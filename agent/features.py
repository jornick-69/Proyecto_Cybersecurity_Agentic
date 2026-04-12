import pandas as pd


class FeatureBuilder:
    def build_features(self, df: pd.DataFrame, behavior_repository=None, memory_agent=None) -> pd.DataFrame:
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
        out['known_user'] = 0
        out['known_device'] = 0
        out['known_ip'] = 0
        out['fails_same_context'] = 0
        out['fails_same_user'] = 0
        out['fails_user_device'] = 0
        out['fails_user_ip'] = 0
        out['ip_fail_total'] = 0
        out['ip_fail_users'] = 0

        if memory_agent is not None:
            out['same_user_prev_incidents'] = out['username'].astype(str).apply(memory_agent.count_incidents_for_user)

        if behavior_repository is not None:
            for idx, row in out.iterrows():
                username = str(row.get('username') or 'unknown')
                ip = str(row.get('ip') or 'unknown')
                device = str(row.get('device') or 'unknown')
                ts = row.get('timestamp')
                baseline = behavior_repository.get_user_baseline(username)
                out.at[idx, 'known_user'] = 1 if baseline['known_user'] else 0
                out.at[idx, 'known_device'] = 1 if behavior_repository.is_known_device(username, device) else 0
                out.at[idx, 'known_ip'] = 1 if behavior_repository.is_known_ip(username, ip) else 0
                out.at[idx, 'fails_same_context'] = behavior_repository.count_failures_same_context(username, ip, device, ts)
                out.at[idx, 'fails_same_user'] = behavior_repository.count_failures_same_user(username, ts)
                out.at[idx, 'fails_user_device'] = behavior_repository.count_failures_user_device(username, device, ts)
                out.at[idx, 'fails_user_ip'] = behavior_repository.count_failures_user_ip(username, ip, ts)
                out.at[idx, 'ip_fail_total'] = behavior_repository.count_failures_from_ip(ip, ts)
                out.at[idx, 'ip_fail_users'] = behavior_repository.count_distinct_users_failed_from_ip(ip, ts)

        cols = [
            'hour', 'is_failed', 'is_login_attempt', 'is_out_of_hours', 'is_mobile',
            'username_len', 'details_len', 'ip_last_octet', 'event_id_mod',
            'same_user_prev_incidents', 'known_user', 'known_device', 'known_ip',
            'fails_same_context', 'fails_same_user', 'fails_user_device',
            'fails_user_ip', 'ip_fail_total', 'ip_fail_users'
        ]
        return out[cols]

    @staticmethod
    def _extract_last_octet(ip):
        try:
            return int(str(ip).split('.')[-1])
        except Exception:
            return 0
