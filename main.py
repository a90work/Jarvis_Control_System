from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.button import MDFloatingActionButton
from kivymd.uix.label import MDLabel
from kivy.clock import Clock
import requests
import threading

# آدرس آی‌پِی کامپیوتر شما در شبکه وای‌فای خانه
# باید بعد از روشن کردن سرور ویندوز، این مچ شود
SERVER_URL = "http://192.168.1.100:5000/api/command"

class JarvisScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.md_bg_color = [0.01, 0.01, 0.03, 1] # تم تاریک تونی استارک
        
        # وضعیت جارویس
        self.status_label = MDLabel(
            text="JARVIS CORE: STANDBY",
            halign="center",
            theme_text_color="Custom",
            text_color=[0, 0.8, 1, 1], # رنگ آبی نئونی
            font_style="H5",
            pos_hint={"center_x": 0.5, "center_y": 0.6}
        )
        self.add_widget(self.status_label)
        
        # دکمه رآکتور آرک (Arc Reactor) برای صحبت کردن
        self.mic_button = MDFloatingActionButton(
            icon="microphone",
            icon_size="64sp",
            md_bg_color=[0, 0.6, 0.8, 1],
            pos_hint={"center_x": 0.5, "center_y": 0.3},
            on_release=self.start_listening
        )
        self.add_widget(self.mic_button)

    def start_listening(self, instance):
        self.status_label.text = "LISTENING, SIR..."
        self.status_label.text_color = [1, 0.3, 0.3, 1] # قرمز شدن موقع ضبط
        
        # در دنیای واقعی اینجا صدای میکروفون اندروید ضبط می‌شود
        # برای تست اولیه، یک دستور فرضی می‌فرستیم:
        fake_user_command = "open notepad and write Hello from Android"
        
        # اجرای ارسال شبکه در یک Thread جداگانه تا برنامه قفل نکند
        threading.Thread(target=self.send_to_pc, args=(fake_user_command,)).start()

    def send_to_pc(self, command):
        try:
            response = requests.post(SERVER_URL, json={"command": command}, timeout=5)
            if response.status_color == 200:
                reply_text = response.json().get("reply", "Done, Sir.")
                Clock.schedule_once(lambda dt: self.update_status(f"JARVIS: {reply_text}", [0, 1, 0.4, 1]))
            else:
                Clock.schedule_once(lambda dt: self.update_status("SERVER ERROR", [1, 0, 0, 1]))
        except Exception as e:
            Clock.schedule_once(lambda dt: self.update_status("CONNECTION FAILED", [1, 0, 0, 1]))

    def update_status(self, text, color):
        self.status_label.text = text
        self.status_label.text_color = color

class JarvisAndroidApp(MDApp):
    def build(self):
        self.theme_cls.theme_style = "Dark"
        return JarvisScreen()

if __name__ == "__main__":
    JarvisAndroidApp().run()