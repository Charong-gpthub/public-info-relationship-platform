from __future__ import annotations

from contextlib import closing
import sqlite3
import sys
import unittest
from pathlib import Path
import shutil
from uuid import uuid4

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = PROJECT_ROOT / "backend"
TEST_OUTPUT_ROOT = PROJECT_ROOT / "data" / "tmp-test-runs"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from scripts.init_app import initialize_app  # noqa: E402


class InitAppTestCase(unittest.TestCase):
    def setUp(self) -> None:
        TEST_OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
        self.temp_dir = TEST_OUTPUT_ROOT / uuid4().hex
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.database_path = self.temp_dir / "app.db"

    def tearDown(self) -> None:
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_initialize_app_creates_current_core_tables(self) -> None:
        initialize_app(database_path=self.database_path)

        self.assertTrue(self.database_path.exists())

        with closing(sqlite3.connect(self.database_path)) as connection:
            table_names = {
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }

        expected_core_tables = {
            "alembic_version",
            "change_set",
            "organization",
            "person",
            "project",
            "relation_result",
            "review_log",
            "seed_target",
            "source_snapshot",
            "standard_term",
            "task_run",
            "tenure_fact",
            "timeline_event_result",
        }
        not_expected_tables = {
            "claim",
            "relation_candidate",
        }

        self.assertTrue(expected_core_tables.issubset(table_names))
        self.assertTrue(not_expected_tables.isdisjoint(table_names))

    def test_initialize_app_seeds_default_terms_and_project_idempotently(self) -> None:
        initialize_app(database_path=self.database_path)
        initialize_app(database_path=self.database_path)

        with closing(sqlite3.connect(self.database_path)) as connection:
            default_project_count = connection.execute(
                "SELECT COUNT(*) FROM project WHERE slug = ?",
                ("zhejiang-party-gov-main-samples-v0",),
            ).fetchone()[0]

            time_granularity_count = connection.execute(
                "SELECT COUNT(*) FROM standard_term WHERE term_type = ?",
                ("time_granularity",),
            ).fetchone()[0]
            system_type_count = connection.execute(
                "SELECT COUNT(*) FROM standard_term WHERE term_type = ?",
                ("system_type",),
            ).fetchone()[0]

        self.assertEqual(default_project_count, 1)
        self.assertGreaterEqual(time_granularity_count, 4)
        self.assertGreaterEqual(system_type_count, 4)

    def test_initialize_app_recovers_when_alembic_version_table_is_empty(self) -> None:
        initialize_app(database_path=self.database_path)

        with closing(sqlite3.connect(self.database_path)) as connection:
            connection.execute("DELETE FROM alembic_version")
            connection.commit()

        result = initialize_app(database_path=self.database_path)

        with closing(sqlite3.connect(self.database_path)) as connection:
            versions = connection.execute(
                "SELECT version_num FROM alembic_version"
            ).fetchall()

        self.assertEqual(result["migration_action"], "stamped_legacy")
        self.assertEqual(versions, [("20260322_0008",)])


if __name__ == "__main__":
    unittest.main()
