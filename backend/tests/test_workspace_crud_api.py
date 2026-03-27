from __future__ import annotations

import sys
import unittest
from pathlib import Path
from uuid import uuid4

from starlette.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = PROJECT_ROOT / "backend"
TEST_OUTPUT_ROOT = PROJECT_ROOT / "data" / "tmp-test-runs"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.main import create_app  # noqa: E402
from scripts.init_app import initialize_app  # noqa: E402


class WorkspaceCrudApiTestCase(unittest.TestCase):
    def setUp(self) -> None:
        TEST_OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
        self.temp_dir = TEST_OUTPUT_ROOT / uuid4().hex
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.database_path = self.temp_dir / "app.db"
        initialize_app(database_path=self.database_path)
        self.app = create_app(database_path=self.database_path)
        self.client = TestClient(self.app)

    def tearDown(self) -> None:
        import shutil

        self.client.close()
        self.app.state.engine.dispose()
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_project_crud_flow(self) -> None:
        list_response = self.client.get("/api/workspace/projects")
        self.assertEqual(list_response.status_code, 200)
        initial_count = len(list_response.json()["items"])

        create_response = self.client.post(
            "/api/workspace/projects",
            json={"name": "测试项目", "slug": "test-project", "status": "draft"},
        )
        self.assertEqual(create_response.status_code, 201)
        created = create_response.json()
        self.assertEqual(created["name"], "测试项目")
        self.assertEqual(created["slug"], "test-project")

        patch_response = self.client.patch(
            f"/api/workspace/projects/{created['id']}",
            json={"name": "测试项目已更新", "status": "active"},
        )
        self.assertEqual(patch_response.status_code, 200)
        updated = patch_response.json()
        self.assertEqual(updated["name"], "测试项目已更新")
        self.assertEqual(updated["status"], "active")

        final_list_response = self.client.get("/api/workspace/projects")
        self.assertEqual(final_list_response.status_code, 200)
        self.assertEqual(len(final_list_response.json()["items"]), initial_count + 1)

    def test_seed_target_crud_flow_with_project_filter(self) -> None:
        default_project = self.client.get("/api/workspace/projects").json()["items"][0]

        create_response = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": default_project["id"],
                "target_type": "person",
                "display_name": "测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        )
        self.assertEqual(create_response.status_code, 201)
        created = create_response.json()
        self.assertEqual(created["display_name"], "测试种子")

        filtered_response = self.client.get(
            "/api/workspace/seeds",
            params={"project_id": default_project["id"]},
        )
        self.assertEqual(filtered_response.status_code, 200)
        items = filtered_response.json()["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["display_name"], "测试种子")

        patch_response = self.client.patch(
            f"/api/workspace/seeds/{created['id']}",
            json={"display_name": "测试种子已更新", "status": "paused"},
        )
        self.assertEqual(patch_response.status_code, 200)
        updated = patch_response.json()
        self.assertEqual(updated["display_name"], "测试种子已更新")
        self.assertEqual(updated["status"], "paused")

    def test_source_snapshot_crud_flow_with_seed_filter(self) -> None:
        default_project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed_response = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": default_project["id"],
                "target_type": "person",
                "display_name": "来源测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        )
        seed_id = seed_response.json()["id"]

        create_response = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed_id,
                "source_url": "https://example.com/profile",
                "published_at": "2026-03-21T08:00:00",
                "storage_path": "data/snapshots/demo.html",
                "status": "captured",
            },
        )
        self.assertEqual(create_response.status_code, 201)
        created = create_response.json()
        self.assertEqual(created["source_url"], "https://example.com/profile")

        filtered_response = self.client.get(
            "/api/workspace/sources",
            params={"seed_target_id": seed_id},
        )
        self.assertEqual(filtered_response.status_code, 200)
        items = filtered_response.json()["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["seed_target_id"], seed_id)

        patch_response = self.client.patch(
            f"/api/workspace/sources/{created['id']}",
            json={
                "status": "verified",
                "storage_path": "data/snapshots/demo-v2.html",
            },
        )
        self.assertEqual(patch_response.status_code, 200)
        updated = patch_response.json()
        self.assertEqual(updated["status"], "verified")
        self.assertEqual(updated["storage_path"], "data/snapshots/demo-v2.html")


if __name__ == "__main__":
    unittest.main()
