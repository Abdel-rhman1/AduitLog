import time
import sqlite3
import requests
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# --- الإعدادات ---
LOG_FILE_TO_WATCH = "E:\Systems\Estimation\storage\laravel.log"  # غير المسار لمسار ملفك
OLLAMA_API_URL = "http://192.168.5.28:11434/api/generate"

import os
OLLAMA_API_URL = os.getenv("OLLAMA_URL", "http://host.docker.internal:11434/api/generate")

MODEL_NAME = "llama3" # أو mistral

class LogAgentHandler(FileSystemEventHandler):
    def on_modified(self, event):
        # التأكد أن التغيير حصل في ملف الـ log المحدد
        if event.src_path == LOG_FILE_TO_WATCH:
            with open(LOG_FILE_TO_WATCH, 'r') as f:
                lines = f.readlines()
                if not lines: return
                last_line = lines[-1].strip()
                
                # نفلتر فقط السطور التي تحتوي على أخطاء
                keywords = ["ERROR", "EXCEPTION", "CRITICAL", "FAILED"]
                if any(word in last_line.upper() for word in keywords):
                    print(f"New error detected: {last_line[:50]}...")
                    self.analyze_with_ai(last_line)

    def analyze_with_ai(self, log_line):
        prompt = (
            f"Analyze this log entry: '{log_line}'. "
            "Provide a short summary and a potential fix. "
            "Format your answer as: Summary: [text] | Fix: [text]"
        )
        
        try:
            response = requests.post(OLLAMA_API_URL, json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False
            })
            result = response.json().get('response', '')
            self.save_to_dashboard(log_line, result)
        except Exception as e:
            print(f"AI Analysis failed: {e}")

    def save_to_dashboard(self, raw, ai_output):
        # تقسيم رد الذكاء الاصطناعي لسهولة العرض
        parts = ai_output.split('|')
        summary = parts[0].replace('Summary:', '').strip() if len(parts) > 0 else ai_output
        fix = parts[1].replace('Fix:', '').strip() if len(parts) > 1 else "Check logs for details"

        conn = sqlite3.connect('logs_analysis.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO issues (log_level, raw_log, summary, suggested_fix) 
            VALUES (?, ?, ?, ?)
        ''', ("ERROR", raw, summary, fix))
        conn.commit()
        conn.close()
        print("Dashboard updated with new analysis.")

if __name__ == "__main__":
    print(f"Agent started... Watching: {LOG_FILE_TO_WATCH}")
    event_handler = LogAgentHandler()
    observer = Observer()
    observer.schedule(event_handler, path=".", recursive=False) # يراقب المجلد الحالي
    observer.start()
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()