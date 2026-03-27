from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TaskRunRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_type: str
    status: str
    payload_json: str | None
    error_message: str | None
    created_at: datetime
    updated_at: datetime


class ChangeSetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    status: str
    summary: str | None
    created_at: datetime
    updated_at: datetime


class ReviewLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    change_set_id: int | None
    entity_type: str
    entity_id: int
    action: str
    reason: str | None
    created_at: datetime
    updated_at: datetime


class TaskExecutionSummary(BaseModel):
    processed: int
    completed: int
    failed: int


class RelationBatchStatusUpdateRequest(BaseModel):
    ids: list[int]
    status: str
    reason: str | None = None


class RelationBatchStatusUpdateSummary(BaseModel):
    change_set_id: int | None
    matched: int
    updated: int
    status: str


class TermBatchStatusUpdateRequest(BaseModel):
    ids: list[int]
    status: str
    reason: str | None = None


class TermBatchStatusUpdateSummary(BaseModel):
    change_set_id: int | None
    matched: int
    updated: int
    status: str


class FactBatchStatusUpdateRequest(BaseModel):
    ids: list[int]
    status: str
    reason: str | None = None


class FactBatchStatusUpdateSummary(BaseModel):
    change_set_id: int | None
    matched: int
    updated: int
    status: str


class SourceCaptureEnqueueSummary(BaseModel):
    change_set_id: int | None
    task_id: int
    source_id: int
    task_type: str
    status: str


class SourceExtractTermsEnqueueSummary(BaseModel):
    change_set_id: int | None
    task_id: int
    source_id: int
    task_type: str
    status: str


class SourceExtractFactsEnqueueSummary(BaseModel):
    change_set_id: int | None
    task_id: int
    source_id: int
    task_type: str
    status: str


class SourceExpandAnnouncementListEnqueueSummary(BaseModel):
    change_set_id: int | None
    task_id: int
    source_id: int
    task_type: str
    status: str
