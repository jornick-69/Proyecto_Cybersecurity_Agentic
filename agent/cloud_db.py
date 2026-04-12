from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from config import DATABASE_URL

engine: Engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=300,
    future=True,
)


def test_connection() -> None:
    with engine.connect() as conn:
        conn.execute(text('SELECT 1'))
