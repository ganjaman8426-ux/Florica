"""SQLAlchemy: движок, сессия, базовый класс."""
import os
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

BASE_DIR = Path(__file__).resolve().parent.parent
# По умолчанию SQLite; в Docker — PostgreSQL через env DATABASE_URL.
DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{(BASE_DIR / 'florica_core.db').as_posix()}")

_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=_connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def init_db() -> None:
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        # Роли (RBAC) — обязательны для /auth/register.
        for name in ["client_b2c", "client_b2b", "contractor", "partner", "admin", "coordinator"]:
            if db.query(models.Role).filter_by(name=name).first() is None:
                db.add(models.Role(name=name))
        if db.query(models.Bouquet).count() == 0:
            db.add_all([
                models.Bouquet(name="Букет «Мэрцишор»", description="Весенний букет к Мэрцишору", price_bani=45000),
                models.Bouquet(name="Тюльпаны из Бардара", description="Свежие тюльпаны, 21 шт.", price_bani=145000),
                models.Bouquet(name="Авторский букет", description="Эксклюзивная композиция", price_bani=88000),
            ])
        db.commit()
    finally:
        db.close()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
