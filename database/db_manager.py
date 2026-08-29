import sqlite3
from datetime import datetime

class DBManager:
    def __init__(self, db_path="posture_logs.db"):
        self.db_path = db_path
        self.init_db()

    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posture_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                status TEXT NOT NULL,
                neck_angle REAL,
                shoulder_distance REAL
            )
        ''')
        conn.commit()
        conn.close()

    def log_record(self, status, neck_angle, shoulder_distance):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute('''
            INSERT INTO posture_logs (timestamp, status, neck_angle, shoulder_distance)
            VALUES (?, ?, ?, ?)
        ''', (now, status, float(neck_angle), float(shoulder_distance)))
        conn.commit()
        conn.close()