from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(UTC).replace(tzinfo=None),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(UTC).replace(tzinfo=None),
        onupdate=lambda: datetime.now(UTC).replace(tzinfo=None),
    )


class Project(TimestampMixin, Base):
    __tablename__ = "project"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), unique=True)
    slug: Mapped[str] = mapped_column(String(255), unique=True)
    status: Mapped[str] = mapped_column(String(50), default="draft")


class SeedTarget(TimestampMixin, Base):
    __tablename__ = "seed_target"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id"))
    sample_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    external_key: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
    )
    target_type: Mapped[str] = mapped_column(String(50))
    display_name: Mapped[str] = mapped_column(String(255))
    level: Mapped[str] = mapped_column(String(50), default="province_department")
    status: Mapped[str] = mapped_column(String(50), default="active")
    needs_recompute: Mapped[bool] = mapped_column(Boolean, default=False)


class SourceSnapshot(TimestampMixin, Base):
    __tablename__ = "source_snapshot"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    seed_target_id: Mapped[int | None] = mapped_column(
        ForeignKey("seed_target.id"),
        nullable=True,
    )
    sample_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    external_key: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
    )
    source_url: Mapped[str] = mapped_column(Text)
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    captured_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    content_hash: Mapped[str | None] = mapped_column(String(128), nullable=True)
    storage_path: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="captured")


class StandardTerm(TimestampMixin, Base):
    __tablename__ = "standard_term"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sample_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    external_key: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
    )
    term_type: Mapped[str] = mapped_column(String(50))
    canonical_name: Mapped[str] = mapped_column(String(255))
    raw_name: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(50), default="pending")


class Person(TimestampMixin, Base):
    __tablename__ = "person"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sample_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    external_key: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
    )
    display_name: Mapped[str] = mapped_column(String(255))
    source_name: Mapped[str] = mapped_column(String(255))


class Organization(TimestampMixin, Base):
    __tablename__ = "organization"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sample_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    external_key: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
    )
    display_name: Mapped[str] = mapped_column(String(255))
    org_type: Mapped[str] = mapped_column(String(50))


class Claim(TimestampMixin, Base):
    __tablename__ = "claim"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_snapshot_id: Mapped[int | None] = mapped_column(
        ForeignKey("source_snapshot.id"),
        nullable=True,
    )
    claim_type: Mapped[str] = mapped_column(String(50))
    raw_text: Mapped[str] = mapped_column(Text)
    asserted_time_text: Mapped[str | None] = mapped_column(Text, nullable=True)


class TenureFact(TimestampMixin, Base):
    __tablename__ = "tenure_fact"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sample_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    external_key: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
    )
    person_id: Mapped[int | None] = mapped_column(ForeignKey("person.id"), nullable=True)
    organization_id: Mapped[int | None] = mapped_column(
        ForeignKey("organization.id"),
        nullable=True,
    )
    title_term_id: Mapped[int | None] = mapped_column(
        ForeignKey("standard_term.id"),
        nullable=True,
    )
    start_date: Mapped[Date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[Date | None] = mapped_column(Date, nullable=True)
    date_granularity: Mapped[str] = mapped_column(String(20), default="unknown")
    time_text_raw: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="candidate")
    source_refs_json: Mapped[str | None] = mapped_column(Text, nullable=True)


class RelationCandidate(TimestampMixin, Base):
    __tablename__ = "relation_candidate"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    relation_type: Mapped[str] = mapped_column(String(50))
    source_entity_type: Mapped[str] = mapped_column(String(50))
    source_entity_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    target_entity_type: Mapped[str] = mapped_column(String(50))
    target_entity_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="candidate")


class RelationResult(TimestampMixin, Base):
    __tablename__ = "relation_result"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sample_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    external_key: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
    )
    relation_type: Mapped[str] = mapped_column(String(50))
    source_entity_type: Mapped[str] = mapped_column(String(50))
    source_entity_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    target_entity_type: Mapped[str] = mapped_column(String(50))
    target_entity_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    effective_start_date: Mapped[Date | None] = mapped_column(Date, nullable=True)
    effective_end_date: Mapped[Date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="candidate")


class TimelineEventResult(TimestampMixin, Base):
    __tablename__ = "timeline_event_result"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sample_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    external_key: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        unique=True,
    )
    subject_type: Mapped[str] = mapped_column(String(50))
    subject_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    organization_id: Mapped[int | None] = mapped_column(
        ForeignKey("organization.id"),
        nullable=True,
    )
    title_term_id: Mapped[int | None] = mapped_column(
        ForeignKey("standard_term.id"),
        nullable=True,
    )
    event_type: Mapped[str] = mapped_column(String(50))
    event_date: Mapped[Date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="candidate")


class ReviewLog(TimestampMixin, Base):
    __tablename__ = "review_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    change_set_id: Mapped[int | None] = mapped_column(
        ForeignKey("change_set.id"),
        nullable=True,
    )
    entity_type: Mapped[str] = mapped_column(String(50))
    entity_id: Mapped[int] = mapped_column(Integer)
    action: Mapped[str] = mapped_column(String(50))
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)


class ChangeSet(TimestampMixin, Base):
    __tablename__ = "change_set"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(50), default="draft")
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)


class TaskRun(TimestampMixin, Base):
    __tablename__ = "task_run"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    task_type: Mapped[str] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(50), default="pending")
    payload_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
