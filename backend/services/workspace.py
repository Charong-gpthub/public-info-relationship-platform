from __future__ import annotations

from collections import defaultdict
import json
from datetime import UTC, datetime

from sqlalchemy import or_, select
from sqlalchemy.orm import aliased
from sqlalchemy.orm import Session

from models.entities import (
    ChangeSet,
    Organization,
    Person,
    Project,
    RelationResult,
    ReviewLog,
    SeedTarget,
    SourceSnapshot,
    StandardTerm,
    TaskRun,
    TenureFact,
    TimelineEventResult,
)
from schemas.workspace import (
    ProjectCreate,
    ProjectUpdate,
    SeedTargetCreate,
    SeedTargetUpdate,
    SourceSnapshotCreate,
    SourceSnapshotUpdate,
)


def _extract_source_ref(external_key: str | None) -> str | None:
    if not external_key or ":source:" not in external_key:
        return None
    return external_key.split(":source:", 1)[1]


def _build_source_lookup(sources: list[SourceSnapshot]) -> dict[str, dict[str, object]]:
    lookup: dict[str, dict[str, object]] = {}
    for source in sources:
        source_ref = _extract_source_ref(source.external_key)
        if not source_ref:
            continue
        lookup[source_ref] = {
            "source_ref": source_ref,
            "source_url": source.source_url,
            "published_at": source.published_at,
            "status": source.status,
        }
    return lookup


def _resolve_evidence_sources(
    source_refs_json: str | None,
    source_lookup: dict[str, dict[str, object]],
) -> list[dict[str, object]]:
    if not source_refs_json:
        return []

    try:
        refs = json.loads(source_refs_json)
    except json.JSONDecodeError:
        return []

    if not isinstance(refs, list):
        return []

    evidence_sources: list[dict[str, object]] = []
    for source_ref in refs:
        if not isinstance(source_ref, str):
            continue
        source = source_lookup.get(source_ref)
        if source is not None:
            evidence_sources.append(source)
    return evidence_sources


def list_projects(session: Session) -> list[Project]:
    statement = select(Project).order_by(Project.created_at.asc(), Project.id.asc())
    return list(session.scalars(statement).all())


def create_project(session: Session, payload: ProjectCreate) -> Project:
    project = Project(**payload.model_dump())
    session.add(project)
    session.commit()
    session.refresh(project)
    return project


def _now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def _collect_changes(entity: object, values: dict[str, object]) -> dict[str, dict[str, object]]:
    changes: dict[str, dict[str, object]] = {}
    for field, value in values.items():
        before = getattr(entity, field)
        if before == value:
            continue
        changes[field] = {"before": before, "after": value}
        setattr(entity, field, value)
    return changes


def _record_change_and_recompute(
    session: Session,
    *,
    entity_type: str,
    entity_id: int,
    action: str,
    changed_fields: dict[str, dict[str, object]],
    affected_seed_id: int | None,
) -> None:
    if not changed_fields:
        return

    label_map = {
        "source_snapshot": "source",
        "seed_target": "seed",
    }
    change_label = label_map.get(entity_type, entity_type)
    change_set = ChangeSet(
        name=f"workspace_{change_label}_update",
        status="applied",
        summary=json.dumps(changed_fields, ensure_ascii=False),
        created_at=_now(),
        updated_at=_now(),
    )
    session.add(change_set)
    session.flush()

    session.add(
        ReviewLog(
            change_set_id=change_set.id,
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            reason="changed_fields:" + ",".join(sorted(changed_fields.keys())),
            created_at=_now(),
            updated_at=_now(),
        )
    )

    if affected_seed_id is not None:
        seed = session.get(SeedTarget, affected_seed_id)
        if seed is not None:
            seed.needs_recompute = True
            session.add(
                TaskRun(
                    task_type="recompute_object",
                    status="pending",
                    payload_json=json.dumps(
                        {
                            "entity_type": "seed_target",
                            "entity_id": affected_seed_id,
                            "change_set_id": change_set.id,
                        },
                        ensure_ascii=False,
                    ),
                    error_message=None,
                    created_at=_now(),
                    updated_at=_now(),
                )
            )


def update_project(session: Session, project_id: int, payload: ProjectUpdate) -> Project | None:
    project = session.get(Project, project_id)
    if project is None:
        return None

    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(project, field, value)

    session.commit()
    session.refresh(project)
    return project


def list_seeds(session: Session, project_id: int | None = None) -> list[SeedTarget]:
    statement = select(SeedTarget)
    if project_id is not None:
        statement = statement.where(SeedTarget.project_id == project_id)
    statement = statement.order_by(SeedTarget.created_at.asc(), SeedTarget.id.asc())
    return list(session.scalars(statement).all())


def create_seed(session: Session, payload: SeedTargetCreate) -> SeedTarget:
    seed = SeedTarget(**payload.model_dump())
    session.add(seed)
    session.commit()
    session.refresh(seed)
    return seed


def update_seed(session: Session, seed_id: int, payload: SeedTargetUpdate) -> SeedTarget | None:
    seed = session.get(SeedTarget, seed_id)
    if seed is None:
        return None

    changed_fields = _collect_changes(seed, payload.model_dump(exclude_none=True))
    _record_change_and_recompute(
        session,
        entity_type="seed_target",
        entity_id=seed.id,
        action="update",
        changed_fields=changed_fields,
        affected_seed_id=seed.id,
    )

    session.commit()
    session.refresh(seed)
    return seed


def list_sources(session: Session, seed_target_id: int | None = None) -> list[SourceSnapshot]:
    statement = select(SourceSnapshot)
    if seed_target_id is not None:
        statement = statement.where(SourceSnapshot.seed_target_id == seed_target_id)
    statement = statement.order_by(SourceSnapshot.created_at.asc(), SourceSnapshot.id.asc())
    return list(session.scalars(statement).all())


def create_source(session: Session, payload: SourceSnapshotCreate) -> SourceSnapshot:
    source = SourceSnapshot(
        seed_target_id=payload.seed_target_id,
        source_url=payload.source_url,
        published_at=payload.published_at,
        storage_path=payload.storage_path,
        status=payload.status,
    )
    session.add(source)
    session.commit()
    session.refresh(source)
    return source


def update_source(
    session: Session,
    source_id: int,
    payload: SourceSnapshotUpdate,
) -> SourceSnapshot | None:
    source = session.get(SourceSnapshot, source_id)
    if source is None:
        return None

    changed_fields = _collect_changes(source, payload.model_dump(exclude_none=True))
    _record_change_and_recompute(
        session,
        entity_type="source_snapshot",
        entity_id=source.id,
        action="update",
        changed_fields=changed_fields,
        affected_seed_id=source.seed_target_id,
    )

    session.commit()
    session.refresh(source)
    return source


def list_terms(
    session: Session,
    sample_id: str | None = None,
    term_type: str | None = None,
) -> list[StandardTerm]:
    statement = select(StandardTerm)
    if sample_id:
        statement = statement.where(StandardTerm.sample_id == sample_id)
    if term_type:
        statement = statement.where(StandardTerm.term_type == term_type)
    statement = statement.order_by(
        StandardTerm.term_type.asc(),
        StandardTerm.canonical_name.asc(),
        StandardTerm.id.asc(),
    )
    return list(session.scalars(statement).all())


def list_tenure_facts(
    session: Session,
    sample_id: str | None = None,
    person_name: str | None = None,
    organization_name: str | None = None,
) -> list[dict[str, object]]:
    statement = (
        select(
            TenureFact,
            Person.display_name.label("person_name"),
            Organization.display_name.label("organization_name"),
            StandardTerm.canonical_name.label("position_name"),
        )
        .outerjoin(Person, TenureFact.person_id == Person.id)
        .outerjoin(Organization, TenureFact.organization_id == Organization.id)
        .outerjoin(StandardTerm, TenureFact.title_term_id == StandardTerm.id)
    )

    if sample_id:
        statement = statement.where(TenureFact.sample_id == sample_id)
    if person_name:
        statement = statement.where(Person.display_name == person_name)
    if organization_name:
        statement = statement.where(Organization.display_name == organization_name)

    statement = statement.order_by(
        TenureFact.created_at.asc(),
        TenureFact.id.asc(),
    )

    items: list[dict[str, object]] = []
    for row in session.execute(statement):
        fact = row[0]
        items.append(
            {
                "id": fact.id,
                "sample_id": fact.sample_id,
                "external_key": fact.external_key,
                "person_id": fact.person_id,
                "person_name": row.person_name,
                "organization_id": fact.organization_id,
                "organization_name": row.organization_name,
                "title_term_id": fact.title_term_id,
                "position_name": row.position_name,
                "start_date": fact.start_date,
                "end_date": fact.end_date,
                "date_granularity": fact.date_granularity,
                "time_text_raw": fact.time_text_raw,
                "status": fact.status,
                "source_refs_json": fact.source_refs_json,
                "created_at": fact.created_at,
                "updated_at": fact.updated_at,
            }
        )
    return items


def list_relations(
    session: Session,
    sample_id: str | None = None,
    relation_type: str | None = None,
    person_name: str | None = None,
) -> list[dict[str, object]]:
    source_person = aliased(Person)
    target_person = aliased(Person)
    statement = (
        select(
            RelationResult,
            source_person.display_name.label("source_name"),
            target_person.display_name.label("target_name"),
        )
        .outerjoin(source_person, RelationResult.source_entity_id == source_person.id)
        .outerjoin(target_person, RelationResult.target_entity_id == target_person.id)
        .where(
            RelationResult.source_entity_type == "person",
            RelationResult.target_entity_type == "person",
        )
    )

    if sample_id:
        statement = statement.where(RelationResult.sample_id == sample_id)
    if relation_type:
        statement = statement.where(RelationResult.relation_type == relation_type)
    if person_name:
        statement = statement.where(
            or_(
                source_person.display_name == person_name,
                target_person.display_name == person_name,
            )
        )

    statement = statement.order_by(
        RelationResult.created_at.asc(),
        RelationResult.id.asc(),
    )

    items: list[dict[str, object]] = []
    for row in session.execute(statement):
        relation = row[0]
        items.append(
            {
                "id": relation.id,
                "sample_id": relation.sample_id,
                "external_key": relation.external_key,
                "relation_type": relation.relation_type,
                "source_entity_type": relation.source_entity_type,
                "source_entity_id": relation.source_entity_id,
                "source_name": row.source_name,
                "target_entity_type": relation.target_entity_type,
                "target_entity_id": relation.target_entity_id,
                "target_name": row.target_name,
                "effective_start_date": relation.effective_start_date,
                "effective_end_date": relation.effective_end_date,
                "status": relation.status,
                "created_at": relation.created_at,
                "updated_at": relation.updated_at,
            }
        )
    return items


def list_timeline_results(
    session: Session,
    sample_id: str | None = None,
    subject_name: str | None = None,
) -> list[dict[str, object]]:
    subject_person = aliased(Person)
    statement = (
        select(
            TimelineEventResult,
            subject_person.display_name.label("subject_name"),
            Organization.display_name.label("organization_name"),
            StandardTerm.canonical_name.label("position_name"),
        )
        .outerjoin(subject_person, TimelineEventResult.subject_id == subject_person.id)
        .outerjoin(Organization, TimelineEventResult.organization_id == Organization.id)
        .outerjoin(StandardTerm, TimelineEventResult.title_term_id == StandardTerm.id)
        .where(TimelineEventResult.subject_type == "person")
    )

    if sample_id:
        statement = statement.where(TimelineEventResult.sample_id == sample_id)
    if subject_name:
        statement = statement.where(subject_person.display_name == subject_name)

    statement = statement.order_by(
        TimelineEventResult.event_date.desc().nullslast(),
        TimelineEventResult.id.asc(),
    )

    items: list[dict[str, object]] = []
    for row in session.execute(statement):
        item = row[0]
        items.append(
            {
                "id": item.id,
                "sample_id": item.sample_id,
                "external_key": item.external_key,
                "subject_type": item.subject_type,
                "subject_id": item.subject_id,
                "subject_name": row.subject_name,
                "organization_id": item.organization_id,
                "organization_name": row.organization_name,
                "title_term_id": item.title_term_id,
                "position_name": row.position_name,
                "event_type": item.event_type,
                "event_date": item.event_date,
                "status": item.status,
                "created_at": item.created_at,
                "updated_at": item.updated_at,
            }
        )
    return items


def get_person_workspace(session: Session, seed_id: int) -> dict[str, object] | None:
    seed = session.get(SeedTarget, seed_id)
    if seed is None:
        return None

    sample_id = seed.sample_id
    person = None
    if sample_id:
        person_statement = (
            select(Person)
            .where(Person.sample_id == sample_id)
            .order_by(Person.created_at.asc(), Person.id.asc())
        )
        person = session.scalars(person_statement).first()

    sources = list_sources(session, seed_target_id=seed.id)
    source_lookup = _build_source_lookup(sources)
    tenure_facts = list_tenure_facts(
        session,
        sample_id=sample_id,
        person_name=person.display_name if person is not None else None,
    )
    for item in tenure_facts:
        item["evidence_sources"] = _resolve_evidence_sources(
            item.get("source_refs_json"),
            source_lookup,
        )
    timeline_items = sorted(
        [
            {
                "organization_name": item["organization_name"],
                "position_name": item["position_name"],
                "start_date": item["start_date"],
                "end_date": item["end_date"],
                "date_granularity": item["date_granularity"],
                "time_text_raw": item["time_text_raw"],
                "evidence_sources": item["evidence_sources"],
            }
            for item in tenure_facts
        ],
        key=lambda item: (item["start_date"] is not None, item["start_date"]),
        reverse=True,
    )

    term_summary: dict[str, list[str]] = defaultdict(list)
    if sample_id:
        term_statement = (
            select(StandardTerm)
            .where(
                StandardTerm.sample_id == sample_id,
                StandardTerm.term_type.in_(("position", "organization")),
            )
            .order_by(
                StandardTerm.term_type.asc(),
                StandardTerm.canonical_name.asc(),
                StandardTerm.id.asc(),
            )
        )
        for term in session.scalars(term_statement):
            if term.canonical_name not in term_summary[term.term_type]:
                term_summary[term.term_type].append(term.canonical_name)

    relation_items = []
    related_name = person.display_name if person is not None else seed.display_name
    for relation in list_relations(session, person_name=related_name):
        if relation["source_name"] == related_name:
            counterpart_name = relation["target_name"]
            direction = "outbound"
        else:
            counterpart_name = relation["source_name"]
            direction = "inbound"
        relation_items.append(
            {
                **relation,
                "counterpart_name": counterpart_name,
                "direction": direction,
            }
        )

    deduped_relations: dict[tuple[object, ...], dict[str, object]] = {}
    for item in relation_items:
        dedupe_key = (
            item["relation_type"],
            item["counterpart_name"],
            item["status"],
        )
        existing = deduped_relations.get(dedupe_key)
        if existing is None:
            deduped_relations[dedupe_key] = item
            continue

        current_score = (
            0 if item["sample_id"] == seed.sample_id else 1,
            0 if item["direction"] == "outbound" else 1,
            item["id"],
        )
        existing_score = (
            0 if existing["sample_id"] == seed.sample_id else 1,
            0 if existing["direction"] == "outbound" else 1,
            existing["id"],
        )
        if current_score < existing_score:
            deduped_relations[dedupe_key] = item

    relation_items = list(deduped_relations.values())
    relation_items.sort(
        key=lambda item: (
            item["relation_type"],
            item["counterpart_name"] or "",
            item["id"],
        )
    )
    timeline_results = list_timeline_results(
        session,
        sample_id=sample_id,
        subject_name=person.display_name if person is not None else seed.display_name,
    )

    return {
        "seed": {
            "id": seed.id,
            "project_id": seed.project_id,
            "sample_id": seed.sample_id,
            "target_type": seed.target_type,
            "display_name": seed.display_name,
            "level": seed.level,
            "status": seed.status,
            "needs_recompute": seed.needs_recompute,
            "created_at": seed.created_at,
            "updated_at": seed.updated_at,
        },
        "person": (
            {
                "id": person.id,
                "sample_id": person.sample_id,
                "external_key": person.external_key,
                "display_name": person.display_name,
                "source_name": person.source_name,
                "created_at": person.created_at,
                "updated_at": person.updated_at,
            }
            if person is not None
            else None
        ),
        "tenure_facts": tenure_facts,
        "timeline_items": timeline_items,
        "timeline_results": timeline_results,
        "relations": relation_items,
        "sources": [
            {
                "id": source.id,
                "seed_target_id": source.seed_target_id,
                "source_url": source.source_url,
                "published_at": source.published_at,
                "captured_at": source.captured_at,
                "storage_path": source.storage_path,
                "status": source.status,
                "created_at": source.created_at,
                "updated_at": source.updated_at,
            }
            for source in sources
        ],
        "term_summary": {
            "position_terms": term_summary["position"],
            "organization_terms": term_summary["organization"],
        },
    }
