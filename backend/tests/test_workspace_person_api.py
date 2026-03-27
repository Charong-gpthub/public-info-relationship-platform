from __future__ import annotations

import sys
import unittest
from datetime import date
from pathlib import Path
from uuid import uuid4

from starlette.testclient import TestClient
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = PROJECT_ROOT / "backend"
TEST_OUTPUT_ROOT = PROJECT_ROOT / "data" / "tmp-test-runs"
PACKAGE_ROOT = PROJECT_ROOT / "data" / "truth-samples" / "zhejiang-v0"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.main import create_app  # noqa: E402
from models.entities import Organization, Person, StandardTerm, TenureFact  # noqa: E402
from scripts.import_truth_samples import import_truth_samples, parse_sources_markdown  # noqa: E402
from scripts.init_app import initialize_app  # noqa: E402


class WorkspacePersonApiTestCase(unittest.TestCase):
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

    def expected_source_count(self, sample_id: str) -> int:
        return len(parse_sources_markdown(PACKAGE_ROOT / sample_id / "sources.md"))

    def test_person_endpoint_returns_seed_person_sources_and_terms(self) -> None:
        seeds_response = self.client.get("/api/workspace/seeds")
        self.assertEqual(seeds_response.status_code, 200)
        seed = next(
            item for item in seeds_response.json()["items"] if item["display_name"] == "王浩"
        )

        response = self.client.get(f"/api/workspace/persons/{seed['id']}")

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["seed"]["id"], seed["id"])
        self.assertEqual(payload["seed"]["sample_id"], "ZJ-M-01")
        self.assertEqual(payload["person"]["display_name"], "王浩")
        self.assertEqual(len(payload["tenure_facts"]), 1)
        self.assertEqual(payload["tenure_facts"][0]["position_name"], "省委书记")
        self.assertEqual(len(payload["sources"]), self.expected_source_count("ZJ-M-01"))
        self.assertIn("省委书记", payload["term_summary"]["position_terms"])
        self.assertIn("中共浙江省委", payload["term_summary"]["organization_terms"])
        self.assertIn("relations", payload)
        self.assertEqual(
            payload["tenure_facts"][0]["evidence_sources"],
            [
                {
                    "source_ref": "S1",
                    "source_url": "https://ct.zj.gov.cn/art/2025/7/28/art_1688014_59027323.html",
                    "published_at": "2025-07-28T00:00:00",
                    "status": "captured",
                },
                {
                    "source_ref": "S2",
                    "source_url": "https://www.zjsjw.gov.cn/toutiao/202603/t20260306_23976864.shtml",
                    "published_at": "2026-03-06T00:00:00",
                    "status": "captured",
                },
            ],
        )
        self.assertEqual(
            payload["timeline_items"][0]["evidence_sources"],
            payload["tenure_facts"][0]["evidence_sources"],
        )

    def test_person_endpoint_returns_timeline_items_sorted_by_start_date_desc(self) -> None:
        session_factory = self.app.state.session_factory
        with session_factory() as session:
            person = (
                session.query(Person)
                .filter(
                    Person.sample_id == "ZJ-M-01",
                    Person.display_name == "王浩",
                )
                .one()
            )
            position_term = StandardTerm(
                sample_id="ZJ-M-01",
                external_key="sample:ZJ-M-01:term:test-position:timeline",
                term_type="position",
                canonical_name="省委副书记",
                raw_name="省委副书记",
                status="normalized",
            )
            organization = Organization(
                sample_id="ZJ-M-01",
                external_key="sample:ZJ-M-01:org:test-timeline",
                display_name="中共浙江省委办公厅",
                org_type="unknown",
            )
            session.add_all([position_term, organization])
            session.flush()
            session.add(
                TenureFact(
                    sample_id="ZJ-M-01",
                    external_key="sample:ZJ-M-01:tenure:test-timeline-001",
                    person_id=person.id,
                    organization_id=organization.id,
                    title_term_id=position_term.id,
                    start_date=date(2025, 1, 1),
                    end_date=None,
                    date_granularity="day",
                    time_text_raw="2025年1月起",
                )
            )
            session.commit()

        seeds_response = self.client.get("/api/workspace/seeds")
        seed = next(
            item for item in seeds_response.json()["items"] if item["display_name"] == "王浩"
        )

        response = self.client.get(f"/api/workspace/persons/{seed['id']}")

        self.assertEqual(response.status_code, 200)
        timeline_items = response.json()["timeline_items"]
        self.assertGreaterEqual(len(timeline_items), 2)
        self.assertEqual(timeline_items[0]["position_name"], "省委副书记")
        self.assertEqual(timeline_items[0]["organization_name"], "中共浙江省委办公厅")
        self.assertEqual(timeline_items[0]["start_date"], "2025-01-01")
        self.assertEqual(timeline_items[-1]["position_name"], "省委书记")
        self.assertEqual(timeline_items[-1]["start_date"], None)

    def test_person_endpoint_returns_related_person_relations(self) -> None:
        response = self.client.get("/api/workspace/seeds")
        seed = next(item for item in response.json()["items"] if item["display_name"] == "刘捷")

        person_response = self.client.get(f"/api/workspace/persons/{seed['id']}")

        self.assertEqual(person_response.status_code, 200)
        relations = person_response.json()["relations"]
        self.assertEqual(len(relations), 3)
        relation_types = {item["relation_type"] for item in relations}
        self.assertEqual(
            relation_types,
            {"same_leadership_team", "formal_hierarchy", "working_proximity"},
        )
        counterpart_names = {item["counterpart_name"] for item in relations}
        self.assertEqual(counterpart_names, {"王浩", "徐文光", "施清宏"})

    def test_person_endpoint_returns_timeline_results(self) -> None:
        response = self.client.get("/api/workspace/seeds")
        seed = next(item for item in response.json()["items"] if item["display_name"] == "刘捷")

        person_response = self.client.get(f"/api/workspace/persons/{seed['id']}")

        self.assertEqual(person_response.status_code, 200)
        timeline_results = person_response.json()["timeline_results"]
        self.assertEqual(len(timeline_results), 2)
        self.assertEqual({item["event_type"] for item in timeline_results}, {"active_role_snapshot"})
        self.assertEqual({item["position_name"] for item in timeline_results}, {"省委副书记", "省长"})
        self.assertEqual({item["event_date"] for item in timeline_results}, {"2026-03-20"})

    def test_person_endpoint_returns_404_for_unknown_seed(self) -> None:
        response = self.client.get("/api/workspace/persons/999999")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "seed not found")


if __name__ == "__main__":
    unittest.main()
