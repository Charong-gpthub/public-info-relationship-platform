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
PACKAGE_ROOT = PROJECT_ROOT / "data" / "truth-samples" / "zhejiang-v0"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from scripts.init_app import initialize_app  # noqa: E402


class TruthSampleImportTestCase(unittest.TestCase):
    def setUp(self) -> None:
        TEST_OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
        self.temp_dir = TEST_OUTPUT_ROOT / uuid4().hex
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.database_path = self.temp_dir / "app.db"
        initialize_app(database_path=self.database_path)

    def tearDown(self) -> None:
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def import_truth_samples(self, sample_ids: list[str] | None = None) -> dict[str, object]:
        try:
            from scripts.import_truth_samples import import_truth_samples
        except ImportError as exc:  # pragma: no cover - expected RED before impl
            self.fail(f"import_truth_samples module unavailable: {exc}")

        return import_truth_samples(
            database_path=self.database_path,
            package_root=PACKAGE_ROOT,
            sample_ids=sample_ids,
        )

    def expected_source_count(self, sample_id: str) -> int:
        from scripts.import_truth_samples import parse_sources_markdown

        return len(parse_sources_markdown(PACKAGE_ROOT / sample_id / "sources.md"))

    def test_import_truth_samples_loads_single_sample_records(self) -> None:
        result = self.import_truth_samples(sample_ids=["ZJ-M-01"])

        self.assertEqual(result["imported_samples"], ["ZJ-M-01"])

        with closing(sqlite3.connect(self.database_path)) as connection:
            seed_row = connection.execute(
                """
                SELECT display_name, sample_id, external_key
                FROM seed_target
                WHERE sample_id = ?
                """,
                ("ZJ-M-01",),
            ).fetchone()
            source_count = connection.execute(
                "SELECT COUNT(*) FROM source_snapshot WHERE sample_id = ?",
                ("ZJ-M-01",),
            ).fetchone()[0]
            source_row = connection.execute(
                """
                SELECT external_key, published_at
                FROM source_snapshot
                WHERE sample_id = ? AND external_key = ?
                """,
                ("ZJ-M-01", "sample:ZJ-M-01:source:S5"),
            ).fetchone()
            imported_term_count = connection.execute(
                "SELECT COUNT(*) FROM standard_term WHERE sample_id = ?",
                ("ZJ-M-01",),
            ).fetchone()[0]
            tenure_count = connection.execute(
                "SELECT COUNT(*) FROM tenure_fact WHERE sample_id = ?",
                ("ZJ-M-01",),
            ).fetchone()[0]
            tenure_row = connection.execute(
                """
                SELECT external_key, source_refs_json
                FROM tenure_fact
                WHERE sample_id = ?
                ORDER BY id ASC
                LIMIT 1
                """,
                ("ZJ-M-01",),
            ).fetchone()
            relation_count = connection.execute(
                "SELECT COUNT(*) FROM relation_result WHERE sample_id = ?",
                ("ZJ-M-01",),
            ).fetchone()[0]
            timeline_result_count = connection.execute(
                "SELECT COUNT(*) FROM timeline_event_result WHERE sample_id = ?",
                ("ZJ-M-01",),
            ).fetchone()[0]
            timeline_result_row = connection.execute(
                """
                SELECT event_type, event_date
                FROM timeline_event_result
                WHERE sample_id = ?
                ORDER BY id ASC
                LIMIT 1
                """,
                ("ZJ-M-01",),
            ).fetchone()
            relation_row = connection.execute(
                """
                SELECT relation_type, status
                FROM relation_result
                WHERE sample_id = ?
                ORDER BY id ASC
                LIMIT 1
                """,
                ("ZJ-M-01",),
            ).fetchone()
            person_count = connection.execute(
                "SELECT COUNT(*) FROM person WHERE sample_id = ?",
                ("ZJ-M-01",),
            ).fetchone()[0]
            organization_count = connection.execute(
                "SELECT COUNT(*) FROM organization WHERE sample_id = ?",
                ("ZJ-M-01",),
            ).fetchone()[0]

        self.assertEqual(seed_row, ("王浩", "ZJ-M-01", "sample:ZJ-M-01:seed"))
        self.assertEqual(source_count, self.expected_source_count("ZJ-M-01"))
        self.assertEqual(source_row, ("sample:ZJ-M-01:source:S5", None))
        self.assertEqual(imported_term_count, 4)
        self.assertEqual(tenure_count, 1)
        self.assertEqual(
            tenure_row,
            ("sample:ZJ-M-01:tenure:TEN-01-01", '["S1", "S2"]'),
        )
        self.assertEqual(relation_count, 1)
        self.assertEqual(timeline_result_count, 1)
        self.assertEqual(timeline_result_row, ("active_role_snapshot", "2026-03-20"))
        self.assertEqual(relation_row, ("same_leadership_team", "confirmed"))
        self.assertEqual(person_count, 2)
        self.assertEqual(organization_count, 1)

    def test_import_truth_samples_is_idempotent_for_repeated_imports(self) -> None:
        self.import_truth_samples(sample_ids=["ZJ-M-02"])
        result = self.import_truth_samples(sample_ids=["ZJ-M-02"])

        self.assertEqual(result["imported_samples"], ["ZJ-M-02"])

        with closing(sqlite3.connect(self.database_path)) as connection:
            seed_count = connection.execute(
                "SELECT COUNT(*) FROM seed_target WHERE sample_id = ?",
                ("ZJ-M-02",),
            ).fetchone()[0]
            source_count = connection.execute(
                "SELECT COUNT(*) FROM source_snapshot WHERE sample_id = ?",
                ("ZJ-M-02",),
            ).fetchone()[0]
            imported_term_count = connection.execute(
                "SELECT COUNT(*) FROM standard_term WHERE sample_id = ?",
                ("ZJ-M-02",),
            ).fetchone()[0]
            tenure_count = connection.execute(
                "SELECT COUNT(*) FROM tenure_fact WHERE sample_id = ?",
                ("ZJ-M-02",),
            ).fetchone()[0]
            relation_count = connection.execute(
                "SELECT COUNT(*) FROM relation_result WHERE sample_id = ?",
                ("ZJ-M-02",),
            ).fetchone()[0]
            timeline_result_count = connection.execute(
                "SELECT COUNT(*) FROM timeline_event_result WHERE sample_id = ?",
                ("ZJ-M-02",),
            ).fetchone()[0]

        self.assertEqual(seed_count, 1)
        self.assertEqual(source_count, self.expected_source_count("ZJ-M-02"))
        self.assertEqual(imported_term_count, 6)
        self.assertEqual(tenure_count, 2)
        self.assertEqual(relation_count, 3)
        self.assertEqual(timeline_result_count, 2)


if __name__ == "__main__":
    unittest.main()
