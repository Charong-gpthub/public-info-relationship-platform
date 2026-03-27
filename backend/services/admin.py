from __future__ import annotations

from datetime import UTC, date, datetime
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urljoin
from urllib.request import urlopen

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from models.entities import (
    ChangeSet,
    Organization,
    Person,
    RelationResult,
    ReviewLog,
    SeedTarget,
    SourceSnapshot,
    StandardTerm,
    TaskRun,
    TenureFact,
    TimelineEventResult,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _now() -> datetime:
    return datetime.now(UTC).replace(tzinfo=None)


def list_tasks(session: Session) -> list[TaskRun]:
    statement = select(TaskRun).order_by(TaskRun.created_at.desc(), TaskRun.id.desc())
    return list(session.scalars(statement).all())


def list_change_sets(session: Session) -> list[ChangeSet]:
    statement = select(ChangeSet).order_by(ChangeSet.created_at.desc(), ChangeSet.id.desc())
    return list(session.scalars(statement).all())


def list_review_logs(session: Session) -> list[ReviewLog]:
    statement = select(ReviewLog).order_by(ReviewLog.created_at.desc(), ReviewLog.id.desc())
    return list(session.scalars(statement).all())


def _execute_recompute_task(session: Session, task: TaskRun) -> None:
    payload = json.loads(task.payload_json or "{}")
    if payload.get("entity_type") != "seed_target":
        raise ValueError("unsupported recompute entity_type")

    entity_id = payload.get("entity_id")
    if not isinstance(entity_id, int):
        raise ValueError("missing entity_id")

    seed = session.get(SeedTarget, entity_id)
    if seed is None:
        raise ValueError("seed_target not found")

    seed.needs_recompute = False


def _storage_path_for_display(file_path: Path) -> str:
    try:
        return file_path.relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return str(file_path)


def _resolve_storage_file_path(session: Session, source: SourceSnapshot) -> Path:
    bind = session.get_bind()
    if bind is None or bind.url.database is None:
        raise ValueError("database path unavailable")

    if source.storage_path:
        configured = Path(source.storage_path)
        if configured.is_absolute():
            file_path = configured
        else:
            file_path = PROJECT_ROOT / configured
    else:
        db_dir = Path(bind.url.database).resolve().parent
        snapshot_dir = db_dir / "snapshots" / "captured"
        snapshot_dir.mkdir(parents=True, exist_ok=True)
        file_path = snapshot_dir / f"source-{source.id}.html"

    file_path.parent.mkdir(parents=True, exist_ok=True)
    return file_path


def _source_task_already_exists(
    session: Session,
    *,
    task_type: str,
    source_id: int,
) -> bool:
    payload_patterns = (
        f'%"source_snapshot_id": {source_id}%',
        f'%"source_snapshot_id":{source_id}%',
    )
    statement = select(TaskRun.id).where(
        TaskRun.task_type == task_type,
        or_(
            TaskRun.payload_json.like(payload_patterns[0]),
            TaskRun.payload_json.like(payload_patterns[1]),
        ),
    )
    return session.scalar(statement) is not None


def _enqueue_source_task_if_missing(
    session: Session,
    *,
    task_type: str,
    source_id: int,
    change_set_id: int | None = None,
) -> TaskRun | None:
    if _source_task_already_exists(session, task_type=task_type, source_id=source_id):
        return None

    task = TaskRun(
        task_type=task_type,
        status="pending",
        payload_json=json.dumps(
            {
                "source_snapshot_id": source_id,
                "change_set_id": change_set_id,
            },
            ensure_ascii=False,
        ),
        error_message=None,
    )
    session.add(task)
    session.flush()
    return task


def _execute_capture_source_task(session: Session, task: TaskRun) -> None:
    payload = json.loads(task.payload_json or "{}")
    source_id = payload.get("source_snapshot_id")
    if not isinstance(source_id, int):
        raise ValueError("missing source_snapshot_id")

    source = session.get(SourceSnapshot, source_id)
    if source is None:
        raise ValueError("source_snapshot not found")

    if not source.source_url:
        raise ValueError("source_url missing")

    with urlopen(source.source_url, timeout=10) as response:
        content = response.read()

    file_path = _resolve_storage_file_path(session, source)
    file_path.write_bytes(content)

    source.storage_path = _storage_path_for_display(file_path)
    source.content_hash = sha256(content).hexdigest()
    source.captured_at = _now()
    source.status = "captured"

    if source.external_key and source.external_key.startswith("expand:source:"):
        _enqueue_source_task_if_missing(
            session,
            task_type="extract_terms",
            source_id=source.id,
        )
        _enqueue_source_task_if_missing(
            session,
            task_type="extract_facts",
            source_id=source.id,
        )


TITLE_PATTERN = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
TITLE_TENURE_PATTERN = re.compile(
    r"^(?P<person>[\u4e00-\u9fff·]{2,8})任(?P<organization>.+?)(?P<position>常务副省长|常务副市长|副书记|副秘书长|副省长|副市长|秘书长|书记|常委|省长|市长)$"
)
HTML_TAG_PATTERN = re.compile(r"<[^>]+>")
BODY_TENURE_PATTERN = re.compile(
    r"(?P<date>\d{4}年\d{1,2}月\d{1,2}日)?[，,:：\s]*"
    r"(?P<person>[\u4e00-\u9fff·]{2,8})任"
    r"(?P<organization>.+?)"
    r"(?P<position>常务副省长|常务副市长|副书记|副秘书长|副省长|副市长|秘书长|书记|常委|省长|市长)"
    r"[。；;，,]?"
)
APPOINTMENT_NOTICE_PATTERN = re.compile(
    r"(?P<date>\d{4}年\d{1,2}月\d{1,2}日)?[\s，,:：]*"
    r"(?:经研究，?)?决定任命(?P<person>[\u4e00-\u9fff·]{2,8})为"
    r"(?P<organization>.+?)"
    r"(?P<position>常务副省长|常务副市长|副书记|副秘书长|副省长|副市长|秘书长|书记|常委|省长|市长)"
    r"[。；;，,]?"
)
ANCHOR_PATTERN = re.compile(
    r"<a[^>]+href=[\"'](?P<href>[^\"']+)[\"'][^>]*>(?P<label>.*?)</a>",
    re.IGNORECASE | re.DOTALL,
)
LEADER_NAME_PATTERN = re.compile(r"(?:姓名|名字)\s*[：:]\s*(?P<name>[\u4e00-\u9fff·]{2,8})")
LEADER_POSITION_PATTERN = re.compile(
    r"(?:职务|职位)\s*[：:]\s*(?P<position>[^\n\r。；;]{2,40})"
)
LEADER_ORG_LABEL_PATTERN = re.compile(
    r"(?:机构|单位|工作单位)\s*[：:]\s*(?P<organization>[^\n\r。；;]{2,60})"
)
TITLE_SPLIT_PATTERN = re.compile(r"[_\-|｜丨/]+")
ORG_TITLE_FRAGMENT_PATTERN = re.compile(
    r".{2,60}(?:人民政府|党委|市委|省委|政府办公厅|政府办公室|人大常委会|政协|委员会)$"
)
ANNOUNCEMENT_LABEL_PATTERN = re.compile(r"(任免|任命|任职|免职|免去|通知)")


def _extract_html_title(content: str) -> str | None:
    match = TITLE_PATTERN.search(content)
    if match is None:
        return None
    title = re.sub(r"\s+", " ", match.group(1)).strip()
    return title or None


def _extract_html_text(content: str) -> str:
    text = HTML_TAG_PATTERN.sub(" ", content)
    text = text.replace("&nbsp;", " ")
    return re.sub(r"\s+", " ", text).strip()


def _parse_cn_date(value: str | None) -> date | None:
    if not value:
        return None
    match = re.fullmatch(r"(\d{4})年(\d{1,2})月(\d{1,2})日", value.strip())
    if match is None:
        return None
    return date(int(match.group(1)), int(match.group(2)), int(match.group(3)))


def _extract_body_tenures(content: str) -> list[dict[str, object]]:
    text = _extract_html_text(content)
    notice_matches = list(APPOINTMENT_NOTICE_PATTERN.finditer(text))
    if notice_matches:
        return [
            {
                "person": match.group("person"),
                "organization": match.group("organization").strip(),
                "position": match.group("position"),
                "start_date": _parse_cn_date(match.group("date")),
                "date_granularity": "day" if _parse_cn_date(match.group("date")) is not None else "unknown",
                "time_text_raw": match.group(0).strip(),
            }
            for match in notice_matches
        ]

    body_matches = list(BODY_TENURE_PATTERN.finditer(text))
    if not body_matches:
        return []

    extracted: list[dict[str, object]] = []
    for match in body_matches:
        matched_text = match.group(0).strip()
        start_date = _parse_cn_date(match.group("date"))
        extracted.append(
            {
                "person": match.group("person"),
                "organization": match.group("organization").strip(),
                "position": match.group("position"),
                "start_date": start_date,
                "date_granularity": "day" if start_date is not None else "unknown",
                "time_text_raw": matched_text,
            }
        )
    return extracted


def _extract_body_tenure(content: str) -> dict[str, object] | None:
    extracted = _extract_body_tenures(content)
    if not extracted:
        return None
    return extracted[0]


def _infer_organization_from_title(title: str | None) -> str | None:
    if not title:
        return None

    parts = [part.strip() for part in TITLE_SPLIT_PATTERN.split(title) if part.strip()]
    for part in reversed(parts):
        if ORG_TITLE_FRAGMENT_PATTERN.fullmatch(part):
            return part
    return None


def _extract_leader_profile(content: str, title: str | None) -> dict[str, str] | None:
    text = _extract_html_text(content)

    name_match = LEADER_NAME_PATTERN.search(text)
    position_match = LEADER_POSITION_PATTERN.search(text)
    if name_match is None or position_match is None:
        return None

    organization_match = LEADER_ORG_LABEL_PATTERN.search(text)
    organization = (
        organization_match.group("organization").strip()
        if organization_match is not None
        else _infer_organization_from_title(title)
    )

    time_text_parts = [
        f"姓名：{name_match.group('name').strip()}",
        f"职务：{position_match.group('position').strip()}",
    ]
    if organization:
        time_text_parts.append(f"机构：{organization}")

    return {
        "person": name_match.group("name").strip(),
        "position": position_match.group("position").strip(),
        "organization": organization or "",
        "time_text_raw": " ".join(time_text_parts),
    }


def _extract_announcement_links(source_url: str, content: str) -> list[dict[str, str]]:
    links: list[dict[str, str]] = []
    seen_urls: set[str] = set()

    for match in ANCHOR_PATTERN.finditer(content):
        href = match.group("href").strip()
        label = _extract_html_text(match.group("label")).strip()
        if not href or not label:
            continue
        if ANNOUNCEMENT_LABEL_PATTERN.search(label) is None:
            continue

        absolute_url = urljoin(source_url, href)
        if absolute_url in seen_urls:
            continue
        seen_urls.add(absolute_url)
        links.append(
            {
                "source_url": absolute_url,
                "label": label,
            }
        )

    return links


def _resolve_page_title(session: Session, source: SourceSnapshot) -> str | None:
    term = session.scalar(
        select(StandardTerm).where(
            StandardTerm.external_key == f"capture:source:{source.id}:term:page_title"
        )
    )
    if term is not None:
        return term.canonical_name

    file_path = _resolve_storage_file_path(session, source)
    if not file_path.exists():
        return None

    content = file_path.read_text(encoding="utf-8", errors="ignore")
    return _extract_html_title(content)


def _ensure_person(session: Session, source: SourceSnapshot, display_name: str) -> Person:
    statement = select(Person).where(
        Person.sample_id == source.sample_id,
        Person.display_name == display_name,
    )
    person = session.scalar(statement)
    if person is not None:
        return person

    scope = source.sample_id or "captured"
    person = Person(
        sample_id=source.sample_id,
        external_key=f"{scope}:person:{display_name}",
        display_name=display_name,
        source_name=display_name,
    )
    session.add(person)
    session.flush()
    return person


def _ensure_organization(session: Session, source: SourceSnapshot, display_name: str) -> Organization:
    statement = select(Organization).where(
        Organization.sample_id == source.sample_id,
        Organization.display_name == display_name,
    )
    organization = session.scalar(statement)
    if organization is not None:
        return organization

    scope = source.sample_id or "captured"
    organization = Organization(
        sample_id=source.sample_id,
        external_key=f"{scope}:org:{display_name}",
        display_name=display_name,
        org_type="unknown",
    )
    session.add(organization)
    session.flush()
    return organization


def _ensure_position_term(session: Session, source: SourceSnapshot, position_name: str) -> StandardTerm:
    statement = select(StandardTerm).where(
        StandardTerm.sample_id == source.sample_id,
        StandardTerm.term_type == "position",
        StandardTerm.canonical_name == position_name,
    )
    term = session.scalar(statement)
    if term is not None:
        return term

    scope = source.sample_id or "captured"
    term = StandardTerm(
        sample_id=source.sample_id,
        external_key=f"{scope}:term:position:{position_name}",
        term_type="position",
        canonical_name=position_name,
        raw_name=position_name,
        status="extracted",
    )
    session.add(term)
    session.flush()
    return term


def _upsert_standard_term(
    session: Session,
    *,
    external_key: str,
    sample_id: str | None,
    term_type: str,
    canonical_name: str,
    raw_name: str,
    status: str = "extracted",
) -> None:
    existing = session.scalar(select(StandardTerm).where(StandardTerm.external_key == external_key))
    if existing is None:
        session.add(
            StandardTerm(
                sample_id=sample_id,
                external_key=external_key,
                term_type=term_type,
                canonical_name=canonical_name,
                raw_name=raw_name,
                status=status,
            )
        )
        return

    existing.sample_id = sample_id
    existing.term_type = term_type
    existing.canonical_name = canonical_name
    existing.raw_name = raw_name
    existing.status = status


def _execute_extract_terms_task(session: Session, task: TaskRun) -> None:
    payload = json.loads(task.payload_json or "{}")
    source_id = payload.get("source_snapshot_id")
    if not isinstance(source_id, int):
        raise ValueError("missing source_snapshot_id")

    source = session.get(SourceSnapshot, source_id)
    if source is None:
        raise ValueError("source_snapshot not found")

    file_path = _resolve_storage_file_path(session, source)
    if not file_path.exists():
        raise ValueError("captured file not found")

    content = file_path.read_text(encoding="utf-8", errors="ignore")
    title = _extract_html_title(content)
    if title is None:
        raise ValueError("title not found in captured html")

    _upsert_standard_term(
        session,
        external_key=f"capture:source:{source.id}:term:page_title",
        sample_id=source.sample_id,
        term_type="page_title",
        canonical_name=title,
        raw_name=title,
    )

    leader_profile = _extract_leader_profile(content, title)
    if leader_profile is not None:
        _upsert_standard_term(
            session,
            external_key=f"capture:source:{source.id}:term:leader_name",
            sample_id=source.sample_id,
            term_type="person_name",
            canonical_name=leader_profile["person"],
            raw_name=leader_profile["person"],
        )
        _upsert_standard_term(
            session,
            external_key=f"capture:source:{source.id}:term:leader_position",
            sample_id=source.sample_id,
            term_type="position",
            canonical_name=leader_profile["position"],
            raw_name=leader_profile["position"],
        )
        if leader_profile["organization"]:
            _upsert_standard_term(
                session,
                external_key=f"capture:source:{source.id}:term:leader_organization",
                sample_id=source.sample_id,
                term_type="organization_name",
                canonical_name=leader_profile["organization"],
                raw_name=leader_profile["organization"],
            )

    source.status = "terms_extracted"


def _execute_extract_facts_task(session: Session, task: TaskRun) -> None:
    payload = json.loads(task.payload_json or "{}")
    source_id = payload.get("source_snapshot_id")
    if not isinstance(source_id, int):
        raise ValueError("missing source_snapshot_id")

    source = session.get(SourceSnapshot, source_id)
    if source is None:
        raise ValueError("source_snapshot not found")

    title = _resolve_page_title(session, source)
    extracted_facts: list[dict[str, object]] = []
    external_key_prefix = f"extract:source:{source.id}:tenure:title_pattern"

    if title is not None:
        normalized_title = re.sub(r"\s+", "", title)
        match = TITLE_TENURE_PATTERN.match(normalized_title)
        if match is not None:
            extracted_facts = [
                {
                    "person": match.group("person"),
                    "organization": match.group("organization"),
                    "position": match.group("position"),
                    "start_date": None,
                    "date_granularity": "unknown",
                    "time_text_raw": title,
                }
            ]

    if not extracted_facts:
        file_path = _resolve_storage_file_path(session, source)
        if not file_path.exists():
            raise ValueError("captured file not found")

        content = file_path.read_text(encoding="utf-8", errors="ignore")
        leader_profile = _extract_leader_profile(content, title)
        if leader_profile is not None and leader_profile["organization"]:
            extracted_facts = [
                {
                    "person": leader_profile["person"],
                    "organization": leader_profile["organization"],
                    "position": leader_profile["position"],
                    "start_date": None,
                    "date_granularity": "unknown",
                    "time_text_raw": leader_profile["time_text_raw"],
                }
            ]
            external_key_prefix = f"extract:source:{source.id}:tenure:leader_profile"

    if not extracted_facts:
        file_path = _resolve_storage_file_path(session, source)
        if not file_path.exists():
            raise ValueError("captured file not found")

        content = file_path.read_text(encoding="utf-8", errors="ignore")
        extracted_facts = _extract_body_tenures(content)
        if not extracted_facts:
            raise ValueError("no supported fact pattern found")
        external_key_prefix = f"extract:source:{source.id}:tenure:body_pattern"

    source_ref = None
    if source.external_key and ":source:" in source.external_key:
        source_ref = source.external_key.split(":source:", 1)[1]
    source_refs_json = json.dumps([source_ref], ensure_ascii=False) if source_ref else json.dumps([])

    for index, extracted_fact in enumerate(extracted_facts, start=1):
        external_key = (
            external_key_prefix
            if len(extracted_facts) == 1
            else f"{external_key_prefix}:{index:03d}"
        )
        person = _ensure_person(session, source, str(extracted_fact["person"]))
        organization = _ensure_organization(session, source, str(extracted_fact["organization"]))
        position_term = _ensure_position_term(session, source, str(extracted_fact["position"]))
        existing = session.scalar(select(TenureFact).where(TenureFact.external_key == external_key))

        if existing is None:
            session.add(
                TenureFact(
                    sample_id=source.sample_id,
                    external_key=external_key,
                    person_id=person.id,
                    organization_id=organization.id,
                    title_term_id=position_term.id,
                    start_date=extracted_fact["start_date"],
                    end_date=None,
                    date_granularity=str(extracted_fact["date_granularity"]),
                    time_text_raw=str(extracted_fact["time_text_raw"]),
                    status="extracted",
                    source_refs_json=source_refs_json,
                )
            )
        else:
            existing.sample_id = source.sample_id
            existing.person_id = person.id
            existing.organization_id = organization.id
            existing.title_term_id = position_term.id
            existing.start_date = extracted_fact["start_date"]
            existing.date_granularity = str(extracted_fact["date_granularity"])
            existing.time_text_raw = str(extracted_fact["time_text_raw"])
            existing.status = "extracted"
            existing.source_refs_json = source_refs_json

    _enqueue_source_task_if_missing(
        session,
        task_type="build_relations",
        source_id=source.id,
    )
    _enqueue_source_task_if_missing(
        session,
        task_type="build_timeline",
        source_id=source.id,
    )
    source.status = "facts_extracted"


def _upsert_relation_result(
    session: Session,
    *,
    external_key: str,
    sample_id: str | None,
    relation_type: str,
    source_person_id: int,
    target_person_id: int,
    status: str,
) -> None:
    existing = session.scalar(select(RelationResult).where(RelationResult.external_key == external_key))
    if existing is None:
        session.add(
            RelationResult(
                sample_id=sample_id,
                external_key=external_key,
                relation_type=relation_type,
                source_entity_type="person",
                source_entity_id=source_person_id,
                target_entity_type="person",
                target_entity_id=target_person_id,
                effective_start_date=None,
                effective_end_date=None,
                status=status,
            )
        )
        return

    existing.sample_id = sample_id
    existing.relation_type = relation_type
    existing.source_entity_type = "person"
    existing.source_entity_id = source_person_id
    existing.target_entity_type = "person"
    existing.target_entity_id = target_person_id
    existing.status = status


def _execute_build_relations_task(session: Session, task: TaskRun) -> None:
    payload = json.loads(task.payload_json or "{}")
    source_id = payload.get("source_snapshot_id")
    if not isinstance(source_id, int):
        raise ValueError("missing source_snapshot_id")

    source = session.get(SourceSnapshot, source_id)
    if source is None:
        raise ValueError("source_snapshot not found")

    fact_statement = (
        select(TenureFact)
        .where(TenureFact.external_key.like(f"extract:source:{source.id}:tenure:%"))
        .order_by(TenureFact.id.asc())
    )
    facts = list(session.scalars(fact_statement).all())
    if len(facts) < 2:
        return

    grouped_facts: dict[int, list[TenureFact]] = {}
    for fact in facts:
        if fact.organization_id is None or fact.person_id is None:
            continue
        grouped_facts.setdefault(fact.organization_id, []).append(fact)

    for organization_id, organization_facts in grouped_facts.items():
        ordered = sorted(
            organization_facts,
            key=lambda item: (item.person_id or 0, item.id),
        )
        for left_index in range(len(ordered)):
            left = ordered[left_index]
            for right_index in range(left_index + 1, len(ordered)):
                right = ordered[right_index]
                if left.person_id == right.person_id:
                    continue
                external_key = (
                    f"build:source:{source.id}:relation:same_leadership_team:"
                    f"{organization_id}:{left.person_id}:{right.person_id}"
                )
                _upsert_relation_result(
                    session,
                    external_key=external_key,
                    sample_id=source.sample_id,
                    relation_type="same_leadership_team",
                    source_person_id=left.person_id,
                    target_person_id=right.person_id,
                    status="candidate",
                )


def _upsert_timeline_result(
    session: Session,
    *,
    external_key: str,
    sample_id: str | None,
    subject_id: int,
    organization_id: int | None,
    title_term_id: int | None,
    event_type: str,
    event_date: date | None,
    status: str,
) -> None:
    existing = session.scalar(
        select(TimelineEventResult).where(TimelineEventResult.external_key == external_key)
    )
    if existing is None:
        session.add(
            TimelineEventResult(
                sample_id=sample_id,
                external_key=external_key,
                subject_type="person",
                subject_id=subject_id,
                organization_id=organization_id,
                title_term_id=title_term_id,
                event_type=event_type,
                event_date=event_date,
                status=status,
            )
        )
        return

    existing.sample_id = sample_id
    existing.subject_type = "person"
    existing.subject_id = subject_id
    existing.organization_id = organization_id
    existing.title_term_id = title_term_id
    existing.event_type = event_type
    existing.event_date = event_date
    existing.status = status


def _execute_build_timeline_task(session: Session, task: TaskRun) -> None:
    payload = json.loads(task.payload_json or "{}")
    source_id = payload.get("source_snapshot_id")
    if not isinstance(source_id, int):
        raise ValueError("missing source_snapshot_id")

    source = session.get(SourceSnapshot, source_id)
    if source is None:
        raise ValueError("source_snapshot not found")

    fact_statement = (
        select(TenureFact)
        .where(TenureFact.external_key.like(f"extract:source:{source.id}:tenure:%"))
        .order_by(TenureFact.id.asc())
    )
    facts = list(session.scalars(fact_statement).all())
    if not facts:
        return

    for fact in facts:
        if fact.person_id is None:
            continue
        external_key = f"build:source:{source.id}:timeline:role_observed:{fact.id}"
        _upsert_timeline_result(
            session,
            external_key=external_key,
            sample_id=source.sample_id,
            subject_id=fact.person_id,
            organization_id=fact.organization_id,
            title_term_id=fact.title_term_id,
            event_type="role_observed",
            event_date=fact.start_date,
            status="candidate",
        )


def _execute_expand_announcement_list_task(session: Session, task: TaskRun) -> None:
    payload = json.loads(task.payload_json or "{}")
    source_id = payload.get("source_snapshot_id")
    if not isinstance(source_id, int):
        raise ValueError("missing source_snapshot_id")

    source = session.get(SourceSnapshot, source_id)
    if source is None:
        raise ValueError("source_snapshot not found")

    if not source.source_url:
        raise ValueError("source_url missing")

    file_path = _resolve_storage_file_path(session, source)
    if not file_path.exists():
        raise ValueError("captured file not found")

    content = file_path.read_text(encoding="utf-8", errors="ignore")
    links = _extract_announcement_links(source.source_url, content)
    if not links:
        raise ValueError("no supported announcement links found")

    for index, link in enumerate(links, start=1):
        key_hash = sha256(link["source_url"].encode("utf-8")).hexdigest()[:16]
        external_key = f"expand:source:{source.id}:link:{key_hash}"
        existing = session.scalar(
            select(SourceSnapshot).where(SourceSnapshot.external_key == external_key)
        )
        if existing is None:
            child_source = SourceSnapshot(
                seed_target_id=source.seed_target_id,
                sample_id=source.sample_id,
                external_key=external_key,
                source_url=link["source_url"],
                published_at=None,
                captured_at=None,
                content_hash=None,
                storage_path=None,
                status="pending_capture",
            )
            session.add(child_source)
            session.flush()
            _enqueue_source_task_if_missing(
                session,
                task_type="capture_source",
                source_id=child_source.id,
            )

    source.status = "announcement_list_expanded"


def run_pending_tasks(session: Session, limit: int = 10) -> dict[str, int]:
    statement = (
        select(TaskRun)
        .where(TaskRun.status == "pending")
        .order_by(TaskRun.created_at.asc(), TaskRun.id.asc())
        .limit(limit)
    )
    tasks = list(session.scalars(statement).all())

    summary = {
        "processed": 0,
        "completed": 0,
        "failed": 0,
    }

    for task in tasks:
        summary["processed"] += 1
        task.status = "running"
        task.error_message = None
        session.flush()

        try:
            if task.task_type == "capture_source":
                _execute_capture_source_task(session, task)
            elif task.task_type == "extract_terms":
                _execute_extract_terms_task(session, task)
            elif task.task_type == "extract_facts":
                _execute_extract_facts_task(session, task)
            elif task.task_type == "build_relations":
                _execute_build_relations_task(session, task)
            elif task.task_type == "build_timeline":
                _execute_build_timeline_task(session, task)
            elif task.task_type == "expand_announcement_list":
                _execute_expand_announcement_list_task(session, task)
            elif task.task_type == "recompute_object":
                _execute_recompute_task(session, task)
            else:
                raise ValueError("unsupported task_type")
        except Exception as exc:
            task.status = "failed"
            task.error_message = str(exc)
            summary["failed"] += 1
            continue

        task.status = "completed"
        task.error_message = None
        summary["completed"] += 1

    session.commit()
    return summary


def batch_update_relation_status(
    session: Session,
    *,
    relation_ids: list[int],
    status: str,
    reason: str | None = None,
) -> dict[str, int | str | None]:
    statement = (
        select(RelationResult)
        .where(RelationResult.id.in_(relation_ids))
        .order_by(RelationResult.id.asc())
    )
    relations = list(session.scalars(statement).all())
    matched = len(relations)

    change_set = ChangeSet(
        name="relation_result_batch_status_update",
        status="applied",
        summary=json.dumps(
            {
                "relation_ids": relation_ids,
                "status": status,
                "reason": reason,
            },
            ensure_ascii=False,
        ),
    )
    session.add(change_set)
    session.flush()

    updated = 0
    for relation in relations:
        if relation.status != status:
            relation.status = status
            updated += 1

        session.add(
            ReviewLog(
                change_set_id=change_set.id,
                entity_type="relation_result",
                entity_id=relation.id,
                action="batch_status_update",
                reason=reason,
            )
        )

    session.commit()
    return {
        "change_set_id": change_set.id,
        "matched": matched,
        "updated": updated,
        "status": status,
    }


def batch_update_term_status(
    session: Session,
    *,
    term_ids: list[int],
    status: str,
    reason: str | None = None,
) -> dict[str, int | str | None]:
    statement = (
        select(StandardTerm)
        .where(StandardTerm.id.in_(term_ids))
        .order_by(StandardTerm.id.asc())
    )
    terms = list(session.scalars(statement).all())
    matched = len(terms)

    change_set = ChangeSet(
        name="standard_term_batch_status_update",
        status="applied",
        summary=json.dumps(
            {
                "term_ids": term_ids,
                "status": status,
                "reason": reason,
            },
            ensure_ascii=False,
        ),
    )
    session.add(change_set)
    session.flush()

    updated = 0
    for term in terms:
        if term.status != status:
            term.status = status
            updated += 1

        session.add(
            ReviewLog(
                change_set_id=change_set.id,
                entity_type="standard_term",
                entity_id=term.id,
                action="batch_status_update",
                reason=reason,
            )
        )

    session.commit()
    return {
        "change_set_id": change_set.id,
        "matched": matched,
        "updated": updated,
        "status": status,
    }


def batch_update_fact_status(
    session: Session,
    *,
    fact_ids: list[int],
    status: str,
    reason: str | None = None,
) -> dict[str, int | str | None]:
    statement = (
        select(TenureFact)
        .where(TenureFact.id.in_(fact_ids))
        .order_by(TenureFact.id.asc())
    )
    facts = list(session.scalars(statement).all())
    matched = len(facts)

    change_set = ChangeSet(
        name="tenure_fact_batch_status_update",
        status="applied",
        summary=json.dumps(
            {
                "fact_ids": fact_ids,
                "status": status,
                "reason": reason,
            },
            ensure_ascii=False,
        ),
    )
    session.add(change_set)
    session.flush()

    updated = 0
    for fact in facts:
        if fact.status != status:
            fact.status = status
            updated += 1

        session.add(
            ReviewLog(
                change_set_id=change_set.id,
                entity_type="tenure_fact",
                entity_id=fact.id,
                action="batch_status_update",
                reason=reason,
            )
        )

    session.commit()
    return {
        "change_set_id": change_set.id,
        "matched": matched,
        "updated": updated,
        "status": status,
    }


def enqueue_capture_source(
    session: Session,
    *,
    source_id: int,
) -> dict[str, int | str | None]:
    source = session.get(SourceSnapshot, source_id)
    if source is None:
        raise ValueError("source_snapshot not found")

    change_set = ChangeSet(
        name="source_capture_enqueue",
        status="applied",
        summary=json.dumps(
            {
                "source_id": source.id,
                "source_url": source.source_url,
            },
            ensure_ascii=False,
        ),
    )
    session.add(change_set)
    session.flush()

    source.status = "queued"
    session.add(
        ReviewLog(
            change_set_id=change_set.id,
            entity_type="source_snapshot",
            entity_id=source.id,
            action="enqueue_capture",
            reason="manual_capture_enqueue",
        )
    )

    task = TaskRun(
        task_type="capture_source",
        status="pending",
        payload_json=json.dumps(
            {
                "source_snapshot_id": source.id,
                "change_set_id": change_set.id,
            },
            ensure_ascii=False,
        ),
        error_message=None,
    )
    session.add(task)
    session.commit()
    session.refresh(task)

    return {
        "change_set_id": change_set.id,
        "task_id": task.id,
        "source_id": source.id,
        "task_type": task.task_type,
        "status": task.status,
    }


def enqueue_extract_terms(
    session: Session,
    *,
    source_id: int,
) -> dict[str, int | str | None]:
    source = session.get(SourceSnapshot, source_id)
    if source is None:
        raise ValueError("source_snapshot not found")

    change_set = ChangeSet(
        name="source_extract_terms_enqueue",
        status="applied",
        summary=json.dumps(
            {
                "source_id": source.id,
                "source_url": source.source_url,
            },
            ensure_ascii=False,
        ),
    )
    session.add(change_set)
    session.flush()

    session.add(
        ReviewLog(
            change_set_id=change_set.id,
            entity_type="source_snapshot",
            entity_id=source.id,
            action="enqueue_extract_terms",
            reason="manual_extract_terms_enqueue",
        )
    )

    task = TaskRun(
        task_type="extract_terms",
        status="pending",
        payload_json=json.dumps(
            {
                "source_snapshot_id": source.id,
                "change_set_id": change_set.id,
            },
            ensure_ascii=False,
        ),
        error_message=None,
    )
    session.add(task)
    session.commit()
    session.refresh(task)

    return {
        "change_set_id": change_set.id,
        "task_id": task.id,
        "source_id": source.id,
        "task_type": task.task_type,
        "status": task.status,
    }


def enqueue_extract_facts(
    session: Session,
    *,
    source_id: int,
) -> dict[str, int | str | None]:
    source = session.get(SourceSnapshot, source_id)
    if source is None:
        raise ValueError("source_snapshot not found")

    change_set = ChangeSet(
        name="source_extract_facts_enqueue",
        status="applied",
        summary=json.dumps(
            {
                "source_id": source.id,
                "source_url": source.source_url,
            },
            ensure_ascii=False,
        ),
    )
    session.add(change_set)
    session.flush()

    session.add(
        ReviewLog(
            change_set_id=change_set.id,
            entity_type="source_snapshot",
            entity_id=source.id,
            action="enqueue_extract_facts",
            reason="manual_extract_facts_enqueue",
        )
    )

    task = TaskRun(
        task_type="extract_facts",
        status="pending",
        payload_json=json.dumps(
            {
                "source_snapshot_id": source.id,
                "change_set_id": change_set.id,
            },
            ensure_ascii=False,
        ),
        error_message=None,
    )
    session.add(task)
    session.commit()
    session.refresh(task)

    return {
        "change_set_id": change_set.id,
        "task_id": task.id,
        "source_id": source.id,
        "task_type": task.task_type,
        "status": task.status,
    }


def enqueue_expand_announcement_list(
    session: Session,
    *,
    source_id: int,
) -> dict[str, int | str | None]:
    source = session.get(SourceSnapshot, source_id)
    if source is None:
        raise ValueError("source_snapshot not found")

    change_set = ChangeSet(
        name="source_expand_announcement_list_enqueue",
        status="applied",
        summary=json.dumps(
            {
                "source_id": source.id,
                "source_url": source.source_url,
            },
            ensure_ascii=False,
        ),
    )
    session.add(change_set)
    session.flush()

    session.add(
        ReviewLog(
            change_set_id=change_set.id,
            entity_type="source_snapshot",
            entity_id=source.id,
            action="enqueue_expand_announcement_list",
            reason="manual_expand_announcement_list_enqueue",
        )
    )

    task = TaskRun(
        task_type="expand_announcement_list",
        status="pending",
        payload_json=json.dumps(
            {
                "source_snapshot_id": source.id,
                "change_set_id": change_set.id,
            },
            ensure_ascii=False,
        ),
        error_message=None,
    )
    session.add(task)
    session.commit()
    session.refresh(task)

    return {
        "change_set_id": change_set.id,
        "task_id": task.id,
        "source_id": source.id,
        "task_type": task.task_type,
        "status": task.status,
    }
