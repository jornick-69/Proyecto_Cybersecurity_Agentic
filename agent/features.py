import pandas as pd


class FeatureBuilder:
    def build_features(self, df: pd.DataFrame, memory_agent=None) -> pd.DataFrame:
        if df.empty:
            return df

        out = df.copy()
        out['hour'] = out['timestamp'].dt.hour.fillna(0).astype(int)
        out['is_failed'] = (out['status'].astype(str).str.lower() == 'failed').astype(int)
        out['is_login_attempt'] = (out['event_type'].astype(str) == 'login_attempt').astype(int)
        out['is_out_of_hours'] = ((out['hour'] < 6) | (out['hour'] > 22)).astype(int)
        out['is_mobile'] = out['device'].astype(str).str.lower().str.contains('mobile').astype(int)
        out['username_len'] = out['username'].astype(str).str.len()
        out['details_len'] = out['details'].astype(str).str.len()
        out['ip_last_octet'] = out['ip'].astype(str).apply(self._extract_last_octet)
        out['event_id_mod'] = out['id'].fillna(0).astype(int) % 256
        out['same_user_prev_incidents'] = 0

        if memory_agent is not None:
            out['same_user_prev_incidents'] = out['username'].astype(str).apply(memory_agent.count_incidents_for_user)

        cols = [
            'hour',
            'is_failed',
            'is_login_attempt',
            'is_out_of_hours',
            'is_mobile',
            'username_len',
            'details_len',
            'ip_last_octet',
            'event_id_mod',
            'same_user_prev_incidents',
        ]
        return out[cols]

    @staticmethod
    def _extract_last_octet(ip):
        try:
            return int(str(ip).split('.')[-1])
        except Exception:
            return 0
