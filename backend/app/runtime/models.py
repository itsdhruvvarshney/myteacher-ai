from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    String,
    Text,
    UniqueConstraint,
    Uuid,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class Operation(Base):
    __tablename__ = "operations"
    __table_args__ = (
        UniqueConstraint("scope_learner_id", "id"),
        UniqueConstraint("scope_key", "action_kind", "client_key"),
        CheckConstraint("scope_kind IN ('learner','system')"),
        CheckConstraint("(scope_kind = 'learner') = (scope_learner_id IS NOT NULL)"),
        CheckConstraint(
            "state IN ('accepted','processing','succeeded','failed','cancelled','superseded','revoked','needs_attention')"
        ),
        {"schema": "runtime"},
    )
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    scope_kind: Mapped[str] = mapped_column(String)
    scope_learner_id: Mapped[UUID | None] = mapped_column(Uuid)
    scope_key: Mapped[UUID] = mapped_column(Uuid)
    action_kind: Mapped[str] = mapped_column(String)
    client_key: Mapped[str] = mapped_column(String)
    input_binding: Mapped[str] = mapped_column(String)
    owner_domain: Mapped[str] = mapped_column(String)
    state: Mapped[str] = mapped_column(String, default="accepted")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    result_reference: Mapped[str | None] = mapped_column(Text)
    failure_code: Mapped[str | None] = mapped_column(String)


class Job(Base):
    __tablename__ = "jobs"
    __table_args__ = (
        UniqueConstraint("scope_learner_id", "id"),
        UniqueConstraint("origin_key", "stage_kind", "intended_revision"),
        ForeignKeyConstraint(
            ["scope_learner_id", "operation_id"],
            ["runtime.operations.scope_learner_id", "runtime.operations.id"],
        ),
        CheckConstraint(
            "(scope_kind = 'system' AND scope_learner_id IS NULL) OR (scope_kind = 'learner' AND scope_learner_id IS NOT NULL)"
        ),
        CheckConstraint("current_generation >= 0"),
        CheckConstraint(
            "state IN ('queued','leased','running','retry_waiting','reconciliation','needs_attention','succeeded','failed','cancelled','superseded','revoked')"
        ),
        Index("idx_jobs_due", "queue_class", "state", "due_at", "priority_bucket", "created_at"),
        {"schema": "runtime"},
    )
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    scope_kind: Mapped[str] = mapped_column(String, default="system")
    scope_learner_id: Mapped[UUID | None] = mapped_column(Uuid)
    operation_id: Mapped[UUID] = mapped_column(ForeignKey("runtime.operations.id"), index=True)
    origin_key: Mapped[str] = mapped_column(Text)
    stage_kind: Mapped[str] = mapped_column(String)
    intended_revision: Mapped[str] = mapped_column(Text)
    queue_class: Mapped[str] = mapped_column(String, default="maintenance")
    state: Mapped[str] = mapped_column(String, default="queued")
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    priority_bucket: Mapped[int] = mapped_column(BigInteger, default=0)
    current_generation: Mapped[int] = mapped_column(BigInteger, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Claim(Base):
    __tablename__ = "job_claims"
    __table_args__ = (
        UniqueConstraint("scope_learner_id", "id"),
        UniqueConstraint("job_id", "generation"),
        Index("uq_claim_open", "job_id", unique=True, postgresql_where=text("released_at IS NULL")),
        ForeignKeyConstraint(
            ["scope_learner_id", "job_id"], ["runtime.jobs.scope_learner_id", "runtime.jobs.id"]
        ),
        CheckConstraint(
            "(scope_kind = 'system' AND scope_learner_id IS NULL) OR (scope_kind = 'learner' AND scope_learner_id IS NOT NULL)"
        ),
        CheckConstraint("generation > 0"),
        CheckConstraint("expires_at > acquired_at"),
        CheckConstraint("last_renewed_at >= acquired_at"),
        {"schema": "runtime"},
    )
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    scope_kind: Mapped[str] = mapped_column(String, default="system")
    scope_learner_id: Mapped[UUID | None] = mapped_column(Uuid)
    job_id: Mapped[UUID] = mapped_column(ForeignKey("runtime.jobs.id"), index=True)
    generation: Mapped[int] = mapped_column(BigInteger)
    claimant_ref: Mapped[str] = mapped_column(String)
    acquired_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    last_renewed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    released_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class JobEvent(Base):
    __tablename__ = "job_events"
    __table_args__ = (
        UniqueConstraint("scope_learner_id", "id"),
        UniqueConstraint("job_id", "event_key"),
        ForeignKeyConstraint(
            ["scope_learner_id", "job_id"], ["runtime.jobs.scope_learner_id", "runtime.jobs.id"]
        ),
        ForeignKeyConstraint(
            ["scope_learner_id", "claim_id"], ["runtime.job_claims.scope_learner_id", "runtime.job_claims.id"]
        ),
        CheckConstraint(
            "(scope_kind = 'system' AND scope_learner_id IS NULL) OR (scope_kind = 'learner' AND scope_learner_id IS NOT NULL)"
        ),
        {"schema": "runtime"},
    )
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    scope_kind: Mapped[str] = mapped_column(String, default="system")
    scope_learner_id: Mapped[UUID | None] = mapped_column(Uuid)
    job_id: Mapped[UUID] = mapped_column(ForeignKey("runtime.jobs.id"), index=True)
    claim_id: Mapped[UUID | None] = mapped_column(ForeignKey("runtime.job_claims.id"))
    event_key: Mapped[str] = mapped_column(String)
    disposition: Mapped[str] = mapped_column(String)
    policy_revision: Mapped[str] = mapped_column(String, default="module-a-maintenance-v1")
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    next_due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    reason_code: Mapped[str] = mapped_column(String)
