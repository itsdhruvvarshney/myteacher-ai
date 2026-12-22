"""Provision the two restricted login roles on the local Compose cluster only."""

import os
import re

from sqlalchemy import text

from app.config import Settings
from app.db import database


def provision():
    config = Settings()
    engine, _ = database(config)
    if config.environment != "development" or engine.url.host != "db" or engine.url.database != "teacher":
        raise RuntimeError("Local Compose database required")
    with engine.begin() as conn:
        for role, key in (("teacher_api", "API_DB_PASSWORD"), ("teacher_worker", "WORKER_DB_PASSWORD")):
            password = os.environ[key]
            if not re.fullmatch("[0-9a-f]{64}", password):
                raise ValueError(f"Generate a random hex value for {key}")
            if not conn.scalar(text("SELECT 1 FROM pg_roles WHERE rolname=:name"), {"name": role}):
                conn.exec_driver_sql(f"CREATE ROLE {role} LOGIN")
            # Use the driver's identifier/literal quoting outside SQLAlchemy's statement logs.
            from psycopg import sql

            with conn.connection.driver_connection.cursor() as cur:
                cur.execute(
                    sql.SQL("ALTER ROLE {} PASSWORD {}").format(sql.Identifier(role), sql.Literal(password))
                )
        grant_access(conn)
    engine.dispose()


def grant_access(conn):
    conn.exec_driver_sql("GRANT USAGE ON SCHEMA doc TO teacher_api, teacher_worker")
    conn.exec_driver_sql("REVOKE INSERT, UPDATE ON doc.materials FROM teacher_worker")
    conn.exec_driver_sql("REVOKE SELECT, DELETE ON doc.pages FROM teacher_worker")
    conn.exec_driver_sql("GRANT SELECT, INSERT, UPDATE ON doc.materials TO teacher_api")
    conn.exec_driver_sql(
        "GRANT SELECT, UPDATE (status, failure, purged_at, extraction_revision_id, page_count, details) ON doc.materials TO teacher_worker"
    )
    conn.exec_driver_sql("GRANT SELECT, DELETE ON doc.pages, doc.topics TO teacher_api")
    conn.exec_driver_sql("GRANT INSERT ON doc.pages, doc.topics TO teacher_worker")
    conn.exec_driver_sql(
        "GRANT SELECT, DELETE, UPDATE(material_id,source_revision_id) ON doc.outcomes TO teacher_api"
    )
    conn.exec_driver_sql("GRANT INSERT ON runtime.jobs TO teacher_api")
    conn.exec_driver_sql("GRANT EXECUTE ON FUNCTION doc.allowed(uuid) TO teacher_worker")
    # Explicit allowlist so future module tables remain private by default.
    conn.exec_driver_sql("GRANT USAGE ON SCHEMA identity, runtime TO teacher_api, teacher_worker")
    conn.exec_driver_sql("GRANT SELECT ON public.alembic_version TO teacher_api, teacher_worker")
    conn.exec_driver_sql(
        "GRANT SELECT, INSERT, UPDATE ON identity.sessions, identity.login_transactions, identity.preferences, identity.learners TO teacher_api"
    )
    conn.exec_driver_sql(
        "GRANT SELECT, INSERT ON identity.bindings, identity.access_fences, runtime.operations TO teacher_api"
    )
    conn.exec_driver_sql("GRANT UPDATE(epoch) ON identity.access_fences TO teacher_api")
    conn.exec_driver_sql(
        "GRANT SELECT, INSERT, UPDATE ON runtime.operations, runtime.jobs, runtime.job_claims TO teacher_worker"
    )
    conn.exec_driver_sql("GRANT SELECT, INSERT ON runtime.job_events TO teacher_worker")
    conn.exec_driver_sql(
        "GRANT SELECT(id, status, expires_at), UPDATE(status, protected_pkce) ON identity.login_transactions TO teacher_worker"
    )


if __name__ == "__main__":
    provision()
