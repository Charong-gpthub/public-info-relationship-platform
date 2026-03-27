from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = PROJECT_ROOT / "backend"
DEFAULT_PACKAGE_ROOT = PROJECT_ROOT / "data" / "truth-samples" / "zhejiang-v0"

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.database import build_sqlite_url
from models.entities import (
    Organization,
    Person,
    Project,
    RelationResult,
    SeedTarget,
    SourceSnapshot,
    StandardTerm,
    TenureFact,
    TimelineEventResult,
)
from scripts.init_app import DEFAULT_PROJECT_NAME, DEFAULT_PROJECT_SLUG, initialize_app


SOURCE_SECTION_PATTERN = re.compile(r"^###\s+(S\d+)\b")
SOURCE_TYPE_PATTERN = re.compile(r"^-\s+来源类型：`([^`]+)`$")
PUBLISHED_AT_PATTERN = re.compile(r"^-\s+发布时间：`([^`]+)`$")
URL_PATTERN = re.compile(r"^-\s+URL:\s+(.+)$")


def parse_sources_markdown(markdown_path: Path) -> list[dict[str, str | None]]:
    sources: list[dict[str, str | None]] = []
    current: dict[str, str | None] | None = None

    for raw_line in markdown_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        section_match = SOURCE_SECTION_PATTERN.match(line)
        if section_match:
            if current is not None and current.get("source_ref") and current.get("url"):
                sources.append(current)
            current = {
                "source_ref": section_match.group(1),
                "url": None,
                "source_type": None,
                "published_at": None,
            }
            continue

        if current is None:
            continue

        url_match = URL_PATTERN.match(line)
        if url_match:
            current["url"] = url_match.group(1).strip()
            continue

        source_type_match = SOURCE_TYPE_PATTERN.match(line)
        if source_type_match:
            current["source_type"] = source_type_match.group(1).strip()
            continue

        published_at_match = PUBLISHED_AT_PATTERN.match(line)
        if published_at_match:
            current["published_at"] = published_at_match.group(1).strip()

    if current is not None and current.get("source_ref") and current.get("url"):
        sources.append(current)

    return sources


def parse_iso_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        return None


def parse_iso_date(value: str | None) -> date | None:
    if not value:
        return None
    return date.fromisoformat(value)


def fallback_project_slug(package_id: str) -> str:
    slug = package_id.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", slug).strip("-")
    return f"truth-sample-{slug}"


def init_summary() -> dict[str, object]:
    tracked = (
        "project",
        "seed_target",
        "source_snapshot",
        "standard_term",
        "person",
        "organization",
        "tenure_fact",
        "relation_result",
        "timeline_event_result",
    )
    return {
        "imported_samples": [],
        "created": {key: 0 for key in tracked},
        "updated": {key: 0 for key in tracked},
        "skipped": {key: 0 for key in tracked},
        "failed": 0,
    }


def upsert_by_external_key(
    session: Session,
    model: type,
    external_key: str,
    summary: dict[str, object],
    summary_key: str,
    defaults: dict[str, object],
):
    existing = session.scalar(select(model).where(model.external_key == external_key))
    if existing is None:
        instance = model(external_key=external_key, **defaults)
        session.add(instance)
        summary["created"][summary_key] += 1
        return instance

    changed = False
    for key, value in defaults.items():
        if getattr(existing, key) != value:
            setattr(existing, key, value)
            changed = True

    if changed:
        summary["updated"][summary_key] += 1
    else:
        summary["skipped"][summary_key] += 1

    return existing


def ensure_project(
    session: Session,
    manifest: dict[str, object],
    summary: dict[str, object],
) -> Project:
    package_id = manifest["package_id"]
    if package_id == "zhejiang-v0":
        slug = DEFAULT_PROJECT_SLUG
        name = DEFAULT_PROJECT_NAME
    else:
        slug = fallback_project_slug(package_id)
        name = f"真值样本 {package_id}"

    existing = session.scalar(select(Project).where(Project.slug == slug))
    if existing is None:
        instance = Project(name=name, slug=slug, status="active")
        session.add(instance)
        summary["created"]["project"] += 1
        session.flush()
        return instance

    changed = False
    if existing.name != name:
        existing.name = name
        changed = True
    if existing.status != "active":
        existing.status = "active"
        changed = True

    if changed:
        summary["updated"]["project"] += 1
    else:
        summary["skipped"]["project"] += 1

    session.flush()
    return existing


def build_sample_lookup(manifest: dict[str, object]) -> dict[str, dict[str, object]]:
    return {sample["sample_id"]: sample for sample in manifest["samples"]}


def load_sample_ids(manifest: dict[str, object], sample_ids: list[str] | None) -> list[str]:
    sample_lookup = build_sample_lookup(manifest)
    if sample_ids is None:
        return [sample["sample_id"] for sample in manifest["samples"]]

    missing = [sample_id for sample_id in sample_ids if sample_id not in sample_lookup]
    if missing:
        raise ValueError(f"Unknown sample ids: {', '.join(missing)}")
    return sample_ids


def import_standard_terms(
    session: Session,
    summary: dict[str, object],
    sample_id: str,
    sample_dir: Path,
) -> None:
    terms_document = json.loads((sample_dir / "standard-terms.json").read_text(encoding="utf-8"))

    for group_name, items in terms_document["terms"].items():
        for item in items:
            external_key = f"sample:{sample_id}:term:{item['term_id']}"
            defaults = {
                "sample_id": sample_id,
                "term_type": item["term_type"],
                "canonical_name": item["normalized_value"],
                "raw_name": item["raw_value"],
                "status": item.get("status", "normalized"),
            }
            upsert_by_external_key(
                session,
                StandardTerm,
                external_key,
                summary,
                "standard_term",
                defaults,
            )

    session.flush()


def ensure_seed_target(
    session: Session,
    summary: dict[str, object],
    project_id: int,
    manifest_sample: dict[str, object],
    manifest_scope: dict[str, object],
) -> SeedTarget:
    sample_id = manifest_sample["sample_id"]
    external_key = f"sample:{sample_id}:seed"
    defaults = {
        "project_id": project_id,
        "sample_id": sample_id,
        "target_type": "person",
        "display_name": manifest_sample["name"],
        "level": manifest_scope["level"],
        "status": "active",
    }
    seed = upsert_by_external_key(
        session,
        SeedTarget,
        external_key,
        summary,
        "seed_target",
        defaults,
    )
    session.flush()
    return seed


def import_sources(
    session: Session,
    summary: dict[str, object],
    seed_target_id: int,
    sample_id: str,
    sample_dir: Path,
) -> None:
    sources = parse_sources_markdown(sample_dir / "sources.md")
    for source in sources:
        source_ref = source["source_ref"]
        external_key = f"sample:{sample_id}:source:{source_ref}"
        defaults = {
            "seed_target_id": seed_target_id,
            "sample_id": sample_id,
            "source_url": source["url"],
            "published_at": parse_iso_datetime(source["published_at"]),
            "captured_at": None,
            "content_hash": None,
            "storage_path": None,
            "status": "captured",
        }
        upsert_by_external_key(
            session,
            SourceSnapshot,
            external_key,
            summary,
            "source_snapshot",
            defaults,
        )

    session.flush()


def ensure_person(
    session: Session,
    summary: dict[str, object],
    sample_id: str,
    person_name: str,
) -> Person:
    external_key = f"sample:{sample_id}:person:{person_name}"
    defaults = {
        "sample_id": sample_id,
        "display_name": person_name,
        "source_name": person_name,
    }
    person = upsert_by_external_key(
        session,
        Person,
        external_key,
        summary,
        "person",
        defaults,
    )
    session.flush()
    return person


def ensure_organization(
    session: Session,
    summary: dict[str, object],
    sample_id: str,
    organization_name: str,
) -> Organization:
    external_key = f"sample:{sample_id}:org:{organization_name}"
    defaults = {
        "sample_id": sample_id,
        "display_name": organization_name,
        "org_type": "unknown",
    }
    organization = upsert_by_external_key(
        session,
        Organization,
        external_key,
        summary,
        "organization",
        defaults,
    )
    session.flush()
    return organization


def resolve_title_term_id(
    session: Session,
    summary: dict[str, object],
    sample_id: str,
    title: str,
) -> int | None:
    term = session.scalar(
        select(StandardTerm).where(
            StandardTerm.sample_id == sample_id,
            StandardTerm.term_type == "position",
            StandardTerm.canonical_name == title,
        )
    )
    if term is not None:
        return term.id

    external_key = f"sample:{sample_id}:term:auto-position:{title}"
    auto_term = upsert_by_external_key(
        session,
        StandardTerm,
        external_key,
        summary,
        "standard_term",
        {
            "sample_id": sample_id,
            "term_type": "position",
            "canonical_name": title,
            "raw_name": title,
            "status": "normalized",
        },
    )
    session.flush()
    return auto_term.id


def import_tenure_facts(
    session: Session,
    summary: dict[str, object],
    sample_id: str,
    sample_dir: Path,
) -> None:
    facts_document = json.loads((sample_dir / "facts.json").read_text(encoding="utf-8"))

    for item in facts_document["tenure_facts"]:
        person = ensure_person(session, summary, sample_id, item["person_name"])
        organization = ensure_organization(
            session,
            summary,
            sample_id,
            item["organization"],
        )
        title_term_id = resolve_title_term_id(session, summary, sample_id, item["position"])
        external_key = f"sample:{sample_id}:tenure:{item['fact_id']}"
        defaults = {
            "sample_id": sample_id,
            "person_id": person.id,
            "organization_id": organization.id,
            "title_term_id": title_term_id,
            "start_date": parse_iso_date(item.get("start_date")),
            "end_date": parse_iso_date(item.get("end_date")),
            "date_granularity": item.get("date_granularity", "unknown"),
            "time_text_raw": item.get("time_text_raw"),
            "status": "candidate",
            "source_refs_json": json.dumps(item.get("source_refs", []), ensure_ascii=False),
        }
        upsert_by_external_key(
            session,
            TenureFact,
            external_key,
            summary,
            "tenure_fact",
            defaults,
        )

    session.flush()


ALLOWED_PERSON_RELATION_TYPES = {
    "same_leadership_team",
    "formal_hierarchy",
    "working_proximity",
}


def import_relation_results(
    session: Session,
    summary: dict[str, object],
    sample_id: str,
    sample_dir: Path,
) -> None:
    relations_document = json.loads((sample_dir / "expected-relations.json").read_text(encoding="utf-8"))

    for item in relations_document["person_person_relations"]:
        relation_type = item["relation_type"]
        if relation_type not in ALLOWED_PERSON_RELATION_TYPES:
            continue

        subject = ensure_person(session, summary, sample_id, item["subject"])
        target = ensure_person(session, summary, sample_id, item["object"])
        external_key = (
            f"sample:{sample_id}:relation:{relation_type}:{item['subject']}:{item['object']}"
        )
        defaults = {
            "sample_id": sample_id,
            "relation_type": relation_type,
            "source_entity_type": "person",
            "source_entity_id": subject.id,
            "target_entity_type": "person",
            "target_entity_id": target.id,
            "effective_start_date": None,
            "effective_end_date": None,
            "status": item.get("expected_level", "confirmed"),
        }
        upsert_by_external_key(
            session,
            RelationResult,
            external_key,
            summary,
            "relation_result",
            defaults,
        )

    session.flush()


def import_timeline_results(
    session: Session,
    summary: dict[str, object],
    sample_id: str,
    sample_name: str,
    sample_dir: Path,
) -> None:
    timeline_document = json.loads(
        (sample_dir / "expected-timeline.json").read_text(encoding="utf-8")
    )
    subject = ensure_person(session, summary, sample_id, sample_name)

    for snapshot_index, snapshot in enumerate(
        timeline_document.get("timeline_snapshots", []),
        start=1,
    ):
        event_date = parse_iso_date(snapshot.get("as_of_date"))
        for role_index, role in enumerate(snapshot.get("active_roles", []), start=1):
            organization = ensure_organization(
                session,
                summary,
                sample_id,
                role["organization"],
            )
            title_term_id = resolve_title_term_id(
                session,
                summary,
                sample_id,
                role["position"],
            )
            external_key = (
                f"sample:{sample_id}:timeline:snapshot:{snapshot_index}:role:{role_index}"
            )
            defaults = {
                "sample_id": sample_id,
                "subject_type": "person",
                "subject_id": subject.id,
                "organization_id": organization.id,
                "title_term_id": title_term_id,
                "event_type": "active_role_snapshot",
                "event_date": event_date,
                "status": "confirmed",
            }
            upsert_by_external_key(
                session,
                TimelineEventResult,
                external_key,
                summary,
                "timeline_event_result",
                defaults,
            )

    session.flush()


def import_truth_samples(
    database_path: Path | None = None,
    package_root: Path | None = None,
    sample_ids: list[str] | None = None,
) -> dict[str, object]:
    target_package_root = package_root or DEFAULT_PACKAGE_ROOT
    initialize_app(database_path=database_path)

    manifest = json.loads((target_package_root / "manifest-v0.json").read_text(encoding="utf-8"))
    selected_sample_ids = load_sample_ids(manifest, sample_ids)
    sample_lookup = build_sample_lookup(manifest)
    summary = init_summary()

    engine = create_engine(build_sqlite_url(database_path), future=True)
    try:
        with Session(engine) as session:
            project = ensure_project(session, manifest, summary)

            for sample_id in selected_sample_ids:
                manifest_sample = sample_lookup[sample_id]
                sample_dir = target_package_root / sample_id
                seed = ensure_seed_target(
                    session,
                    summary,
                    project.id,
                    manifest_sample,
                    manifest["scope"],
                )
                import_sources(session, summary, seed.id, sample_id, sample_dir)
                import_standard_terms(session, summary, sample_id, sample_dir)
                import_tenure_facts(session, summary, sample_id, sample_dir)
                import_relation_results(session, summary, sample_id, sample_dir)
                import_timeline_results(
                    session,
                    summary,
                    sample_id,
                    manifest_sample["name"],
                    sample_dir,
                )
                summary["imported_samples"].append(sample_id)

            session.commit()
    finally:
        engine.dispose()

    return summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Import truth samples into the local app database.")
    parser.add_argument(
        "--database",
        type=Path,
        default=None,
        help="Path to the SQLite database. Defaults to data/app.db.",
    )
    parser.add_argument(
        "--package-root",
        type=Path,
        default=DEFAULT_PACKAGE_ROOT,
        help="Path to the truth-sample package root.",
    )
    parser.add_argument(
        "--sample-id",
        dest="sample_ids",
        action="append",
        default=None,
        help="Import one or more specific sample ids. Omit to import the full manifest.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    summary = import_truth_samples(
        database_path=args.database,
        package_root=args.package_root,
        sample_ids=args.sample_ids,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
