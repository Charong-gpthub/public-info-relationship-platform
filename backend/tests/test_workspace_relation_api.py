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


class WorkspaceRelationApiTestCase(unittest.TestCase):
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
            sample_ids=["ZJ-M-01", "ZJ-M-02", "ZJ-M-03", "ZJ-M-04"],
        )
        self.app = create_app(database_path=self.database_path)
        self.client = TestClient(self.app)
        self.addCleanup(self.client.close)
        self.addCleanup(self.app.state.engine.dispose)
        self.addCleanup(lambda: shutil.rmtree(self.temp_dir, ignore_errors=True))

    def test_relations_endpoint_supports_sample_relation_and_person_filters(self) -> None:
        response = self.client.get(
            "/api/workspace/relations",
            params={
                "sample_id": "ZJ-M-02",
                "relation_type": "formal_hierarchy",
                "person_name": "刘捷",
            },
        )

        self.assertEqual(response.status_code, 200)
        items = response.json()["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["sample_id"], "ZJ-M-02")
        self.assertEqual(items[0]["relation_type"], "formal_hierarchy")
        self.assertEqual(items[0]["source_name"], "刘捷")
        self.assertEqual(items[0]["target_name"], "徐文光")
        self.assertEqual(items[0]["status"], "confirmed")


if __name__ == "__main__":
    unittest.main()
