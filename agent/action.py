import requests

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, TELEGRAM_ENABLED


class ActionAgent:
    def send_telegram(self, message: str):
        if not TELEGRAM_ENABLED:
            return
        if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
            print('Telegram no configurado.')
            return
        url = f'https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage'
        payload = {'chat_id': TELEGRAM_CHAT_ID, 'text': message}
        try:
            requests.post(url, data=payload, timeout=20)
        except Exception as exc:
            print(f'Error enviando alerta a Telegram: {exc}')

    def build_message(self, row, result):
        return (
            f"ALERTA DE AUTENTICACIÓN\n\n"
            f"Usuario: {row.get('username')}\n"
            f"IP: {row.get('ip')}\n"
            f"Fecha: {row.get('timestamp')}\n"
            f"Evento: {row.get('event_type')}\n"
            f"Estado: {row.get('status')}\n"
            f"Dispositivo: {row.get('device')}\n"
            f"Motor: {result.get('engine')}\n"
            f"Anomalía: {result.get('anomaly_type')}\n"
            f"Riesgo: {result.get('risk')}\n"
            f"Motivo ML/LLM: {result.get('reason')}\n"
            f"Motivo Política: {result.get('policy_reason')}\n"
            f"Recomendación: {result.get('recommendation')}"
        )
