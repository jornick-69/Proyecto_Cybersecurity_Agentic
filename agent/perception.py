import json
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from agent.cloud_db import engine
from config import BACKUP_EXPORT_DIR, STATE_FILE


class CloudPerceptionAgent:
    def __init__(self):
        Path(STATE_FILE).parent.mkdir(parents=True, exist_ok=True)
        Path(BACKUP_EXPORT_DIR).mkdir(parents=True, exist_ok=True)
        if not Path(STATE_FILE).exists():
            Path(STATE_FILE).write_text('{"last_id": 0}', encoding='utf-8')

    def _read_state(self) -> dict:
        return json.loads(Path(STATE_FILE).read_text(encoding='utf-8'))

    def _save_state(self, state: dict) -> None:
        Path(STATE_FILE).write_text(json.dumps(state), encoding='utf-8')

    def read_new_events(self) -> pd.DataFrame:
        state = self._read_state()
        last_id = int(state.get('last_id', 0))

        query = text(
            """
            SELECT id, timestamp, event_type, username, status, ip,
                   method, path, device, browser, os, session_id, details
            FROM public.login_events
            WHERE id > :last_id
            ORDER BY id ASC
            LIMIT 500
            """
        )

        with engine.connect() as conn:
            df = pd.read_sql_query(query, conn, params={'last_id': last_id})

        if df.empty:
            return df

        df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce', utc=True)
        state['last_id'] = int(df['id'].max())
        self._save_state(state)
        return df
