"""SQLAlchemy: движок, сессия и реестр задач.

Для старта используется SQLite (файл designer.db). Для продакшена замените
DATABASE_URL на PostgreSQL и добавьте Alembic-миграции.
"""
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_URL = f"sqlite:///{(BASE_DIR / 'designer.db').as_posix()}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Базовый класс декларативных моделей."""


def init_db() -> None:
    """Создаёт таблицы, если их нет (для прода — Alembic-миграции)."""
    from app import models  # noqa: F401  — регистрирует модели в metadata

    Base.metadata.create_all(bind=engine)


def get_db():
    """FastAPI-зависимость: сессия на время запроса."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def update_task_record(task_id: str, **fields) -> None:
    """Обновляет запись задачи (используется воркером Celery)."""
    from app import models

    db = SessionLocal()
    try:
        record = db.get(models.TaskRecord, task_id)
        if record:
            for key, value in fields.items():
                setattr(record, key, value)
            db.commit()
    finally:
        db.close()
