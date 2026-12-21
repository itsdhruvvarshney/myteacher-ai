"""Deny access to profiles and preferences outside the transaction's verified owner."""

from alembic import op

revision = "0002_owner"
down_revision = "0001_foundation"


def upgrade():
    for table, column in (("learners", "id"), ("preferences", "learner_id")):
        op.execute(f"ALTER TABLE identity.{table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"""CREATE POLICY owned ON identity.{table}
                    USING ({column} = nullif(current_setting('teacher.learner', true), '')::uuid)""")


def downgrade():
    for table in ("preferences", "learners"):
        op.execute(f"DROP POLICY owned ON identity.{table}")
        op.execute(f"ALTER TABLE identity.{table} DISABLE ROW LEVEL SECURITY")
