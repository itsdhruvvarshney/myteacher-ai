"""Keep immutable extractions and per-topic learning objects."""

import sqlalchemy as sa
from alembic import op

revision = "0004_topics"
down_revision = "0003_materials"


def upgrade():
    op.execute(
        "ALTER TABLE doc.materials DROP CONSTRAINT materials_format_check, ADD CONSTRAINT materials_format_check CHECK(format IN ('PDF','PPT','PPTX','TXT'))"
    )
    op.execute(
        "ALTER TABLE doc.pages DROP CONSTRAINT pages_material_id_position_key, ADD UNIQUE(material_id, extraction_revision_id, position)"
    )
    op.execute("""CREATE TABLE doc.topics(
        learner_id uuid NOT NULL, material_id uuid NOT NULL, source_revision_id uuid NOT NULL,
        extraction_revision_id uuid NOT NULL, topic_id uuid NOT NULL, position integer NOT NULL,
        payload jsonb NOT NULL,
        PRIMARY KEY(material_id, extraction_revision_id, topic_id),
        FOREIGN KEY(learner_id,material_id,source_revision_id) REFERENCES doc.materials(learner_id,id,source_revision_id),
        FOREIGN KEY(material_id,extraction_revision_id,position) REFERENCES doc.pages(material_id,extraction_revision_id,position),
        CHECK(jsonb_typeof(payload)='object' AND payload ? 'schema_version' AND payload->>'topic_id'=topic_id::text)
    )""")
    op.execute("ALTER TABLE doc.topics ENABLE ROW LEVEL SECURITY")
    op.execute(
        """CREATE POLICY owned ON doc.topics USING (learner_id=nullif(current_setting('teacher.learner',true),'')::uuid)"""
    )
    op.execute("""UPDATE doc.materials SET status='needs_attention' WHERE status='ready'""")


def downgrade():
    if op.get_bind().scalar(
        sa.text(
            """SELECT EXISTS(SELECT FROM doc.topics) OR EXISTS(SELECT FROM doc.materials WHERE format IN ('TXT','PPT')) OR EXISTS(SELECT FROM doc.pages GROUP BY material_id,position HAVING count(*)>1)"""
        )
    ):
        raise RuntimeError(
            "Rollback would discard learning revisions. Restore a compatible backup in isolation."
        )
    op.execute("DROP TABLE doc.topics")
    op.execute(
        "ALTER TABLE doc.pages DROP CONSTRAINT pages_material_id_extraction_revision_id_position_key, ADD UNIQUE(material_id,position)"
    )
    op.execute(
        "ALTER TABLE doc.materials DROP CONSTRAINT materials_format_check, ADD CONSTRAINT materials_format_check CHECK(format IN ('PDF','PPTX'))"
    )
