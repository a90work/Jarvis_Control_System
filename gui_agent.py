import customtkinter as ctk
import threading
import sounddevice as sd
import scipy.io.wavfile as wav
import speech_recognition as sr
import os
import time
import random
import numpy as np
import asyncio
import io  
import pygame  
import math
import cv2  # کتابخانه پایش محیطی چشم جارویس

# کتابخانه‌های گرافیکی هولوگرام
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import edge_tts

# هسته منطقی سیستم
from memory import init_db, save_message, load_memory
from planner import plan_action, generate_final_speech
from executor import execute_actions

ctk.set_appearance_mode("dark")

# کانفیگ میکسر صوتی سرعت بالا
pygame.mixer.init(frequency=24000, size=-16, channels=1, buffer=512)

class JarvisIronManHUD(ctk.CTk):
    def __init__(self):
        super().__init__()

        # حالت تمام صفحه بدون حاشیه هولوگرافیک ویندوز
        self.attributes('-fullscreen', True)
        self.configure(fg_color="#020205") 
        
        # متغیرهای سیستم صوتی و بینایی
        self.is_recording = False
        self.audio_data = []
        self.memory = []
        self.fs = 16000
        self.chunk_size = 1024
        self.camera_active = True

        init_db()
        self.memory = load_memory(limit=10)

        # رنگ‌های تم Stark HUD
        self.theme_cyan = "#00D2FF"
        self.theme_blue = "#006699"
        self.theme_red = "#FF3366"
        self.theme_amber = "#FFCC00"
        
        # ----------------------------------------------------
        # ساخت بخش‌های بالایی HUD
        # ----------------------------------------------------
        self.top_hud = ctk.CTkFrame(self, fg_color="transparent")
        self.top_hud.pack(fill="x", padx=40, pady=20)
        
        self.title_label = ctk.CTkLabel(self.top_hud, text="MARK-LXXXV  H.U.D  INTERFACE // OPTIC CORE ACTIVE", 
                                       font=ctk.CTkFont(family="Orbitron", size=18, weight="bold"), text_color=self.theme_cyan)
        self.title_label.pack(side="left")
        
        self.close_btn = ctk.CTkButton(self, text="[ DISCONNECT CORE ]", font=ctk.CTkFont(family="Consolas", size=11, weight="bold"),
                                       fg_color="transparent", text_color=self.theme_red, hover_color="#220005", width=140, command=self.quit_system)
        self.close_btn.place(relx=0.98, rely=0.02, anchor="ne")

        # ----------------------------------------------------
        # ساخت استیج مرکزی (آرک راکت تونی استارک)
        # ----------------------------------------------------
        self.center_stage = ctk.CTkFrame(self, fg_color="transparent")
        self.center_stage.pack(fill="both", expand=True, padx=40)

        # بوم نقاشی هولوگرام مرکزی
        self.arc_canvas = ctk.CTkCanvas(self.center_stage, width=350, height=350, bg="#020205", highlightthickness=0)
        self.arc_canvas.pack(pady=10)
        
        self.angle_ring1 = 0
        self.angle_ring2 = 180
        self.pulse_radius = 60
        self.pulse_dir = 1
        
        # ----------------------------------------------------
        # لایه تصویرسازی امواج صوتی قرینه مانیتورینگ
        # ----------------------------------------------------
        self.wave_frame = ctk.CTkFrame(self.center_stage, fg_color="transparent")
        self.wave_frame.pack(fill="x", pady=5)
        
        self.fig = Figure(figsize=(7, 1.2), facecolor='#020205')
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor('#020205')
        self.ax.get_xaxis().set_visible(False)
        self.ax.get_yaxis().set_visible(False)
        for spine in self.ax.spines.values(): spine.set_visible(False)
        
        self.x_wave = np.linspace(0, self.chunk_size, self.chunk_size)
        self.line_left, = self.ax.plot(self.x_wave, np.zeros(self.chunk_size), color=self.theme_cyan, lw=1.5, alpha=0.8)
        self.line_right, = self.ax.plot(self.x_wave, np.zeros(self.chunk_size), color=self.theme_blue, lw=1, alpha=0.5)
        self.ax.set_ylim(-10000, 10000)

        self.wave_canvas = FigureCanvasTkAgg(self.fig, master=self.wave_frame)
        self.wave_canvas.get_tk_widget().pack(fill="none", expand=True)

        # ----------------------------------------------------
        # کنسول شیشه‌ای چت‌ها و لاگ‌ها (Terminal Display)
        # ----------------------------------------------------
        self.console_frame = ctk.CTkFrame(self.center_stage, fg_color="#060914", border_color=self.theme_blue, border_width=1, corner_radius=10)
        self.console_frame.pack(fill="both", expand=True, padx=80, pady=10)
        
        self.chat_display = ctk.CTkTextbox(self.console_frame, font=ctk.CTkFont(family="Consolas", size=13), 
                                           fg_color="transparent", text_color="#A0D0E0", border_width=0)
        self.chat_display.pack(fill="both", expand=True, padx=15, pady=10)
        self.chat_display.configure(state="disabled")

        # نوار وضعیت سیستم در ویندوز
        self.status_label = ctk.CTkLabel(self, text="⚡ CORE STATUS: ONLINE // LINK SECURE", font=ctk.CTkFont(family="Consolas", size=12, weight="bold"), text_color="#00FF66")
        self.status_label.pack(pady=2)

        # دکمه نئونی و مینیمال برقراری ارتباط صوتی
        self.mic_button = ctk.CTkButton(self, text="⚡ HOLD TO ACCESS JARVIS CORE ⚡", font=ctk.CTkFont(family="Orbitron", size=14, weight="bold"), 
                                        fg_color="#041226", hover_color="#00D2FF", text_color=self.theme_cyan,
                                        height=45, width=450, corner_radius=10, border_width=1, border_color=self.theme_blue)
        self.mic_button.pack(side="bottom", pady=20)
        
        self.mic_button.bind("<ButtonPress-1>", self.start_recording)
        self.mic_button.bind("<ButtonRelease-1>", self.stop_recording)
        self.bind("<Escape>", lambda e: self.quit_system())

        # اجرای لوپ چرخش هولوگرام مرکزی و استارت پایش موازی دوربین محیطی
        self.animate_ironman_hud()
        threading.Thread(target=self.run_perimeter_camera_scan, daemon=True).start()

        # پیام و وویس خوش‌آمدگویی استارکی
        self.append_chat("JARVIS", "Systems fully operational, Sir. Optic sensors calibrated. I am online.")
        threading.Thread(target=self.run_tts_safe, args=("Systems fully operational, Sir. Optic sensors calibrated. I am online.",), daemon=True).start()

    # ----------------------------------------------------
    # 👁️ سیستم پایش زنده محیطی دوربین (Perimeter Surveillance)
    # ----------------------------------------------------
    def run_perimeter_camera_scan(self):
        """اسکنر دوربین لپ‌تاپ: تشخیص حضور سرور و خوش‌آمدگویی هوشمند"""
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("[surveillance core] Webcam offline.")
            return

        # لود کردن فایل تشخیص الگوی صورت پیش‌فرض OpenCV
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        user_detected_once = False
        
        while self.camera_active:
            ret, frame = cap.read()
            if not ret:
                time.sleep(2)
                continue
                
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5, minSize=(60, 60))
            
            # اگر چهره شما ردیابی شد و هنوز خوش‌آمدگویی صوتی انجام نشده است
            if len(faces) > 0 and not user_detected_once:
                user_detected_once = True
                self.update_status("👤 SECURITY PROTOCOL: SIR DETECTED AT MAIN TERMINAL", self.theme_cyan)
                self.append_chat("JARVIS", "Welcome back, Sir. Visual confirmation achieved. It is splendid to see you.")
                threading.Thread(target=self.run_tts_safe, args=("Welcome back, Sir. Visual confirmation achieved. It is splendid to see you.",), daemon=True).start()
                
            # اگر شما از جلوی لپ‌تاپ بلند شدید، سیستم آماده تشخیص مجدد می‌شود
            elif len(faces) == 0 and user_detected_once:
                user_detected_once = False
                self.update_status("⚡ CORE STATUS: ONLINE // LINK SECURE", "#00FF66")
                
            time.sleep(1.5) # پایش دوره‌ای بهینه‌سازی شده برای جلوگیری از داغ شدن پردازنده
            
        cap.release()

    # ----------------------------------------------------
    # انیمیشن پیشرفته دایره‌ای کروی مارک ۸۵ (Stark Core Animation)
    # ----------------------------------------------------
    def animate_ironman_hud(self):
        self.arc_canvas.delete("all")
        cx, cy = 175, 175
        
        # ۱. تپش هسته اصلی داخل راکتور (Arc Glow)
        self.pulse_radius += self.pulse_dir * 0.8
        if self.pulse_radius > 46 or self.pulse_radius < 38:
            self.pulse_dir *= -1
        self.arc_canvas.create_oval(cx-self.pulse_radius, cy-self.pulse_radius, cx+self.pulse_radius, cy+self.pulse_radius, fill="#041830", outline=self.theme_cyan, width=2)
        self.arc_canvas.create_oval(cx-20, cy-20, cx+20, cy+20, fill=self.theme_cyan, outline="#FFFFFF", width=1)
        
        # ۲. حلقه متقاطع اول (ساعتگرد)
        self.angle_ring1 = (self.angle_ring1 + 3) % 360
        for i in range(0, 360, 45):
            start_a = self.angle_ring1 + i
            self.arc_canvas.create_arc(cx-90, cy-90, cx+90, cy+90, start=start_a, extent=25, outline=self.theme_cyan, width=4, style="arc")
            
        # ۳. حلقه متقاطع دوم (پاد ساعتگرد)
        self.angle_ring2 = (self.angle_ring2 - 2) % 360
        for j in range(0, 360, 60):
            start_b = self.angle_ring2 + j
            self.arc_canvas.create_arc(cx-120, cy-120, cx+120, cy+120, start=start_b, extent=35, outline=self.theme_blue, width=2, style="arc")
            
        # ۴. رادارهای HUD خارجی معلق
        self.arc_canvas.create_arc(cx-145, cy-145, cx+145, cy+145, start=self.angle_ring1, extent=120, outline=self.theme_blue, width=1, style="arc")
        self.arc_canvas.create_arc(cx-150, cy-150, cx+150, cy+150, start=self.angle_ring2, extent=80, outline=self.theme_cyan, width=1, style="arc")
        
        self.after(25, self.animate_ironman_hud)

    def append_chat(self, sender, message):
        self.after(0, lambda: self._safe_append_chat(sender, message))

    def _safe_append_chat(self, sender, message):
        self.chat_display.configure(state="normal")
        timestamp = time.strftime("%H:%M:%S")
        if sender == "YOU":
            self.chat_display.insert("end", f"[{timestamp}] 👤 STARK_CORE // {message}\n\n")
        else:
            self.chat_display.insert("end", f"[{timestamp}] 🤖 JARVIS_CORE // {message}\n\n")
        self.chat_display.see("end")
        self.chat_display.configure(state="disabled")

    def update_status(self, text, color="#00D2FF"):
        self.after(0, lambda: self._safe_update_status(text, color))

    def _safe_update_status(self, text, color):
        self.status_label.configure(text=text, text_color=color)

    # ----------------------------------------------------
    # سیستم ضبط فرکانس و مانیتورینگ صوتی
    # ----------------------------------------------------
    def start_recording(self, event):
        if self.is_recording: return
        self.is_recording = True
        self.audio_data = []
        
        self.update_status("🔴 HUD_LINK: CAPTURING AUDIO STREAM...", self.theme_red)
        self.mic_button.configure(fg_color="#400A14", border_color=self.theme_red)

        def callback(indata, frames, time, status):
            if self.is_recording:
                self.audio_data.append(indata.copy())
                y_signal = indata[:, 0]
                self.line_left.set_ydata(y_signal)
                self.line_right.set_ydata(-y_signal * 0.6)
                self.wave_canvas.draw_idle()

        self.stream = sd.InputStream(samplerate=self.fs, channels=1, blocksize=self.chunk_size, callback=callback, dtype='int16')
        self.stream.start()

    def stop_recording(self, event):
        if not self.is_recording: return
        self.is_recording = False
        
        self.update_status("⚙️ GRID ANALYZING: RECONSTRUCTING MATRIX...", self.theme_amber)
        self.mic_button.configure(fg_color="#041226", border_color=self.theme_blue)
        
        self.stream.stop()
        self.stream.close()

        self.line_left.set_ydata(np.zeros(self.chunk_size))
        self.line_right.set_ydata(np.zeros(self.chunk_size))
        self.wave_canvas.draw_idle()

        if len(self.audio_data) == 0:
            self.update_status("⚡ CORE STATUS: ONLINE // LINK SECURE", "#00FF66")
            return

        threading.Thread(target=self.process_pipeline, daemon=True).start()

    def process_pipeline(self):
        filename = "cinema_voice.wav"
        audio_np = np.concatenate(self.audio_data, axis=0)
        wav.write(filename, self.fs, audio_np)

        r = sr.Recognizer()
        user_input = ""
        if os.path.exists(filename):
            with sr.AudioFile(filename) as source:
                audio = r.record(source)
            try: user_input = r.recognize_google(audio)
            except: user_input = ""
            try: os.remove(filename)
            except: pass

        if not user_input.strip():
            self.update_status("⚡ CORE STATUS: ONLINE // LINK SECURE", "#00FF66")
            return

        self.append_chat("YOU", user_input)
        save_message("user", user_input)
        self.memory.append({"role": "user", "content": user_input})

        self.update_status("🧠 QUANTUM COMPUTING: COMPUTING...", self.theme_cyan)
        
        planner_response = plan_action(self.memory, user_input)
        execution = execute_actions(planner_response)
        
        if execution["is_tool"]:
            combined_results = " | ".join([str(r) for r in execution["results"]])
            final_response = generate_final_speech(user_input, combined_results)
        else:
            final_response = execution["message"]

        self.append_chat("JARVIS", final_response)
        save_message("assistant", final_response)
        self.memory.append({"role": "assistant", "content": final_response})

        threading.Thread(target=self.run_tts_safe, args=(final_response,), daemon=True).start()
        self.update_status("⚡ CORE STATUS: ONLINE // LINK SECURE", "#00FF66")

    def run_tts_safe(self, text):
        try:
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
            asyncio.run(self.speak_audio_ai(text))
        except Exception as e:
            print("Loop Execution Safe Wrapper Log:", e)

    async def speak_audio_ai(self, text):
        try:
            voice_style = "en-GB-RyanNeural"
            communicate = edge_tts.Communicate(text, voice_style)
            
            audio_buffer = io.BytesIO()
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_buffer.write(chunk["data"])
            
            audio_buffer.seek(0)
            
            pygame.mixer.music.load(audio_buffer, "mp3")
            pygame.mixer.music.play()
            
            while pygame.mixer.music.get_busy():
                await asyncio.sleep(0.05)
                
        except Exception as e:
            print("In-Memory Sound Stream Error:", e)

    def quit_system(self):
        self.camera_active = False
        pygame.mixer.quit()
        self.destroy()

if __name__ == "__main__":
    app = JarvisIronManHUD()
    app.mainloop()