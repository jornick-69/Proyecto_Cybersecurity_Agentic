import sqlite3

import pandas as pd

from config import LOCAL_DB_PATH


class DashboardService:
    def __init__(self):
        self.conn = sqlite3.connect(LOCAL_DB_PATH, check_same_thread=False)

    def get_metrics(self):
        metrics = {}
        metrics['total_events'] = pd.read_sql_query('SELECT COUNT(*) AS c FROM events', self.conn)['c'].iloc[0]
        metrics['total_incidents'] = pd.read_sql_query('SELECT COUNT(*) AS c FROM incidents', self.conn)['c'].iloc[0]
        metrics['total_alerts'] = pd.read_sql_query('SELECT COUNT(*) AS c FROM alerts', self.conn)['c'].iloc[0]
        metrics['training_rows'] = pd.read_sql_query('SELECT COUNT(*) AS c FROM training_data', self.conn)['c'].iloc[0]
        metrics['risk_distribution'] = pd.read_sql_query('SELECT risk, COUNT(*) AS total FROM incidents GROUP BY risk', self.conn)
        metrics['events_by_status'] = pd.read_sql_query('SELECT status, COUNT(*) AS total FROM events GROUP BY status', self.conn)
        metrics['alerts_by_type'] = pd.read_sql_query('SELECT anomaly_type, COUNT(*) AS total FROM alerts GROUP BY anomaly_type ORDER BY total DESC', self.conn)
        metrics['top_risky_users'] = pd.read_sql_query(
            "SELECT username, COUNT(*) AS total FROM incidents WHERE risk IN ('MEDIO', 'ALTO') GROUP BY username ORDER BY total DESC LIMIT 10",
            self.conn,
        )
        return metrics

    def get_incidents_df(self):
        return pd.read_sql_query('SELECT * FROM incidents ORDER BY id DESC', self.conn)

    def get_events_df(self):
        return pd.read_sql_query('SELECT * FROM events ORDER BY id DESC', self.conn)

    def get_alerts_df(self):
        return pd.read_sql_query('SELECT * FROM alerts ORDER BY id DESC', self.conn)

    def get_training_df(self):
        return pd.read_sql_query('SELECT * FROM training_data ORDER BY id DESC', self.conn)
