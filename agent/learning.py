import os

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier

from agent.features import FeatureBuilder
from config import MODEL_PATH


class LearningAgent:
    def __init__(self, memory_agent):
        self.memory_agent = memory_agent
        self.feature_builder = FeatureBuilder()

    def retrain_model(self):
        rows = self.memory_agent.get_training_data()
        if not rows or len(rows) < 30:
            return False, 'No hay suficientes datos para reentrenar.'

        df = pd.DataFrame(
            rows,
            columns=[
                'timestamp', 'event_type', 'username', 'status', 'ip', 'method', 'path', 'device',
                'browser', 'os', 'session_id', 'details', 'label', 'source_event_id',
                'known_user', 'known_device', 'known_ip', 'fails_same_context', 'fails_same_user',
                'fails_user_device', 'fails_user_ip', 'ip_fail_total', 'ip_fail_users'
            ],
        )
        df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
        df['id'] = df['source_event_id'].fillna(0)
        X = self.feature_builder.build_features(df, behavior_repository=None, memory_agent=self.memory_agent)
        for col in ['known_user', 'known_device', 'known_ip', 'fails_same_context', 'fails_same_user', 'fails_user_device', 'fails_user_ip', 'ip_fail_total', 'ip_fail_users']:
            if col in df.columns:
                X[col] = df[col].fillna(0).astype(int)
        y = df['label'].astype(int)

        model = RandomForestClassifier(n_estimators=220, max_depth=10, random_state=42)
        model.fit(X, y)
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        joblib.dump(model, MODEL_PATH)
        return True, f'Modelo reentrenado correctamente con {len(df)} registros.'
