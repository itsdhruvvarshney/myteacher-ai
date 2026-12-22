CREATE TABLE doc.materials (
	id UUID NOT NULL,
	learner_id UUID NOT NULL,
	source_revision_id UUID NOT NULL,
	extraction_revision_id UUID,
	operation_id UUID NOT NULL,
	display_name VARCHAR NOT NULL,
	format VARCHAR NOT NULL,
	size_bytes INTEGER NOT NULL,
	checksum VARCHAR,
	uploaded_at TIMESTAMP WITH TIME ZONE NOT NULL,
	deleted_at TIMESTAMP WITH TIME ZONE,
	purged_at TIMESTAMP WITH TIME ZONE,
	status VARCHAR NOT NULL,
	attempt INTEGER NOT NULL,
	failure VARCHAR,
	page_count INTEGER,
	details JSONB,
	PRIMARY KEY (id),
	UNIQUE (learner_id, id, source_revision_id),
	FOREIGN KEY(learner_id, operation_id) REFERENCES runtime.operations (scope_learner_id, id),
	CHECK (format IN ('PDF','PPTX')),
	CHECK (status IN ('queued','processing','ready','needs_attention','failed','deleted')),
	CHECK (size_bytes > 0 AND attempt > 0),
	FOREIGN KEY(learner_id) REFERENCES identity.learners (id),
	UNIQUE (source_revision_id),
	UNIQUE (operation_id)
);

CREATE INDEX ix_material_library ON doc.materials (learner_id, uploaded_at, id);

CREATE UNIQUE INDEX uq_material_content ON doc.materials (learner_id, checksum) WHERE deleted_at IS NULL;

CREATE TABLE doc.pages (
	id UUID NOT NULL,
	learner_id UUID NOT NULL,
	material_id UUID NOT NULL,
	source_revision_id UUID NOT NULL,
	extraction_revision_id UUID NOT NULL,
	position INTEGER NOT NULL,
	quality VARCHAR NOT NULL,
	blocks JSONB NOT NULL,
	PRIMARY KEY (id),
	FOREIGN KEY(learner_id, material_id, source_revision_id) REFERENCES doc.materials (learner_id, id, source_revision_id),
	UNIQUE (material_id, position),
	CHECK (position > 0)
);
