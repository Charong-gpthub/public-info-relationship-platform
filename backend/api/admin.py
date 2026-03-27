from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db_session
from schemas.admin import (
    ChangeSetRead,
    FactBatchStatusUpdateRequest,
    FactBatchStatusUpdateSummary,
    RelationBatchStatusUpdateRequest,
    RelationBatchStatusUpdateSummary,
    ReviewLogRead,
    SourceCaptureEnqueueSummary,
    SourceExpandAnnouncementListEnqueueSummary,
    SourceExtractFactsEnqueueSummary,
    SourceExtractTermsEnqueueSummary,
    TermBatchStatusUpdateRequest,
    TermBatchStatusUpdateSummary,
    TaskExecutionSummary,
    TaskRunRead,
)
from services.admin import (
    batch_update_fact_status,
    batch_update_term_status,
    batch_update_relation_status,
    enqueue_expand_announcement_list,
    enqueue_capture_source,
    enqueue_extract_facts,
    enqueue_extract_terms,
    list_change_sets,
    list_review_logs,
    list_tasks,
    run_pending_tasks,
)

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/tasks")
def get_tasks(session: Session = Depends(get_db_session)) -> dict[str, object]:
    return {
        "items": [TaskRunRead.model_validate(item) for item in list_tasks(session)],
        "phase": "minimal_audit_loop",
        "supported_task_types": [
            "capture_source",
            "expand_announcement_list",
            "extract_terms",
            "extract_facts",
            "build_relations",
            "build_timeline",
            "recompute_object",
        ],
    }


@router.post("/tasks/run-pending")
def post_run_pending_tasks(
    limit: int = Query(default=10, ge=1, le=100),
    session: Session = Depends(get_db_session),
) -> TaskExecutionSummary:
    return TaskExecutionSummary.model_validate(run_pending_tasks(session, limit=limit))


@router.get("/change-sets")
def get_change_sets(
    session: Session = Depends(get_db_session),
) -> dict[str, list[ChangeSetRead]]:
    return {"items": [ChangeSetRead.model_validate(item) for item in list_change_sets(session)]}


@router.get("/review-logs")
def get_review_logs(
    session: Session = Depends(get_db_session),
) -> dict[str, list[ReviewLogRead]]:
    return {"items": [ReviewLogRead.model_validate(item) for item in list_review_logs(session)]}


@router.post("/relations/batch-status")
def post_batch_update_relation_status(
    payload: RelationBatchStatusUpdateRequest,
    session: Session = Depends(get_db_session),
) -> RelationBatchStatusUpdateSummary:
    return RelationBatchStatusUpdateSummary.model_validate(
        batch_update_relation_status(
            session,
            relation_ids=payload.ids,
            status=payload.status,
            reason=payload.reason,
        )
    )


@router.post("/terms/batch-status")
def post_batch_update_term_status(
    payload: TermBatchStatusUpdateRequest,
    session: Session = Depends(get_db_session),
) -> TermBatchStatusUpdateSummary:
    return TermBatchStatusUpdateSummary.model_validate(
        batch_update_term_status(
            session,
            term_ids=payload.ids,
            status=payload.status,
            reason=payload.reason,
        )
    )


@router.post("/facts/batch-status")
def post_batch_update_fact_status(
    payload: FactBatchStatusUpdateRequest,
    session: Session = Depends(get_db_session),
) -> FactBatchStatusUpdateSummary:
    return FactBatchStatusUpdateSummary.model_validate(
        batch_update_fact_status(
            session,
            fact_ids=payload.ids,
            status=payload.status,
            reason=payload.reason,
        )
    )


@router.post("/sources/{source_id}/enqueue-capture")
def post_enqueue_capture_source(
    source_id: int,
    session: Session = Depends(get_db_session),
) -> SourceCaptureEnqueueSummary:
    return SourceCaptureEnqueueSummary.model_validate(
        enqueue_capture_source(session, source_id=source_id)
    )


@router.post("/sources/{source_id}/enqueue-extract-terms")
def post_enqueue_extract_terms(
    source_id: int,
    session: Session = Depends(get_db_session),
) -> SourceExtractTermsEnqueueSummary:
    return SourceExtractTermsEnqueueSummary.model_validate(
        enqueue_extract_terms(session, source_id=source_id)
    )


@router.post("/sources/{source_id}/enqueue-extract-facts")
def post_enqueue_extract_facts(
    source_id: int,
    session: Session = Depends(get_db_session),
) -> SourceExtractFactsEnqueueSummary:
    return SourceExtractFactsEnqueueSummary.model_validate(
        enqueue_extract_facts(session, source_id=source_id)
    )


@router.post("/sources/{source_id}/enqueue-expand-announcement-list")
def post_enqueue_expand_announcement_list(
    source_id: int,
    session: Session = Depends(get_db_session),
) -> SourceExpandAnnouncementListEnqueueSummary:
    return SourceExpandAnnouncementListEnqueueSummary.model_validate(
        enqueue_expand_announcement_list(session, source_id=source_id)
    )
