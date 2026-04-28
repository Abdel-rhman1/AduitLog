import sqlite3

def setup_db():
    conn = sqlite3.connect('logs_analysis.db')
    cursor = conn.cursor()
    # إنشاء جدول لتخزين الأخطاء وتلخيصها
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS issues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            log_level TEXT,
            raw_log TEXT,
            summary TEXT,
            suggested_fix TEXT
        )
    ''')
    conn.commit()
    conn.close()
    print("Database initialized successfully.")

if __name__ == "__main__":
    setup_db()