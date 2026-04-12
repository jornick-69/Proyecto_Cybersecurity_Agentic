import os
import sqlite3

from config import LOCAL_DB_PATH


class AlertRepository:
    def __init__(self):
        os.makedirs(os.path.dirname(LOCAL_DB_PATH), exist_ok=True)
        self.conn = sqlite3.connect(LOCAL_DB_PATH, check_same_thread=False)
        self._create_table()

    def _create_table(self):
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_event_id INTEGER,
                timestamp TEXT,
                username TEXT,
                ip TEXT,
                risk TEXT,
                anomaly_type TEXT,
                message TEXT,
                viewed INTEGER DEFAULT 0
            )
            """
        )
        self.conn.commit()

    def save_alert(self, source_event_id, timestamp, username, ip, risk, message, anomaly_type):
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT INTO alerts (source_event_id, timestamp, username, ip, risk, anomaly_type, message)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (source_event_id, timestamp, username, ip, risk, anomaly_type, message),
        )
        self.conn.commit()
