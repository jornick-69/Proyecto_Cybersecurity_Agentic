import os
import sqlite3

from config import LOCAL_DB_PATH


class EventRepository:
    def __init__(self):
        os.makedirs(os.path.dirname(LOCAL_DB_PATH), exist_ok=True)
        self.conn = sqlite3.connect(LOCAL_DB_PATH, check_same_thread=False)
        self._create_table()

    def _create_table(self):
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_event_id INTEGER UNIQUE,
                timestamp TEXT,
                event_type TEXT,
                username TEXT,
                status TEXT,
                ip TEXT,
                method TEXT,
                path TEXT,
                device TEXT,
                browser TEXT,
                os TEXT,
                session_id TEXT,
                details TEXT
            )
            """
        )
        self.conn.commit()

    def save_event(self, row: dict):
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT OR IGNORE INTO events (
                source_event_id, timestamp, event_type, username, status, ip,
                method, path, device, browser, os, session_id, details
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(row.get('id')) if row.get('id') is not None else None,
                str(row.get('timestamp')),
                row.get('event_type'),
                row.get('username'),
                row.get('status'),
                row.get('ip'),
                row.get('method'),
                row.get('path'),
                row.get('device'),
                row.get('browser'),
                row.get('os'),
                row.get('session_id'),
                row.get('details'),
            ),
        )
        self.conn.commit()
