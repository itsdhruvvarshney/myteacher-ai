import hashlib
import hmac
import json
from dataclasses import dataclass
from datetime import timedelta
from uuid import UUID, uuid4

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.config import Settings
from app.errors import Problem, unauthorized
from app.identity.models import Binding, Fence, Learner, LoginTransaction, Preferences, SessionRecord
from app.identity.oidc import csrf_token, digest, random_token
from app.runtime.models import Operation


def db_now(db: Session):
    return db.scalar(select(func.clock_timestamp()))


@dataclass
class Actor:
    learner: Learner
    session: SessionRecord
    cookie: str


def set_owner(db: Session, learner_id: UUID):
    db.execute(text("SELECT set_config('teacher.learner', :owner, true)"), {"owner": str(learner_id)})


def active_learner(db: Session, learner_id: UUID):
    set_owner(db, learner_id)
    fence = db.scalar(
        select(Fence)
        .where(Fence.scope_learner_id == learner_id, Fence.scope_type == "learner")
        .with_for_update()
    )
    learner = db.get(Learner, learner_id, with_for_update=True)
    if (
        not fence
        or fence.denied
        or fence.coverage_state != "verified"
        or not learner
        or (
            learner.access_state != "active"
            or not learner.adult_declared
            or fence.scope_key != learner.fence_key
        )
    ):
        raise unauthorized()
    return learner


def authenticate(db: Session, settings: Settings, cookie: str | None):
    if not cookie or len(cookie) > 128:
        raise unauthorized()
    token_digest = digest(settings, cookie)
    initial = db.scalar(select(SessionRecord).where(SessionRecord.token_digest == token_digest))
    if initial is None:
        raise unauthorized()
    learner = active_learner(db, initial.learner_id)
    # Refresh after acquiring the owning authority lock to observe intervening revocation.
    record = db.scalar(
        select(SessionRecord)
        .where(SessionRecord.id == initial.id)
        .execution_options(populate_existing=True)
        .with_for_update()
    )
    now = db_now(db)
    if not record or record.revoked_at or record.expires_at <= now or record.idle_expires_at <= now:
        raise unauthorized()
    binding = db.get(Binding, record.binding_id)
    if not binding or binding.binding_state != "verified" or binding.learner_id != learner.id:
        raise unauthorized()
    record.last_seen_at = now
    record.idle_expires_at = min(record.expires_at, now + timedelta(minutes=settings.idle_minutes))
    return Actor(learner, record, cookie)


def ensure_csrf(actor: Actor, settings: Settings, proof: str | None):
    if (
        not proof
        or len(proof) > 128
        or not hmac.compare_digest(actor.session.csrf_digest, digest(settings, proof))
    ):
        raise Problem(403, "csrf_invalid", "Your security proof is invalid. Sign in again.", "sign_in")


def establish_session(
    db: Session,
    settings: Settings,
    transaction_id: UUID,
    issuer: str,
    subject: str,
    adult_eligible: bool,
    purpose: str,
    old_cookie: str | None,
):
    # An issuer/subject-scoped transaction lock serializes concurrent first enrollment.
    lock_id = int.from_bytes(hashlib.sha256(f"{issuer}\0{subject}".encode()).digest()[:8], "big", signed=True)
    db.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": lock_id})
    now = db_now(db)
    transaction = db.get(LoginTransaction, transaction_id, with_for_update=True)
    if not transaction or transaction.status != "claimed" or transaction.expires_at <= now:
        raise unauthorized()
    binding = db.scalar(select(Binding).where(Binding.issuer == issuer, Binding.subject == subject))
    if binding is None:
        if not adult_eligible or purpose == "recovery":
            raise unauthorized()
        learner_id, fence_key = uuid4(), uuid4()
        set_owner(db, learner_id)
        db.add(Fence(scope_learner_id=learner_id, scope_key=fence_key, target_ref=learner_id))
        db.flush()
        learner = Learner(
            id=learner_id, fence_key=fence_key, adult_declared=True, created_at=now, updated_at=now
        )
        db.add(learner)
        db.flush()
        binding = Binding(learner_id=learner_id, issuer=issuer, subject=subject, verified_at=now)
        db.add(binding)
        db.add(Preferences(learner_id=learner_id, effective_at=now))
        db.flush()
    else:
        if binding.binding_state != "verified":
            raise unauthorized()
        learner = active_learner(db, binding.learner_id)
    transaction.scope_kind = "learner"
    transaction.scope_learner_id = learner.id
    transaction.binding_id = binding.id
    transaction.status = "consumed"
    transaction.consumed_at = now
    transaction.protected_pkce = ""
    db.flush()
    predecessor = None
    if old_cookie and len(old_cookie) <= 128:
        previous = db.scalar(
            select(SessionRecord).where(SessionRecord.token_digest == digest(settings, old_cookie))
        )
        if previous:
            # No foreign account mutation through a stale session during account switching.
            if previous.learner_id == learner.id:
                previous.revoked_at = now
                predecessor = previous.id
    token = random_token()
    proof = csrf_token(settings, token)
    db.add(
        SessionRecord(
            learner_id=learner.id,
            binding_id=binding.id,
            login_transaction_id=transaction.id,
            token_digest=digest(settings, token),
            csrf_digest=digest(settings, proof),
            created_at=now,
            last_seen_at=now,
            expires_at=now + timedelta(minutes=settings.session_minutes),
            idle_expires_at=now + timedelta(minutes=settings.idle_minutes),
            predecessor_id=predecessor,
        )
    )
    return token


def instant(dt):
    return dt.isoformat(timespec="milliseconds").replace("+00:00", "Z")


def get_profile(learner):
    return {
        "education_level": learner.education_level,
        "field_of_study": learner.field_of_study,
        "updated_at": instant(learner.updated_at),
    }


def profile_etag(learner):
    return f'"profile-{learner.id}-{learner.profile_revision}"'


def current_preferences(db, learner):
    return db.scalar(
        select(Preferences).where(Preferences.learner_id == learner.id, Preferences.superseded_at.is_(None))
    )


def preferences_etag(pref):
    return f'"preferences-{pref.id}-{pref.revision}"'


PREF_FIELDS = (
    "language",
    "interface_language",
    "depth",
    "pacing",
    "example_choice",
    "narration",
    "text_size",
    "reduced_motion",
)


def pref_view(pref):
    fields = {name: getattr(pref, name) for name in PREF_FIELDS}
    fields["language"] = fields["language"].lower() if fields["language"] else None
    return {**fields, "revision": pref.revision}


def accept_edit(db, settings, learner, action, key, etag, expected, values):
    # Check an accepted same-key intent before stale preconditions.
    if not key or len(key) != 38 or not key.startswith('"') or not key.endswith('"'):
        raise Problem(
            400, "idempotency_key_required", "A quoted UUID command key is required.", "correct_input"
        )
    try:
        parsed = UUID(key[1:-1])
        if str(parsed) != key[1:-1] or parsed.int == 0:
            raise ValueError()
    except ValueError:
        raise Problem(400, "invalid_request", "Invalid command key.", "correct_input")
    fingerprint = digest(
        settings, json.dumps({"values": values, "etag": etag}, sort_keys=True, separators=(",", ":"))
    )
    operation = db.scalar(
        select(Operation).where(
            Operation.scope_key == learner.fence_key,
            Operation.action_kind == action,
            Operation.client_key == str(parsed),
        )
    )
    if operation:
        if not hmac.compare_digest(operation.input_binding, fingerprint):
            raise Problem(409, "idempotency_conflict", "This command key has a different intent.", "refresh")
        if operation.state != "succeeded":
            raise Problem(409, "state_conflict", "The earlier command needs review.", "refresh")
        return None
    if etag is None:
        raise Problem(428, "precondition_required", "Refresh before editing.", "refresh")
    if etag != expected:
        raise Problem(
            412, "precondition_failed", "The settings have changed. Refresh and try again.", "refresh"
        )
    operation = Operation(
        scope_kind="learner",
        scope_learner_id=learner.id,
        scope_key=learner.fence_key,
        action_kind=action,
        client_key=str(parsed),
        input_binding=fingerprint,
        owner_domain="identity",
        state="succeeded",
        created_at=db_now(db),
    )
    db.add(operation)
    return operation


def update_profile(db, settings, learner, values, key, etag):
    operation = accept_edit(db, settings, learner, "profile_patch", key, etag, profile_etag(learner), values)
    if operation is not None:
        for name, value in values.items():
            setattr(learner, name, value)
        learner.profile_revision += 1
        learner.updated_at = db_now(db)
        operation.result_reference = profile_etag(learner)
    return get_profile(learner), profile_etag(learner)


def update_preferences(db, settings, learner, values, key, etag):
    previous = current_preferences(db, learner)
    operation = accept_edit(
        db, settings, learner, "preferences_patch", key, etag, preferences_etag(previous), values
    )
    if operation is None:
        return pref_view(previous), preferences_etag(previous)
    now = db_now(db)
    merged = {name: getattr(previous, name) for name in PREF_FIELDS}
    merged.update(values)
    if merged["language"]:
        merged["language"] = merged["language"].capitalize()
    previous.superseded_at = now
    current = Preferences(
        id=uuid4(), learner_id=learner.id, revision=previous.revision + 1, effective_at=now, **merged
    )
    operation.result_reference = preferences_etag(current)
    db.flush()
    db.add(current)
    return pref_view(current), preferences_etag(current)
