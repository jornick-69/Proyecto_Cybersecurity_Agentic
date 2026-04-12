import os
import sqlite3

from config import LOCAL_DB_PATH


class MemoryAgent:
    def __init__(self):
        os.makedirs(os.path.dirname(LOCAL_DB_PATH), exist_ok=True)
        self.conn = sqlite3.connect(LOCAL_DB_PATH, check_same_thread=False)
        self._create_tables()

    def _create_tables(self):
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS incidents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_event_id INTEGER,
                timestamp TEXT,
                event_type TEXT,
                username TEXT,
                status TEXT,
                ip TEXT,
                device TEXT,
                engine TEXT,
                risk TEXT,
                score REAL,
                anomaly_type TEXT,
                reason TEXT,
                policy_reason TEXT,
                recommendation TEXT,
                alerted INTEGER,
                known_user INTEGER,
                known_device INTEGER,
                known_ip INTEGER
            )
            """
        )
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS training_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_event_id INTEGER,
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
                details TEXT,
                label INTEGER,
                anomaly_type TEXT,
                known_user INTEGER,
                known_device INTEGER,
                known_ip INTEGER,
                fails_same_context INTEGER,
                fails_same_user INTEGER,
                fails_user_device INTEGER,
                fails_user_ip INTEGER,
                ip_fail_total INTEGER,
                ip_fail_users INTEGER
            )
            """
        )
        self.conn.commit()

    def save_incident(self, row, result):
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT INTO incidents (
                source_event_id, timestamp, event_type, username, status, ip, device, engine,
                risk, score, anomaly_type, reason, policy_reason, recommendation, alerted,
                known_user, known_device, known_ip
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                int(row.get('id')) if row.get('id') is not None else None,
                str(row.get('timestamp')),
                row.get('event_type'),
                row.get('username'),
                row.get('status'),
                row.get('ip'),
                row.get('device'),
                result.get('engine'),
                result.get('risk'),
                result.get('score'),
                result.get('anomaly_type'),
                result.get('reason'),
                result.get('policy_reason'),
                result.get('recommendation'),
                1 if result.get('is_alert') else 0,
                1 if result.get('known_user') else 0,
                1 if result.get('known_device') else 0,
                1 if result.get('known_ip') else 0,
            ),
        )
        self.conn.commit()

    def save_training_record(self, row, result):
        counters = result.get('policy_counters', {})
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT INTO training_data (
                source_event_id, timestamp, event_type, username, status, ip,
                method, path, device, browser, os, session_id, details, label,
                anomaly_type, known_user, known_device, known_ip,
                fails_same_context, fails_same_user, fails_user_device, fails_user_ip,
                ip_fail_total, ip_fail_users
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
                1 if result.get('is_alert') else 0,
                result.get('anomaly_type'),
                1 if result.get('known_user') else 0,
                1 if result.get('known_device') else 0,
                1 if result.get('known_ip') else 0,
                counters.get('fails_same_context', 0),
                counters.get('fails_same_user', 0),
                counters.get('fails_user_device', 0),
                counters.get('fails_user_ip', 0),
                counters.get('ip_fail_total', 0),
                counters.get('ip_fail_users', 0),
            ),
        )
        self.conn.commit()

    def get_training_data(self):
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT timestamp, event_type, username, status, ip, method, path, device,
                   browser, os, session_id, details, label, source_event_id,
                   known_user, known_device, known_ip,
                   fails_same_context, fails_same_user, fails_user_device, fails_user_ip,
                   ip_fail_total, ip_fail_users
            FROM training_data
            """
        )
        return cur.fetchall()

    def count_incidents_for_user(self, username: str) -> int:
        cur = self.conn.cursor()
        cur.execute('SELECT COUNT(*) FROM incidents WHERE username = ?', (username,))
        row = cur.fetchone()
        return int(row[0]) if row else 0
