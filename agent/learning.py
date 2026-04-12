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
                'timestamp', 'event_type', 'username', 'status', 'ip', 'method', 'path',
                'device', 'browser', 'os', 'session_id', 'details', 'label', 'id'
            ],
        )
        df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce', utc=True)
        X = self.feature_builder.build_features(df, self.memory_agent)
        y = df['label'].astype(int)

        model = RandomForestClassifier(n_estimators=220, max_depth=10, random_state=42)
        model.fit(X, y)
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        joblib.dump(model, MODEL_PATH)
        return True, 'Modelo reentrenado correctamente.'
