import os
import sqlite3
from datetime import datetime, timedelta

from config import (
    ALERT_COOLDOWN_MINUTES,
    BASELINE_SUCCESS_MIN,
    FAIL_WINDOW_MINUTES,
    KNOWN_DEVICE_MIN_SUCCESSES,
    KNOWN_IP_MIN_SUCCESSES,
    LOCAL_DB_PATH,
)


class BehaviorRepository:
    def __init__(self):
        os.makedirs(os.path.dirname(LOCAL_DB_PATH), exist_ok=True)
        self.conn = sqlite3.connect(LOCAL_DB_PATH, check_same_thread=False)

    def _to_str(self, dt):
        if isinstance(dt, str):
            return dt
        return dt.strftime('%Y-%m-%d %H:%M:%S')

    def _window_start(self, current_ts, minutes=FAIL_WINDOW_MINUTES):
        if isinstance(current_ts, str):
            current_ts = datetime.fromisoformat(current_ts.replace('Z', ''))
        return self._to_str(current_ts - timedelta(minutes=minutes))

    def get_user_baseline(self, username: str) -> dict:
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT COUNT(*) FROM events
            WHERE username = ? AND event_type = 'login_attempt' AND status = 'success'
            """,
            (username,),
        )
        total_success = int((cur.fetchone() or [0])[0])
        return {'known_user': total_success >= BASELINE_SUCCESS_MIN, 'total_success': total_success}

    def is_known_device(self, username: str, device: str) -> bool:
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT COUNT(*) FROM events
            WHERE username = ? AND device = ? AND event_type = 'login_attempt' AND status = 'success'
            """,
            (username, device),
        )
        return int((cur.fetchone() or [0])[0]) >= KNOWN_DEVICE_MIN_SUCCESSES

    def is_known_ip(self, username: str, ip: str) -> bool:
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT COUNT(*) FROM events
            WHERE username = ? AND ip = ? AND event_type = 'login_attempt' AND status = 'success'
            """,
            (username, ip),
        )
        return int((cur.fetchone() or [0])[0]) >= KNOWN_IP_MIN_SUCCESSES

    def count_failures_same_context(self, username: str, ip: str, device: str, current_ts, minutes=FAIL_WINDOW_MINUTES) -> int:
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT COUNT(*) FROM events
            WHERE username = ? AND ip = ? AND device = ?
              AND event_type = 'login_attempt' AND status = 'failed' AND timestamp >= ?
            """,
            (username, ip, device, self._window_start(current_ts, minutes)),
        )
        return int((cur.fetchone() or [0])[0])

    def count_failures_same_user(self, username: str, current_ts, minutes=FAIL_WINDOW_MINUTES) -> int:
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT COUNT(*) FROM events
            WHERE username = ? AND event_type = 'login_attempt' AND status = 'failed' AND timestamp >= ?
            """,
            (username, self._window_start(current_ts, minutes)),
        )
        return int((cur.fetchone() or [0])[0])

    def count_failures_user_device(self, username: str, device: str, current_ts, minutes=FAIL_WINDOW_MINUTES) -> int:
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT COUNT(*) FROM events
            WHERE username = ? AND device = ? AND event_type = 'login_attempt' AND status = 'failed' AND timestamp >= ?
            """,
            (username, device, self._window_start(current_ts, minutes)),
        )
        return int((cur.fetchone() or [0])[0])

    def count_failures_user_ip(self, username: str, ip: str, current_ts, minutes=FAIL_WINDOW_MINUTES) -> int:
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT COUNT(*) FROM events
            WHERE username = ? AND ip = ? AND event_type = 'login_attempt' AND status = 'failed' AND timestamp >= ?
            """,
            (username, ip, self._window_start(current_ts, minutes)),
        )
        return int((cur.fetchone() or [0])[0])

    def count_failures_from_ip(self, ip: str, current_ts, minutes=FAIL_WINDOW_MINUTES) -> int:
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT COUNT(*) FROM events
            WHERE ip = ? AND event_type = 'login_attempt' AND status = 'failed' AND timestamp >= ?
            """,
            (ip, self._window_start(current_ts, minutes)),
        )
        return int((cur.fetchone() or [0])[0])

    def count_distinct_users_failed_from_ip(self, ip: str, current_ts, minutes=FAIL_WINDOW_MINUTES) -> int:
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT COUNT(DISTINCT username) FROM events
            WHERE ip = ? AND event_type = 'login_attempt' AND status = 'failed' AND timestamp >= ?
            """,
            (ip, self._window_start(current_ts, minutes)),
        )
        return int((cur.fetchone() or [0])[0])

    def count_recent_incidents_for_user(self, username: str, current_ts, minutes=FAIL_WINDOW_MINUTES, risk: str | None = None) -> int:
        cur = self.conn.cursor()
        if risk:
            cur.execute(
                'SELECT COUNT(*) FROM incidents WHERE username = ? AND risk = ? AND timestamp >= ?',
                (username, risk, self._window_start(current_ts, minutes)),
            )
        else:
            cur.execute(
                'SELECT COUNT(*) FROM incidents WHERE username = ? AND timestamp >= ?',
                (username, self._window_start(current_ts, minutes)),
            )
        return int((cur.fetchone() or [0])[0])

    def was_alert_sent_recently(self, username: str, ip: str, anomaly_type: str, current_ts, minutes=ALERT_COOLDOWN_MINUTES) -> bool:
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT COUNT(*) FROM alerts
            WHERE username = ? AND ip = ? AND anomaly_type = ? AND timestamp >= ?
            """,
            (username, ip, anomaly_type, self._window_start(current_ts, minutes)),
        )
        return int((cur.fetchone() or [0])[0]) > 0
