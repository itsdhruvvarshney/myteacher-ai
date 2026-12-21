from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import (
    BigInteger,
    Boolean,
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


class Fence(Base):
    __tablename__ = "access_fences"
    __table_args__ = (
        UniqueConstraint("scope_learner_id", "scope_key"),
        UniqueConstraint("scope_learner_id", "id"),
        UniqueConstraint("scope_type", "target_ref"),
        CheckConstraint("epoch >= 0"),
        CheckConstraint("scope_kind = 'learner' AND scope_learner_id IS NOT NULL"),
        CheckConstraint("scope_type = 'learner'"),
        CheckConstraint("coverage_state IN ('verified','uncertain')"),
        CheckConstraint("NOT denied OR coverage_state = 'uncertain'"),
        {"schema": "identity"},
    )
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    scope_kind: Mapped[str] = mapped_column(String, default="learner")
    scope_learner_id: Mapped[UUID] = mapped_column(Uuid)
    scope_key: Mapped[UUID] = mapped_column(Uuid, unique=True)
    scope_type: Mapped[str] = mapped_column(String, default="learner")
    target_ref: Mapped[UUID] = mapped_column(Uuid)
    parent_scope_key: Mapped[UUID | None] = mapped_column(Uuid)
    epoch: Mapped[int] = mapped_column(BigInteger, default=0)
    denied: Mapped[bool] = mapped_column(Boolean, default=False)
    coverage_state: Mapped[str] = mapped_column(String, default="verified")


class Learner(Base):
    __tablename__ = "learners"
    __table_args__ = (
        ForeignKeyConstraint(
            ["id", "fence_key"],
            ["identity.access_fences.scope_learner_id", "identity.access_fences.scope_key"],
        ),
        CheckConstraint("access_state IN ('pending','active','revoked','ineligible')"),
        CheckConstraint("access_state <> 'active' OR adult_declared"),
        CheckConstraint("profile_revision > 0"),
        {"schema": "identity"},
    )
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    fence_key: Mapped[UUID] = mapped_column(Uuid)
    access_state: Mapped[str] = mapped_column(String, default="active")
    adult_declared: Mapped[bool] = mapped_column(Boolean)
    profile_revision: Mapped[int] = mapped_column(BigInteger, default=1)
    education_level: Mapped[str | None] = mapped_column(Text)
    field_of_study: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Binding(Base):
    __tablename__ = "bindings"
    __table_args__ = (
        UniqueConstraint("learner_id", "id"),
        UniqueConstraint("issuer", "subject"),
        CheckConstraint("binding_state IN ('verified','retired','revoked')"),
        CheckConstraint("binding_state = 'verified' OR retired_at IS NOT NULL"),
        {"schema": "identity"},
    )
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    learner_id: Mapped[UUID] = mapped_column(ForeignKey("identity.learners.id"), index=True)
    issuer: Mapped[str] = mapped_column(Text)
    subject: Mapped[str] = mapped_column(Text)
    binding_state: Mapped[str] = mapped_column(String, default="verified")
    verified_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    retired_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    link_evidence_ref: Mapped[str | None] = mapped_column(Text)


class LoginTransaction(Base):
    __tablename__ = "login_transactions"
    __table_args__ = (
        UniqueConstraint("scope_learner_id", "id"),
        ForeignKeyConstraint(
            ["scope_learner_id", "binding_id"], ["identity.bindings.learner_id", "identity.bindings.id"]
        ),
        CheckConstraint("scope_kind IN ('preauth','learner')"),
        CheckConstraint("(scope_kind = 'learner') = (scope_learner_id IS NOT NULL)"),
        CheckConstraint("status IN ('pending','claimed','consumed','failed','expired')"),
        CheckConstraint("status <> 'consumed' OR consumed_at IS NOT NULL"),
        CheckConstraint("binding_id IS NULL OR scope_learner_id IS NOT NULL"),
        {"schema": "identity"},
    )
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    scope_kind: Mapped[str] = mapped_column(String, default="preauth")
    scope_learner_id: Mapped[UUID | None] = mapped_column(Uuid)
    issuer: Mapped[str] = mapped_column(Text)
    redirect_uri: Mapped[str] = mapped_column(Text)
    state_digest: Mapped[str] = mapped_column(String, unique=True)
    nonce_digest: Mapped[str] = mapped_column(String)
    protected_pkce: Mapped[str] = mapped_column(Text)
    browser_binding_digest: Mapped[str] = mapped_column(String)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    consumed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    binding_id: Mapped[UUID | None] = mapped_column(Uuid)
    status: Mapped[str] = mapped_column(String, default="pending")


class SessionRecord(Base):
    __tablename__ = "sessions"
    __table_args__ = (
        UniqueConstraint("learner_id", "id"),
        ForeignKeyConstraint(
            ["learner_id", "binding_id"], ["identity.bindings.learner_id", "identity.bindings.id"]
        ),
        ForeignKeyConstraint(
            ["learner_id", "login_transaction_id"],
            ["identity.login_transactions.scope_learner_id", "identity.login_transactions.id"],
        ),
        ForeignKeyConstraint(
            ["learner_id", "predecessor_id"], ["identity.sessions.learner_id", "identity.sessions.id"]
        ),
        Index(
            "uq_sessions_login",
            "login_transaction_id",
            unique=True,
            postgresql_where=text("login_transaction_id IS NOT NULL"),
        ),
        CheckConstraint("expires_at > created_at"),
        CheckConstraint("idle_expires_at <= expires_at"),
        CheckConstraint("predecessor_id IS NULL OR predecessor_id <> id"),
        {"schema": "identity"},
    )
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    learner_id: Mapped[UUID] = mapped_column(ForeignKey("identity.learners.id"), index=True)
    binding_id: Mapped[UUID] = mapped_column(Uuid)
    login_transaction_id: Mapped[UUID | None] = mapped_column(Uuid)
    token_digest: Mapped[str] = mapped_column(String, unique=True)
    csrf_digest: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    idle_expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    predecessor_id: Mapped[UUID | None] = mapped_column(Uuid)


class Preferences(Base):
    __tablename__ = "preferences"
    __table_args__ = (
        UniqueConstraint("learner_id", "id"),
        UniqueConstraint("learner_id", "revision"),
        Index(
            "uq_preferences_current",
            "learner_id",
            unique=True,
            postgresql_where=text("superseded_at IS NULL"),
        ),
        CheckConstraint("revision > 0"),
        CheckConstraint("interface_language IN ('english','hindi')"),
        CheckConstraint("language IS NULL OR language IN ('English','Hindi','Hinglish')"),
        CheckConstraint("superseded_at IS NULL OR superseded_at >= effective_at"),
        {"schema": "identity"},
    )
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    learner_id: Mapped[UUID] = mapped_column(ForeignKey("identity.learners.id"), index=True)
    revision: Mapped[int] = mapped_column(BigInteger, default=1)
    effective_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    superseded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    language: Mapped[str | None] = mapped_column(String)
    depth: Mapped[str | None] = mapped_column(String)
    pacing: Mapped[str | None] = mapped_column(String)
    example_choice: Mapped[str | None] = mapped_column(String)
    narration: Mapped[bool | None] = mapped_column(Boolean)
    text_size: Mapped[str | None] = mapped_column(String)
    reduced_motion: Mapped[bool | None] = mapped_column(Boolean)

    interface_language: Mapped[str | None] = mapped_column(String)
