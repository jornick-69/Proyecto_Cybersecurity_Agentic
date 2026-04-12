from pathlib import Path

import pandas as pd
from sqlalchemy import text

from agent.cloud_db import engine
from config import BACKUP_EXPORT_DIR


def export_cloud_backup(limit: int = 5000) -> str:
    Path(BACKUP_EXPORT_DIR).mkdir(parents=True, exist_ok=True)
    backup_path = Path(BACKUP_EXPORT_DIR) / 'login_events_cloud_backup.csv'
    query = text(
        """
        SELECT id, timestamp, event_type, username, status, ip,
               method, path, device, browser, os, session_id, details
        FROM public.login_events
        ORDER BY id DESC
        LIMIT :limit
        """
    )
    with engine.connect() as conn:
        df = pd.read_sql_query(query, conn, params={'limit': limit})
    df.to_csv(backup_path, index=False)
    return str(backup_path)
