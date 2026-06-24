from flask import Flask, request, jsonify
from planner import plan_action
from executor import execute_actions

app = Flask(__name__)

@app.route('/api/command', methods=['POST'])
def handle_android_command():
    data = request.json
    user_command = data.get("command", "")
    print(f"📡 Command received from Android: {user_command}")
    
    # ۱. فرستادن دستور به هوش مصنوعی (planner.py)
    # حافظه موقت خالی فرستاده می‌شود، می‌توانید آن را به دیتابیس وصل کنید
    ai_plan = plan_action(user_command, memory=[]) 
    
    # ۲. اجرای دستور روی ویندوز (executor.py)
    # خروجی این تابع معمولاً جیسون یا متن پردازش شده است
    execution_result = execute_actions(ai_plan) 
    
    return jsonify({
        "status": "success",
        "reply": "Action executed successfully, Sir."
    })

if __name__ == '__main__':
    # این سرور روی پورت 5000 در شبکه محلی شما روشن می‌شود
    app.run(host='0.0.0.0', port=5000)