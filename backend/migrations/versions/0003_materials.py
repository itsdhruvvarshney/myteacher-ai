"""Private learner material and scope-qualified durable jobs."""

from pathlib import Path

import sqlalchemy as sa
from alembic import op

revision = "0003_materials"
down_revision = "0002_owner"
SYSTEM = "scope_kind = 'system' AND scope_learner_id IS NULL"
TABLES = ("jobs", "job_claims", "job_events")


def upgrade():
    for table in TABLES:
        checks = sa.inspect(op.get_bind()).get_check_constraints(table, schema="runtime")
        (name,) = [
            c["name"] for c in checks if "scope_kind" in c["sqltext"] and "scope_learner_id" in c["sqltext"]
        ]
        op.drop_constraint(name, table, schema="runtime")
        op.create_check_constraint(
            f"{table}_scope",
            table,
            f"({SYSTEM}) OR (scope_kind='learner' AND scope_learner_id IS NOT NULL)",
            schema="runtime",
        )
    op.execute("CREATE SCHEMA doc")
    for sql in Path(__file__).with_name("materials.sql").read_text().split(";"):
        if sql.strip():
            op.execute(sql.strip())
    for table in ("materials", "pages"):
        op.execute(f"ALTER TABLE doc.{table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"""CREATE POLICY owned ON doc.{table} USING
        (learner_id=nullif(current_setting('teacher.learner',true),'')::uuid)""")
    # Return only current eligibility. Do not expose the identity tables to the worker.
    op.execute("""CREATE FUNCTION doc.allowed(owner_id uuid) RETURNS boolean
    LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog AS $$
    SELECT EXISTS (SELECT 1 FROM identity.learners l JOIN identity.access_fences f
      ON l.fence_key=f.scope_key AND f.scope_learner_id=l.id WHERE l.id=owner_id
      AND l.access_state='active' AND l.adult_declared AND NOT f.denied
      AND f.coverage_state='verified' FOR SHARE OF l,f)
    $$""")
    op.execute("REVOKE ALL ON FUNCTION doc.allowed(uuid) FROM PUBLIC")


def downgrade():
    # Reject rollback while the old worker cannot represent learner jobs.
    if op.get_bind().scalar(sa.text("SELECT EXISTS(SELECT 1 FROM runtime.jobs WHERE scope_kind='learner')")):
        raise RuntimeError("Learner jobs exist. Restore a compatible backup in isolation.")
    op.execute("DROP FUNCTION doc.allowed(uuid)")
    op.drop_table("pages", schema="doc")
    op.drop_table("materials", schema="doc")
    op.execute("DROP SCHEMA doc")
    for table in TABLES:
        op.drop_constraint(f"{table}_scope", table, schema="runtime")
        op.create_check_constraint(f"{table}_system", table, SYSTEM, schema="runtime")
