from pathlib import Path

from alembic import op

revision = "0001_foundation"
down_revision = None


def upgrade():
    ddl = Path(__file__).with_name("foundation.sql").read_text(encoding="utf-8")
    for statement in ddl.split(";"):
        if statement.strip():
            op.execute(statement.strip())


def downgrade():
    for schema, tables in {
        "runtime": ["job_events", "job_claims", "jobs", "operations"],
        "identity": [
            "preferences",
            "sessions",
            "login_transactions",
            "bindings",
            "learners",
            "access_fences",
        ],
    }.items():
        for table in tables:
            op.drop_table(table, schema=schema)
        op.execute(f"DROP SCHEMA {schema}")
