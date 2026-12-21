CREATE SCHEMA identity;

CREATE SCHEMA runtime;

CREATE TABLE identity.access_fences (
	id UUID NOT NULL, 
	scope_kind VARCHAR NOT NULL, 
	scope_learner_id UUID NOT NULL, 
	scope_key UUID NOT NULL, 
	scope_type VARCHAR NOT NULL, 
	target_ref UUID NOT NULL, 
	parent_scope_key UUID, 
	epoch BIGINT NOT NULL, 
	denied BOOLEAN NOT NULL, 
	coverage_state VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (scope_learner_id, scope_key), 
	UNIQUE (scope_learner_id, id), 
	UNIQUE (scope_type, target_ref), 
	CHECK (epoch >= 0), 
	CHECK (scope_kind = 'learner' AND scope_learner_id IS NOT NULL), 
	CHECK (scope_type = 'learner'), 
	CHECK (coverage_state IN ('verified','uncertain')), 
	CHECK (NOT denied OR coverage_state = 'uncertain'), 
	UNIQUE (scope_key)
);

CREATE TABLE runtime.operations (
	id UUID NOT NULL, 
	scope_kind VARCHAR NOT NULL, 
	scope_learner_id UUID, 
	scope_key UUID NOT NULL, 
	action_kind VARCHAR NOT NULL, 
	client_key VARCHAR NOT NULL, 
	input_binding VARCHAR NOT NULL, 
	owner_domain VARCHAR NOT NULL, 
	state VARCHAR NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	result_reference TEXT, 
	failure_code VARCHAR, 
	PRIMARY KEY (id), 
	UNIQUE (scope_learner_id, id), 
	UNIQUE (scope_key, action_kind, client_key), 
	CHECK (scope_kind IN ('learner','system')), 
	CHECK ((scope_kind = 'learner') = (scope_learner_id IS NOT NULL)), 
	CHECK (state IN ('accepted','processing','succeeded','failed','cancelled','superseded','revoked','needs_attention'))
);

CREATE TABLE identity.learners (
	id UUID NOT NULL, 
	fence_key UUID NOT NULL, 
	access_state VARCHAR NOT NULL, 
	adult_declared BOOLEAN NOT NULL, 
	profile_revision BIGINT NOT NULL, 
	education_level TEXT, 
	field_of_study TEXT, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(id, fence_key) REFERENCES identity.access_fences (scope_learner_id, scope_key), 
	CHECK (access_state IN ('pending','active','revoked','ineligible')), 
	CHECK (access_state <> 'active' OR adult_declared), 
	CHECK (profile_revision > 0)
);

CREATE TABLE runtime.jobs (
	id UUID NOT NULL, 
	scope_kind VARCHAR NOT NULL, 
	scope_learner_id UUID, 
	operation_id UUID NOT NULL, 
	origin_key TEXT NOT NULL, 
	stage_kind VARCHAR NOT NULL, 
	intended_revision TEXT NOT NULL, 
	queue_class VARCHAR NOT NULL, 
	state VARCHAR NOT NULL, 
	due_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	priority_bucket BIGINT NOT NULL, 
	current_generation BIGINT NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (scope_learner_id, id), 
	UNIQUE (origin_key, stage_kind, intended_revision), 
	FOREIGN KEY(scope_learner_id, operation_id) REFERENCES runtime.operations (scope_learner_id, id), 
	CHECK (scope_kind = 'system' AND scope_learner_id IS NULL), 
	CHECK (current_generation >= 0), 
	CHECK (state IN ('queued','leased','running','retry_waiting','reconciliation','needs_attention','succeeded','failed','cancelled','superseded','revoked')), 
	FOREIGN KEY(operation_id) REFERENCES runtime.operations (id)
);

CREATE INDEX idx_jobs_due ON runtime.jobs (queue_class, state, due_at, priority_bucket, created_at);

CREATE INDEX ix_runtime_jobs_operation_id ON runtime.jobs (operation_id);

CREATE TABLE identity.bindings (
	id UUID NOT NULL, 
	learner_id UUID NOT NULL, 
	issuer TEXT NOT NULL, 
	subject TEXT NOT NULL, 
	binding_state VARCHAR NOT NULL, 
	verified_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	retired_at TIMESTAMP WITH TIME ZONE, 
	link_evidence_ref TEXT, 
	PRIMARY KEY (id), 
	UNIQUE (learner_id, id), 
	UNIQUE (issuer, subject), 
	CHECK (binding_state IN ('verified','retired','revoked')), 
	CHECK (binding_state = 'verified' OR retired_at IS NOT NULL), 
	FOREIGN KEY(learner_id) REFERENCES identity.learners (id)
);

CREATE INDEX ix_identity_bindings_learner_id ON identity.bindings (learner_id);

CREATE TABLE identity.preferences (
	id UUID NOT NULL, 
	learner_id UUID NOT NULL, 
	revision BIGINT NOT NULL, 
	effective_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	superseded_at TIMESTAMP WITH TIME ZONE, 
	language VARCHAR, 
	depth VARCHAR, 
	pacing VARCHAR, 
	example_choice VARCHAR, 
	narration BOOLEAN, 
	text_size VARCHAR, 
	reduced_motion BOOLEAN, 
	interface_language VARCHAR, 
	PRIMARY KEY (id), 
	UNIQUE (learner_id, id), 
	UNIQUE (learner_id, revision), 
	CHECK (revision > 0), 
	CHECK (interface_language IN ('english','hindi')), 
	CHECK (language IS NULL OR language IN ('English','Hindi','Hinglish')), 
	CHECK (superseded_at IS NULL OR superseded_at >= effective_at), 
	FOREIGN KEY(learner_id) REFERENCES identity.learners (id)
);

CREATE INDEX ix_identity_preferences_learner_id ON identity.preferences (learner_id);

CREATE UNIQUE INDEX uq_preferences_current ON identity.preferences (learner_id) WHERE superseded_at IS NULL;

CREATE TABLE runtime.job_claims (
	id UUID NOT NULL, 
	scope_kind VARCHAR NOT NULL, 
	scope_learner_id UUID, 
	job_id UUID NOT NULL, 
	generation BIGINT NOT NULL, 
	claimant_ref VARCHAR NOT NULL, 
	acquired_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	expires_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	last_renewed_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	released_at TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (id), 
	UNIQUE (scope_learner_id, id), 
	UNIQUE (job_id, generation), 
	FOREIGN KEY(scope_learner_id, job_id) REFERENCES runtime.jobs (scope_learner_id, id), 
	CHECK (scope_kind = 'system' AND scope_learner_id IS NULL), 
	CHECK (generation > 0), 
	CHECK (expires_at > acquired_at), 
	CHECK (last_renewed_at >= acquired_at), 
	FOREIGN KEY(job_id) REFERENCES runtime.jobs (id)
);

CREATE INDEX ix_runtime_job_claims_job_id ON runtime.job_claims (job_id);

CREATE UNIQUE INDEX uq_claim_open ON runtime.job_claims (job_id) WHERE released_at IS NULL;

CREATE INDEX ix_runtime_job_claims_expires_at ON runtime.job_claims (expires_at);

CREATE TABLE identity.login_transactions (
	id UUID NOT NULL, 
	scope_kind VARCHAR NOT NULL, 
	scope_learner_id UUID, 
	issuer TEXT NOT NULL, 
	redirect_uri TEXT NOT NULL, 
	state_digest VARCHAR NOT NULL, 
	nonce_digest VARCHAR NOT NULL, 
	protected_pkce TEXT NOT NULL, 
	browser_binding_digest VARCHAR NOT NULL, 
	expires_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	consumed_at TIMESTAMP WITH TIME ZONE, 
	binding_id UUID, 
	status VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (scope_learner_id, id), 
	FOREIGN KEY(scope_learner_id, binding_id) REFERENCES identity.bindings (learner_id, id), 
	CHECK (scope_kind IN ('preauth','learner')), 
	CHECK ((scope_kind = 'learner') = (scope_learner_id IS NOT NULL)), 
	CHECK (status IN ('pending','claimed','consumed','failed','expired')), 
	CHECK (status <> 'consumed' OR consumed_at IS NOT NULL), 
	CHECK (binding_id IS NULL OR scope_learner_id IS NOT NULL), 
	UNIQUE (state_digest)
);

CREATE INDEX ix_identity_login_transactions_expires_at ON identity.login_transactions (expires_at);

CREATE TABLE runtime.job_events (
	id UUID NOT NULL, 
	scope_kind VARCHAR NOT NULL, 
	scope_learner_id UUID, 
	job_id UUID NOT NULL, 
	claim_id UUID, 
	event_key VARCHAR NOT NULL, 
	disposition VARCHAR NOT NULL, 
	policy_revision VARCHAR NOT NULL, 
	recorded_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	next_due_at TIMESTAMP WITH TIME ZONE, 
	reason_code VARCHAR NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (scope_learner_id, id), 
	UNIQUE (job_id, event_key), 
	FOREIGN KEY(scope_learner_id, job_id) REFERENCES runtime.jobs (scope_learner_id, id), 
	FOREIGN KEY(scope_learner_id, claim_id) REFERENCES runtime.job_claims (scope_learner_id, id), 
	CHECK (scope_kind = 'system' AND scope_learner_id IS NULL), 
	FOREIGN KEY(job_id) REFERENCES runtime.jobs (id), 
	FOREIGN KEY(claim_id) REFERENCES runtime.job_claims (id)
);

CREATE INDEX ix_runtime_job_events_job_id ON runtime.job_events (job_id);

CREATE TABLE identity.sessions (
	id UUID NOT NULL, 
	learner_id UUID NOT NULL, 
	binding_id UUID NOT NULL, 
	login_transaction_id UUID, 
	token_digest VARCHAR NOT NULL, 
	csrf_digest VARCHAR NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	last_seen_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	expires_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	idle_expires_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	revoked_at TIMESTAMP WITH TIME ZONE, 
	predecessor_id UUID, 
	PRIMARY KEY (id), 
	UNIQUE (learner_id, id), 
	FOREIGN KEY(learner_id, binding_id) REFERENCES identity.bindings (learner_id, id), 
	FOREIGN KEY(learner_id, login_transaction_id) REFERENCES identity.login_transactions (scope_learner_id, id), 
	FOREIGN KEY(learner_id, predecessor_id) REFERENCES identity.sessions (learner_id, id), 
	CHECK (expires_at > created_at), 
	CHECK (idle_expires_at <= expires_at), 
	CHECK (predecessor_id IS NULL OR predecessor_id <> id), 
	FOREIGN KEY(learner_id) REFERENCES identity.learners (id), 
	UNIQUE (token_digest)
);

CREATE INDEX ix_identity_sessions_learner_id ON identity.sessions (learner_id);

CREATE UNIQUE INDEX uq_sessions_login ON identity.sessions (login_transaction_id) WHERE login_transaction_id IS NOT NULL;

CREATE INDEX ix_identity_sessions_expires_at ON identity.sessions (expires_at);
