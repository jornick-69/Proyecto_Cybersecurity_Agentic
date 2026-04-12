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
            f"<b>ALERTA DE AUTENTICACIÓN</b>\n\n"
            f"<b>Cloud Event ID:</b> {row.get('id')}\n"
            f"<b>Usuario:</b> {row.get('username')}\n"
            f"<b>IP:</b> {row.get('ip')}\n"
            f"<b>Fecha:</b> {row.get('timestamp')}\n"
            f"<b>Evento:</b> {row.get('event_type')}\n"
            f"<b>Estado:</b> {row.get('status')}\n"
            f"<b>Motor:</b> {result.get('engine')}\n"
            f"<b>Riesgo:</b> {result.get('risk')}\n"
            f"<b>Motivo:</b> {result.get('reason')}\n"
            f"<b>Recomendación:</b> {result.get('recommendation')}"
        )
