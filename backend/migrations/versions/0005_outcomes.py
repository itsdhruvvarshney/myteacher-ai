"""Aggregate-only historical outcomes. Detach all source keys on retention."""

import sqlalchemy as sa
from alembic import op

revision = "0005_outcomes"
down_revision = "0004_topics"


def upgrade():
    op.execute("""CREATE TABLE doc.outcomes(
      id uuid PRIMARY KEY, learner_id uuid NOT NULL REFERENCES identity.learners(id) ON DELETE CASCADE,
      material_id uuid, source_revision_id uuid, attempted_on date NOT NULL,
      kind varchar NOT NULL, score integer, scorable integer NOT NULL, skipped integer NOT NULL,
      uncertain integer NOT NULL, invalidated integer NOT NULL,
      FOREIGN KEY(learner_id,material_id,source_revision_id) REFERENCES doc.materials(learner_id,id,source_revision_id),
      CHECK ((material_id IS NULL)=(source_revision_id IS NULL)),
      CHECK(kind IN ('diagnostic','practice','reassessment','post_lesson')),
      CHECK (least(scorable,skipped,uncertain,invalidated)>=0),
      CHECK ((scorable=0 AND score IS NULL) OR (scorable>0 AND score IS NOT NULL AND score BETWEEN 0 AND 100))
    )""")
    op.execute("CREATE INDEX ix_outcomes_owner ON doc.outcomes(learner_id,material_id,attempted_on,id)")
    op.execute("ALTER TABLE doc.outcomes ENABLE ROW LEVEL SECURITY")
    op.execute(
        """CREATE POLICY owned ON doc.outcomes USING (learner_id=nullif(current_setting('teacher.learner',true),'')::uuid)"""
    )


def downgrade():
    if op.get_bind().scalar(sa.text("SELECT EXISTS(SELECT FROM doc.outcomes)")):
        raise RuntimeError("Outcomes exist. Restore a compatible backup in isolation.")
    op.drop_table("outcomes", schema="doc")
