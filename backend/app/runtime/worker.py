"""Durable maintenance and compiler claims with fenced result publication."""

import logging
import signal
from datetime import timedelta
from pathlib import Path
from threading import Event
from uuid import UUID, uuid4

from sqlalchemy import and_, or_, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.exc import SQLAlchemyError

from app.config import WorkerSettings
from app.db import database
from app.identity.models import LoginTransaction
from app.identity.service import db_now
from app.materials import pipeline
from app.runtime.models import Claim, Job, JobEvent, Operation

SYSTEM = UUID("f9e53463-0203-4015-9f66-73bddd9f1584")
STAGE = "expire_login"


def schedule(db):
    now = db_now(db)
    slot = now.replace(second=0, microsecond=0).isoformat()
    operation = db.scalar(
        insert(Operation)
        .values(
            scope_kind="system",
            scope_key=SYSTEM,
            action_kind=STAGE,
            client_key=slot,
            input_binding=slot,
            owner_domain="identity",
            created_at=now,
        )
        .on_conflict_do_nothing()
        .returning(Operation.id)
    )
    if operation:
        db.add(
            Job(
                operation_id=operation,
                origin_key=slot,
                stage_kind=STAGE,
                intended_revision="1",
                due_at=now,
                created_at=now,
            )
        )


def event(db, job, claim, reason, now):
    db.add(
        JobEvent(
            scope_kind=job.scope_kind,
            scope_learner_id=job.scope_learner_id,
            policy_revision="compiler-v1" if job.scope_kind == "learner" else "module-a-maintenance-v1",
            job_id=job.id,
            claim_id=claim.id,
            event_key=f"{claim.generation}:{reason}",
            disposition=job.state,
            recorded_at=now,
            reason_code=reason,
            next_due_at=job.due_at if job.state == "retry_waiting" else None,
        )
    )


def acquire(db, config, worker):
    now = db_now(db)
    expired = select(Claim.job_id).where(Claim.released_at.is_(None), Claim.expires_at <= now)
    job = db.scalar(
        select(Job)
        .where(
            or_(
                and_(Job.queue_class == "maintenance", Job.stage_kind == STAGE, Job.scope_kind == "system"),
                and_(
                    Job.queue_class == "materials",
                    Job.stage_kind.in_(["compile", "purge"]),
                    Job.scope_kind == "learner",
                ),
            ),
            or_(
                Job.intended_revision == "1",
                and_(Job.queue_class == "materials", Job.intended_revision.in_(["2", "3", "4"])),
            ),
            or_(
                and_(Job.state.in_(["queued", "retry_waiting"]), Job.due_at <= now),
                and_(Job.state == "leased", Job.id.in_(expired)),
            ),
        )
        .order_by(Job.due_at)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    if not job:
        return
    operation = db.get(Operation, job.operation_id, with_for_update=True)
    if (
        operation.scope_kind != job.scope_kind
        or operation.scope_learner_id != job.scope_learner_id
        or operation.state not in ("accepted", "processing")
    ):
        job.state = "cancelled"
        return
    if job.state == "leased":
        old = db.scalar(select(Claim).where(Claim.job_id == job.id, Claim.released_at.is_(None)))
        old.released_at = now
        job.state = "retry_waiting"
        if job.current_generation >= config.job_max_attempts:
            operation.state = job.state = "needs_attention"
            operation.failure_code = "lease_expired"
        event(db, job, old, "lease_expired", now)
        db.flush()
        if job.state == "needs_attention":
            if job.scope_kind == "learner":
                pipeline.exhausted(db, job)
            return
    if job.scope_kind == "learner" and not pipeline.start(db, job):
        operation.state = job.state = "revoked"
        return
    job.current_generation += 1
    job.state = "leased"
    operation.state = "processing"
    claim = Claim(
        scope_kind=job.scope_kind,
        scope_learner_id=job.scope_learner_id,
        id=uuid4(),
        job_id=job.id,
        generation=job.current_generation,
        claimant_ref=worker,
        acquired_at=now,
        last_renewed_at=now,
        expires_at=now + timedelta(seconds=config.job_lease_seconds),
    )
    db.add(claim)
    db.flush()
    event(db, job, claim, "acquired", now)
    return job.id, claim.id, worker


def expire_login(db, now):
    batch = (
        select(LoginTransaction.id)
        .where(LoginTransaction.status.in_(["pending", "claimed"]), LoginTransaction.expires_at <= now)
        .limit(500)
        .with_for_update(skip_locked=True)
    )
    db.execute(
        update(LoginTransaction)
        .where(LoginTransaction.id.in_(batch))
        .values(status="expired", protected_pkce="")
        .execution_options(synchronize_session=False)
    )


class LeaseLost(Exception):
    pass


def checked(db, ticket):
    job_id, claim_id, worker = ticket
    job = db.get(Job, job_id, with_for_update=True)
    claim = db.get(Claim, claim_id)
    operation = db.get(Operation, job.operation_id, with_for_update=True)
    if (
        job.state != "leased"
        or claim.job_id != job.id
        or claim.generation != job.current_generation
        or claim.claimant_ref != worker
        or claim.released_at
        or claim.expires_at <= db_now(db)
        or operation.state != "processing"
        or operation.scope_kind != job.scope_kind
        or operation.scope_learner_id != job.scope_learner_id
    ):
        raise LeaseLost()
    return job, claim, operation


def execute(db, config, ticket, result=None):
    job, claim, operation = checked(db, ticket)
    try:
        with db.begin_nested():
            if job.stage_kind == STAGE and job.scope_kind == "system":
                expire_login(db, db_now(db))
                state = "succeeded"
            else:
                state = pipeline.publish(db, job, result)
    except Exception as exc:
        logging.warning(
            '{"event":"job_attempt_failed","stage":"%s","generation":%d,"error":"%s"}',
            job.stage_kind,
            claim.generation,
            type(exc).__name__,
        )
        reason = "maintenance_error" if job.scope_kind == "system" else "processing_interrupted"
        if claim.generation >= config.job_max_attempts:
            job.state = operation.state = "needs_attention"
            operation.failure_code = reason
            if job.scope_kind == "learner":
                pipeline.exhausted(db, job)
        else:
            job.state = "retry_waiting"
            job.due_at = db_now(db) + timedelta(seconds=min(300, 2 ** min(claim.generation, 9)))
    else:
        job.state = operation.state = state
        reason = "completed" if state == "succeeded" else state
        if state == "failed":
            operation.failure_code = result["failure"]
    now = db_now(db)
    if now >= claim.expires_at:
        raise LeaseLost()
    claim.released_at = now
    event(db, job, claim, reason, now)


def run_ticket(sessions, config, ticket):
    with sessions.begin() as db:
        job, _, _ = checked(db, ticket)
        task = pipeline.prepare(db, job) if job.scope_kind == "learner" else None
    # Never hold database locks during object I/O or parsing.
    try:
        result = pipeline.run(config, task) if task else None
    except Exception as exc:
        logging.warning('{"event":"compiler_interrupted","error":"%s"}', type(exc).__name__)
        result = {"retry": True}
    with sessions.begin() as db:
        execute(db, config, ticket, result)


def main():
    config = WorkerSettings()
    engine, sessions = database(config)
    worker = str(uuid4())
    stopping = Event()
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, lambda *_: stopping.set())
    try:
        while not stopping.is_set():
            try:
                with sessions.begin() as db:
                    schedule(db)
                with sessions.begin() as db:
                    ticket = acquire(db, config, worker)
                if ticket:
                    run_ticket(sessions, config, ticket)
                pipeline.reconcile(sessions, config)
                Path("/tmp/teacher-worker-ready").touch()
            except (SQLAlchemyError, LeaseLost) as exc:
                logging.warning(
                    '{"event":"maintenance_interrupted","error":"%s","sqlstate":"%s"}',
                    type(exc).__name__,
                    getattr(getattr(exc, "orig", None), "sqlstate", ""),
                )
            stopping.wait(config.job_poll_seconds)
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
