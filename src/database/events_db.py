import sqlite3
import cv2
import os
from datetime import datetime


class EventsDB:
    def __init__(self, db_name="retail_analytics.db"):
        self.db_name = db_name
        # Определяем корень проекта относительно этого файла
        self.base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.db_path = os.path.join(self.base_dir, self.db_name)
        self.events_dir = os.path.join(self.base_dir, "data", "events")

        # Создаем папку для скриншотов, если её нет
        if not os.path.exists(self.events_dir):
            os.makedirs(self.events_dir, exist_ok=True)

        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_table()

    def create_table(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                event_type TEXT,
                count INTEGER,
                image_path TEXT
            )
        ''')
        self.conn.commit()

    def log_event(self, event_type, count, frame=None):
        db_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        file_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        image_path = ""

        if frame is not None:
            image_name = f"{event_type}_{file_timestamp}.jpg"
            # Сохраняем путь относительно корня проекта для удобства дашборда
            relative_path = os.path.join("data", "events", image_name)
            full_path = os.path.join(self.base_dir, relative_path)

            # Сохранение кадра (OpenCV imwrite)
            success = cv2.imwrite(full_path, frame)
            if success:
                image_path = relative_path

        try:
            self.cursor.execute(
                "INSERT INTO events (timestamp, event_type, count, image_path) VALUES (?, ?, ?, ?)",
                (db_timestamp, event_type, count, image_path)
            )
            self.conn.commit()
        except Exception as e:
            print(f"Database error: {e}")

    def close(self):
        self.conn.close()