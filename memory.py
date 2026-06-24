import sqlite3
import json
import os

DB_NAME = "jarvis_memory.db"

def init_db():
    """ایجاد دیتابیس هوشمند در صورت عدم وجود"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # جدول ذخیره کل مکالمات (حافظه کوتاه مدت / میان مدت)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversation (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT,
            content TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # جدول حافظه بلندمدت و علایق کاربر (Sir Preferences)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS long_term_memory (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_message(role, content):
    """ذخیره پیام جدید در تاریخچه مکالمات"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO conversation (role, content) VALUES (?, ?)", (role, content))
    conn.commit()
    conn.close()

def load_memory(limit=15):
    """بارگذاری آخرین مکالمات برای دادن پس‌زمینه به مدل"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT role, content FROM conversation ORDER BY id DESC LIMIT ?", (limit,))
    rows = cursor.fetchall()
    conn.close()
    
    # برگرداندن به ترتیب زمانی درست (از قدیم به جدید)
    memory = [{"role": row[0], "content": row[1]} for row in reversed(rows)]
    return memory

def remember_fact(key, value):
    """به خاطر سپردن یک حقیقت مهم درباره کاربر (حافظه بلندمدت واقعی)"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("INSERT OR REPLACE INTO long_term_memory (key, value) VALUES (?, ?)", (key, value))
    conn.commit()
    conn.close()

def get_remembered_facts():
    """دریافت تمام حقایق به خاطر سپرده شده برای تزریق به پرامپت سیستم"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT key, value FROM long_term_memory")
        rows = cursor.fetchall()
    except sqlite3.OperationalError:
        # در صورتی که جدول هنوز ساخته نشده باشد
        rows = []
    conn.close()
    
    if not rows:
        return ""
    
    facts = "\n[CRITICAL MEMORY - Information you remember about Sir]:\n"
    for row in rows:
        facts += f"- {row[0]}: {row[1]}\n"
    return facts

def clear_conversation_memory():
    """پاک کردن حافظه کوتاه مدت مکالمات در صورت نیاز"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM conversation")
    conn.commit()
    conn.close()