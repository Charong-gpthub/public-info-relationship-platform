from __future__ import annotations

from collections.abc import Generator
from pathlib import Path

from fastapi import Request
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings
from models import entities  # noqa: F401
from models.base import Base


def build_sqlite_url(database_path: Path | None = None) -> str:
    target_path = database_path or settings.sqlite_path
    return f"sqlite:///{target_path.as_posix()}"


def ensure_data_dir(database_path: Path | None = None) -> None:
    target_path = database_path or settings.sqlite_path
    target_path.parent.mkdir(parents=True, exist_ok=True)


def build_engine(database_path: Path | None = None) -> Engine:
    ensure_data_dir(database_path)
    return create_engine(build_sqlite_url(database_path), future=True)


def build_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def init_database() -> None:
    ensure_data_dir()


def create_all_tables(database_path: Path | None = None) -> None:
    ensure_data_dir(database_path)
    engine = create_engine(build_sqlite_url(database_path), future=True)
    Base.metadata.create_all(bind=engine)
    engine.dispose()


def get_db_session(request: Request) -> Generator[Session, None, None]:
    session_factory = request.app.state.session_factory
    session = session_factory()
    try:
        yield session
    finally:
        session.close()
