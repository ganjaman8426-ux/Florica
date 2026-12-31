"""Общие фикстуры для тестов."""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models  # noqa: F401  — регистрирует таблицы в metadata
from app.db import Base


@pytest.fixture()
def session_factory():
    """Фабрика сессий поверх свежей in-memory SQLite (StaticPool — общий коннект)."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    yield factory
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture()
def session(session_factory):
    """Одна сессия на тест (закрывается автоматически)."""
    db = session_factory()
    try:
        yield db
    finally:
        db.close()
