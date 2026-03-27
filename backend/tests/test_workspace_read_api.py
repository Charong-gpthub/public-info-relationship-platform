from __future__ import annotations

import sys
import unittest
from pathlib import Path
from uuid import uuid4

from starlette.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = PROJECT_ROOT / "backend"
TEST_OUTPUT_ROOT = PROJECT_ROOT / "data" / "tmp-test-runs"
PACKAGE_ROOT = PROJECT_ROOT / "data" / "truth-samples" / "zhejiang-v0"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.main import create_app  # noqa: E402
from scripts.import_truth_samples import import_truth_samples  # noqa: E402
from scripts.init_app import initialize_app  # noqa: E402


class WorkspaceReadApiTestCase(unittest.TestCase):
    def setUp(self) -> None:
        import shutil

        TEST_OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
        self.temp_dir = TEST_OUTPUT_ROOT / uuid4().hex
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.database_path = self.temp_dir / "app.db"
        initialize_app(database_path=self.database_path)
        import_truth_samples(
            database_path=self.database_path,
            package_root=PACKAGE_ROOT,
            sample_ids=["ZJ-M-01", "ZJ-M-02"],
        )
        self.app = create_app(database_path=self.database_path)
        self.client = TestClient(self.app)
        self.addCleanup(self.client.close)
        self.addCleanup(self.app.state.engine.dispose)
        self.addCleanup(lambda: shutil.rmtree(self.temp_dir, ignore_errors=True))

    def test_terms_endpoint_supports_sample_and_type_filters(self) -> None:
        response = self.client.get(
            "/api/workspace/terms",
            params={"sample_id": "ZJ-M-01", "term_type": "position"},
        )

        self.assertEqual(response.status_code, 200)
        items = response.json()["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["sample_id"], "ZJ-M-01")
        self.assertEqual(items[0]["term_type"], "position")
        self.assertEqual(items[0]["canonical_name"], "省委书记")

    def test_tenure_facts_endpoint_returns_joined_display_fields(self) -> None:
        response = self.client.get(
            "/api/workspace/tenure-facts",
            params={
                "sample_id": "ZJ-M-02",
                "person_name": "刘捷",
                "organization_name": "浙江省人民政府",
            },
        )

        self.assertEqual(response.status_code, 200)
        items = response.json()["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["sample_id"], "ZJ-M-02")
        self.assertEqual(items[0]["person_name"], "刘捷")
        self.assertEqual(items[0]["organization_name"], "浙江省人民政府")
        self.assertEqual(items[0]["position_name"], "省长")
        self.assertEqual(items[0]["date_granularity"], "unknown")

    def test_timeline_results_endpoint_returns_snapshot_roles(self) -> None:
        response = self.client.get(
            "/api/workspace/timeline-results",
            params={
                "sample_id": "ZJ-M-02",
                "subject_name": "刘捷",
            },
        )

        self.assertEqual(response.status_code, 200)
        items = response.json()["items"]
        self.assertEqual(len(items), 2)
        self.assertEqual({item["event_type"] for item in items}, {"active_role_snapshot"})
        self.assertEqual({item["position_name"] for item in items}, {"省委副书记", "省长"})
        self.assertEqual({item["organization_name"] for item in items}, {"中共浙江省委", "浙江省人民政府"})
        self.assertEqual({item["event_date"] for item in items}, {"2026-03-20"})


if __name__ == "__main__":
    unittest.main()
