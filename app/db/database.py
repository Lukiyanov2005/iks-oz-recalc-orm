# -*- coding: utf-8 -*-
"""Конфигурация подключения к БД (SQLite для учебного стенда, PostgreSQL — целевая СУБД ВКР)."""

from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

DATABASE_URL = "sqlite:///iks_oz.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)


@event.listens_for(engine, "connect")
def _set_sqlite_pragma(dbapi_connection, _connection_record) -> None:
    """Включаем проверку внешних ключей для SQLite."""
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Базовый класс всех ORM-моделей приложения."""


def get_db() -> Generator[Session, None, None]:
    """Генератор сессии БД для внедрения зависимостей."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
