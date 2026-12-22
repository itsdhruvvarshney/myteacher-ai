from datetime import date, datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Material(Base):
    """One immutable source per library entry. Retries replace only the compilation."""

    __tablename__ = "materials"
    __table_args__ = (
        UniqueConstraint("learner_id", "id", "source_revision_id"),
        ForeignKeyConstraint(
            ["learner_id", "operation_id"], ["runtime.operations.scope_learner_id", "runtime.operations.id"]
        ),
        Index(
            "uq_material_content",
            "learner_id",
            "checksum",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
        Index("ix_material_library", "learner_id", "uploaded_at", "id"),
        CheckConstraint("format IN ('PDF','PPT','PPTX')"),
        CheckConstraint("status IN ('queued','processing','ready','needs_attention','failed','deleted')"),
        CheckConstraint("size_bytes > 0 AND attempt > 0"),
        {"schema": "doc"},
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    learner_id: Mapped[UUID] = mapped_column(ForeignKey("identity.learners.id"))
    source_revision_id: Mapped[UUID] = mapped_column(unique=True)
    extraction_revision_id: Mapped[UUID | None]
    operation_id: Mapped[UUID] = mapped_column(unique=True)
    display_name: Mapped[str]
    format: Mapped[str]
    size_bytes: Mapped[int]
    checksum: Mapped[str | None]
    uploaded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    purged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    status: Mapped[str]
    attempt: Mapped[int] = mapped_column(default=1)
    failure: Mapped[str | None]
    page_count: Mapped[int | None]
    details: Mapped[dict | None] = mapped_column(JSONB)


class Page(Base):
    __tablename__ = "pages"
    __table_args__ = (
        ForeignKeyConstraint(
            ["learner_id", "material_id", "source_revision_id"],
            ["doc.materials.learner_id", "doc.materials.id", "doc.materials.source_revision_id"],
        ),
        UniqueConstraint("material_id", "extraction_revision_id", "position"),
        CheckConstraint("position > 0"),
        {"schema": "doc"},
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    learner_id: Mapped[UUID]
    material_id: Mapped[UUID]
    source_revision_id: Mapped[UUID]
    extraction_revision_id: Mapped[UUID]
    position: Mapped[int]
    quality: Mapped[str]
    blocks: Mapped[list] = mapped_column(JSONB)


class Topic(Base):
    __tablename__ = "topics"
    __table_args__ = (
        ForeignKeyConstraint(
            ["learner_id", "material_id", "source_revision_id"],
            ["doc.materials.learner_id", "doc.materials.id", "doc.materials.source_revision_id"],
        ),
        ForeignKeyConstraint(
            ["material_id", "extraction_revision_id", "position"],
            ["doc.pages.material_id", "doc.pages.extraction_revision_id", "doc.pages.position"],
        ),
        CheckConstraint(
            "jsonb_typeof(payload)='object' AND payload ? 'schema_version' AND payload->>'topic_id'=topic_id::text"
        ),
        {"schema": "doc"},
    )
    learner_id: Mapped[UUID]
    material_id: Mapped[UUID] = mapped_column(primary_key=True)
    source_revision_id: Mapped[UUID]
    extraction_revision_id: Mapped[UUID] = mapped_column(primary_key=True)
    topic_id: Mapped[UUID] = mapped_column(primary_key=True)
    position: Mapped[int]
    payload: Mapped[dict] = mapped_column(JSONB)


class Outcome(Base):
    """Boundary for valid aggregate results supplied by assessment. No raw attempts."""

    __tablename__ = "outcomes"
    __table_args__ = (
        ForeignKeyConstraint(
            ["learner_id", "material_id", "source_revision_id"],
            ["doc.materials.learner_id", "doc.materials.id", "doc.materials.source_revision_id"],
        ),
        CheckConstraint("(material_id IS NULL)=(source_revision_id IS NULL)"),
        CheckConstraint("kind IN ('diagnostic','practice','reassessment','post_lesson')"),
        CheckConstraint("least(scorable,skipped,uncertain,invalidated)>=0"),
        CheckConstraint(
            "(scorable=0 AND score IS NULL) OR (scorable>0 AND score IS NOT NULL AND score BETWEEN 0 AND 100)"
        ),
        Index("ix_outcomes_owner", "learner_id", "material_id", "attempted_on", "id"),
        {"schema": "doc"},
    )
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    learner_id: Mapped[UUID] = mapped_column(ForeignKey("identity.learners.id", ondelete="CASCADE"))
    material_id: Mapped[UUID | None]
    source_revision_id: Mapped[UUID | None]
    attempted_on: Mapped[date]
    kind: Mapped[str]
    score: Mapped[int | None]
    scorable: Mapped[int]
    skipped: Mapped[int]
    uncertain: Mapped[int]
    invalidated: Mapped[int]
