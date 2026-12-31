"""SQLAlchemy: движок, сессия и базовый класс моделей.

Для старта используется SQLite (файл flowers.db рядом с проектом).
Для продакшена замените DATABASE_URL на PostgreSQL и добавьте Alembic-миграции.
"""
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_URL = f"sqlite:///{(BASE_DIR / 'flowers.db').as_posix()}"

# check_same_thread=False нужен, т.к. FastAPI раздаёт сессии из разных потоков.
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Базовый класс декларативных моделей."""


def init_db() -> None:
    """Создаёт таблицы, если их нет (для прода — Alembic-миграции)."""
    from app import models  # noqa: F401  — регистрирует модели в metadata

    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI-зависимость: открывает сессию на время запроса и закрывает её."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
