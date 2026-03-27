from __future__ import annotations

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class ProjectCreate(BaseModel):
    name: str
    slug: str
    status: str = "draft"


class ProjectUpdate(BaseModel):
    name: str | None = None
    status: str | None = None


class ProjectRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str
    status: str
    created_at: datetime
    updated_at: datetime


class SeedTargetCreate(BaseModel):
    project_id: int
    target_type: str
    display_name: str
    level: str = "province_department"
    status: str = "active"


class SeedTargetUpdate(BaseModel):
    display_name: str | None = None
    level: str | None = None
    status: str | None = None


class SeedTargetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    target_type: str
    display_name: str
    level: str
    status: str
    needs_recompute: bool
    created_at: datetime
    updated_at: datetime


class SourceSnapshotCreate(BaseModel):
    seed_target_id: int
    source_url: str
    published_at: datetime | None = None
    storage_path: str | None = None
    status: str = "captured"


class SourceSnapshotUpdate(BaseModel):
    source_url: str | None = None
    published_at: datetime | None = None
    storage_path: str | None = None
    status: str | None = None


class SourceSnapshotRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    seed_target_id: int | None
    source_url: str
    published_at: datetime | None
    captured_at: datetime | None
    storage_path: str | None
    status: str
    created_at: datetime
    updated_at: datetime


class StandardTermRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sample_id: str | None
    external_key: str | None
    term_type: str
    canonical_name: str
    raw_name: str
    status: str
    created_at: datetime
    updated_at: datetime


class EvidenceSourceRead(BaseModel):
    source_ref: str
    source_url: str
    published_at: datetime | None
    status: str


class TenureFactRead(BaseModel):
    id: int
    sample_id: str | None
    external_key: str | None
    person_id: int | None
    person_name: str | None
    organization_id: int | None
    organization_name: str | None
    title_term_id: int | None
    position_name: str | None
    start_date: date | None
    end_date: date | None
    date_granularity: str
    time_text_raw: str | None
    status: str
    evidence_sources: list["EvidenceSourceRead"] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class PersonWorkspaceSeedRead(BaseModel):
    id: int
    project_id: int
    sample_id: str | None
    target_type: str
    display_name: str
    level: str
    status: str
    needs_recompute: bool
    created_at: datetime
    updated_at: datetime


class PersonWorkspacePersonRead(BaseModel):
    id: int
    sample_id: str | None
    external_key: str | None
    display_name: str
    source_name: str
    created_at: datetime
    updated_at: datetime


class PersonWorkspaceTermSummaryRead(BaseModel):
    position_terms: list[str]
    organization_terms: list[str]


class TimelineItemRead(BaseModel):
    organization_name: str | None
    position_name: str | None
    start_date: date | None
    end_date: date | None
    date_granularity: str
    time_text_raw: str | None
    evidence_sources: list["EvidenceSourceRead"] = Field(default_factory=list)


class RelationResultRead(BaseModel):
    id: int
    sample_id: str | None
    external_key: str | None
    relation_type: str
    source_entity_type: str
    source_entity_id: int | None
    source_name: str | None
    target_entity_type: str
    target_entity_id: int | None
    target_name: str | None
    effective_start_date: date | None
    effective_end_date: date | None
    status: str
    created_at: datetime
    updated_at: datetime
    counterpart_name: str | None = None
    direction: str | None = None


class TimelineEventResultRead(BaseModel):
    id: int
    sample_id: str | None
    external_key: str | None
    subject_type: str
    subject_id: int | None
    subject_name: str | None
    organization_id: int | None
    organization_name: str | None
    title_term_id: int | None
    position_name: str | None
    event_type: str
    event_date: date | None
    status: str
    created_at: datetime
    updated_at: datetime


class PersonWorkspaceRead(BaseModel):
    seed: PersonWorkspaceSeedRead
    person: PersonWorkspacePersonRead | None
    tenure_facts: list[TenureFactRead]
    timeline_items: list[TimelineItemRead]
    timeline_results: list[TimelineEventResultRead]
    relations: list[RelationResultRead]
    sources: list[SourceSnapshotRead]
    term_summary: PersonWorkspaceTermSummaryRead


class ListResponse(BaseModel):
    items: list[BaseModel]
