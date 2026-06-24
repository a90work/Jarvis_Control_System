import os
import subprocess
import webbrowser
import json
import pyautogui
import psutil
import time
import requests
import ctypes
import base64
from bs4 import BeautifulSoup
from duckduckgo_search import DDGS
from groq import Groq

# استفاده از کلید پروژه اصلی شما
GROQ_API_KEY = ""

def open_app(app_name):
    """باز کردن برنامه‌های اصلی ویندوز با پشتیبانی از مسیرهای پیش‌فرض سیستم"""
    apps = {
        "notepad": "notepad.exe", 
        "calculator": "calc.exe", 
        "paint": "mspaint.exe", 
        "explorer": "explorer.exe", 
        "cmd": "cmd.exe", 
        "chrome": os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        "google chrome": os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        "edge": os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe")
    }
    
    if not os.path.exists(apps["chrome"]):
        apps["chrome"] = os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe")
        apps["google chrome"] = apps["chrome"]

    name = app_name.lower().strip()
    if name in apps:
        try:
            subprocess.Popen(apps[name])
            time.sleep(1.0) 
            return f"Successfully opened {app_name}."
        except Exception as e:
            return f"Failed to open {app_name}: {str(e)}"
    
    try:
        subprocess.Popen(name if name.endswith(".exe") else f"{name}.exe")
        time.sleep(1.2)
        return f"Attempted to open process '{app_name}' directly."
    except:
        return f"Application '{app_name}' not recognized."

def close_app(app_name):
    """بستن اجباری یک برنامه در حال اجرا"""
    name = app_name.lower().strip()
    if not name.endswith(".exe") and name not in ["explorer", "cmd"]:
        name = f"{name}.exe"
    
    deleted = False
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] and proc.info['name'].lower() == name:
            try:
                proc.kill()
                deleted = True
            except:
                pass
    if deleted:
        return f"Successfully terminated all instances of '{app_name}'."
    return f"No active process named '{app_name}' was found running."

def open_url(url):
    """باز کردن لینک‌ها در مرورگر پیش‌فرض سیستم"""
    clean_url = url.strip()
    if not clean_url.startswith("http://") and not clean_url.startswith("https://"):
        clean_url = "https://" + clean_url
    try:
        webbrowser.open(clean_url)
        return f"Successfully opened URL: {clean_url}"
    except Exception as e:
        return f"Failed to open link: {str(e)}"

def type_text(text):
    """تایپ مستقیم متون در پنجره فعال ویندوز"""
    try:
        pyautogui.write(text, interval=0.01)
        return f"Successfully typed the specified text sequence."
    except Exception as e:
        return f"Typing sequence failed: {str(e)}"

def press_key(key_name):
    """فشردن دکمه‌های کیبورد"""
    try:
        key = key_name.lower().strip()
        if "+" in key:
            parts = key.split("+")
            for p in parts: pyautogui.keyDown(p.strip())
            for p in reversed(parts): pyautogui.keyUp(p.strip())
        else:
            pyautogui.press(key)
        return f"Successfully simulated keypress: {key_name}"
    except Exception as e:
        return f"Keypress simulation failed: {str(e)}"

def mouse_click(action="left"):
    """کنترل کلیک‌های ماوس"""
    try:
        act = action.lower().strip()
        if "right" in act: pyautogui.rightClick()
        elif "double" in act: pyautogui.doubleClick()
        else: pyautogui.click()
        return f"Executed {act} mouse click."
    except Exception as e:
        return f"Mouse interaction failed: {str(e)}"

def create_desktop_file(filename, content):
    """ایجاد فایل متنی روی دسکتاپ"""
    try:
        desktop = os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop')
        file_path = os.path.join(desktop, filename)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"File '{filename}' successfully created on Sir's Desktop."
    except Exception as e:
        return f"Failed to create desktop file: {str(e)}"

def set_system_volume(action):
    """تنظیم صدا"""
    act = action.lower().strip()
    try:
        if "up" in act or "increase" in act:
            for _ in range(5): pyautogui.press("volumeup")
            return "System volume increased."
        elif "down" in act or "decrease" in act:
            for _ in range(5): pyautogui.press("volumedown")
            return "System volume decreased."
        elif "mute" in act:
            pyautogui.press("volumemute")
            return "System audio muted/unmuted."
    except Exception as e:
        return f"Audio core tracking error: {str(e)}"
    return "Volume operation parameter unrecognized."

def web_search(query):
    """جستجوی سریع وب از طریق داک‌داک‌گو"""
    try:
        with DDGS() as ddgs:
            results = [r for r in ddgs.text(query, max_results=3)]
        if results:
            summary = " | ".join([f"Title: {res['title']} - Snippet: {res['body']}" for res in results])
            return summary
        return "No relevant web resources located, Sir."
    except Exception as e:
        return f"Web crawling failed: {str(e)}"

def run_terminal_command(command):
    """اجرای فرآیندهای خط فرمان"""
    try:
        result = subprocess.run(command, shell=True, text=True, capture_output=True, timeout=10)
        output = result.stdout if result.stdout else result.stderr
        return f"Command execution completed. Output: {output[:300]}"
    except Exception as e:
        return f"Shell termination error: {str(e)}"

def take_screenshot(path="screenshot.png"):
    """گرفتن اسکرین شات پیش‌فرض"""
    try:
        screenshot = pyautogui.screenshot()
        screenshot.save(path)
        return path
    except Exception as e:
        return f"Optic link snapshot failure: {str(e)}"

def analyze_screen(user_request="Describe what is on the screen"):
    """👁️ چشم مانیتور: کپچر، فشرده‌سازی و آنالیز تصویر با مدل اختصاصی ویژن"""
    try:
        import cv2 # برای فشرده‌سازی سطح بالا
        img_path = "temp_vision_core.png"
        
        # گرفتن اسکرین‌شات
        take_screenshot(img_path)
        
        if not os.path.exists(img_path):
            return "Optic error: Unable to capture screen surface, Sir."
            
        # ریسایز و فشرده‌سازی عکس برای جلوگیری از ارور 403 پلتفرم Groq
        img = cv2.imread(img_path)
        # کاهش رزولوشن به کیفیت بهینه برای مدل‌های بینایی
        img_resized = cv2.resize(img, (1024, 768), interpolation=cv2.INTER_AREA)
        cv2.imwrite(img_path, img_resized, [cv2.IMWRITE_PNG_COMPRESSION, 9])
        
        with open(img_path, "rb") as image_file:
            base64_image = base64.b64encode(image_file.read()).decode('utf-8')
            
        try: os.remove(img_path)
        except: pass
        
        # زدن ریکوئست مستقیم به مدل اختصاصی بینایی لاما
        v_client = Groq(api_key=GROQ_API_KEY)
        v_response = v_client.chat.completions.create(
            model="llama-3.2-11b-vision-preview", # مدل حتما باید ویژن باشد
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": f"You are JARVIS. Answer Sir's request based on this image: {user_request}"},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{base64_image}"}}
                    ]
                }
            ],
            temperature=0.2
        )
        return v_response.choices[0].message.content.strip()
    except Exception as e:
        return f"Visual Core processing failed: {str(e)}"
    
def get_system_info():
    """دریافت جزییات سخت‌افزاری سیستم"""
    try:
        cpu = psutil.cpu_percent(interval=0.1)
        ram = psutil.virtual_memory().percent
        battery = psutil.sensors_battery()
        bat_str = f"{battery.percent}%" if battery else "Unknown"
        return f"Central Processor: {cpu}%, Memory Usage: {ram}%, Power Supply Core: {bat_str}."
    except Exception as e:
        return f"Hardware matrix tracking error: {str(e)}"

def execute_actions(planner_output):
    """مپ کردن ابزارها و فرستادن خروجی نهایی به پلنر صوتی"""
    response = {"is_tool": False, "results": [], "message": ""}
    
    try:
        data = json.loads(planner_output)
        if "tools" in data and data["tools"]:
            response["is_tool"] = True
            for tool in data["tools"]:
                tool_name = tool.get("name")
                args = tool.get("arguments", {})
                
                if tool_name == "open_app": res = open_app(args.get("app_name", ""))
                elif tool_name == "close_app": res = close_app(args.get("app_name", ""))
                elif tool_name == "open_url": res = open_url(args.get("url", ""))
                elif tool_name == "type_text": res = type_text(args.get("text", ""))
                elif tool_name == "press_key": res = press_key(args.get("key_name", ""))
                elif tool_name == "mouse_click": res = mouse_click(args.get("action", ""))
                elif tool_name == "create_desktop_file": res = create_desktop_file(args.get("filename", ""), args.get("content", ""))
                elif tool_name == "set_system_volume": res = set_system_volume(args.get("action", ""))
                elif tool_name == "web_search": res = web_search(args.get("query", ""))
                elif tool_name == "run_terminal_command": res = run_terminal_command(args.get("command", ""))
                elif tool_name == "take_screenshot": res = take_screenshot(args.get("path", "screenshot.png"))
                elif tool_name == "analyze_screen": res = analyze_screen(args.get("user_request", "Describe what is on the screen"))
                elif tool_name == "get_system_info": res = get_system_info()
                else: res = f"Unknown tool structure '{tool_name}'."
                
                response["results"].append(res)
                time.sleep(0.1)
        else:
            response["is_tool"] = False
            response["message"] = data.get("message", "Processing completed, Sir.")
    except Exception as e:
        response["is_tool"] = False
        response["message"] = planner_output
        
    return response