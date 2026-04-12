from google import genai

from agent.key_rotation import RotatingKeyManager
from config import GEMINI_API_KEYS, GEMINI_MODEL


class GeminiReasoner:
    def __init__(self):
        self.keys = RotatingKeyManager(GEMINI_API_KEYS)

    def analyze(self, row: dict):
        prompt = f"""
Eres un analista SOC. Evalúa este evento y responde SOLO en este formato:
ALERTA: SI o NO
RIESGO: BAJO, MEDIO o ALTO
MOTIVO: texto breve
RECOMENDACION: texto breve

Evento:
id: {row.get('id')}
timestamp: {row.get('timestamp')}
event_type: {row.get('event_type')}
username: {row.get('username')}
status: {row.get('status')}
ip: {row.get('ip')}
method: {row.get('method')}
path: {row.get('path')}
device: {row.get('device')}
browser: {row.get('browser')}
os: {row.get('os')}
details: {row.get('details')}
"""
        last_error = None
        for api_key in self.keys.all_attempts():
            try:
                client = genai.Client(api_key=api_key)
                response = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
                text = response.text.strip()
                return self._parse_response(text)
            except Exception as exc:
                last_error = exc
                continue
        raise RuntimeError(f'Gemini no respondió con ninguna API key. Último error: {last_error}')

    def _parse_response(self, text: str) -> dict:
        upper = text.upper()
        is_alert = 'ALERTA: SI' in upper
        risk = 'MEDIO'
        if 'RIESGO: ALTO' in upper:
            risk = 'ALTO'
        elif 'RIESGO: BAJO' in upper:
            risk = 'BAJO'

        return {
            'engine': 'gemini',
            'is_alert': is_alert,
            'score': None,
            'risk': risk,
            'reason': text,
            'recommendation': 'Ver respuesta del modelo',
        }
