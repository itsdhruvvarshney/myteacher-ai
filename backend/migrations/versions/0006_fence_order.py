"""Serialize compiler eligibility checks in the same order as active_learner."""

from alembic import op

revision = "0006_fence_order"
down_revision = "0005_outcomes"


def upgrade():
    # Separate statements guarantee lock order regardless of the query plan.
    # CREATE OR REPLACE preserves the restricted function ACL.
    op.execute("""CREATE OR REPLACE FUNCTION doc.allowed(owner_id uuid) RETURNS boolean
    LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
    DECLARE authority uuid;
    BEGIN
      SELECT scope_key INTO authority FROM identity.access_fences
        WHERE scope_learner_id=owner_id AND scope_type='learner'
          AND NOT denied AND coverage_state='verified' FOR SHARE;
      IF NOT FOUND THEN RETURN false; END IF;
      PERFORM 1 FROM identity.learners
        WHERE id=owner_id AND fence_key=authority AND access_state='active'
          AND adult_declared FOR SHARE;
      RETURN FOUND;
    END;
    $$""")


def downgrade():
    op.execute("""CREATE OR REPLACE FUNCTION doc.allowed(owner_id uuid) RETURNS boolean
    LANGUAGE sql SECURITY DEFINER SET search_path=pg_catalog AS $$
    SELECT EXISTS (SELECT 1 FROM identity.learners l JOIN identity.access_fences f
      ON l.fence_key=f.scope_key AND f.scope_learner_id=l.id WHERE l.id=owner_id
      AND l.access_state='active' AND l.adult_declared AND NOT f.denied
      AND f.coverage_state='verified' FOR SHARE OF l,f)
    $$""")
