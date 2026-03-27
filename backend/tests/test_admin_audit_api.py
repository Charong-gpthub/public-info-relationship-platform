from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import sys
import threading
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
from scripts.import_truth_samples import import_truth_samples  # noqa: E402
from scripts.init_app import initialize_app  # noqa: E402


class AdminAuditApiTestCase(unittest.TestCase):
    def setUp(self) -> None:
        import shutil

        TEST_OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
        self.temp_dir = TEST_OUTPUT_ROOT / uuid4().hex
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        self.database_path = self.temp_dir / "app.db"
        initialize_app(database_path=self.database_path)
        self.app = create_app(database_path=self.database_path)
        self.client = TestClient(self.app)
        self.addCleanup(self.client.close)
        self.addCleanup(self.app.state.engine.dispose)
        self.addCleanup(lambda: shutil.rmtree(self.temp_dir, ignore_errors=True))

    def test_source_patch_creates_change_set_review_log_and_recompute_task(self) -> None:
        project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": project["id"],
                "target_type": "person",
                "display_name": "审计测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        ).json()
        source = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed["id"],
                "source_url": "https://example.com/audit-source",
                "published_at": "2026-03-21T09:00:00",
                "storage_path": "data/snapshots/audit-source-v1.html",
                "status": "captured",
            },
        ).json()

        patch_response = self.client.patch(
            f"/api/workspace/sources/{source['id']}",
            json={
                "status": "verified",
                "storage_path": "data/snapshots/audit-source-v2.html",
            },
        )
        self.assertEqual(patch_response.status_code, 200)

        seeds = self.client.get("/api/workspace/seeds").json()["items"]
        patched_seed = next(item for item in seeds if item["id"] == seed["id"])
        self.assertEqual(patched_seed["needs_recompute"], True)

        change_sets = self.client.get("/api/admin/change-sets")
        self.assertEqual(change_sets.status_code, 200)
        change_set = change_sets.json()["items"][0]
        self.assertEqual(change_set["name"], "workspace_source_update")
        self.assertEqual(change_set["status"], "applied")

        review_logs = self.client.get("/api/admin/review-logs")
        self.assertEqual(review_logs.status_code, 200)
        review_log = review_logs.json()["items"][0]
        self.assertEqual(review_log["entity_type"], "source_snapshot")
        self.assertEqual(review_log["entity_id"], source["id"])
        self.assertEqual(review_log["action"], "update")
        self.assertEqual(review_log["change_set_id"], change_set["id"])

        tasks = self.client.get("/api/admin/tasks")
        self.assertEqual(tasks.status_code, 200)
        task = tasks.json()["items"][0]
        self.assertEqual(task["task_type"], "recompute_object")
        self.assertEqual(task["status"], "pending")
        self.assertEqual(
            json.loads(task["payload_json"]),
            {
                "entity_type": "seed_target",
                "entity_id": seed["id"],
                "change_set_id": change_set["id"],
            },
        )

    def test_run_pending_tasks_completes_recompute_and_clears_seed_flag(self) -> None:
        project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": project["id"],
                "target_type": "person",
                "display_name": "执行任务测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        ).json()
        source = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed["id"],
                "source_url": "https://example.com/execute-task-source",
                "published_at": "2026-03-21T10:00:00",
                "storage_path": "data/snapshots/execute-task-v1.html",
                "status": "captured",
            },
        ).json()

        patch_response = self.client.patch(
            f"/api/workspace/sources/{source['id']}",
            json={"status": "verified"},
        )
        self.assertEqual(patch_response.status_code, 200)

        run_response = self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})
        self.assertEqual(run_response.status_code, 200)
        self.assertEqual(
            run_response.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        seeds = self.client.get("/api/workspace/seeds").json()["items"]
        updated_seed = next(item for item in seeds if item["id"] == seed["id"])
        self.assertEqual(updated_seed["needs_recompute"], False)

        tasks = self.client.get("/api/admin/tasks").json()["items"]
        executed_task = next(item for item in tasks if item["task_type"] == "recompute_object")
        self.assertEqual(executed_task["status"], "completed")
        self.assertEqual(executed_task["error_message"], None)

    def test_batch_update_relation_results_creates_change_set_and_review_logs(self) -> None:
        import_truth_samples(database_path=self.database_path, sample_ids=["ZJ-M-02"])

        relations_response = self.client.get(
            "/api/workspace/relations",
            params={"sample_id": "ZJ-M-02"},
        )
        self.assertEqual(relations_response.status_code, 200)
        relation_items = relations_response.json()["items"]
        self.assertGreaterEqual(len(relation_items), 2)
        relation_ids = [relation_items[0]["id"], relation_items[1]["id"]]

        batch_response = self.client.post(
            "/api/admin/relations/batch-status",
            json={
                "ids": relation_ids,
                "status": "rejected",
                "reason": "批量核对退回",
            },
        )
        self.assertEqual(batch_response.status_code, 200)
        batch_summary = batch_response.json()
        self.assertEqual(batch_summary["updated"], 2)
        self.assertEqual(batch_summary["status"], "rejected")
        self.assertIsInstance(batch_summary["change_set_id"], int)

        refreshed_relations = self.client.get(
            "/api/workspace/relations",
            params={"sample_id": "ZJ-M-02"},
        ).json()["items"]
        refreshed_map = {item["id"]: item for item in refreshed_relations}
        self.assertEqual(refreshed_map[relation_ids[0]]["status"], "rejected")
        self.assertEqual(refreshed_map[relation_ids[1]]["status"], "rejected")

        change_sets = self.client.get("/api/admin/change-sets").json()["items"]
        relation_change_set = next(
            item for item in change_sets if item["id"] == batch_summary["change_set_id"]
        )
        self.assertEqual(relation_change_set["name"], "relation_result_batch_status_update")
        self.assertIn("批量核对退回", relation_change_set["summary"])

        review_logs = self.client.get("/api/admin/review-logs").json()["items"]
        matching_logs = [
            item
            for item in review_logs
            if item["change_set_id"] == batch_summary["change_set_id"]
            and item["entity_type"] == "relation_result"
        ]
        self.assertEqual(len(matching_logs), 2)
        self.assertEqual({item["entity_id"] for item in matching_logs}, set(relation_ids))
        self.assertEqual({item["action"] for item in matching_logs}, {"batch_status_update"})

    def test_batch_update_standard_terms_creates_change_set_and_review_logs(self) -> None:
        import_truth_samples(database_path=self.database_path, sample_ids=["ZJ-M-02"])

        terms_response = self.client.get(
            "/api/workspace/terms",
            params={"sample_id": "ZJ-M-02"},
        )
        self.assertEqual(terms_response.status_code, 200)
        term_items = terms_response.json()["items"]
        self.assertGreaterEqual(len(term_items), 2)
        term_ids = [term_items[0]["id"], term_items[1]["id"]]

        batch_response = self.client.post(
            "/api/admin/terms/batch-status",
            json={
                "ids": term_ids,
                "status": "confirmed",
                "reason": "标准项批量确认",
            },
        )
        self.assertEqual(batch_response.status_code, 200)
        batch_summary = batch_response.json()
        self.assertEqual(batch_summary["updated"], 2)
        self.assertEqual(batch_summary["status"], "confirmed")
        self.assertIsInstance(batch_summary["change_set_id"], int)

        refreshed_terms = self.client.get(
            "/api/workspace/terms",
            params={"sample_id": "ZJ-M-02"},
        ).json()["items"]
        refreshed_map = {item["id"]: item for item in refreshed_terms}
        self.assertEqual(refreshed_map[term_ids[0]]["status"], "confirmed")
        self.assertEqual(refreshed_map[term_ids[1]]["status"], "confirmed")

        change_sets = self.client.get("/api/admin/change-sets").json()["items"]
        term_change_set = next(
            item for item in change_sets if item["id"] == batch_summary["change_set_id"]
        )
        self.assertEqual(term_change_set["name"], "standard_term_batch_status_update")
        self.assertIn("标准项批量确认", term_change_set["summary"])

        review_logs = self.client.get("/api/admin/review-logs").json()["items"]
        matching_logs = [
            item
            for item in review_logs
            if item["change_set_id"] == batch_summary["change_set_id"]
            and item["entity_type"] == "standard_term"
        ]
        self.assertEqual(len(matching_logs), 2)
        self.assertEqual({item["entity_id"] for item in matching_logs}, set(term_ids))
        self.assertEqual({item["action"] for item in matching_logs}, {"batch_status_update"})

    def test_batch_update_tenure_facts_creates_change_set_and_review_logs(self) -> None:
        import_truth_samples(database_path=self.database_path, sample_ids=["ZJ-M-02"])

        facts_response = self.client.get(
            "/api/workspace/tenure-facts",
            params={"sample_id": "ZJ-M-02"},
        )
        self.assertEqual(facts_response.status_code, 200)
        fact_items = facts_response.json()["items"]
        self.assertGreaterEqual(len(fact_items), 2)
        fact_ids = [fact_items[0]["id"], fact_items[1]["id"]]

        batch_response = self.client.post(
            "/api/admin/facts/batch-status",
            json={
                "ids": fact_ids,
                "status": "confirmed",
                "reason": "事实批量确认",
            },
        )
        self.assertEqual(batch_response.status_code, 200)
        batch_summary = batch_response.json()
        self.assertEqual(batch_summary["updated"], 2)
        self.assertEqual(batch_summary["status"], "confirmed")
        self.assertIsInstance(batch_summary["change_set_id"], int)

        refreshed_facts = self.client.get(
            "/api/workspace/tenure-facts",
            params={"sample_id": "ZJ-M-02"},
        ).json()["items"]
        refreshed_map = {item["id"]: item for item in refreshed_facts}
        self.assertEqual(refreshed_map[fact_ids[0]]["status"], "confirmed")
        self.assertEqual(refreshed_map[fact_ids[1]]["status"], "confirmed")

        change_sets = self.client.get("/api/admin/change-sets").json()["items"]
        fact_change_set = next(
            item for item in change_sets if item["id"] == batch_summary["change_set_id"]
        )
        self.assertEqual(fact_change_set["name"], "tenure_fact_batch_status_update")
        self.assertIn("事实批量确认", fact_change_set["summary"])

        review_logs = self.client.get("/api/admin/review-logs").json()["items"]
        matching_logs = [
            item
            for item in review_logs
            if item["change_set_id"] == batch_summary["change_set_id"]
            and item["entity_type"] == "tenure_fact"
        ]
        self.assertEqual(len(matching_logs), 2)
        self.assertEqual({item["entity_id"] for item in matching_logs}, set(fact_ids))
        self.assertEqual({item["action"] for item in matching_logs}, {"batch_status_update"})

    def test_enqueue_capture_source_and_run_pending_tasks_captures_snapshot(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                body = b"<html><head><title>capture test</title></head><body>ok</body></html>"
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A003
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: thread.join(timeout=2))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": project["id"],
                "target_type": "person",
                "display_name": "抓取测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        ).json()
        source = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed["id"],
                "source_url": f"http://127.0.0.1:{server.server_port}/profile.html",
                "status": "pending_capture",
            },
        ).json()

        enqueue_response = self.client.post(f"/api/admin/sources/{source['id']}/enqueue-capture")
        self.assertEqual(enqueue_response.status_code, 200)
        enqueue_summary = enqueue_response.json()
        self.assertEqual(enqueue_summary["source_id"], source["id"])
        self.assertEqual(enqueue_summary["task_type"], "capture_source")
        self.assertEqual(enqueue_summary["status"], "pending")

        tasks = self.client.get("/api/admin/tasks").json()["items"]
        capture_task = next(item for item in tasks if item["task_type"] == "capture_source")
        self.assertEqual(capture_task["status"], "pending")

        run_response = self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})
        self.assertEqual(run_response.status_code, 200)
        self.assertEqual(
            run_response.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        refreshed_source = self.client.get(
            "/api/workspace/sources",
            params={"seed_target_id": seed["id"]},
        ).json()["items"][0]
        self.assertEqual(refreshed_source["status"], "captured")
        self.assertIsNotNone(refreshed_source["captured_at"])
        self.assertIsNotNone(refreshed_source["storage_path"])
        self.assertTrue(refreshed_source["storage_path"].endswith(".html"))

        storage_path = Path(refreshed_source["storage_path"])
        if not storage_path.is_absolute():
            storage_path = PROJECT_ROOT / storage_path
        self.assertTrue(storage_path.exists())
        self.assertIn("capture test", storage_path.read_text(encoding="utf-8"))

        review_logs = self.client.get("/api/admin/review-logs").json()["items"]
        capture_logs = [
            item
            for item in review_logs
            if item["entity_type"] == "source_snapshot"
            and item["entity_id"] == source["id"]
            and item["action"] == "enqueue_capture"
        ]
        self.assertEqual(len(capture_logs), 1)

    def test_enqueue_extract_terms_and_run_pending_tasks_creates_page_title_term(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                body = (
                    "<html><head><title>刘捷任浙江省人民政府省长</title></head><body>ok</body></html>"
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A003
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: thread.join(timeout=2))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": project["id"],
                "target_type": "person",
                "display_name": "抽取测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        ).json()
        source = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed["id"],
                "source_url": f"http://127.0.0.1:{server.server_port}/extract.html",
                "status": "pending_capture",
            },
        ).json()

        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-capture")
        run_capture_response = self.client.post(
            "/api/admin/tasks/run-pending",
            params={"limit": 10},
        )
        self.assertEqual(run_capture_response.status_code, 200)
        self.assertEqual(run_capture_response.json()["completed"], 1)

        enqueue_response = self.client.post(f"/api/admin/sources/{source['id']}/enqueue-extract-terms")
        self.assertEqual(enqueue_response.status_code, 200)
        enqueue_summary = enqueue_response.json()
        self.assertEqual(enqueue_summary["source_id"], source["id"])
        self.assertEqual(enqueue_summary["task_type"], "extract_terms")
        self.assertEqual(enqueue_summary["status"], "pending")

        run_extract_response = self.client.post(
            "/api/admin/tasks/run-pending",
            params={"limit": 10},
        )
        self.assertEqual(run_extract_response.status_code, 200)
        self.assertEqual(
            run_extract_response.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        refreshed_source = self.client.get(
            "/api/workspace/sources",
            params={"seed_target_id": seed["id"]},
        ).json()["items"][0]
        self.assertEqual(refreshed_source["status"], "terms_extracted")

        terms_response = self.client.get(
            "/api/workspace/terms",
            params={"term_type": "page_title"},
        )
        self.assertEqual(terms_response.status_code, 200)
        items = terms_response.json()["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["canonical_name"], "刘捷任浙江省人民政府省长")
        self.assertEqual(items[0]["raw_name"], "刘捷任浙江省人民政府省长")

        review_logs = self.client.get("/api/admin/review-logs").json()["items"]
        extract_logs = [
            item
            for item in review_logs
            if item["entity_type"] == "source_snapshot"
            and item["entity_id"] == source["id"]
            and item["action"] == "enqueue_extract_terms"
        ]
        self.assertEqual(len(extract_logs), 1)

    def test_enqueue_extract_facts_and_run_pending_tasks_creates_tenure_fact(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                body = (
                    "<html><head><title>刘捷任浙江省人民政府省长</title></head><body>ok</body></html>"
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A003
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: thread.join(timeout=2))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": project["id"],
                "target_type": "person",
                "display_name": "事实抽取测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        ).json()
        source = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed["id"],
                "source_url": f"http://127.0.0.1:{server.server_port}/facts.html",
                "status": "pending_capture",
            },
        ).json()

        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-capture")
        self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})
        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-extract-terms")
        self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})

        enqueue_response = self.client.post(f"/api/admin/sources/{source['id']}/enqueue-extract-facts")
        self.assertEqual(enqueue_response.status_code, 200)
        enqueue_summary = enqueue_response.json()
        self.assertEqual(enqueue_summary["source_id"], source["id"])
        self.assertEqual(enqueue_summary["task_type"], "extract_facts")
        self.assertEqual(enqueue_summary["status"], "pending")

        run_extract_response = self.client.post(
            "/api/admin/tasks/run-pending",
            params={"limit": 10},
        )
        self.assertEqual(run_extract_response.status_code, 200)
        self.assertEqual(
            run_extract_response.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        refreshed_source = self.client.get(
            "/api/workspace/sources",
            params={"seed_target_id": seed["id"]},
        ).json()["items"][0]
        self.assertEqual(refreshed_source["status"], "facts_extracted")

        facts_response = self.client.get(
            "/api/workspace/tenure-facts",
            params={
                "person_name": "刘捷",
                "organization_name": "浙江省人民政府",
            },
        )
        self.assertEqual(facts_response.status_code, 200)
        items = facts_response.json()["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["person_name"], "刘捷")
        self.assertEqual(items[0]["organization_name"], "浙江省人民政府")
        self.assertEqual(items[0]["position_name"], "省长")

        review_logs = self.client.get("/api/admin/review-logs").json()["items"]
        extract_logs = [
            item
            for item in review_logs
            if item["entity_type"] == "source_snapshot"
            and item["entity_id"] == source["id"]
            and item["action"] == "enqueue_extract_facts"
        ]
        self.assertEqual(len(extract_logs), 1)

    def test_enqueue_extract_facts_uses_body_text_when_title_is_generic(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                body = (
                    "<html><head><title>浙江新闻</title></head>"
                    "<body><article><p>2026年3月20日，刘捷任浙江省人民政府省长。</p></article></body></html>"
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A003
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: thread.join(timeout=2))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": project["id"],
                "target_type": "person",
                "display_name": "正文抽取测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        ).json()
        source = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed["id"],
                "source_url": f"http://127.0.0.1:{server.server_port}/body-facts.html",
                "status": "pending_capture",
            },
        ).json()

        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-capture")
        self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})

        enqueue_response = self.client.post(f"/api/admin/sources/{source['id']}/enqueue-extract-facts")
        self.assertEqual(enqueue_response.status_code, 200)

        run_extract_response = self.client.post(
            "/api/admin/tasks/run-pending",
            params={"limit": 10},
        )
        self.assertEqual(run_extract_response.status_code, 200)
        self.assertEqual(
            run_extract_response.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        facts_response = self.client.get(
            "/api/workspace/tenure-facts",
            params={
                "person_name": "刘捷",
                "organization_name": "浙江省人民政府",
            },
        )
        self.assertEqual(facts_response.status_code, 200)
        items = facts_response.json()["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["position_name"], "省长")
        self.assertEqual(items[0]["start_date"], "2026-03-20")
        self.assertEqual(items[0]["date_granularity"], "day")
        self.assertIn("2026年3月20日", items[0]["time_text_raw"])

    def test_enqueue_extract_terms_creates_leader_profile_terms_from_official_leader_page(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                body = (
                    "<html><head><title>汤飞帆_领导之窗_宁波市人民政府</title></head>"
                    "<body>"
                    "<div class='leader-profile'>"
                    "<p>姓名：汤飞帆</p>"
                    "<p>职务：市委副书记、市长</p>"
                    "</div>"
                    "</body></html>"
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A003
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: thread.join(timeout=2))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": project["id"],
                "target_type": "person",
                "display_name": "领导页抽取测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        ).json()
        source = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed["id"],
                "source_url": f"http://127.0.0.1:{server.server_port}/leader-terms.html",
                "status": "pending_capture",
            },
        ).json()

        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-capture")
        self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})

        enqueue_response = self.client.post(f"/api/admin/sources/{source['id']}/enqueue-extract-terms")
        self.assertEqual(enqueue_response.status_code, 200)

        run_extract_response = self.client.post(
            "/api/admin/tasks/run-pending",
            params={"limit": 10},
        )
        self.assertEqual(run_extract_response.status_code, 200)
        self.assertEqual(
            run_extract_response.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        person_terms = self.client.get(
            "/api/workspace/terms",
            params={"term_type": "person_name"},
        ).json()["items"]
        self.assertEqual(len(person_terms), 1)
        self.assertEqual(person_terms[0]["canonical_name"], "汤飞帆")

        position_terms = self.client.get(
            "/api/workspace/terms",
            params={"term_type": "position"},
        ).json()["items"]
        self.assertEqual(len(position_terms), 1)
        self.assertEqual(position_terms[0]["canonical_name"], "市委副书记、市长")

        organization_terms = self.client.get(
            "/api/workspace/terms",
            params={"term_type": "organization_name"},
        ).json()["items"]
        self.assertEqual(len(organization_terms), 1)
        self.assertEqual(organization_terms[0]["canonical_name"], "宁波市人民政府")

    def test_enqueue_extract_facts_creates_tenure_fact_from_leader_profile_template(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                body = (
                    "<html><head><title>汤飞帆_领导之窗_宁波市人民政府</title></head>"
                    "<body>"
                    "<section class='leader-card'>"
                    "<p>姓名：汤飞帆</p>"
                    "<p>职务：市委副书记、市长</p>"
                    "</section>"
                    "</body></html>"
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A003
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: thread.join(timeout=2))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": project["id"],
                "target_type": "person",
                "display_name": "领导页事实测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        ).json()
        source = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed["id"],
                "source_url": f"http://127.0.0.1:{server.server_port}/leader-facts.html",
                "status": "pending_capture",
            },
        ).json()

        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-capture")
        self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})

        enqueue_response = self.client.post(f"/api/admin/sources/{source['id']}/enqueue-extract-facts")
        self.assertEqual(enqueue_response.status_code, 200)

        run_extract_response = self.client.post(
            "/api/admin/tasks/run-pending",
            params={"limit": 10},
        )
        self.assertEqual(run_extract_response.status_code, 200)
        self.assertEqual(
            run_extract_response.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        facts_response = self.client.get(
            "/api/workspace/tenure-facts",
            params={
                "person_name": "汤飞帆",
                "organization_name": "宁波市人民政府",
            },
        )
        self.assertEqual(facts_response.status_code, 200)
        items = facts_response.json()["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["position_name"], "市委副书记、市长")
        self.assertEqual(items[0]["date_granularity"], "unknown")
        self.assertIn("姓名：汤飞帆", items[0]["time_text_raw"])

    def test_enqueue_expand_announcement_list_creates_child_sources_idempotently(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                body = (
                    "<html><head><title>浙江省人民政府任免通知</title></head>"
                    "<body>"
                    "<ul>"
                    "<li><a href=\"/art/2026/03/20/art_01.html\">浙江省人民政府关于刘捷任职的通知</a></li>"
                    "<li><a href=\"/art/2026/03/21/art_02.html\">浙江省人民政府关于徐文光任职的通知</a></li>"
                    "<li><a href=\"/art/2026/03/22/art_03.html\">浙江新闻</a></li>"
                    "</ul>"
                    "</body></html>"
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A003
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: thread.join(timeout=2))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": project["id"],
                "target_type": "person",
                "display_name": "任免列表测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        ).json()
        source = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed["id"],
                "source_url": f"http://127.0.0.1:{server.server_port}/list.html",
                "status": "pending_capture",
            },
        ).json()

        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-capture")
        self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})

        enqueue_response = self.client.post(
            f"/api/admin/sources/{source['id']}/enqueue-expand-announcement-list"
        )
        self.assertEqual(enqueue_response.status_code, 200)

        run_response = self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})
        self.assertEqual(run_response.status_code, 200)
        self.assertEqual(
            run_response.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        sources = self.client.get(
            "/api/workspace/sources",
            params={"seed_target_id": seed["id"]},
        ).json()["items"]
        child_urls = {item["source_url"] for item in sources if item["id"] != source["id"]}
        self.assertEqual(
            child_urls,
            {
                f"http://127.0.0.1:{server.server_port}/art/2026/03/20/art_01.html",
                f"http://127.0.0.1:{server.server_port}/art/2026/03/21/art_02.html",
            },
        )
        self.assertEqual(len(sources), 3)
        self.assertEqual(
            {item["status"] for item in sources if item["id"] != source["id"]},
            {"pending_capture"},
        )
        tasks_after_first_expand = self.client.get("/api/admin/tasks").json()["items"]
        pending_capture_tasks = [
            item
            for item in tasks_after_first_expand
            if item["task_type"] == "capture_source" and item["status"] == "pending"
        ]
        self.assertEqual(len(pending_capture_tasks), 2)

        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-expand-announcement-list")
        rerun_response = self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})
        self.assertEqual(rerun_response.status_code, 200)
        self.assertEqual(
            rerun_response.json(),
            {
                "processed": 3,
                "completed": 3,
                "failed": 0,
            },
        )

        rerun_sources = self.client.get(
            "/api/workspace/sources",
            params={"seed_target_id": seed["id"]},
        ).json()["items"]
        self.assertEqual(len(rerun_sources), 3)
        self.assertEqual(
            {item["status"] for item in rerun_sources if item["id"] != source["id"]},
            {"captured"},
        )
        tasks_after_rerun = self.client.get("/api/admin/tasks").json()["items"]
        pending_capture_tasks_after_rerun = [
            item
            for item in tasks_after_rerun
            if item["task_type"] == "capture_source" and item["status"] == "pending"
        ]
        self.assertEqual(len(pending_capture_tasks_after_rerun), 0)

        review_logs = self.client.get("/api/admin/review-logs").json()["items"]
        expand_logs = [
            item
            for item in review_logs
            if item["entity_type"] == "source_snapshot"
            and item["entity_id"] == source["id"]
            and item["action"] == "enqueue_expand_announcement_list"
        ]
        self.assertEqual(len(expand_logs), 2)

    def test_enqueue_extract_facts_creates_tenure_fact_from_appointment_notice_body(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                body = (
                    "<html><head><title>浙江省人民政府关于刘捷任职的通知</title></head>"
                    "<body>"
                    "<article><p>经研究，决定任命刘捷为浙江省人民政府省长。</p></article>"
                    "</body></html>"
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A003
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: thread.join(timeout=2))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": project["id"],
                "target_type": "person",
                "display_name": "任命公告测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        ).json()
        source = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed["id"],
                "source_url": f"http://127.0.0.1:{server.server_port}/appointment.html",
                "status": "pending_capture",
            },
        ).json()

        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-capture")
        self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})
        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-extract-terms")
        self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})

        enqueue_response = self.client.post(f"/api/admin/sources/{source['id']}/enqueue-extract-facts")
        self.assertEqual(enqueue_response.status_code, 200)

        run_extract_response = self.client.post(
            "/api/admin/tasks/run-pending",
            params={"limit": 10},
        )
        self.assertEqual(run_extract_response.status_code, 200)
        self.assertEqual(
            run_extract_response.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        facts_response = self.client.get(
            "/api/workspace/tenure-facts",
            params={
                "person_name": "刘捷",
                "organization_name": "浙江省人民政府",
            },
        )
        self.assertEqual(facts_response.status_code, 200)
        items = facts_response.json()["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["position_name"], "省长")
        self.assertEqual(items[0]["date_granularity"], "unknown")
        self.assertIn("决定任命刘捷为浙江省人民政府省长", items[0]["time_text_raw"])

    def test_enqueue_extract_facts_creates_multiple_tenure_facts_from_multi_notice_body(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                body = (
                    "<html><head><title>浙江省人民政府关于职务任命的通知</title></head>"
                    "<body>"
                    "<article>"
                    "<p>经研究，决定任命刘捷为浙江省人民政府省长。</p>"
                    "<p>经研究，决定任命徐文光为浙江省人民政府常务副省长。</p>"
                    "</article>"
                    "</body></html>"
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A003
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: thread.join(timeout=2))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": project["id"],
                "target_type": "person",
                "display_name": "多任命公告测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        ).json()
        source = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed["id"],
                "source_url": f"http://127.0.0.1:{server.server_port}/multi-appointments.html",
                "status": "pending_capture",
            },
        ).json()

        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-capture")
        self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})

        enqueue_response = self.client.post(f"/api/admin/sources/{source['id']}/enqueue-extract-facts")
        self.assertEqual(enqueue_response.status_code, 200)

        run_extract_response = self.client.post(
            "/api/admin/tasks/run-pending",
            params={"limit": 10},
        )
        self.assertEqual(run_extract_response.status_code, 200)
        self.assertEqual(
            run_extract_response.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        facts_response = self.client.get("/api/workspace/tenure-facts")
        self.assertEqual(facts_response.status_code, 200)
        items = facts_response.json()["items"]
        self.assertEqual(len(items), 2)
        self.assertEqual(
            {(item["person_name"], item["position_name"]) for item in items},
            {
                ("刘捷", "省长"),
                ("徐文光", "常务副省长"),
            },
        )
        self.assertTrue(
            all("决定任命" in item["time_text_raw"] for item in items),
        )

    def test_extract_facts_auto_enqueues_build_relations_and_generates_same_team_result(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                body = (
                    "<html><head><title>浙江省人民政府关于职务任命的通知</title></head>"
                    "<body>"
                    "<article>"
                    "<p>经研究，决定任命刘捷为浙江省人民政府省长。</p>"
                    "<p>经研究，决定任命徐文光为浙江省人民政府常务副省长。</p>"
                    "</article>"
                    "</body></html>"
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A003
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: thread.join(timeout=2))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": project["id"],
                "target_type": "person",
                "display_name": "自动关系生成测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        ).json()
        source = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed["id"],
                "source_url": f"http://127.0.0.1:{server.server_port}/auto-relations.html",
                "status": "pending_capture",
            },
        ).json()

        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-capture")
        self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})
        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-extract-facts")

        extract_run_response = self.client.post(
            "/api/admin/tasks/run-pending",
            params={"limit": 10},
        )
        self.assertEqual(extract_run_response.status_code, 200)
        self.assertEqual(
            extract_run_response.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        pending_tasks = self.client.get("/api/admin/tasks").json()["items"]
        build_tasks = [
            item
            for item in pending_tasks
            if item["task_type"] == "build_relations" and item["status"] == "pending"
        ]
        self.assertEqual(len(build_tasks), 1)

        build_run_response = self.client.post(
            "/api/admin/tasks/run-pending",
            params={"limit": 1},
        )
        self.assertEqual(build_run_response.status_code, 200)
        self.assertEqual(
            build_run_response.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        relations_response = self.client.get("/api/workspace/relations")
        self.assertEqual(relations_response.status_code, 200)
        items = relations_response.json()["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["relation_type"], "same_leadership_team")
        self.assertEqual(items[0]["source_name"], "刘捷")
        self.assertEqual(items[0]["target_name"], "徐文光")
        self.assertEqual(items[0]["status"], "candidate")

    def test_extract_facts_auto_enqueues_build_timeline_and_generates_timeline_result(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                body = (
                    "<html><head><title>浙江省人民政府关于刘捷任职的通知</title></head>"
                    "<body>"
                    "<article><p>2026年3月20日，经研究，决定任命刘捷为浙江省人民政府省长。</p></article>"
                    "</body></html>"
                ).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A003
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: thread.join(timeout=2))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": project["id"],
                "target_type": "person",
                "display_name": "自动时间线生成测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        ).json()
        source = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed["id"],
                "source_url": f"http://127.0.0.1:{server.server_port}/auto-timeline.html",
                "status": "pending_capture",
            },
        ).json()

        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-capture")
        self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})
        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-extract-facts")

        extract_run_response = self.client.post(
            "/api/admin/tasks/run-pending",
            params={"limit": 10},
        )
        self.assertEqual(extract_run_response.status_code, 200)
        self.assertEqual(
            extract_run_response.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        pending_tasks = self.client.get("/api/admin/tasks").json()["items"]
        build_tasks = [
            item
            for item in pending_tasks
            if item["task_type"] == "build_timeline" and item["status"] == "pending"
        ]
        self.assertEqual(len(build_tasks), 1)

        build_run_response = self.client.post(
            "/api/admin/tasks/run-pending",
            params={"limit": 10},
        )
        self.assertEqual(build_run_response.status_code, 200)
        self.assertEqual(
            build_run_response.json(),
            {
                "processed": 2,
                "completed": 2,
                "failed": 0,
            },
        )

        timeline_response = self.client.get(
            "/api/workspace/timeline-results",
            params={"subject_name": "刘捷"},
        )
        self.assertEqual(timeline_response.status_code, 200)
        items = timeline_response.json()["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["event_type"], "role_observed")
        self.assertEqual(items[0]["subject_name"], "刘捷")
        self.assertEqual(items[0]["position_name"], "省长")
        self.assertEqual(items[0]["organization_name"], "浙江省人民政府")
        self.assertEqual(items[0]["event_date"], "2026-03-20")
        self.assertEqual(items[0]["status"], "candidate")

    def test_expand_announcement_list_auto_chains_child_capture_and_fact_extraction(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self) -> None:  # noqa: N802
                if self.path == "/list.html":
                    body = (
                        "<html><head><title>任免通知列表</title></head>"
                        "<body>"
                        "<ul>"
                        "<li><a href=\"/art_01.html\">浙江省人民政府关于刘捷任职的通知</a></li>"
                        "</ul>"
                        "</body></html>"
                    ).encode("utf-8")
                elif self.path == "/art_01.html":
                    body = (
                        "<html><head><title>浙江省人民政府关于刘捷任职的通知</title></head>"
                        "<body><article><p>经研究，决定任命刘捷为浙江省人民政府省长。</p></article></body></html>"
                    ).encode("utf-8")
                else:
                    body = b"not found"
                    self.send_response(404)
                    self.send_header("Content-Type", "text/plain; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return

                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format: str, *args: object) -> None:  # noqa: A003
                return

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(lambda: thread.join(timeout=2))
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        project = self.client.get("/api/workspace/projects").json()["items"][0]
        seed = self.client.post(
            "/api/workspace/seeds",
            json={
                "project_id": project["id"],
                "target_type": "person",
                "display_name": "列表联动测试种子",
                "level": "department_bureau",
                "status": "active",
            },
        ).json()
        source = self.client.post(
            "/api/workspace/sources",
            json={
                "seed_target_id": seed["id"],
                "source_url": f"http://127.0.0.1:{server.server_port}/list.html",
                "status": "pending_capture",
            },
        ).json()

        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-capture")
        self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})
        self.client.post(f"/api/admin/sources/{source['id']}/enqueue-expand-announcement-list")

        expand_run = self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})
        self.assertEqual(expand_run.status_code, 200)
        self.assertEqual(
            expand_run.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        sources_after_expand = self.client.get(
            "/api/workspace/sources",
            params={"seed_target_id": seed["id"]},
        ).json()["items"]
        child_source = next(item for item in sources_after_expand if item["id"] != source["id"])
        self.assertEqual(child_source["status"], "pending_capture")

        tasks_after_expand = self.client.get("/api/admin/tasks").json()["items"]
        pending_capture_tasks = [
            item
            for item in tasks_after_expand
            if item["task_type"] == "capture_source" and item["status"] == "pending"
        ]
        self.assertEqual(len(pending_capture_tasks), 1)

        capture_child_run = self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})
        self.assertEqual(capture_child_run.status_code, 200)
        self.assertEqual(
            capture_child_run.json(),
            {
                "processed": 1,
                "completed": 1,
                "failed": 0,
            },
        )

        tasks_after_capture = self.client.get("/api/admin/tasks").json()["items"]
        pending_follow_ups = [
            item
            for item in tasks_after_capture
            if item["status"] == "pending" and item["task_type"] in {"extract_terms", "extract_facts"}
        ]
        self.assertEqual({item["task_type"] for item in pending_follow_ups}, {"extract_terms", "extract_facts"})

        extract_run = self.client.post("/api/admin/tasks/run-pending", params={"limit": 10})
        self.assertEqual(extract_run.status_code, 200)
        self.assertEqual(
            extract_run.json(),
            {
                "processed": 2,
                "completed": 2,
                "failed": 0,
            },
        )

        facts_response = self.client.get(
            "/api/workspace/tenure-facts",
            params={
                "person_name": "刘捷",
                "organization_name": "浙江省人民政府",
            },
        )
        self.assertEqual(facts_response.status_code, 200)
        items = facts_response.json()["items"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["position_name"], "省长")


if __name__ == "__main__":
    unittest.main()
