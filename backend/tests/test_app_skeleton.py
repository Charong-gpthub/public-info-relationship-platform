from __future__ import annotations

import sys
import unittest
from pathlib import Path

from starlette.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = PROJECT_ROOT / "backend"

if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.main import create_app


class AppSkeletonTestCase(unittest.TestCase):
    def test_app_metadata_matches_skeleton_contract(self) -> None:
        app = create_app()
        self.addCleanup(app.state.engine.dispose)

        self.assertEqual(app.title, "公开信息关系研究平台")
        self.assertEqual(app.version, "0.1.0")

    def test_route_groups_are_registered(self) -> None:
        app = create_app()
        self.addCleanup(app.state.engine.dispose)
        paths = {route.path for route in app.routes}

        self.assertIn("/api/health", paths)
        self.assertIn("/api/workspace/projects", paths)
        self.assertIn("/api/admin/tasks", paths)
        self.assertIn("/api/admin/change-sets", paths)
        self.assertIn("/api/admin/review-logs", paths)

    def test_frontend_build_is_served_from_root_and_workspace_routes(self) -> None:
        app = create_app()
        self.addCleanup(app.state.engine.dispose)

        with TestClient(app) as client:
            root_response = client.get("/")
            self.assertEqual(root_response.status_code, 200)
            self.assertIn("公开信息关系研究平台", root_response.text)

            workspace_response = client.get("/workspace/projects")
            self.assertEqual(workspace_response.status_code, 200)
            self.assertIn('<div id="root"></div>', workspace_response.text)


if __name__ == "__main__":
    unittest.main()
