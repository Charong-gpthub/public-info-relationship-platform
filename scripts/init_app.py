from __future__ import annotations

from contextlib import closing
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
import sqlite3
import sys

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = PROJECT_ROOT / "backend"
DEFAULT_DATABASE_PATH = PROJECT_ROOT / "data" / "app.db"
DEFAULT_PROJECT_NAME = "浙江省党政主样本 v0"
DEFAULT_PROJECT_SLUG = "zhejiang-party-gov-main-samples-v0"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.database import build_sqlite_url, ensure_data_dir
from models.entities import Project, StandardTerm


@dataclass(frozen=True)
class SeedTerm:
    term_type: str
    canonical_name: str


DEFAULT_STANDARD_TERMS = [
    SeedTerm("time_granularity", "year"),
    SeedTerm("time_granularity", "month"),
    SeedTerm("time_granularity", "day"),
    SeedTerm("time_granularity", "unknown"),
    SeedTerm("system_type", "party_committee_system"),
    SeedTerm("system_type", "government_system"),
    SeedTerm("system_type", "organization_line"),
    SeedTerm("system_type", "general_office_line"),
    SeedTerm("org_type", "provincial_party_committee"),
    SeedTerm("org_type", "provincial_government"),
    SeedTerm("org_type", "municipal_party_committee"),
    SeedTerm("org_type", "municipal_government"),
    SeedTerm("position_type", "party_secretary"),
    SeedTerm("position_type", "party_deputy_secretary"),
    SeedTerm("position_type", "party_committee_member"),
    SeedTerm("position_type", "governor"),
    SeedTerm("position_type", "executive_vice_governor"),
    SeedTerm("position_type", "mayor"),
    SeedTerm("position_type", "executive_vice_mayor"),
    SeedTerm("position_type", "secretary_general"),
]

FIRST_MIGRATION_CORE_TABLES = {
    "project",
    "seed_target",
    "source_snapshot",
    "standard_term",
    "person",
    "organization",
    "tenure_fact",
    "task_run",
}
SECOND_MIGRATION_REQUIRED_COLUMNS = {
    "seed_target": {"status"},
    "source_snapshot": {"seed_target_id"},
}


def build_alembic_config(database_path: Path) -> Config:
    config = Config(str(BACKEND_ROOT / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_ROOT / "migrations"))
    config.set_main_option("sqlalchemy.url", build_sqlite_url(database_path))
    return config


def read_existing_tables(database_path: Path) -> set[str]:
    if not database_path.exists():
        return set()

    with closing(sqlite3.connect(database_path)) as connection:
        return {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }


def read_alembic_versions(database_path: Path) -> list[str]:
    if not database_path.exists():
        return []

    with closing(sqlite3.connect(database_path)) as connection:
        table_names = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        if "alembic_version" not in table_names:
            return []

        return [
            row[0]
            for row in connection.execute(
                "SELECT version_num FROM alembic_version"
            ).fetchall()
        ]


def read_table_columns(database_path: Path, table_name: str) -> set[str]:
    if not database_path.exists():
        return set()

    with closing(sqlite3.connect(database_path)) as connection:
        rows = connection.execute(f"PRAGMA table_info({table_name})").fetchall()
        return {row[1] for row in rows}


def has_workspace_crud_columns(database_path: Path) -> bool:
    for table_name, required_columns in SECOND_MIGRATION_REQUIRED_COLUMNS.items():
        existing_columns = read_table_columns(database_path, table_name)
        if not required_columns.issubset(existing_columns):
            return False
    return True


def run_migrations(database_path: Path) -> str:
    ensure_data_dir(database_path)
    config = build_alembic_config(database_path)
    existing_tables = read_existing_tables(database_path)

    if not existing_tables:
        command.upgrade(config, "head")
        return "upgraded_fresh"

    if "alembic_version" in existing_tables:
        version_rows = read_alembic_versions(database_path)
        if not version_rows and FIRST_MIGRATION_CORE_TABLES.issubset(existing_tables):
            command.stamp(config, "head")
            return "stamped_legacy"

        if version_rows == ["20260321_0001"] and has_workspace_crud_columns(database_path):
            command.stamp(config, "20260321_0002")
            return "stamped_workspace_upgrade"
        command.upgrade(config, "head")
        return "upgraded_existing"

    if FIRST_MIGRATION_CORE_TABLES.issubset(existing_tables):
        command.stamp(config, "head")
        return "stamped_legacy"

    raise RuntimeError(
        "Database exists but is not compatible with the initial schema stamp flow."
    )


def seed_default_terms(session: Session) -> int:
    inserted = 0
    for term in DEFAULT_STANDARD_TERMS:
        exists = session.scalar(
            select(StandardTerm).where(
                StandardTerm.term_type == term.term_type,
                StandardTerm.canonical_name == term.canonical_name,
            )
        )
        if exists is not None:
            continue

        session.add(
            StandardTerm(
                term_type=term.term_type,
                canonical_name=term.canonical_name,
                raw_name=term.canonical_name,
                status="confirmed",
            )
        )
        inserted += 1

    return inserted


def seed_default_project(session: Session) -> bool:
    exists = session.scalar(select(Project).where(Project.slug == DEFAULT_PROJECT_SLUG))
    if exists is not None:
        return False

    now = datetime.now(UTC).replace(tzinfo=None)
    session.add(
        Project(
            name=DEFAULT_PROJECT_NAME,
            slug=DEFAULT_PROJECT_SLUG,
            status="active",
            created_at=now,
            updated_at=now,
        )
    )
    return True


def initialize_app(database_path: Path | None = None) -> dict[str, object]:
    target_path = database_path or DEFAULT_DATABASE_PATH
    migration_action = run_migrations(target_path)

    engine = create_engine(build_sqlite_url(target_path), future=True)
    inserted_terms = 0
    created_project = False

    with Session(engine) as session:
        inserted_terms = seed_default_terms(session)
        created_project = seed_default_project(session)
        session.commit()

    engine.dispose()

    return {
        "database_path": str(target_path),
        "migration_action": migration_action,
        "inserted_terms": inserted_terms,
        "created_project": created_project,
    }


def main() -> None:
    result = initialize_app()
    print("init_app completed")
    print(f"database_path={result['database_path']}")
    print(f"migration_action={result['migration_action']}")
    print(f"inserted_terms={result['inserted_terms']}")
    print(f"created_project={result['created_project']}")


if __name__ == "__main__":
    main()
