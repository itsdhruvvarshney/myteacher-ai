from datetime import timedelta
from uuid import uuid4

import pytest
from sqlalchemy import select

from app.identity.service import db_now
from app.runtime import worker
from app.runtime.models import Claim, Job, JobEvent, Operation


def test_recovery_and_retry(app, monkeypatch):
    sessions = app.state.sessions
    config = app.state.settings
    with sessions.begin() as db:
        worker.schedule(db)
        first = worker.acquire(db, config, "a")
    with sessions.begin() as db:
        assert worker.acquire(db, config, "b") is None
        claim = db.get(Claim, first[1])
        claim.acquired_at -= timedelta(minutes=2)
        claim.expires_at = db_now(db) - timedelta(seconds=1)
    with sessions.begin() as db:
        second = worker.acquire(db, config, "b")
    with pytest.raises(worker.LeaseLost), sessions.begin() as db:
        worker.execute(db, config, first)

    def fail(*args):
        raise RuntimeError()

    with monkeypatch.context() as patch, sessions.begin() as db:
        patch.setattr(worker, "expire_login", fail)
        worker.execute(db, config, second)
    with sessions.begin() as db:
        job = db.get(Job, first[0])
        assert job.state == "retry_waiting"
        job.due_at = db_now(db)
    with sessions.begin() as db:
        third = worker.acquire(db, config, "c")
    with sessions.begin() as db:
        worker.execute(db, config, third)
    with sessions.begin() as db:
        assert db.get(Job, first[0]).state == "succeeded"


def test_atomic_claim_and_terminal_failure(app, monkeypatch):
    sessions = app.state.sessions
    config = app.state.settings.model_copy(update={"job_max_attempts": 1})
    # Distinct schedule slot even when another test ran in this same minute.
    slot = uuid4().hex
    with sessions.begin() as db:
        now = db_now(db)
        operation = Operation(
            scope_kind="system",
            scope_key=worker.SYSTEM,
            action_kind=worker.STAGE,
            client_key=slot,
            input_binding=slot,
            owner_domain="identity",
            created_at=now,
        )
        db.add(operation)
        db.flush()
        job = Job(
            operation_id=operation.id,
            origin_key=slot,
            stage_kind=worker.STAGE,
            intended_revision="1",
            due_at=now,
            created_at=now,
        )
        db.add(job)
    with sessions.begin() as first:
        ticket = worker.acquire(first, config, "first")
        assert ticket[0] == job.id
        with sessions.begin() as second:
            assert worker.acquire(second, config, "second") is None

    def fail(*args):
        raise RuntimeError("private details")

    monkeypatch.setattr(worker, "expire_login", fail)
    with sessions.begin() as db:
        worker.execute(db, config, ticket)
    with sessions.begin() as db:
        assert db.get(Job, job.id).state == "needs_attention"
        assert db.get(Operation, operation.id).failure_code == "maintenance_error"
        assert (
            db.scalar(
                select(JobEvent).where(JobEvent.job_id == job.id, JobEvent.disposition == "needs_attention")
            ).reason_code
            == "maintenance_error"
        )
        assert worker.acquire(db, config, "third") is None
    with pytest.raises(worker.LeaseLost), sessions.begin() as db:
        worker.execute(db, config, ticket)


def test_schedule_deduplication(app, monkeypatch):
    with app.state.sessions.begin() as db:
        slot = worker.db_now(db) + timedelta(days=1)
        monkeypatch.setattr(worker, "db_now", lambda db: slot)
        worker.schedule(db)
        worker.schedule(db)
        key = slot.replace(second=0, microsecond=0).isoformat()
        assert len(db.scalars(select(Job).where(Job.origin_key == key)).all()) == 1


def test_expire_login_under_worker_role(app, client):
    from urllib.parse import parse_qs, urlsplit

    from sqlalchemy import text

    from app.identity.models import LoginTransaction
    from app.identity.oidc import digest

    response = client.post("/api/v1/auth/transactions", json={"purpose": "sign_in_or_register"})
    state = parse_qs(urlsplit(response.json()["data"]["authorization_url"]).query)["state"][0]
    selector = select(LoginTransaction).where(
        LoginTransaction.state_digest == digest(app.state.settings, state)
    )
    with app.state.sessions.begin() as db:
        login = db.scalar(selector)
        login.expires_at = db_now(db) - timedelta(minutes=1)
    with app.state.sessions.begin() as db:
        db.execute(text("SET LOCAL ROLE teacher_worker"))
        assert not db.scalar(text("SELECT has_table_privilege(current_user,'identity.learners','SELECT')"))
        worker.expire_login(db, db_now(db))
        worker.expire_login(db, db_now(db))
    with app.state.sessions.begin() as db:
        login = db.scalar(selector)
        assert login.status == "expired" and not login.protected_pkce
