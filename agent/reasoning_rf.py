import joblib

from config import MODEL_PATH, RF_ALERT_THRESHOLD


class RandomForestReasoner:
    def __init__(self):
        self.model = joblib.load(MODEL_PATH)

    def analyze(self, original_row: dict, features_row):
        prob = float(self.model.predict_proba([features_row])[0][1])
        is_alert = prob >= RF_ALERT_THRESHOLD
        if is_alert:
            recommendation = 'Revisar cuenta, validar IP y considerar contención temporal.'
            risk = 'ALTO' if prob >= 0.85 else 'MEDIO'
            reason = f'Probabilidad de anomalía: {prob:.2f}'
        else:
            recommendation = 'Sin acción inmediata.'
            risk = 'BAJO'
            reason = f'Evento normal, probabilidad: {prob:.2f}'

        return {
            'engine': 'randomforest',
            'is_alert': is_alert,
            'score': prob,
            'risk': risk,
            'reason': reason,
            'recommendation': recommendation,
        }
