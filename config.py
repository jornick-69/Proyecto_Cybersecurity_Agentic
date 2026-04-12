import os
from pathlib import Path
from urllib.parse import parse_qs, quote_plus, urlparse

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env')


def parse_csv_env(name: str) -> list[str]:
    raw = os.getenv(name, '')
    return [item.strip() for item in raw.split(',') if item.strip()]


def normalize_database_url(raw_url: str) -> str:
    raw_url = (raw_url or '').strip()
    if not raw_url:
        raise ValueError('DATABASE_URL no configurada.')

    if raw_url.startswith('jdbc:postgresql://'):
        parsed = urlparse(raw_url[len('jdbc:'):])
        query = parse_qs(parsed.query)
        user = query.get('user', [''])[0]
        password = query.get('password', [''])[0]
        dbname = parsed.path.lstrip('/') or 'postgres'
        host = parsed.hostname or 'localhost'
        port = parsed.port or 5432
        return f"postgresql+psycopg2://{quote_plus(user)}:{quote_plus(password)}@{host}:{port}/{dbname}"

    if raw_url.startswith('postgresql://'):
        return raw_url.replace('postgresql://', 'postgresql+psycopg2://', 1)

    return raw_url


DATABASE_URL = normalize_database_url(os.getenv('DATABASE_URL', ''))
MODEL_PATH = os.getenv('MODEL_PATH', str(BASE_DIR / 'model' / 'random_forest_model.pkl'))
STATE_FILE = os.getenv('STATE_FILE', str(BASE_DIR / 'data' / 'state.json'))
LOCAL_DB_PATH = os.getenv('LOCAL_DB_PATH', str(BASE_DIR / 'db' / 'incidents.db'))
BACKUP_EXPORT_DIR = os.getenv('BACKUP_EXPORT_DIR', str(BASE_DIR / 'logs'))

ENGINE = os.getenv('ENGINE', 'randomforest').strip().lower()
POLL_SECONDS = int(os.getenv('POLL_SECONDS', '3'))
RF_ALERT_THRESHOLD = float(os.getenv('RF_ALERT_THRESHOLD', '0.65'))

AUTO_RETRAIN = os.getenv('AUTO_RETRAIN', 'true').strip().lower() == 'true'
RETRAIN_EVERY_N_EVENTS = int(os.getenv('RETRAIN_EVERY_N_EVENTS', '20'))
DASHBOARD_REFRESH_SECONDS = int(os.getenv('DASHBOARD_REFRESH_SECONDS', '5'))

GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')
GEMINI_API_KEYS = parse_csv_env('GEMINI_API_KEYS')

LLAMA_BASE_URL = os.getenv('LLAMA_BASE_URL', 'https://openrouter.ai/api/v1').rstrip('/')
LLAMA_MODEL = os.getenv('LLAMA_MODEL', 'meta-llama/llama-3.1-8b-instruct')
LLAMA_API_KEYS = parse_csv_env('LLAMA_API_KEYS')
LLAMA_TIMEOUT_SECONDS = int(os.getenv('LLAMA_TIMEOUT_SECONDS', '45'))

TELEGRAM_ENABLED = os.getenv('TELEGRAM_ENABLED', 'false').strip().lower() == 'true'
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '')
