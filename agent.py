import time, os, requests, sqlite3, json, re
from watchdog.observers.polling import PollingObserver as Observer
from watchdog.events import FileSystemEventHandler
from dotenv import load_dotenv

# Load environment variables from .env if it exists
load_dotenv()

# --- Configuration ---
# Monitoring the Laravel project's logs
# Use environment variable if provided (useful for Docker), otherwise fallback to the Playstation project path
LOG_DIRECTORY = os.getenv("LOG_DIRECTORY", "/home/abdel-rhman/Documents/Projects/Playstation/storage/logs") 
DB_FILE = "logs_analysis.db"

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
IGNORE_KEYWORDS = ["firebase", "jobs", "queue:work", "worker", "telemetry"]

class LaravelLogHandler(FileSystemEventHandler):
    def __init__(self):
        self.last_positions = {}
        # Pattern for Laravel logs: [2023-10-27 10:00:00] local.ERROR: message
        self.log_pattern = re.compile(r"\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\].*?(\w+)\.(ERROR|CRITICAL|ALERT|EMERGENCY|EXCEPTION): (.*)", re.DOTALL)

    def on_modified(self, event):
        if not event.is_directory and event.src_path.endswith(".log"):
            self.process(event.src_path)

    def process(self, file_path):
        last_pos = self.last_positions.get(file_path, 0)
        try:
            if not os.path.exists(file_path): return
            
            with open(file_path, 'r') as f:
                f.seek(0, os.SEEK_END)
                curr_pos = f.tell()
                if curr_pos < last_pos: last_pos = 0 # Handle log rotation
                
                f.seek(last_pos)
                content = f.read()
                self.last_positions[file_path] = curr_pos

                if not content: return

                # Split by Laravel log entry start
                entries = re.split(r"(\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\])", content)
                
                # entries[0] is everything before the first timestamp
                # Then entries[1] is timestamp, entries[2] is message, etc.
                for i in range(1, len(entries), 2):
                    timestamp = entries[i]
                    message = entries[i+1] if i+1 < len(entries) else ""
                    full_entry = timestamp + message
                    
                    line_up = full_entry.upper()
                    if any(kw.upper() in line_up for kw in ["ERROR", "EXCEPTION", "CRITICAL", "FATAL"]):
                        if any(word.upper() in line_up for word in IGNORE_KEYWORDS):
                            continue
                        self.analyze_with_ai(full_entry, os.path.basename(file_path))
        except Exception as e: 
            print(f"Error processing {file_path}: {e}")

    def analyze_with_ai(self, raw_log, source):
        if not GROQ_API_KEY:
            print("⚠️ GROQ_API_KEY not found. Skipping AI analysis.")
            # Still save but with placeholder
            self.save(raw_log, {"category":"Uncategorized", "severity": 5, "summary_ar": "خطأ يحتاج لتحليل (مفتاح API مفقود)", "fix": "Please provide GROQ_API_KEY in .env"}, source)
            return

        headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
        prompt = f"""Analyze this Laravel log entry from {source}:
        {raw_log}
        
        Provide:
        1. Category: Database, Authentication, Logic, System, or UI.
        2. Severity: 1-10.
        3. Summary (Arabic): A short description of what happened.
        4. Fix (English): Steps to resolve it.
        
        Return ONLY a JSON object:
        {{
            "category": "...",
            "severity": 0,
            "summary_ar": "...",
            "fix": "..."
        }}"""

        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"}
        }
        try:
            r = requests.post(GROQ_URL, headers=headers, json=payload, timeout=20)
            r.raise_for_status()
            data = json.loads(r.json()['choices'][0]['message']['content'])
            self.save(raw_log, data, source)
            print(f"✅ Analyzed: {data.get('summary_ar')}")
        except Exception as e: 
            print(f"❌ AI Analysis Failed: {e}")

    def save(self, raw, ai, source):
        try:
            conn = sqlite3.connect(DB_FILE)
            conn.execute("INSERT INTO issues (raw_log, summary, suggested_fix, category, severity, source_file) VALUES (?, ?, ?, ?, ?, ?)", 
                         (raw, ai.get('summary_ar'), ai.get('fix'), ai.get('category'), ai.get('severity'), source))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Error saving to DB: {e}")

def init_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP, 
            raw_log TEXT, 
            summary TEXT, 
            suggested_fix TEXT, 
            category TEXT, 
            severity INTEGER, 
            source_file TEXT
        )
    """)
    conn.close()

if __name__ == "__main__":
    init_db()
    
    if not os.path.exists(LOG_DIRECTORY):
        print(f"Creating log directory: {LOG_DIRECTORY}")
        os.makedirs(LOG_DIRECTORY, exist_ok=True)

    print(f"🚀 AuditLog Agent started. Monitoring: {LOG_DIRECTORY}")
    
    event_handler = LaravelLogHandler()
    
    # Initial scan of existing log files
    for filename in os.listdir(LOG_DIRECTORY):
        if filename.endswith(".log"):
            full_path = os.path.join(LOG_DIRECTORY, filename)
            print(f"Initial scan of: {filename}")
            event_handler.process(full_path)

    observer = Observer()
    observer.schedule(event_handler, path=LOG_DIRECTORY, recursive=False)
    observer.start()

    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()