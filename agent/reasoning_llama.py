import requests

from agent.key_rotation import RotatingKeyManager
from config import LLAMA_API_KEYS, LLAMA_BASE_URL, LLAMA_MODEL, LLAMA_TIMEOUT_SECONDS


class LlamaCompatibleReasoner:
    def __init__(self):
        self.keys = RotatingKeyManager(LLAMA_API_KEYS)
        self.endpoint = f'{LLAMA_BASE_URL}/chat/completions'

    def analyze(self, row: dict):
        payload = {
            'model': LLAMA_MODEL,
            'messages': [
                {
                    'role': 'system',
                    'content': 'Eres un analista SOC. Responde SIEMPRE en formato: ALERTA, RIESGO, MOTIVO, RECOMENDACION.',
                },
                {
                    'role': 'user',
                    'content': (
                        f"Evalúa este evento de autenticación.\n"
                        f"id: {row.get('id')}\n"
                        f"timestamp: {row.get('timestamp')}\n"
                        f"event_type: {row.get('event_type')}\n"
                        f"username: {row.get('username')}\n"
                        f"status: {row.get('status')}\n"
                        f"ip: {row.get('ip')}\n"
                        f"method: {row.get('method')}\n"
                        f"path: {row.get('path')}\n"
                        f"device: {row.get('device')}\n"
                        f"browser: {row.get('browser')}\n"
                        f"os: {row.get('os')}\n"
                        f"details: {row.get('details')}"
                    ),
                },
            ],
            'temperature': 0.1,
        }

        last_error = None
        for api_key in self.keys.all_attempts():
            try:
                response = requests.post(
                    self.endpoint,
                    headers={
                        'Authorization': f'Bearer {api_key}',
                        'Content-Type': 'application/json',
                    },
                    json=payload,
                    timeout=LLAMA_TIMEOUT_SECONDS,
                )
                response.raise_for_status()
                data = response.json()
                text = data['choices'][0]['message']['content'].strip()
                return self._parse_response(text)
            except Exception as exc:
                last_error = exc
                continue
        raise RuntimeError(f'Llama-compatible no respondió con ninguna API key. Último error: {last_error}')

    def _parse_response(self, text: str) -> dict:
        upper = text.upper()
        is_alert = 'ALERTA: SI' in upper
        risk = 'MEDIO'
        if 'RIESGO: ALTO' in upper:
            risk = 'ALTO'
        elif 'RIESGO: BAJO' in upper:
            risk = 'BAJO'

        return {
            'engine': 'llama_compatible',
            'is_alert': is_alert,
            'score': None,
            'risk': risk,
            'reason': text,
            'recommendation': 'Ver respuesta del modelo',
        }
