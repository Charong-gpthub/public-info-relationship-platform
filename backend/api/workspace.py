from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db_session
from schemas.workspace import (
    PersonWorkspaceRead,
    ProjectCreate,
    ProjectRead,
    ProjectUpdate,
    RelationResultRead,
    SeedTargetCreate,
    SeedTargetRead,
    SeedTargetUpdate,
    StandardTermRead,
    SourceSnapshotCreate,
    SourceSnapshotRead,
    SourceSnapshotUpdate,
    TenureFactRead,
    TimelineEventResultRead,
)
from services.workspace import (
    create_project,
    create_seed,
    create_source,
    get_person_workspace,
    list_projects,
    list_relations,
    list_seeds,
    list_sources,
    list_tenure_facts,
    list_terms,
    list_timeline_results,
    update_project,
    update_seed,
    update_source,
)

router = APIRouter(prefix="/workspace", tags=["workspace"])


@router.get("/projects")
def get_projects(session: Session = Depends(get_db_session)) -> dict[str, list[ProjectRead]]:
    items = [ProjectRead.model_validate(item) for item in list_projects(session)]
    return {"items": items}


@router.post("/projects", status_code=status.HTTP_201_CREATED)
def post_project(
    payload: ProjectCreate,
    session: Session = Depends(get_db_session),
) -> ProjectRead:
    return ProjectRead.model_validate(create_project(session, payload))


@router.patch("/projects/{project_id}")
def patch_project(
    project_id: int,
    payload: ProjectUpdate,
    session: Session = Depends(get_db_session),
) -> ProjectRead:
    project = update_project(session, project_id, payload)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="project not found")
    return ProjectRead.model_validate(project)


@router.get("/seeds")
def get_seeds(
    project_id: int | None = Query(default=None),
    session: Session = Depends(get_db_session),
) -> dict[str, list[SeedTargetRead]]:
    items = [SeedTargetRead.model_validate(item) for item in list_seeds(session, project_id)]
    return {"items": items}


@router.post("/seeds", status_code=status.HTTP_201_CREATED)
def post_seed(
    payload: SeedTargetCreate,
    session: Session = Depends(get_db_session),
) -> SeedTargetRead:
    return SeedTargetRead.model_validate(create_seed(session, payload))


@router.patch("/seeds/{seed_id}")
def patch_seed(
    seed_id: int,
    payload: SeedTargetUpdate,
    session: Session = Depends(get_db_session),
) -> SeedTargetRead:
    seed = update_seed(session, seed_id, payload)
    if seed is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="seed not found")
    return SeedTargetRead.model_validate(seed)


@router.get("/sources")
def get_sources(
    seed_target_id: int | None = Query(default=None),
    session: Session = Depends(get_db_session),
) -> dict[str, list[SourceSnapshotRead]]:
    items = [
        SourceSnapshotRead.model_validate(item)
        for item in list_sources(session, seed_target_id)
    ]
    return {"items": items}


@router.post("/sources", status_code=status.HTTP_201_CREATED)
def post_source(
    payload: SourceSnapshotCreate,
    session: Session = Depends(get_db_session),
) -> SourceSnapshotRead:
    return SourceSnapshotRead.model_validate(create_source(session, payload))


@router.patch("/sources/{source_id}")
def patch_source(
    source_id: int,
    payload: SourceSnapshotUpdate,
    session: Session = Depends(get_db_session),
) -> SourceSnapshotRead:
    source = update_source(session, source_id, payload)
    if source is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="source not found")
    return SourceSnapshotRead.model_validate(source)


@router.get("/terms")
def get_terms(
    sample_id: str | None = Query(default=None),
    term_type: str | None = Query(default=None),
    session: Session = Depends(get_db_session),
) -> dict[str, list[StandardTermRead]]:
    items = [
        StandardTermRead.model_validate(item)
        for item in list_terms(session, sample_id=sample_id, term_type=term_type)
    ]
    return {"items": items}


@router.get("/tenure-facts")
def get_tenure_facts(
    sample_id: str | None = Query(default=None),
    person_name: str | None = Query(default=None),
    organization_name: str | None = Query(default=None),
    session: Session = Depends(get_db_session),
) -> dict[str, list[TenureFactRead]]:
    items = [
        TenureFactRead.model_validate(item)
        for item in list_tenure_facts(
            session,
            sample_id=sample_id,
            person_name=person_name,
            organization_name=organization_name,
        )
    ]
    return {"items": items}


@router.get("/relations")
def get_relations(
    sample_id: str | None = Query(default=None),
    relation_type: str | None = Query(default=None),
    person_name: str | None = Query(default=None),
    session: Session = Depends(get_db_session),
) -> dict[str, list[RelationResultRead]]:
    items = [
        RelationResultRead.model_validate(item)
        for item in list_relations(
            session,
            sample_id=sample_id,
            relation_type=relation_type,
            person_name=person_name,
        )
    ]
    return {"items": items}


@router.get("/timeline-results")
def get_timeline_results(
    sample_id: str | None = Query(default=None),
    subject_name: str | None = Query(default=None),
    session: Session = Depends(get_db_session),
) -> dict[str, list[TimelineEventResultRead]]:
    items = [
        TimelineEventResultRead.model_validate(item)
        for item in list_timeline_results(
            session,
            sample_id=sample_id,
            subject_name=subject_name,
        )
    ]
    return {"items": items}


@router.get("/persons/{seed_id}")
def get_person(seed_id: int, session: Session = Depends(get_db_session)) -> PersonWorkspaceRead:
    payload = get_person_workspace(session, seed_id)
    if payload is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="seed not found")
    return PersonWorkspaceRead.model_validate(payload)
