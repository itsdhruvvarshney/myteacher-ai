# MyTeacher AI — Proposed Physical PostgreSQL Schema Design

## 1. Scope, authority and maturity

Phase 3.3.3 proposes PostgreSQL physical tables and semantic columns for the independently reviewed [database requirements](DATABASE_REQUIREMENTS.md), [ER relationship catalog](ER_DIAGRAM.md) and [logical model](LOGICAL_DATA_MODEL.md). The [PRD](../product/PRD.md), [Scope](../product/SCOPE.md), [Architecture Principles](../architecture/ARCHITECTURE_PRINCIPLES.md), [Architecture Decisions](../architecture/ARCHITECTURE_DECISIONS.md), [System Architecture](../architecture/SYSTEM_ARCHITECTURE.md), [Component Design](../architecture/COMPONENT_DESIGN.md), [Data Flow](../architecture/DATA_FLOW.md), [Async Processing](../architecture/ASYNC_PROCESSING.md) and [Security and Trust Boundaries](../architecture/SECURITY_TRUST_BOUNDARIES.md) remain authoritative. These twelve files were reviewed as inputs. Design details are proposals, not accepted ADR changes, executable DDL or implementation success. [Index and Query Design](INDEX_AND_QUERY_DESIGN.md) and [Transaction and Integrity Design](TRANSACTION_AND_INTEGRITY_DESIGN.md) complete the design set.

The proposed catalog contains **109 PostgreSQL tables**, mapping all 83 logical groups and all 234 relationship roles. Typed bridge tables, revision roots, economic ledger effects and scope gates explain why the candidate table count differs from the logical groups. Several groups also share physical storage or derive via approved queries. The independent revocation mechanism and private bytes remain protected outside ordinary PostgreSQL state. No second database, new vendor, Redis, Celery, Kafka, separate broker or vector deployment is introduced. Names use candidate domain namespaces in one PostgreSQL database. SQLAlchemy/Alembic remain proposed in ADR-005, with implementation deferred. All 24 ADR statuses remain 20 proposed, 4 deferred, 0 accepted. Q-01–Q-10 remain open. FR-046–FR-049 remain Post-MVP and FR-050–FR-056 Advanced. Proposed 30-day active-copy purge and 90-day backup expiry from confirmation remain pending Q-06 approval. No product requirement is revised.

The PostgreSQL documentation references below verify the engine features under discussion without selecting a major version. Exact supported version, NULL-safe uniqueness support, driver/role configuration and operational policy require qualification before implementation.

## 2. Common physical conventions and constraint semantics

| Design area | Proposed specification |
| --- | --- |
| Row identity | Each proposed table has an application-generated opaque UUID id (required, primary key). Logical keys/versions/effects carry additional explicit unique rules. UUID generation, deferrability and final naming remain reviewable. Never assume a provider-assigned ID before dispatch. |
| Private owner P | Every table marked P also has required learner_id UUID, FK to identity.learners.id, and a non-partial unique pair (learner_id, id). All its cross-private FKs use the same learner_id plus exact target id to enforce owner equality. This deliberate redundant scope is a security/lookup optimization. RLS can be evaluated as defense in depth, no RLS acceptance or SQL policy is established here. |
| Learner root L | identity.learners.id is the learner identity. The required fence_key FK binds (id, fence_key) to the precreated same-learner fence. |
| Typed technical scope T | Every T table also has required scope_kind text, nullable scope_learner_id UUID and unique pair (scope_learner_id, id). Learner scope requires learner identity. Preauth/system/cohort use separate typed authority, recovery/retained use approved opaque scope. The scope value is deliberately not always a live FK to a learner who may be deleted. Current authorization and reference scope must be verified through application/Identity. Same-scope live relationships add a composite FK where meaningful. |
| Non-learner G | Global policy, qualification, approved aggregate, report and recovery records. Current least-privilege purpose membership governs every query, not an all-learner permission. All identifiable reporting must remain scoped and consent-aware. |
| Types and nullability | Every attribute listed as UUID, bigint, numeric, boolean, text, date, timestamptz or jsonb is a candidate PostgreSQL type. R = required, O = nullable unless conditionally required. Use exact numeric for money and scoring, explicit units/currency with approved precision and rounding. Reject non-finite values in every numeric domain at both validation and database type/domain enforcement. Select precise type/domain constraints after qualification; these common type rules are separate from counted row-local checks. No floating-point monetary balance. JSONB only for owner-validated bounded structured content/qualification/evidence or derived metrics, no opaque authorization/dependency FKs hidden inside JSON. Exact scales, text limits, defaults and retention await approved policy. |
| Unique and check rules | U = candidate unique enforcement rule (ordinary unique constraint when unconditional, partial unique index when predicate-limited), C = candidate row-local check, PK = primary key, F = candidate FK. "Nulls not distinct" specifies desired null-safe equality for typed association identities. Evaluate engine support or equivalent subtype uniqueness, with partial alternatives reviewed. A partial unique index is not an ordinary unique constraint or FK target. Candidate predicates and expressions below are descriptive. No executable SQL is supplied. |
| Conditional references | Required live FKs reference PK or explicitly non-partial unique scope keys. Nullable typed target uses ordinary optional semantics plus shape checks, exact owner validation and required-at-gate rules. Composite references with a required owner and optional target use MATCH SIMPLE semantics plus shape/owner checks. Blind nullable FK bypass is prohibited. An exact target id FK accompanies same-scope T-to-T composite FKs when learner scope is nullable. Cross-scope cap/admission allocations are intentionally role validated rather than enforced as equal learner scope. |
| Lifecycle | Default live FKs restrict or use no action. No blanket cascade across owners. Owner purge order removes dependent records/links first under irrevocable denial. Only specifically approved optional technical links detach after retention/minimization. Protected opaque IDs and evidence can outlive live rows without access. No required child-first/root reverse cyclic creation. Optional current pointers added/updated after target exists, and owner verifies parent relationship. |
| Protection and authority | Non-owner runtime roles, no row-policy bypass, transaction-local trusted scope and pooled context reset. Narrow separate migration/recovery/processor/budget roles, protected credentials and transport/at-rest configuration under qualification. Roles are logical subdivisions of one backend. An RLS policy alone cannot verify external object presence, cross-row semantics, owner compatibilities or independent backup history. |

PostgreSQL enforces row-local checks, unique keys and live referential targets as implemented. Cross-row/domain coherence, applicability, state transitions and authorization require owner commands with transactional guards. RLS policy/role configuration must be tested with actual runtime roles including table-owner and bypass behavior. FK referencing paths are independently reviewed in the index document. [PostgreSQL constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) and [row security](https://www.postgresql.org/docs/current/ddl-rowsecurity.html).

All PK/FK/unique/check entries are proposed countable rules, not generated SQL. A partial uniqueness candidate is counted once in U and classified separately from ordinary unique constraints. Shared constraints such as owner scope and one current version are database mechanisms under review. Application validations are separate from the enforcement-rule count.

## 3. Proposed table catalog

For each table the section gives candidate primary key, all important semantic columns and nullability (including common scope columns), FK relationships, unique and row-local checks, application/coordination invariants, lifecycle and principal access. Table namespace identifies the owning domain/technical authority and **the only authorized writer is that namespace's owner contract**, with application orchestration coordinating commands in shared transactions. Recovery performs only removal/reconciliation and does not directly mutate another domain's educational decisions. No arbitrary privilege grant follows from a schema name.

**Catalog counts:** 109 primary keys, 363 candidate foreign-key constraints, 225 ordinary unique-constraint candidates, 21 partial unique index rules and 255 row-local checks (973 proposed enforcement rules, comprising 952 ordinary constraint candidates and 21 partial index rules, excluding application checks and not-null attributes). Table labels Pxxx and constraint IDs below are local design identifiers, not executable names. Rule U220 was superseded during design review by the stable typed cap-window identity in U219.

### 3.1 Identity and authorization

#### P001 — identity.learners

- **Owner and kind.** Identity and authorization. authoritative. Logical groups ID-01, ID-05. Internal eligible account and current optional profile.
- **Columns.** id (UUID, R), access_state (text, R), adult_declared (boolean, R), profile_revision (bigint, R), education_level (text, O), field_of_study (text, O), created_at (timestamptz, R), updated_at (timestamptz, R), fence_key (UUID, R).
- **Primary key.** PK001 (id).
- **Ownership path.** Learner root id, same-learner precreated access fence.
- **Foreign keys.** F001 id, fence_key → identity.access_fences (scope_learner_id, scope_key) required
- **Unique rules.** PK is sufficient for row identity. Additional effect rules enforced as noted.
- **Row-local checks.** C001 access_state in pending/active/revoked/ineligible. C002 active requires adult_declared. C003 profile_revision positive.
- **Application / coordination invariants.** Identity validates eligibility and current session. Profile optional and never achievement evidence. Create account fence first in same onboarding transaction using known new learner identity and verified authority.
- **Lifecycle.** Purge after all owned records retired, retain independent opaque revocation only.
- **Primary access patterns.** Identity lookup, eligibility and scoped owner joins.

#### P002 — identity.bindings

- **Owner and kind.** Identity and authorization. authoritative. Logical groups ID-02. Verified issuer/subject binding.
- **Columns.** id (UUID, R), learner_id (UUID, R), issuer (text, R), subject (text, R), binding_state (text, R), verified_at (timestamptz, R), retired_at (timestamptz, O), link_evidence_ref (text, O).
- **Primary key.** PK002 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F002 learner_id → identity.learners (id) required
- **Unique rules.** U001 (learner_id, id). U002 (issuer, subject).
- **Row-local checks.** C004 binding_state in verified/retired/revoked. C005 retired_at required if nonverified.
- **Application / coordination invariants.** Exact trusted issuer and verified subject. Recent proof and confirmation for linking, never email matching.
- **Lifecycle.** Revoke and remove binding with account, preserve minimal independent decision evidence.
- **Primary access patterns.** Unique issuer/subject lookup and owner bindings.

#### P003 — identity.login_transactions

- **Owner and kind.** Identity and authorization. technical. Logical groups ID-03. Expiring one-use browser-bound OIDC transaction.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), issuer (text, R), redirect_uri (text, R), state_digest (text, R), nonce_digest (text, R), protected_pkce (text, R), browser_binding_digest (text, R), expires_at (timestamptz, R), consumed_at (timestamptz, O), binding_id (UUID, O), status (text, R).
- **Primary key.** PK003 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F003 scope_learner_id, binding_id → identity.bindings (learner_id, id) conditional/optional
- **Unique rules.** U003 (scope_learner_id, id). U004 (state_digest).
- **Row-local checks.** C006 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C007 status in pending/claimed/consumed/failed/expired. C008 consumed requires consumed_at. C245 binding_id present requires scope_learner_id present.
- **Application / coordination invariants.** Before verification scope may be preauth. When binding present enforce same verified learner and issuer, not a session guarantee.
- **Lifecycle.** Minimize expiry/consumption evidence, erase protected verifier on use/expiry. Delete scoped private data on account removal.
- **Primary access patterns.** State digest unique lookup, expiry cleanup.

#### P004 — identity.sessions

- **Owner and kind.** Identity and authorization. authoritative. Logical groups ID-04. Revocable server-side application session.
- **Columns.** id (UUID, R), learner_id (UUID, R), binding_id (UUID, R), login_transaction_id (UUID, O), token_digest (text, R), csrf_digest (text, R), created_at (timestamptz, R), last_seen_at (timestamptz, R), expires_at (timestamptz, R), idle_expires_at (timestamptz, R), revoked_at (timestamptz, O), predecessor_id (UUID, O).
- **Primary key.** PK004 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F004 learner_id → identity.learners (id) required, F005 learner_id, binding_id → identity.bindings (learner_id, id) required, F006 learner_id, login_transaction_id → identity.login_transactions (scope_learner_id, id) conditional/optional, F007 learner_id, predecessor_id → identity.sessions (learner_id, id) conditional/optional
- **Unique rules.** U005 (learner_id, id). U006 (token_digest). U007 (login_transaction_id), only when present.
- **Row-local checks.** C009 expires_at after created_at. C010 idle_expires_at no later than expires_at. C011 predecessor differs from id.
- **Application / coordination invariants.** Rotation invalidates predecessor atomically, check account fence and verified binding. Secret proofs protected, no raw bearer token. Initial login transaction when referenced must correspond to same verified binding.
- **Lifecycle.** Revoke all affected sessions on deletion, purge protected credentials and history within approved policy.
- **Primary access patterns.** Digest lookup, active sessions per learner and expiry.

#### P005 — identity.preferences

- **Owner and kind.** Identity and authorization. authoritative. Logical groups ID-06. Versioned effective optional presentation settings.
- **Columns.** id (UUID, R), learner_id (UUID, R), revision (bigint, R), effective_at (timestamptz, R), superseded_at (timestamptz, O), language (text, O), depth (text, O), pacing (text, O), example_choice (text, O), narration (boolean, O), text_size (text, O), reduced_motion (boolean, O).
- **Primary key.** PK005 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F008 learner_id → identity.learners (id) required
- **Unique rules.** U008 (learner_id, id). U009 (learner_id, revision). U010 (learner_id), only when superseded_at absent.
- **Row-local checks.** C012 revision positive. C013 language if present in English/Hindi/Hinglish. C014 superseded_at if present no earlier than effective_at.
- **Application / coordination invariants.** Null explicit unspecified/reset under owner policy. Compatible language/choice never resets progress.
- **Lifecycle.** Remove with account, minimize past revisions to approved owner context.
- **Primary access patterns.** Current learner preference and prior exact revision when required.

#### P006 — identity.consent_choices

- **Owner and kind.** Identity and authorization. authoritative. Logical groups ID-07. Purpose-specific consent and notice decision.
- **Columns.** id (UUID, R), learner_id (UUID, R), purpose (text, R), revision (bigint, R), decision (text, R), notice_revision (text, R), effective_at (timestamptz, R), superseded_at (timestamptz, O).
- **Primary key.** PK006 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F009 learner_id → identity.learners (id) required
- **Unique rules.** U011 (learner_id, id). U012 (learner_id, purpose, revision). U013 (learner_id, purpose), only when superseded_at absent.
- **Row-local checks.** C015 decision in opt_in/declined/withdrawn. C016 revision positive.
- **Application / coordination invariants.** Purpose allowlist excludes implied provider training consent. Withdrawal triggers research recomputation.
- **Lifecycle.** Remove account-owned choices per policy and minimal approved accountability separation.
- **Primary access patterns.** Latest purpose-specific consent, version audit.

#### P007 — identity.privacy_requests

- **Owner and kind.** Identity and authorization. authoritative. Logical groups ID-08, ID-09. Scoped access/export or discrepancy report container.
- **Columns.** id (UUID, R), learner_id (UUID, R), operation_id (UUID, O), request_kind (text, R), scope_kind (text, R), scope_ref (UUID, O), status (text, R), opened_at (timestamptz, R), result_object_id (UUID, O), report_category (text, O), minimal_context (jsonb, O).
- **Primary key.** PK007 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F010 learner_id → identity.learners (id) required, F011 learner_id, operation_id → runtime.operations (scope_learner_id, id) conditional/optional, F012 learner_id, result_object_id → runtime.object_versions (scope_learner_id, id) conditional/optional
- **Unique rules.** U014 (learner_id, id). U015 (operation_id), only when present.
- **Row-local checks.** C017 request_kind in account_access/account_export/privacy_report/security_report/discrepancy_report. C018 result_object_id allowed only for export. C019 report_category required for report kinds.
- **Application / coordination invariants.** Authorization verifies typed scope through owners. Account export includes only permitted data and retired summaries. Report routed narrowly and never gives blanket account access.
- **Lifecycle.** Revoke export/download immediately. Delete report private context and server artifacts as approved, minimize any review evidence.
- **Primary access patterns.** Owner request list, operation/status lookup, scoped export access.

#### P008 — identity.deletion_decisions

- **Owner and kind.** Identity and authorization. authoritative. Logical groups ID-10. Identity-owned irreversible decision with history choice.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), operation_id (UUID, O), confirmation_key (text, R), scope_key (UUID, R), scope_type (text, R), target_ref (UUID, R), history_choice (text, R), confirmed_at (timestamptz, O), state (text, R), decision_sequence (bigint, O).
- **Primary key.** PK008 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F013 operation_id → runtime.operations (id) conditional/optional, F014 scope_learner_id, operation_id → runtime.operations (scope_learner_id, id) conditional/optional
- **Unique rules.** U016 (scope_learner_id, id). U017 (operation_id), only when present. U018 (scope_key, confirmation_key). U019 (decision_sequence), only when present.
- **Row-local checks.** C020 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C021 scope_type in learner/material/retired_summary. C022 history_choice in remove/retain_minimal. C023 retain_minimal only material. C024 confirmed requires confirmed_at and decision_sequence. C249 state in pending/reconciling/confirmed.
- **Application / coordination invariants.** Verify owner, explicit choice and durable effective fence plus independently protected evidence before accepted confirmation. target_ref opaque after removal. Once confirmed, a permitted minimization may detach the operation link while preserving the opaque decision confirmation key and independent evidence.
- **Lifecycle.** Do not live-FK target or learner. Minimize retained decision fields under Q-06 and independent coverage.
- **Primary access patterns.** Stable confirmation lookup, scoped denial and purge coordination.

#### P009 — identity.access_fences

- **Owner and kind.** Identity and authorization. protected infrastructure. Logical groups ID-10, INF-11. Live transactional learner/material/summary access gate and revocation shadow.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), scope_key (UUID, R), scope_type (text, R), target_ref (UUID, R), parent_scope_key (UUID, O), epoch (bigint, R), denied (boolean, R), latest_decision_id (UUID, O), latest_sequence (bigint, O), coverage_state (text, R).
- **Primary key.** PK009 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F015 latest_decision_id → identity.deletion_decisions (id) conditional/optional, F016 scope_learner_id, latest_decision_id → identity.deletion_decisions (scope_learner_id, id) conditional/optional
- **Unique rules.** U020 (scope_learner_id, id). U021 (scope_key). U022 (scope_type, target_ref). U023 (scope_learner_id, scope_key).
- **Row-local checks.** C025 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C026 epoch nonnegative. C027 denied requires latest_decision_id or coverage_state uncertain. C028 scope_type in learner/material/retired_summary. C029 coverage_state in verified/uncertain.
- **Application / coordination invariants.** Create before resource becomes usable, parent account guard required for every child access. Current fence not substitute for independent history. Parent scope opaque, validated through Identity.
- **Lifecycle.** Durably deny then retain minimal opaque fence while needed. Reapply independent evidence on restore, never re-enable from stale rows.
- **Primary access patterns.** Lock exact scope for reads/gates, current fence by resource/account.

### 3.2 Document Intelligence

#### P010 — doc.materials

- **Owner and kind.** Document Intelligence. authoritative. Logical groups DI-01. Learner material root with current source metadata.
- **Columns.** id (UUID, R), learner_id (UUID, R), display_name (text, R), declared_format (text, R), uploaded_at (timestamptz, R), state (text, R), current_source_id (UUID, O), fence_key (UUID, R).
- **Primary key.** PK010 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F017 learner_id → identity.learners (id) required, F018 learner_id, fence_key → identity.access_fences (scope_learner_id, scope_key) required, F019 learner_id, current_source_id → doc.source_revisions (learner_id, id) conditional/optional
- **Unique rules.** U024 (learner_id, id).
- **Row-local checks.** C030 declared_format in PDF/PPT/PPTX/TXT. C031 state in queued/processing/ready/needs_attention/failed/revoked.
- **Application / coordination invariants.** Current source pointer optional until child accepted, set under material and fence locks, verify child belongs to material. Same learner and verified fence target. No mandatory reverse dependency.
- **Lifecycle.** Revoke immediately, owner purges all source revisions and metadata. Rename does not change source bytes.
- **Primary access patterns.** Scoped library list, status and current topic source lookup.

#### P011 — doc.source_revisions

- **Owner and kind.** Document Intelligence. authoritative. Logical groups DI-02. Immutable accepted source content version.
- **Columns.** id (UUID, R), learner_id (UUID, R), material_id (UUID, R), revision (bigint, R), object_id (UUID, R), intake_id (UUID, R), format (text, R), integrity_digest (text, R), accepted_at (timestamptz, R), predecessor_id (UUID, O).
- **Primary key.** PK011 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F020 learner_id → identity.learners (id) required, F021 learner_id, material_id → doc.materials (learner_id, id) required, F022 learner_id, object_id → runtime.object_versions (scope_learner_id, id) required, F023 learner_id, intake_id → doc.intakes (learner_id, id) required, F024 learner_id, predecessor_id → doc.source_revisions (learner_id, id) conditional/optional
- **Unique rules.** U025 (learner_id, id). U026 (learner_id, material_id, revision). U027 (intake_id).
- **Row-local checks.** C032 revision positive. C033 format in PDF/PPT/PPTX/TXT. C034 predecessor differs from id.
- **Application / coordination invariants.** Accepted source has exact durable private object and owner intent. Current source set under material lock only after commit. Same learner.
- **Lifecycle.** Purge all linked original versions on material deletion. Object cleanup exact version after fence.
- **Primary access patterns.** Material revision lookup and object provenance.

#### P012 — doc.intakes

- **Owner and kind.** Document Intelligence. authoritative. Logical groups DI-03. Owned accepted upload/processing intent, separate stage status.
- **Columns.** id (UUID, R), learner_id (UUID, R), operation_id (UUID, R), material_id (UUID, O), candidate_object_id (UUID, O), permission_confirmed (boolean, R), declared_format (text, R), state (text, R), reason_code (text, O), accepted_at (timestamptz, O).
- **Primary key.** PK012 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F025 learner_id → identity.learners (id) required, F026 learner_id, operation_id → runtime.operations (scope_learner_id, id) required, F027 learner_id, material_id → doc.materials (learner_id, id) conditional/optional, F028 learner_id, candidate_object_id → runtime.object_versions (scope_learner_id, id) conditional/optional
- **Unique rules.** U028 (learner_id, id). U029 (operation_id).
- **Row-local checks.** C035 declared_format in PDF/PPT/PPTX/TXT. C036 accepted_at requires permission_confirmed and material_id and candidate_object_id.
- **Application / coordination invariants.** Owner acceptance commits exact bytes/intent/source/job together. material root exists first in same transaction. Avoid reverse mandatory FK to source.
- **Lifecycle.** Fence revoked work, clean abandoned private candidate, purge with scope.
- **Primary access patterns.** Operation status, orphan intake recovery.

#### P013 — doc.extractions

- **Owner and kind.** Document Intelligence. authoritative. Logical groups DI-04. Independent published extraction revision.
- **Columns.** id (UUID, R), learner_id (UUID, R), source_id (UUID, R), operation_id (UUID, R), revision (bigint, R), parser_version (text, R), converter_version (text, O), task_basis_id (UUID, O), state (text, R), verified_at (timestamptz, O), predecessor_id (UUID, O).
- **Primary key.** PK013 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F029 learner_id → identity.learners (id) required, F030 learner_id, source_id → doc.source_revisions (learner_id, id) required, F031 learner_id, operation_id → runtime.operations (scope_learner_id, id) required, F032 task_basis_id → spend.task_bases (id) conditional/optional, F033 learner_id, predecessor_id → doc.extractions (learner_id, id) conditional/optional
- **Unique rules.** U030 (learner_id, id). U031 (learner_id, source_id, revision). U032 (operation_id).
- **Row-local checks.** C037 revision positive. C038 state in candidate/published/blocked/superseded/withdrawn. C039 published requires verified_at.
- **Application / coordination invariants.** Validate actual source order and quality before publication, exact source version and parser context.
- **Lifecycle.** Withdraw on quality/source change, purge source-linked versions.
- **Primary access patterns.** Source/version status and current eligible spans.

#### P014 — doc.spans

- **Owner and kind.** Document Intelligence. authoritative. Logical groups DI-05, DI-10. Ordered extracted content and eligible retrieval source.
- **Columns.** id (UUID, R), learner_id (UUID, R), extraction_id (UUID, R), sequence_no (bigint, R), content_kind (text, R), structured_text (jsonb, O), quality_state (text, R), locator_context (text, O).
- **Primary key.** PK014 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F034 learner_id → identity.learners (id) required, F035 learner_id, extraction_id → doc.extractions (learner_id, id) required
- **Unique rules.** U033 (learner_id, id). U034 (learner_id, extraction_id, sequence_no).
- **Row-local checks.** C040 sequence_no nonnegative. C041 quality_state in validated/uncertain/unsupported. C042 validated requires structured_text.
- **Application / coordination invariants.** Ordered source spans need original locator links. quality_state is derived current eligibility metadata, updated with authoritative Document Intelligence quality findings and withdrawal intent. Historical meaning and finding lineage remain independent. Retrieval view filters current published eligible spans, latest quality findings and scope. No mandatory separate index store.
- **Lifecycle.** Withdraw and purge with extraction, rebuild retrieval view/index. No hidden/deleted material.
- **Primary access patterns.** Ordered spans, scoped source retrieval baseline.

#### P015 — doc.locators

- **Owner and kind.** Document Intelligence. authoritative. Logical groups DI-06. Original source locator identity.
- **Columns.** id (UUID, R), learner_id (UUID, R), source_id (UUID, R), locator_kind (text, R), position (bigint, R), readable_label (text, R), span_range (text, O).
- **Primary key.** PK015 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F036 learner_id → identity.learners (id) required, F037 learner_id, source_id → doc.source_revisions (learner_id, id) required
- **Unique rules.** U035 (learner_id, id). U036 (learner_id, source_id, locator_kind, position, readable_label, span_range) null-safe.
- **Row-local checks.** C043 position nonnegative. C044 locator_kind in page/slide/paragraph/section.
- **Application / coordination invariants.** Validate locator against original format and version, do not use converted positions as sole authority.
- **Lifecycle.** Purge with source and dependent source links.
- **Primary access patterns.** Locator by source/order and readable citation.

#### P016 — doc.span_locators

- **Owner and kind.** Document Intelligence. authoritative. Logical groups DI-05, DI-06. Exact span-to-original locator association.
- **Columns.** id (UUID, R), learner_id (UUID, R), span_id (UUID, R), locator_id (UUID, R), ordinal (bigint, R).
- **Primary key.** PK016 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F038 learner_id → identity.learners (id) required, F039 learner_id, span_id → doc.spans (learner_id, id) required, F040 learner_id, locator_id → doc.locators (learner_id, id) required
- **Unique rules.** U037 (learner_id, id). U038 (span_id, locator_id, ordinal).
- **Row-local checks.** C045 ordinal nonnegative.
- **Application / coordination invariants.** Both refs must resolve same exact source revision, verified usable span has at least one locator.
- **Lifecycle.** Remove associations before dependent records. Scoped purge.
- **Primary access patterns.** Span citations and reverse locator dependency.

#### P017 — doc.interpretations

- **Owner and kind.** Document Intelligence. authoritative. Logical groups DI-07. Verified/limited structured simple table visual notation interpretation.
- **Columns.** id (UUID, R), learner_id (UUID, R), extraction_id (UUID, R), interpretation_kind (text, R), content (jsonb, O), quality_state (text, R), reason (text, O).
- **Primary key.** PK017 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F041 learner_id → identity.learners (id) required, F042 learner_id, extraction_id → doc.extractions (learner_id, id) required
- **Unique rules.** U039 (learner_id, id).
- **Row-local checks.** C046 quality_state in validated/uncertain/unsupported. C047 validated requires content.
- **Application / coordination invariants.** Structured payload validated for cell/header/order/grouping/units and source-linked accessible meaning.
- **Lifecycle.** Withdraw dependent meaning. Purge linked source.
- **Primary access patterns.** Extraction interpretations and quality.

#### P018 — doc.candidates

- **Owner and kind.** Document Intelligence. authoritative. Logical groups DI-08. Inferred/documented instructional source candidate.
- **Columns.** id (UUID, R), learner_id (UUID, R), extraction_id (UUID, R), sequence_no (bigint, R), candidate_kind (text, R), description (text, R), inferred (boolean, R).
- **Primary key.** PK018 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F043 learner_id → identity.learners (id) required, F044 learner_id, extraction_id → doc.extractions (learner_id, id) required
- **Unique rules.** U040 (learner_id, id). U041 (extraction_id, sequence_no).
- **Row-local checks.** C048 sequence_no nonnegative. C049 candidate_kind in heading/topic/concept/prerequisite.
- **Application / coordination invariants.** Candidate distinct from canonical identity, record evidence span links.
- **Lifecycle.** Purge/source revalidation. No independent mastery use.
- **Primary access patterns.** Ordered candidate context by extraction.

#### P019 — doc.quality_findings

- **Owner and kind.** Document Intelligence. authoritative. Logical groups DI-09. Source quality and withdrawal review.
- **Columns.** id (UUID, R), learner_id (UUID, R), extraction_id (UUID, R), review_revision (bigint, R), class (text, R), reason (text, R), report_id (UUID, O), prior_id (UUID, O), recorded_at (timestamptz, R), finding_key (text, R).
- **Primary key.** PK019 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F045 learner_id → identity.learners (id) required, F046 learner_id, extraction_id → doc.extractions (learner_id, id) required, F047 learner_id, report_id → identity.privacy_requests (learner_id, id) conditional/optional, F048 learner_id, prior_id → doc.quality_findings (learner_id, id) conditional/optional
- **Unique rules.** U042 (learner_id, id). U043 (learner_id, extraction_id, finding_key, review_revision).
- **Row-local checks.** C050 review_revision positive. C051 class in validated/uncertain/unsupported/withdrawn.
- **Application / coordination invariants.** Typed targeted scope, exact source consistency and owner-authorized report when relevant. Later withdrawal supersedes.
- **Lifecycle.** Preserve authorized review lineage, purge scope payload and propagate withdrawals.
- **Primary access patterns.** Latest quality findings and dependency review.

#### P020 — doc.evidence_links

- **Owner and kind.** Document Intelligence. authoritative. Logical groups DI-07, DI-08, DI-09. Typed interpretation candidate or quality finding evidence/target links.
- **Columns.** id (UUID, R), learner_id (UUID, R), interpretation_id (UUID, O), candidate_id (UUID, O), finding_id (UUID, O), span_id (UUID, O), target_interpretation_id (UUID, O), locator_id (UUID, O), role (text, R), ordinal (bigint, R).
- **Primary key.** PK020 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F049 learner_id → identity.learners (id) required, F050 learner_id, interpretation_id → doc.interpretations (learner_id, id) conditional/optional, F051 learner_id, candidate_id → doc.candidates (learner_id, id) conditional/optional, F052 learner_id, finding_id → doc.quality_findings (learner_id, id) conditional/optional, F053 learner_id, span_id → doc.spans (learner_id, id) conditional/optional, F054 learner_id, target_interpretation_id → doc.interpretations (learner_id, id) conditional/optional, F055 learner_id, locator_id → doc.locators (learner_id, id) conditional/optional
- **Unique rules.** U044 (learner_id, id). U045 (interpretation_id, candidate_id, finding_id, span_id, target_interpretation_id, locator_id, role, ordinal) null-safe.
- **Row-local checks.** C052 exactly one origin of interpretation_id/candidate_id/finding_id. C053 exactly one target of span_id/target_interpretation_id/locator_id. C054 ordinal nonnegative.
- **Application / coordination invariants.** Interpretation and candidate origins require span target, finding targets supported scope. Verify same extraction/source and typed direction.
- **Lifecycle.** Remove typed links with affected owner/version. Quality withdrawal targets downstream.
- **Primary access patterns.** Evidence spans per candidate/interpretation/findings, reverse target traversal.

#### P077 — doc.retrieval_profiles

- **Owner and kind.** Document Intelligence. technical. Logical groups DI-10. Versioned qualified retrieval strategy and evaluation context.
- **Columns.** id (UUID, R), strategy (text, R), revision (bigint, R), state (text, R), evaluation_ref (text, O).
- **Primary key.** PK077 (id).
- **Ownership path.** Approved global/policy/aggregate or recovery purpose, no default learner-content entitlement.
- **Foreign keys.** No live FK proposed for this root or independent/opaque scope.
- **Unique rules.** U179 (strategy, revision).
- **Row-local checks.** C171 revision positive. C172 strategy in lexical/translated_lexical/multilingual_vector/hybrid. C173 state in evaluation/qualified/withdrawn.
- **Application / coordination invariants.** No deployment selected. Source spans and scoped view authoritative. Compare all four with owner/deletion filters. Any optional vector implementation deferred.
- **Lifecycle.** Retain approved non-content qualification evidence. Purge private test data as required.
- **Primary access patterns.** Qualified strategy lookup for task evaluation.

### 3.3 Canonical Learning Object Engine

#### P021 — clo.topics

- **Owner and kind.** Canonical Learning Object Engine. authoritative. Logical groups CLO-01. Owned canonical topic root.
- **Columns.** id (UUID, R), learner_id (UUID, R), material_id (UUID, R), navigation_order (bigint, R), current_version_id (UUID, O), state (text, R).
- **Primary key.** PK021 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F056 learner_id → identity.learners (id) required, F057 learner_id, material_id → doc.materials (learner_id, id) required, F058 learner_id, current_version_id → clo.content_versions (learner_id, id) conditional/optional
- **Unique rules.** U046 (learner_id, id). U047 (material_id, navigation_order).
- **Row-local checks.** C055 navigation_order nonnegative. C056 state in candidate/ready/needs_attention/withdrawn.
- **Application / coordination invariants.** Current version pointer only after matching topic/version validation under root lock. No mandatory reverse FK.
- **Lifecycle.** Withdraw and purge material-linked canons, preserve independently supported topic history only while authorized.
- **Primary access patterns.** Usable topic list by owner/material.

#### P022 — clo.content_versions

- **Owner and kind.** Canonical Learning Object Engine. authoritative. Logical groups CLO-02. Independent canonical schema and content revision.
- **Columns.** id (UUID, R), learner_id (UUID, R), topic_id (UUID, R), revision (bigint, R), schema_version (text, R), title (text, R), explanations (jsonb, R), examples (jsonb, R), glossary (jsonb, R), quality_state (text, R), state (text, R), operation_id (UUID, R), prior_id (UUID, O).
- **Primary key.** PK022 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F059 learner_id → identity.learners (id) required, F060 learner_id, topic_id → clo.topics (learner_id, id) required, F061 learner_id, operation_id → runtime.operations (scope_learner_id, id) required, F062 learner_id, prior_id → clo.content_versions (learner_id, id) conditional/optional
- **Unique rules.** U048 (learner_id, id). U049 (topic_id, revision). U050 (operation_id).
- **Row-local checks.** C057 revision positive. C058 state in draft/published/blocked/superseded/withdrawn.
- **Application / coordination invariants.** Published revision requires required fields or explicit empties, verified objective and blueprint. JSONB structured content carries no unvalidated dependency authority.
- **Lifecycle.** Immutable published meaning. Withdraw/purge all source-linked versions.
- **Primary access patterns.** Exact CLO version and authorized current topic.

#### P023 — clo.concept_versions

- **Owner and kind.** Canonical Learning Object Engine. authoritative. Logical groups CLO-03. Scoped stable concept identity and meaning revision.
- **Columns.** id (UUID, R), learner_id (UUID, R), concept_key (UUID, R), revision (bigint, R), label (text, R), meaning (text, R), state (text, R).
- **Primary key.** PK023 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F063 learner_id → identity.learners (id) required
- **Unique rules.** U051 (learner_id, id). U052 (concept_key, revision).
- **Row-local checks.** C059 revision positive. C060 state in candidate/eligible/withdrawn.
- **Application / coordination invariants.** Concept identity owner-scoped. Independent authorized supporting links required for active use. No cross-learner genome.
- **Lifecycle.** Purge source-dependent meaning. Preserve independent scoped concept only if still supported.
- **Primary access patterns.** Concept by stable key/revision and evidence scope.

#### P024 — clo.concepts_in_content

- **Owner and kind.** Canonical Learning Object Engine. authoritative. Logical groups CLO-03. Canonical version concept membership.
- **Columns.** id (UUID, R), learner_id (UUID, R), content_id (UUID, R), concept_id (UUID, R), ordinal (bigint, R).
- **Primary key.** PK024 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F064 learner_id → identity.learners (id) required, F065 learner_id, content_id → clo.content_versions (learner_id, id) required, F066 learner_id, concept_id → clo.concept_versions (learner_id, id) required
- **Unique rules.** U053 (learner_id, id). U054 (content_id, concept_id).
- **Row-local checks.** C061 ordinal nonnegative.
- **Application / coordination invariants.** Exact compatible concept revision and content/source scope verified by CLO.
- **Lifecycle.** Delete affected association. Independent survivors revalidated.
- **Primary access patterns.** Topic/version concept list, reverse concept lookup.

#### P025 — clo.concept_edges

- **Owner and kind.** Canonical Learning Object Engine. authoritative. Logical groups CLO-03. Typed documented/inferred concept relationship.
- **Columns.** id (UUID, R), learner_id (UUID, R), content_id (UUID, R), from_concept_id (UUID, R), to_concept_id (UUID, R), role (text, R), inferred (boolean, R).
- **Primary key.** PK025 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F067 learner_id → identity.learners (id) required, F068 learner_id, content_id → clo.content_versions (learner_id, id) required, F069 learner_id, from_concept_id → clo.concept_versions (learner_id, id) required, F070 learner_id, to_concept_id → clo.concept_versions (learner_id, id) required
- **Unique rules.** U055 (learner_id, id). U056 (content_id, from_concept_id, to_concept_id, role).
- **Row-local checks.** C062 from_concept_id differs from to_concept_id. C063 role in prerequisite/related.
- **Application / coordination invariants.** Both endpoints eligible within authorized canonical context. Review prerequisite cycles and evidence. Inferred distinction explicit.
- **Lifecycle.** Purge/withdraw dependent relation with content, no global concept linking.
- **Primary access patterns.** Scoped prerequisite/concept traversal.

#### P026 — clo.objective_versions

- **Owner and kind.** Canonical Learning Object Engine. authoritative. Logical groups CLO-04. Stable testable objective identity with revision.
- **Columns.** id (UUID, R), learner_id (UUID, R), content_id (UUID, R), objective_key (UUID, R), revision (bigint, R), meaning (text, R), readiness (text, R), ordinal (bigint, R).
- **Primary key.** PK026 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F071 learner_id → identity.learners (id) required, F072 learner_id, content_id → clo.content_versions (learner_id, id) required
- **Unique rules.** U057 (learner_id, id). U058 (objective_key, revision). U059 (content_id, ordinal).
- **Row-local checks.** C064 revision positive. C065 ordinal nonnegative. C066 readiness in draft/ready/blocked/withdrawn.
- **Application / coordination invariants.** Objective ready only with verified equivalent access and essential source associations, no implicit compatibility.
- **Lifecycle.** Withdraw/purge source-linked objective revisions. No active dependent item on invalid objective.
- **Primary access patterns.** Ready objectives by exact CLO version.

#### P027 — clo.objective_concepts

- **Owner and kind.** Canonical Learning Object Engine. authoritative. Logical groups CLO-03, CLO-04. Objective to canonical concept mapping.
- **Columns.** id (UUID, R), learner_id (UUID, R), objective_id (UUID, R), concept_id (UUID, R), role (text, R).
- **Primary key.** PK027 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F073 learner_id → identity.learners (id) required, F074 learner_id, objective_id → clo.objective_versions (learner_id, id) required, F075 learner_id, concept_id → clo.concept_versions (learner_id, id) required
- **Unique rules.** U060 (learner_id, id). U061 (objective_id, concept_id, role).
- **Row-local checks.** Required fields and typed reference scope still apply.
- **Application / coordination invariants.** Same authorized compatible context, ready objective has at least one mapped concept.
- **Lifecycle.** Scope-linked association purge, recalc affected evidence.
- **Primary access patterns.** Objective concept lookup and reverse eligibility.

#### P028 — clo.source_dependencies

- **Owner and kind.** Canonical Learning Object Engine. authoritative. Logical groups CLO-05. CLO or objective exact source dependency and claim label.
- **Columns.** id (UUID, R), learner_id (UUID, R), content_id (UUID, R), objective_id (UUID, O), span_id (UUID, O), role (text, R), claim_kind (text, R), ordinal (bigint, R).
- **Primary key.** PK028 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F076 learner_id → identity.learners (id) required, F077 learner_id, content_id → clo.content_versions (learner_id, id) required, F078 learner_id, objective_id → clo.objective_versions (learner_id, id) conditional/optional, F079 learner_id, span_id → doc.spans (learner_id, id) conditional/optional
- **Unique rules.** U062 (learner_id, id). U063 (content_id, objective_id, span_id, role, ordinal) null-safe.
- **Row-local checks.** C067 claim_kind in source_supported/generated. C068 source_supported requires span_id. C069 ordinal nonnegative.
- **Application / coordination invariants.** Objective if present belongs to content. Essential objective evidence must resolve exact validated source/locator/quality. Generated additions cannot substitute for source fact.
- **Lifecycle.** Withdraw dependents by exact span/version. Purge mixed unsafe dependent artifact.
- **Primary access patterns.** Reverse source-to-CLO/objective traversal.

#### P029 — clo.dependency_quality

- **Owner and kind.** Canonical Learning Object Engine. authoritative. Logical groups CLO-05. Quality findings associated with exact dependency.
- **Columns.** id (UUID, R), learner_id (UUID, R), dependency_id (UUID, R), finding_id (UUID, R).
- **Primary key.** PK029 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F080 learner_id → identity.learners (id) required, F081 learner_id, dependency_id → clo.source_dependencies (learner_id, id) required, F082 learner_id, finding_id → doc.quality_findings (learner_id, id) required
- **Unique rules.** U064 (learner_id, id). U065 (dependency_id, finding_id).
- **Row-local checks.** Required fields and typed reference scope still apply.
- **Application / coordination invariants.** Finding applies to exact source span/extraction. Active read also rechecks latest quality.
- **Lifecycle.** Remove affected linkage and withdraw dependencies.
- **Primary access patterns.** Reverse finding to content/obligation.

#### P030 — clo.blueprint_versions

- **Owner and kind.** Canonical Learning Object Engine. authoritative. Logical groups CLO-06. Own canonical blueprint guidance revision.
- **Columns.** id (UUID, R), learner_id (UUID, R), content_id (UUID, R), blueprint_key (UUID, R), revision (bigint, R), guidance (jsonb, R), readiness (text, R).
- **Primary key.** PK030 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F083 learner_id → identity.learners (id) required, F084 learner_id, content_id → clo.content_versions (learner_id, id) required
- **Unique rules.** U066 (learner_id, id). U067 (blueprint_key, revision).
- **Row-local checks.** C070 revision positive. C071 readiness in draft/ready/blocked/withdrawn.
- **Application / coordination invariants.** Publish only matching Assessment suitability for draft and current dependencies. Executable keys/rubrics stay Assessment-owned.
- **Lifecycle.** Withdraw/purge with content versions.
- **Primary access patterns.** Blueprint by CLO revision and readiness.

#### P031 — clo.blueprint_objectives

- **Owner and kind.** Canonical Learning Object Engine. authoritative. Logical groups CLO-06, CLO-04. Blueprint objective and evaluation-type guidance.
- **Columns.** id (UUID, R), learner_id (UUID, R), blueprint_id (UUID, R), objective_id (UUID, R), guidance_role (text, R), types (jsonb, R).
- **Primary key.** PK031 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F085 learner_id → identity.learners (id) required, F086 learner_id, blueprint_id → clo.blueprint_versions (learner_id, id) required, F087 learner_id, objective_id → clo.objective_versions (learner_id, id) required
- **Unique rules.** U068 (learner_id, id). U069 (blueprint_id, objective_id, guidance_role).
- **Row-local checks.** Required fields and typed reference scope still apply.
- **Application / coordination invariants.** Item types and concept mappings compatible with exact objective. Concept guidance derived from objective_concepts unless separately annotated within this association. Optional concept guidance uses exact blueprint concept association.
- **Lifecycle.** Remove on blueprint/objective withdrawal, no keys stored.
- **Primary access patterns.** Blueprint mapping lookup, reverse objective.

#### P032 — clo.compatibility_findings

- **Owner and kind.** Canonical Learning Object Engine. authoritative. Logical groups CLO-07. Compatibility/readiness review verdict.
- **Columns.** id (UUID, R), learner_id (UUID, R), revision (bigint, R), review_kind (text, R), verdict (text, R), reason (text, R), recorded_at (timestamptz, R), predecessor_id (UUID, O), review_key (text, R).
- **Primary key.** PK032 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F088 learner_id → identity.learners (id) required, F089 learner_id, predecessor_id → clo.compatibility_findings (learner_id, id) conditional/optional
- **Unique rules.** U070 (learner_id, id). U071 (learner_id, review_key, revision).
- **Row-local checks.** C072 revision positive. C073 verdict in compatible/incompatible/ready/blocked/withdrawn.
- **Application / coordination invariants.** Representation schema readability distinct from educational/access/scoring equivalence. Typed compared targets required.
- **Lifecycle.** Supersede findings and withdraw affected descendants. Purge source-linked review data.
- **Primary access patterns.** Compatibility by targets and effective review.

#### P033 — clo.compatibility_targets

- **Owner and kind.** Canonical Learning Object Engine. authoritative. Logical groups CLO-07. Typed comparison and review evidence links.
- **Columns.** id (UUID, R), learner_id (UUID, R), finding_id (UUID, R), content_id (UUID, O), objective_id (UUID, O), blueprint_id (UUID, O), suitability_id (UUID, O), access_finding_id (UUID, O), role (text, R).
- **Primary key.** PK033 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F090 learner_id → identity.learners (id) required, F091 learner_id, finding_id → clo.compatibility_findings (learner_id, id) required, F092 learner_id, content_id → clo.content_versions (learner_id, id) conditional/optional, F093 learner_id, objective_id → clo.objective_versions (learner_id, id) conditional/optional, F094 learner_id, blueprint_id → clo.blueprint_versions (learner_id, id) conditional/optional, F095 learner_id, suitability_id → assessment.suitability (learner_id, id) conditional/optional, F096 learner_id, access_finding_id → accessibility.findings (learner_id, id) conditional/optional
- **Unique rules.** U072 (learner_id, id). U073 (finding_id, content_id, objective_id, blueprint_id, suitability_id, access_finding_id, role) null-safe.
- **Row-local checks.** C074 exactly one typed target.
- **Application / coordination invariants.** Define compared version role(s), matched suitability for readiness and current access. No reverse mandatory published FK.
- **Lifecycle.** Remove target associations/finding when affected scope purged.
- **Primary access patterns.** Version review lookup, affected dependencies.

#### P108 — clo.blueprint_concepts

- **Owner and kind.** Canonical Learning Object Engine. authoritative. Logical groups CLO-06, CLO-03. Optional explicit concept guidance for an existing blueprint objective mapping.
- **Columns.** id (UUID, R), learner_id (UUID, R), blueprint_objective_id (UUID, R), concept_id (UUID, R), guidance (text, O).
- **Primary key.** PK108 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F355 learner_id → identity.learners (id) required, F356 learner_id, blueprint_objective_id → clo.blueprint_objectives (learner_id, id) required, F357 learner_id, concept_id → clo.concept_versions (learner_id, id) required
- **Unique rules.** U243 (learner_id, id). U244 (blueprint_objective_id, concept_id).
- **Row-local checks.** Required fields and typed reference scope still apply.
- **Application / coordination invariants.** Must match objective_concepts compatible mapping, no independently defined concept semantics.
- **Lifecycle.** Purge mapping with blueprint/objective/concept scope.
- **Primary access patterns.** Concept-specific blueprint guidance.

### 3.4 AI Teaching Engine

#### P034 — teaching.lessons

- **Owner and kind.** AI Teaching Engine. authoritative. Logical groups T-01. Owned lesson activity root.
- **Columns.** id (UUID, R), learner_id (UUID, R), initial_content_id (UUID, R), operation_id (UUID, R), state (text, R), current_revision_id (UUID, O), created_at (timestamptz, R).
- **Primary key.** PK034 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F097 learner_id → identity.learners (id) required, F098 learner_id, initial_content_id → clo.content_versions (learner_id, id) required, F099 learner_id, operation_id → runtime.operations (scope_learner_id, id) required, F100 learner_id, current_revision_id → teaching.lesson_versions (learner_id, id) conditional/optional
- **Unique rules.** U074 (learner_id, id). U075 (operation_id).
- **Row-local checks.** C075 state in pending/ready/failed/limited/revoked.
- **Application / coordination invariants.** Stable lesson independent of auth session, current revision pointer validated after child creation, source scope via content.
- **Lifecycle.** Revoke linked activity and purge dependent data.
- **Primary access patterns.** Owner lesson list and resume lookup.

#### P035 — teaching.lesson_versions

- **Owner and kind.** AI Teaching Engine. authoritative. Logical groups T-02. Verified structured lesson revision.
- **Columns.** id (UUID, R), learner_id (UUID, R), lesson_id (UUID, R), content_id (UUID, R), operation_id (UUID, R), revision (bigint, R), sequence_payload (jsonb, R), language (text, R), state (text, R), verified_at (timestamptz, O).
- **Primary key.** PK035 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F101 learner_id → identity.learners (id) required, F102 learner_id, lesson_id → teaching.lessons (learner_id, id) required, F103 learner_id, content_id → clo.content_versions (learner_id, id) required, F104 learner_id, operation_id → runtime.operations (scope_learner_id, id) required
- **Unique rules.** U076 (learner_id, id). U077 (lesson_id, revision). U078 (operation_id).
- **Row-local checks.** C076 revision positive. C077 language in English/Hindi/Hinglish. C078 state in candidate/published/withdrawn. C079 published requires verified_at.
- **Application / coordination invariants.** Sequence payload validated schema with stable step identifiers and source dependency links. No unverified provider result visible.
- **Lifecycle.** Withhold incompatible version, purge dependent source-linked history.
- **Primary access patterns.** Exact compatible published lesson content.

#### P036 — teaching.lesson_objectives

- **Owner and kind.** AI Teaching Engine. authoritative. Logical groups T-01, T-02. Selected initial or exact lesson-revision objective links.
- **Columns.** id (UUID, R), learner_id (UUID, R), lesson_id (UUID, R), lesson_version_id (UUID, O), objective_id (UUID, R), role (text, R).
- **Primary key.** PK036 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F105 learner_id → identity.learners (id) required, F106 learner_id, lesson_id → teaching.lessons (learner_id, id) required, F107 learner_id, lesson_version_id → teaching.lesson_versions (learner_id, id) conditional/optional, F108 learner_id, objective_id → clo.objective_versions (learner_id, id) required
- **Unique rules.** U079 (learner_id, id). U080 (lesson_id, lesson_version_id, objective_id, role) null-safe.
- **Row-local checks.** Required fields and typed reference scope still apply.
- **Application / coordination invariants.** Null version means initial selection. Version if present must belong to lesson. Validate compatible objective context.
- **Lifecycle.** Purge association with dependent lesson/objective.
- **Primary access patterns.** Objectives for start/resume/version.

#### P037 — teaching.lesson_events

- **Owner and kind.** AI Teaching Engine. authoritative. Logical groups T-03. Confirmed position and lesson-end facts.
- **Columns.** id (UUID, R), learner_id (UUID, R), lesson_version_id (UUID, R), lesson_id (UUID, R), operation_id (UUID, R), sequence_no (bigint, R), event_kind (text, R), step_ref (text, O), occurred_at (timestamptz, R).
- **Primary key.** PK037 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F109 learner_id → identity.learners (id) required, F110 learner_id, lesson_version_id → teaching.lesson_versions (learner_id, id) required, F111 learner_id, lesson_id → teaching.lessons (learner_id, id) required, F112 learner_id, operation_id → runtime.operations (scope_learner_id, id) required
- **Unique rules.** U081 (learner_id, id). U082 (operation_id). U083 (lesson_id, sequence_no). U084 (lesson_version_id), only when event_kind=end.
- **Row-local checks.** C080 sequence_no nonnegative. C081 event_kind in position/end. C082 position requires step_ref.
- **Application / coordination invariants.** Exact lesson and revision match, end event is Teaching fact not completion. Compatible progress resolution from facts.
- **Lifecycle.** Erase with lesson. Retain verified authorized position through reconnect.
- **Primary access patterns.** Latest confirmed position/end and progress fact lookup.

#### P038 — teaching.overrides

- **Owner and kind.** AI Teaching Engine. authoritative. Logical groups T-04. Lesson-level presentation effective version.
- **Columns.** id (UUID, R), learner_id (UUID, R), lesson_id (UUID, R), revision (bigint, R), preference_id (UUID, O), choice (jsonb, R), effective_at (timestamptz, R), superseded_at (timestamptz, O).
- **Primary key.** PK038 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F113 learner_id → identity.learners (id) required, F114 learner_id, lesson_id → teaching.lessons (learner_id, id) required, F115 learner_id, preference_id → identity.preferences (learner_id, id) conditional/optional
- **Unique rules.** U085 (learner_id, id). U086 (lesson_id, revision). U087 (lesson_id), only when superseded_at absent.
- **Row-local checks.** C083 revision positive.
- **Application / coordination invariants.** Allow only approved choices. No meaning/progress reset. Default reference optional.
- **Lifecycle.** Purge with lesson.
- **Primary access patterns.** Current overrides.

#### P039 — teaching.turns

- **Owner and kind.** AI Teaching Engine. authoritative. Logical groups T-05. Owned ordered distinct learner question.
- **Columns.** id (UUID, R), learner_id (UUID, R), lesson_id (UUID, R), operation_id (UUID, R), conversation_key (UUID, R), ordinal (bigint, R), question (text, R), status (text, R).
- **Primary key.** PK039 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F116 learner_id → identity.learners (id) required, F117 learner_id, lesson_id → teaching.lessons (learner_id, id) required, F118 learner_id, operation_id → runtime.operations (scope_learner_id, id) required
- **Unique rules.** U088 (learner_id, id). U089 (operation_id). U090 (lesson_id, conversation_key, ordinal).
- **Row-local checks.** C084 ordinal nonnegative.
- **Application / coordination invariants.** Each distinct question identity, scoped lesson and authorized history.
- **Lifecycle.** Source-dependent conversation/turn purge on deletion.
- **Primary access patterns.** Bounded ordered conversation.

#### P040 — teaching.reply_versions

- **Owner and kind.** AI Teaching Engine. authoritative. Logical groups T-05. Verified answer revision for a turn.
- **Columns.** id (UUID, R), learner_id (UUID, R), turn_id (UUID, R), lesson_version_id (UUID, O), operation_id (UUID, R), revision (bigint, R), answer (jsonb, O), state (text, R).
- **Primary key.** PK040 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F119 learner_id → identity.learners (id) required, F120 learner_id, turn_id → teaching.turns (learner_id, id) required, F121 learner_id, lesson_version_id → teaching.lesson_versions (learner_id, id) conditional/optional, F122 learner_id, operation_id → runtime.operations (scope_learner_id, id) required
- **Unique rules.** U091 (learner_id, id). U092 (turn_id, revision). U093 (operation_id).
- **Row-local checks.** C085 revision positive. C086 state in candidate/published/limited/withdrawn. C087 published requires answer and lesson_version_id.
- **Application / coordination invariants.** Same lesson current compatible revision and restricted context. Answer validation before publication.
- **Lifecycle.** Withdraw/purge linked response, retain authorized correction only.
- **Primary access patterns.** Turn outcome by operation/version.

#### P041 — teaching.citations

- **Owner and kind.** AI Teaching Engine. authoritative. Logical groups T-06. Typed lesson/reply citation and source dependency.
- **Columns.** id (UUID, R), learner_id (UUID, R), lesson_version_id (UUID, O), reply_version_id (UUID, O), objective_id (UUID, R), span_id (UUID, O), claim_kind (text, R), claim_ref (text, R), ordinal (bigint, R).
- **Primary key.** PK041 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F123 learner_id → identity.learners (id) required, F124 learner_id, lesson_version_id → teaching.lesson_versions (learner_id, id) conditional/optional, F125 learner_id, reply_version_id → teaching.reply_versions (learner_id, id) conditional/optional, F126 learner_id, objective_id → clo.objective_versions (learner_id, id) required, F127 learner_id, span_id → doc.spans (learner_id, id) conditional/optional
- **Unique rules.** U094 (learner_id, id). U095 (lesson_version_id, reply_version_id, objective_id, span_id, claim_ref, ordinal) null-safe.
- **Row-local checks.** C088 exactly one lesson_version_id/reply_version_id. C089 ordinal nonnegative. C090 claim_kind in source_supported/generated. C091 source_supported requires span_id.
- **Application / coordination invariants.** Typed owner target, exact source locator via span, same authorized objective/source context, complete dependency set.
- **Lifecycle.** Revoke dependent artifact if affected contribution cannot safely separate. Purge links.
- **Primary access patterns.** Citation by content revision and reverse source dependency.

#### P042 — teaching.activities

- **Owner and kind.** AI Teaching Engine. authoritative. Logical groups T-07. Learner revision or teaching correction activity.
- **Columns.** id (UUID, R), learner_id (UUID, R), lesson_id (UUID, R), lesson_version_id (UUID, O), choice_id (UUID, O), report_id (UUID, O), operation_id (UUID, R), activity_kind (text, R), activity_note (jsonb, O), occurred_at (timestamptz, R).
- **Primary key.** PK042 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F128 learner_id → identity.learners (id) required, F129 learner_id, lesson_id → teaching.lessons (learner_id, id) required, F130 learner_id, lesson_version_id → teaching.lesson_versions (learner_id, id) conditional/optional, F131 learner_id, choice_id → evidence.revision_choices (learner_id, id) conditional/optional, F132 learner_id, report_id → identity.privacy_requests (learner_id, id) conditional/optional, F133 learner_id, operation_id → runtime.operations (scope_learner_id, id) required
- **Unique rules.** U096 (learner_id, id). U097 (operation_id).
- **Row-local checks.** Required fields and typed reference scope still apply.
- **Application / coordination invariants.** Current lesson and learner choice if recommendation-directed, no automatic revision. Scoped review when correction.
- **Lifecycle.** Purge linked source activity. Retain independent eligible context only.
- **Primary access patterns.** Activity and revision choice results.

### 3.5 Assessment Engine

#### P043 — assessment.suitability

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-01. Matching blueprint and item suitability review.
- **Columns.** id (UUID, R), learner_id (UUID, R), blueprint_id (UUID, R), review_revision (bigint, R), verdict (text, R), reason (text, R), reviewed_at (timestamptz, R).
- **Primary key.** PK043 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F134 learner_id → identity.learners (id) required, F135 learner_id, blueprint_id → clo.blueprint_versions (learner_id, id) required
- **Unique rules.** U098 (learner_id, id). U099 (blueprint_id, review_revision).
- **Row-local checks.** C092 review_revision positive. C093 verdict in compatible/blocked/withdrawn.
- **Application / coordination invariants.** Exact draft context, return protected refs and limitation. CLO decides readiness without premature issuance.
- **Lifecycle.** Superseded/withdrawn review and scoped purge.
- **Primary access patterns.** Blueprint suitability by version.

#### P044 — assessment.suitability_targets

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-01. Typed objective/item/rubric/access evidence links for suitability.
- **Columns.** id (UUID, R), learner_id (UUID, R), suitability_id (UUID, R), objective_id (UUID, O), item_id (UUID, O), rubric_id (UUID, O), access_finding_id (UUID, O), role (text, R).
- **Primary key.** PK044 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F136 learner_id → identity.learners (id) required, F137 learner_id, suitability_id → assessment.suitability (learner_id, id) required, F138 learner_id, objective_id → clo.objective_versions (learner_id, id) conditional/optional, F139 learner_id, item_id → assessment.item_versions (learner_id, id) conditional/optional, F140 learner_id, rubric_id → assessment.rubric_versions (learner_id, id) conditional/optional, F141 learner_id, access_finding_id → accessibility.findings (learner_id, id) conditional/optional
- **Unique rules.** U100 (learner_id, id). U101 (suitability_id, objective_id, item_id, rubric_id, access_finding_id, role) null-safe.
- **Row-local checks.** C094 exactly one typed target.
- **Application / coordination invariants.** Matching blueprint/objective/access and compatible item/rubric reviewed. No key content in returned guidance.
- **Lifecycle.** Purge affected scope. Revalidate corrected rubric/item/access.
- **Primary access patterns.** Suitability reviewed target lookup.

#### P045 — assessment.item_versions

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-02. Executable formative item and independent version.
- **Columns.** id (UUID, R), learner_id (UUID, R), item_key (UUID, R), revision (bigint, R), prompt (text, R), item_type (text, R), difficulty_context (text, O), role_context (text, R), state (text, R).
- **Primary key.** PK045 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F142 learner_id → identity.learners (id) required
- **Unique rules.** U102 (learner_id, id). U103 (item_key, revision).
- **Row-local checks.** C095 revision positive. C096 item_type in MCQ/short_answer/conceptual. C097 state in candidate/eligible/withdrawn.
- **Application / coordination invariants.** Eligible item requires compatible blueprint/objective/source target links, equivalent access, scoring contract and freshness/exposure check. Keep hidden items restricted.
- **Lifecycle.** Supersede/withdraw and purge source-linked items.
- **Primary access patterns.** Authorized issue lookups by linked objective/blueprint and role.

#### P046 — assessment.item_choices

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-02. Ordered MCQ choice identity and display text.
- **Columns.** id (UUID, R), learner_id (UUID, R), item_id (UUID, R), ordinal (bigint, R), choice_text (text, R).
- **Primary key.** PK046 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F143 learner_id → identity.learners (id) required, F144 learner_id, item_id → assessment.item_versions (learner_id, id) required
- **Unique rules.** U104 (learner_id, id). U105 (item_id, ordinal).
- **Row-local checks.** C098 ordinal nonnegative.
- **Application / coordination invariants.** Item must be MCQ. Choice belongs to exact item revision. Do not publish key via choice data.
- **Lifecycle.** Remove with item, choice identities pinned by response.
- **Primary access patterns.** Issued choice list only.

#### P047 — assessment.item_targets

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-02. Item compatible blueprint, objective or source dependency mapping.
- **Columns.** id (UUID, R), learner_id (UUID, R), item_id (UUID, R), blueprint_id (UUID, O), objective_id (UUID, O), span_id (UUID, O), role (text, R).
- **Primary key.** PK047 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F145 learner_id → identity.learners (id) required, F146 learner_id, item_id → assessment.item_versions (learner_id, id) required, F147 learner_id, blueprint_id → clo.blueprint_versions (learner_id, id) conditional/optional, F148 learner_id, objective_id → clo.objective_versions (learner_id, id) conditional/optional, F149 learner_id, span_id → doc.spans (learner_id, id) conditional/optional
- **Unique rules.** U106 (learner_id, id). U107 (item_id, blueprint_id, objective_id, span_id, role) null-safe.
- **Row-local checks.** C099 exactly one typed target.
- **Application / coordination invariants.** Each usable item has compatible blueprint, objective/concept and validated source/access context. no held-back items in retrieval.
- **Lifecycle.** Invalidate dependent issuance on withdrawal. Purge exact links.
- **Primary access patterns.** Candidate selection by blueprint/objective. Reverse source invalidation.

#### P048 — assessment.rubric_versions

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-03. Protected executable key/rubric version.
- **Columns.** id (UUID, R), learner_id (UUID, R), item_id (UUID, R), revision (bigint, R), rubric_kind (text, R), key_choice_id (UUID, O), scoring_rules (jsonb, O), maximum_points (numeric, R), review_state (text, R).
- **Primary key.** PK048 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F150 learner_id → identity.learners (id) required, F151 learner_id, item_id → assessment.item_versions (learner_id, id) required, F152 learner_id, key_choice_id → assessment.item_choices (learner_id, id) conditional/optional
- **Unique rules.** U108 (learner_id, id). U109 (item_id, revision).
- **Row-local checks.** C100 revision positive. C101 maximum_points positive. C102 rubric_kind in key/rubric. C103 key requires key_choice_id. C104 rubric requires scoring_rules.
- **Application / coordination invariants.** Key choice must belong to exact MCQ item. Score deterministically. Restricted purpose and owner review.
- **Lifecycle.** Withdraw affected evaluation and purge source-linked key/rubric versions.
- **Primary access patterns.** Protected scoring basis exact version.

#### P049 — assessment.attempts

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-05. Owned attempt identity and issued context.
- **Columns.** id (UUID, R), learner_id (UUID, R), blueprint_id (UUID, R), lesson_id (UUID, O), operation_id (UUID, R), role (text, R), language (text, R), voluntary_mode (text, O), context_at (timestamptz, R), state (text, R).
- **Primary key.** PK049 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F153 learner_id → identity.learners (id) required, F154 learner_id, blueprint_id → clo.blueprint_versions (learner_id, id) required, F155 learner_id, lesson_id → teaching.lessons (learner_id, id) conditional/optional, F156 learner_id, operation_id → runtime.operations (scope_learner_id, id) required
- **Unique rules.** U110 (learner_id, id). U111 (operation_id).
- **Row-local checks.** C105 role in diagnostic/formative/following_lesson/practice/fresh_reassessment. C106 following_lesson requires lesson_id. C107 language in English/Hindi/Hinglish.
- **Application / coordination invariants.** Learner-owned compatible exact blueprint, following assessment relationship explicit. Distinct scope from login session.
- **Lifecycle.** Preserve authorized history and revoke/purge detailed scope. Summary separate.
- **Primary access patterns.** Owner attempt history and lesson context.

#### P050 — assessment.issuances

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-04. Issued occurrence and exposure identity.
- **Columns.** id (UUID, R), learner_id (UUID, R), attempt_id (UUID, R), item_id (UUID, R), rubric_id (UUID, R), ordinal (bigint, R), issued_at (timestamptz, R), exposure_context (jsonb, R), role (text, R).
- **Primary key.** PK050 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F157 learner_id → identity.learners (id) required, F158 learner_id, attempt_id → assessment.attempts (learner_id, id) required, F159 learner_id, item_id → assessment.item_versions (learner_id, id) required, F160 learner_id, rubric_id → assessment.rubric_versions (learner_id, id) required
- **Unique rules.** U112 (learner_id, id). U113 (attempt_id, ordinal).
- **Row-local checks.** C108 ordinal nonnegative.
- **Application / coordination invariants.** Issued item/rubric match exact versions, approved role and prior exposure. Later exposure facts in separate append-only exposure events.
- **Lifecycle.** Withdraw invalid items, retain authorized exposure history and purge upon source removal.
- **Primary access patterns.** Attempt issued items and learner prior item exposure.

#### P051 — assessment.exposure_events

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-04. Append-only permitted exposure/hint or access barrier evidence.
- **Columns.** id (UUID, R), learner_id (UUID, R), issuance_id (UUID, R), event_key (text, R), event_kind (text, R), occurred_at (timestamptz, R), context (jsonb, O).
- **Primary key.** PK051 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F161 learner_id → identity.learners (id) required, F162 learner_id, issuance_id → assessment.issuances (learner_id, id) required
- **Unique rules.** U114 (learner_id, id). U115 (issuance_id, event_key).
- **Row-local checks.** Required fields and typed reference scope still apply.
- **Application / coordination invariants.** Record known hint/solution/translation/feedback/access events. Preserve first independent response semantics, no arbitrary telemetry.
- **Lifecycle.** Purge linked scope, invalidation triggers eligible recompute.
- **Primary access patterns.** Exposure timeline per occurrence and freshness.

#### P052 — assessment.responses

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-06. Issued occurrence response revision.
- **Columns.** id (UUID, R), learner_id (UUID, R), issuance_id (UUID, R), revision (bigint, R), response_state (text, R), choice_id (UUID, O), answer_text (text, O), first_independent (boolean, R), responded_at (timestamptz, R), operation_id (UUID, R).
- **Primary key.** PK052 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F163 learner_id → identity.learners (id) required, F164 learner_id, issuance_id → assessment.issuances (learner_id, id) required, F165 learner_id, choice_id → assessment.item_choices (learner_id, id) conditional/optional, F166 learner_id, operation_id → runtime.operations (scope_learner_id, id) required
- **Unique rules.** U116 (learner_id, id). U117 (issuance_id, revision). U118 (operation_id). U119 (issuance_id), only when first_independent true.
- **Row-local checks.** C109 revision positive. C110 response_state in answered/skipped/unsure/unanswered. C111 answered requires exactly one choice_id or answer_text. C112 other states require neither.
- **Application / coordination invariants.** Select choice from exact issued MCQ. Written responses for permitted types. First independence established from exposure. No response edit after finish except permitted explicit correction context.
- **Lifecycle.** Preserve authorized response revisions, purge with attempt or source.
- **Primary access patterns.** Current response revision by issuance, first independent.

#### P053 — assessment.finishes

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-07. Single confirmed attempt submission or explicit finish.
- **Columns.** id (UUID, R), learner_id (UUID, R), attempt_id (UUID, R), operation_id (UUID, R), finish_kind (text, R), finished_at (timestamptz, R).
- **Primary key.** PK053 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F167 learner_id → identity.learners (id) required, F168 learner_id, attempt_id → assessment.attempts (learner_id, id) required, F169 learner_id, operation_id → runtime.operations (scope_learner_id, id) required
- **Unique rules.** U120 (learner_id, id). U121 (attempt_id). U122 (operation_id).
- **Row-local checks.** C113 finish_kind in submitted/explicit_finish.
- **Application / coordination invariants.** Freeze accepted response revision set concurrently. Evaluation intent durable in same transaction. Independent of score.
- **Lifecycle.** Irrevocable accepted fact under policy. Purge source-linked scope.
- **Primary access patterns.** Exact finish by attempt for progress and evaluation.

#### P054 — assessment.finish_responses

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-07, A-06. Immutable finished response snapshot membership.
- **Columns.** id (UUID, R), learner_id (UUID, R), finish_id (UUID, R), response_id (UUID, R), issuance_id (UUID, R).
- **Primary key.** PK054 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F170 learner_id → identity.learners (id) required, F171 learner_id, finish_id → assessment.finishes (learner_id, id) required, F172 learner_id, response_id → assessment.responses (learner_id, id) required, F173 learner_id, issuance_id → assessment.issuances (learner_id, id) required
- **Unique rules.** U123 (learner_id, id). U124 (response_id). U125 (finish_id, issuance_id).
- **Row-local checks.** Required fields and typed reference scope still apply.
- **Application / coordination invariants.** Same attempt and exact issuance/response match, one per occurrence. Allow empty/explicit skipped finish as PRD permits.
- **Lifecycle.** Purge snapshot links with attempt.
- **Primary access patterns.** Snapshot by finish for scoring.

#### P055 — assessment.evaluations

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-08. Authoritative evaluation revision and valid outcome.
- **Columns.** id (UUID, R), learner_id (UUID, R), response_id (UUID, R), finish_id (UUID, R), rubric_id (UUID, O), operation_id (UUID, R), revision (bigint, R), outcome (text, R), awarded_points (numeric, O), maximum_points (numeric, O), rationale (jsonb, O), state (text, R), task_basis_id (UUID, O).
- **Primary key.** PK055 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F174 learner_id → identity.learners (id) required, F175 learner_id, response_id → assessment.responses (learner_id, id) required, F176 learner_id, finish_id → assessment.finishes (learner_id, id) required, F177 learner_id, rubric_id → assessment.rubric_versions (learner_id, id) conditional/optional, F178 learner_id, operation_id → runtime.operations (scope_learner_id, id) required, F179 task_basis_id → spend.task_bases (id) conditional/optional
- **Unique rules.** U126 (learner_id, id). U127 (response_id, revision). U128 (operation_id). U129 (response_id), only when state=current.
- **Row-local checks.** C114 revision positive. C115 outcome in correct/partial/incorrect/uncertain/invalid/unanswered. C116 state in current/suspended/superseded/withdrawn. C117 points both present or both absent. C118 present implies positive maximum, awarded within zero and maximum. C119 uncertain/invalid/unanswered require absent points. C120 correct/partial/incorrect require points and rubric_id.
- **Application / coordination invariants.** Finish must include same response snapshot. Deterministic MCQ exact key and rubric meaning, task version if external. Normalized score derived from points/max. Corrected result new revision. No stale reactivation.
- **Lifecycle.** Preserve authorized trace and withdrawal. Physical purge linked detailed history.
- **Primary access patterns.** Exact authoritative current result, scoring/review history.

#### P056 — assessment.feedback_versions

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-09. Verified explanation and released feedback revision.
- **Columns.** id (UUID, R), learner_id (UUID, R), evaluation_id (UUID, R), revision (bigint, R), language (text, R), explanation (jsonb, R), source_context (jsonb, O), state (text, R), released_at (timestamptz, O).
- **Primary key.** PK056 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F180 learner_id → identity.learners (id) required, F181 learner_id, evaluation_id → assessment.evaluations (learner_id, id) required
- **Unique rules.** U130 (learner_id, id). U131 (evaluation_id, revision).
- **Row-local checks.** C121 revision positive. C122 language in English/Hindi/Hinglish. C123 state in candidate/released/withdrawn. C124 released requires released_at.
- **Application / coordination invariants.** Owner verifies allowed solution exposure, meaning/source via typed source links. Source_context only generated labels/uncertainty, not authoritative IDs.
- **Lifecycle.** Withdraw dependent invalid feedback. Purge with detailed attempt.
- **Primary access patterns.** Authorized feedback by evaluation revision.

#### P057 — assessment.feedback_sources

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-09. Exact feedback source dependencies.
- **Columns.** id (UUID, R), learner_id (UUID, R), feedback_id (UUID, R), span_id (UUID, R), role (text, R).
- **Primary key.** PK057 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F182 learner_id → identity.learners (id) required, F183 learner_id, feedback_id → assessment.feedback_versions (learner_id, id) required, F184 learner_id, span_id → doc.spans (learner_id, id) required
- **Unique rules.** U132 (learner_id, id). U133 (feedback_id, span_id, role).
- **Row-local checks.** Required fields and typed reference scope still apply.
- **Application / coordination invariants.** If source claim, validate exact authorized span, locator and objective. Preserve uncertainty label otherwise.
- **Lifecycle.** Remove affected feedback dependency and withdraw unsafe feedback.
- **Primary access patterns.** Reverse source to feedback.

#### P058 — assessment.corrections

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-10. Review/invalidation fact and correction disposition.
- **Columns.** id (UUID, R), learner_id (UUID, R), operation_id (UUID, R), report_id (UUID, O), reason (text, R), disposition (text, R), recorded_at (timestamptz, R).
- **Primary key.** PK058 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F185 learner_id → identity.learners (id) required, F186 learner_id, operation_id → runtime.operations (scope_learner_id, id) required, F187 learner_id, report_id → identity.privacy_requests (learner_id, id) conditional/optional
- **Unique rules.** U134 (learner_id, id). U135 (operation_id).
- **Row-local checks.** C125 disposition in suspended/withdrawn/superseded/corrected.
- **Application / coordination invariants.** Only Assessment authorized reviewer or dependency withdrawal, old result cannot override. Commit withdrawal and durable downstream intent.
- **Lifecycle.** Retain authorized correction context then purge detailed linked scope.
- **Primary access patterns.** Correction status and affected target traversal.

#### P059 — assessment.correction_targets

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-10. Typed exact correction targets/optional replacement.
- **Columns.** id (UUID, R), learner_id (UUID, R), correction_id (UUID, R), item_id (UUID, O), rubric_id (UUID, O), attempt_id (UUID, O), evaluation_id (UUID, O), role (text, R).
- **Primary key.** PK059 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F188 learner_id → identity.learners (id) required, F189 learner_id, correction_id → assessment.corrections (learner_id, id) required, F190 learner_id, item_id → assessment.item_versions (learner_id, id) conditional/optional, F191 learner_id, rubric_id → assessment.rubric_versions (learner_id, id) conditional/optional, F192 learner_id, attempt_id → assessment.attempts (learner_id, id) conditional/optional, F193 learner_id, evaluation_id → assessment.evaluations (learner_id, id) conditional/optional
- **Unique rules.** U136 (learner_id, id). U137 (correction_id, item_id, rubric_id, attempt_id, evaluation_id, role) null-safe.
- **Row-local checks.** C126 exactly one typed target.
- **Application / coordination invariants.** Typed prior/replacement context, at least one affected target, replacement linked only validated. No reverse mandatory FK.
- **Lifecycle.** Remove target and linked correction on purge.
- **Primary access patterns.** Reverse affected item/rubric/attempt/result.

#### P060 — assessment.retired_summaries

- **Owner and kind.** Assessment Engine. authoritative. Logical groups A-11. Explicit inactive minimal attempt summary separate from source data.
- **Columns.** id (UUID, R), learner_id (UUID, R), decision_id (UUID, R), retired_attempt_ref (UUID, O), retired_version_ref (UUID, O), attempt_date (date, R), attempt_type (text, R), aggregate_score (numeric, O), scorable_count (bigint, R), skipped_count (bigint, R), uncertain_count (bigint, R), invalidated_count (bigint, R), inactive (boolean, R), summary_key (text, R), fence_key (UUID, R).
- **Primary key.** PK060 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F194 learner_id → identity.learners (id) required, F195 learner_id, decision_id → identity.deletion_decisions (scope_learner_id, id) required, F196 learner_id, fence_key → identity.access_fences (scope_learner_id, scope_key) required
- **Unique rules.** U138 (learner_id, id). U139 (decision_id, retired_attempt_ref, retired_version_ref) null-safe, only when retired_attempt_ref present (nulls not distinct). U140 (decision_id, summary_key).
- **Row-local checks.** C127 inactive true. C128 counts nonnegative. C129 scorable_count zero implies aggregate_score absent. C130 aggregate_score if present between zero and one (normalized representation proposal). C253 scorable_count positive requires aggregate_score.
- **Application / coordination invariants.** Only explicit material-history choice, snapshot allowed fields from authorized history before irrevocable coordination. Stable unique summary result key when opaque identifiers unnecessary handled by publication guard, not extra source link. No live material/attempt FK. The summary_key is a necessary opaque idempotent effect key, never a live detailed attempt reference. Own separately scoped summary fence permits only the authorized retained inactive summary, still under account fence.
- **Lifecycle.** Separately delete or expire. Account removal every summary. Never active evidence/personalization.
- **Primary access patterns.** Owner inactive history/export only.

### 3.6 Learning Evidence Engine

#### P061 — evidence.observations

- **Owner and kind.** Learning Evidence Engine. derived. Logical groups LE-01. Eligible derived outcome reference and disposition.
- **Columns.** id (UUID, R), learner_id (UUID, R), evaluation_id (UUID, R), objective_id (UUID, R), derivation_revision (bigint, R), eligibility (text, R), reason (text, O), observed_at (timestamptz, R), is_current (boolean, R).
- **Primary key.** PK061 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F197 learner_id → identity.learners (id) required, F198 learner_id, evaluation_id → assessment.evaluations (learner_id, id) required, F199 learner_id, objective_id → clo.objective_versions (learner_id, id) required
- **Unique rules.** U141 (learner_id, id). U142 (evaluation_id, objective_id, derivation_revision). U143 (evaluation_id, objective_id), only when is_current true.
- **Row-local checks.** C131 derivation_revision positive. C132 eligibility in eligible/unknown/withdrawn.
- **Application / coordination invariants.** No stored independent score. Use current valid authoritative evaluation and exact compatible objective. Deduplicate fact and projection effect.
- **Lifecycle.** Suppress/recalculate on withdrawal and purge deleted contributions.
- **Primary access patterns.** Current observation by objective/evaluation.

#### P062 — evidence.observation_concepts

- **Owner and kind.** Learning Evidence Engine. derived. Logical groups LE-01, CLO-03. Mapped scoped concept for observation.
- **Columns.** id (UUID, R), learner_id (UUID, R), observation_id (UUID, R), concept_id (UUID, R).
- **Primary key.** PK062 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F200 learner_id → identity.learners (id) required, F201 learner_id, observation_id → evidence.observations (learner_id, id) required, F202 learner_id, concept_id → clo.concept_versions (learner_id, id) required
- **Unique rules.** U144 (learner_id, id). U145 (observation_id, concept_id).
- **Row-local checks.** Required fields and typed reference scope still apply.
- **Application / coordination invariants.** Concept mapping verified against objective and current sources, no cross-owner association.
- **Lifecycle.** Remove affected memberships and rebuild surviving concept state.
- **Primary access patterns.** Concept evidence contributions.

#### P063 — evidence.topic_progress

- **Owner and kind.** Learning Evidence Engine. derived. Logical groups LE-02. Current topic progress independent of score eligibility.
- **Columns.** id (UUID, R), learner_id (UUID, R), topic_id (UUID, R), content_id (UUID, O), state (text, R), end_event_id (UUID, O), finish_id (UUID, O), derivation_revision (bigint, R), dirty (boolean, R), updated_at (timestamptz, R).
- **Primary key.** PK063 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F203 learner_id → identity.learners (id) required, F204 learner_id, topic_id → clo.topics (learner_id, id) required, F205 learner_id, content_id → clo.content_versions (learner_id, id) conditional/optional, F206 learner_id, end_event_id → teaching.lesson_events (learner_id, id) conditional/optional, F207 learner_id, finish_id → assessment.finishes (learner_id, id) conditional/optional
- **Unique rules.** U146 (learner_id, id). U147 (learner_id, topic_id).
- **Row-local checks.** C133 state in not_started/started/completed. C134 completed requires end_event_id and finish_id. C135 derivation_revision positive.
- **Application / coordination invariants.** Both facts from same compatible lesson/following assessment, no score criterion, not reversed by evidence withdrawal alone. Additional evidence history through authoritative facts not duplicate completed states.
- **Lifecycle.** Remove active progress on material deletion, recompute current authorized state.
- **Primary access patterns.** Learner topic dashboard and lesson resume context.

#### P064 — evidence.concept_states

- **Owner and kind.** Learning Evidence Engine. derived. Logical groups LE-03. Current scoped concept evidence projection.
- **Columns.** id (UUID, R), learner_id (UUID, R), concept_id (UUID, R), state (text, R), derivation_revision (bigint, R), dirty (boolean, R), conflict (boolean, R), updated_at (timestamptz, R).
- **Primary key.** PK064 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F208 learner_id → identity.learners (id) required, F209 learner_id, concept_id → clo.concept_versions (learner_id, id) required
- **Unique rules.** U148 (learner_id, id). U149 (learner_id, concept_id).
- **Row-local checks.** C136 state in unknown/needs_review/evidence_of_understanding. C137 derivation_revision positive.
- **Application / coordination invariants.** Use only eligible current supporting observations, no independent grading or retired summary. Unknown when none.
- **Lifecycle.** Suppress dirty before recompute from independent surviving evidence.
- **Primary access patterns.** Concept state per learner and review need.

#### P065 — evidence.recommendations

- **Owner and kind.** Learning Evidence Engine. derived. Logical groups LE-04. Tentative explainable recommendation and target context.
- **Columns.** id (UUID, R), learner_id (UUID, R), concept_id (UUID, O), objective_id (UUID, O), recommendation_key (UUID, R), revision (bigint, R), rationale (text, R), disposition (text, R), priority (bigint, O), dirty (boolean, R), is_current (boolean, R).
- **Primary key.** PK065 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F210 learner_id → identity.learners (id) required, F211 learner_id, concept_id → clo.concept_versions (learner_id, id) conditional/optional, F212 learner_id, objective_id → clo.objective_versions (learner_id, id) conditional/optional
- **Unique rules.** U150 (learner_id, id). U151 (recommendation_key, revision). U152 (recommendation_key), only when is_current true.
- **Row-local checks.** C138 revision positive. C139 concept_id or objective_id required. C140 disposition in current/withdrawn/superseded/insufficient.
- **Application / coordination invariants.** Gap rationale needs eligible support, unknown is not confirmed failure. Learner-controlled action remains separate.
- **Lifecycle.** Withdraw and recompute on support deletion or invalidation.
- **Primary access patterns.** Current recommendation and owned prioritized display.

#### P066 — evidence.support_links

- **Owner and kind.** Learning Evidence Engine. derived. Logical groups LE-03, LE-04. Typed support observation association for projection/recommendation.
- **Columns.** id (UUID, R), learner_id (UUID, R), concept_state_id (UUID, O), recommendation_id (UUID, O), observation_id (UUID, R), role (text, R).
- **Primary key.** PK066 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F213 learner_id → identity.learners (id) required, F214 learner_id, concept_state_id → evidence.concept_states (learner_id, id) conditional/optional, F215 learner_id, recommendation_id → evidence.recommendations (learner_id, id) conditional/optional, F216 learner_id, observation_id → evidence.observations (learner_id, id) required
- **Unique rules.** U153 (learner_id, id). U154 (concept_state_id, recommendation_id, observation_id, role) null-safe.
- **Row-local checks.** C141 exactly one concept_state_id/recommendation_id.
- **Application / coordination invariants.** Verify compatible same-owner eligible observation and current derived revision as parent changes. Support link set replaced under projection lock.
- **Lifecycle.** Remove ineligible links and suppress dependent states. No retired summary link.
- **Primary access patterns.** Reverse observation-to-projection dependency.

#### P067 — evidence.revision_choices

- **Owner and kind.** Learning Evidence Engine. authoritative. Logical groups LE-05. Actual learner-controlled recommendation choice.
- **Columns.** id (UUID, R), learner_id (UUID, R), recommendation_id (UUID, O), operation_id (UUID, R), choice_kind (text, R), chosen_at (timestamptz, R).
- **Primary key.** PK067 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F217 learner_id → identity.learners (id) required, F218 learner_id, recommendation_id → evidence.recommendations (learner_id, id) conditional/optional, F219 learner_id, operation_id → runtime.operations (scope_learner_id, id) required
- **Unique rules.** U155 (learner_id, id). U156 (operation_id).
- **Row-local checks.** C142 choice_kind in accept/dismiss/alternate/reassess.
- **Application / coordination invariants.** Recommendation optional for alternate, if provided current authorized rationale. Actual choice not automatically inferred.
- **Lifecycle.** Purge affected scope, independent learner actions remain only if still authorized.
- **Primary access patterns.** Recent learner choice and specific recommendation outcome.

#### P068 — evidence.choice_assessments

- **Owner and kind.** Learning Evidence Engine. derived. Logical groups LE-05. Later reassessment association to learner revision choice.
- **Columns.** id (UUID, R), learner_id (UUID, R), choice_id (UUID, R), attempt_id (UUID, R), role (text, R).
- **Primary key.** PK068 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F220 learner_id → identity.learners (id) required, F221 learner_id, choice_id → evidence.revision_choices (learner_id, id) required, F222 learner_id, attempt_id → assessment.attempts (learner_id, id) required
- **Unique rules.** U157 (learner_id, id). U158 (choice_id, attempt_id, role).
- **Row-local checks.** Required fields and typed reference scope still apply.
- **Application / coordination invariants.** Later owned attempt linked when available. Teaching activities refer choice directly, no reverse required pointer.
- **Lifecycle.** Remove on either scoped withdrawal, avoid mandatory cycle.
- **Primary access patterns.** Choice outcome and linked fresh attempt.

#### P069 — evidence.measurement_pairs

- **Owner and kind.** Learning Evidence Engine. derived. Logical groups LE-06. Scoped comparable learner/objective pair context.
- **Columns.** id (UUID, R), learner_id (UUID, R), objective_id (UUID, R), protocol_ref (text, R), consent_id (UUID, O), window_ref (text, R), inclusion_state (text, R), exclusion_reason (text, O), revision (bigint, R), is_current (boolean, R).
- **Primary key.** PK069 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F223 learner_id → identity.learners (id) required, F224 learner_id, objective_id → clo.objective_versions (learner_id, id) required, F225 learner_id, consent_id → identity.consent_choices (learner_id, id) conditional/optional
- **Unique rules.** U159 (learner_id, id). U160 (learner_id, objective_id, protocol_ref, window_ref, revision). U161 (learner_id, objective_id, protocol_ref, window_ref), only when is_current true.
- **Row-local checks.** C143 revision positive. C144 inclusion_state in eligible/excluded/incomplete/withdrawn. C145 noneligible requires exclusion_reason.
- **Application / coordination invariants.** Approved cohort/window/measurement protocol, current consent for research. Measure matched item components with independent comparable contexts.
- **Lifecycle.** Withdraw/recompute on source/consent/invalidity. Delete identifiable/pseudonymous data.
- **Primary access patterns.** Eligible pair and reason by learner/objective/window.

#### P070 — evidence.pair_matches

- **Owner and kind.** Learning Evidence Engine. derived. Logical groups LE-06. Exact pre/post item evaluation match components.
- **Columns.** id (UUID, R), learner_id (UUID, R), pair_id (UUID, R), match_no (bigint, R), pre_evaluation_id (UUID, O), post_evaluation_id (UUID, O), pre_observation_id (UUID, O), post_observation_id (UUID, O), inclusion_state (text, R), reason (text, O).
- **Primary key.** PK070 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F226 learner_id → identity.learners (id) required, F227 learner_id, pair_id → evidence.measurement_pairs (learner_id, id) required, F228 learner_id, pre_evaluation_id → assessment.evaluations (learner_id, id) conditional/optional, F229 learner_id, post_evaluation_id → assessment.evaluations (learner_id, id) conditional/optional, F230 learner_id, pre_observation_id → evidence.observations (learner_id, id) conditional/optional, F231 learner_id, post_observation_id → evidence.observations (learner_id, id) conditional/optional
- **Unique rules.** U162 (learner_id, id). U163 (pair_id, match_no). U164 (pair_id, pre_evaluation_id), only when present. U165 (pair_id, post_evaluation_id), only when present.
- **Row-local checks.** C146 match_no nonnegative. C147 eligible requires both evaluations. C148 pre and post differ if both present. C149 excluded/incomplete/withdrawn require reason. C250 inclusion_state in eligible/excluded/incomplete/withdrawn.
- **Application / coordination invariants.** Exact same learner/objective approved comparable first independent pre/post. Ensure no duplicate pair contribution across effective report versions, exposure and current validity. Read points/max from authoritative evaluations.
- **Lifecycle.** Withdraw/rebuild affected match links. No missing-as-zero or retired summary.
- **Primary access patterns.** Matched items by pair, reverse evaluation/observation invalidation.

#### P071 — evidence.recalculations

- **Owner and kind.** Learning Evidence Engine. technical. Logical groups LE-07. Scoped dirty/withdrawal effect and target references.
- **Columns.** id (UUID, R), learner_id (UUID, R), fact_id (UUID, R), derivation_revision (bigint, R), progress_id (UUID, O), concept_state_id (UUID, O), recommendation_id (UUID, O), pair_id (UUID, O), observation_id (UUID, O), state (text, R).
- **Primary key.** PK071 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F232 learner_id → identity.learners (id) required, F233 learner_id, fact_id → runtime.outbox_events (scope_learner_id, id) required, F234 learner_id, progress_id → evidence.topic_progress (learner_id, id) conditional/optional, F235 learner_id, concept_state_id → evidence.concept_states (learner_id, id) conditional/optional, F236 learner_id, recommendation_id → evidence.recommendations (learner_id, id) conditional/optional, F237 learner_id, pair_id → evidence.measurement_pairs (learner_id, id) conditional/optional, F238 learner_id, observation_id → evidence.observations (learner_id, id) conditional/optional
- **Unique rules.** U166 (learner_id, id). U167 (fact_id, progress_id, concept_state_id, recommendation_id, pair_id, observation_id, derivation_revision) null-safe.
- **Row-local checks.** C150 exactly one typed target. C151 derivation_revision positive. C152 state in dirty/suppressed/rebuilt.
- **Application / coordination invariants.** Apply only current fact/effect. Suppress until rebuilt, never restore older withdrawal.
- **Lifecycle.** Target removal/invalidations tracked through owner workflow. Purge scope-linked context.
- **Primary access patterns.** Pending recalculation and fact dedup.

#### P072 — evidence.pilot_reports

- **Owner and kind.** Learning Evidence Engine. derived. Logical groups LE-08, LE-09. Approved aggregate run/window and result snapshot.
- **Columns.** id (UUID, R), protocol_ref (text, R), cohort_ref (text, R), window_start (timestamptz, R), window_end (timestamptz, R), revision (bigint, R), purpose (text, R), metrics (jsonb, R), state (text, R), nonidentifiable (boolean, R).
- **Primary key.** PK072 (id).
- **Ownership path.** Approved global/policy/aggregate or recovery purpose, no default learner-content entitlement.
- **Foreign keys.** No live FK proposed for this root or independent/opaque scope.
- **Unique rules.** U168 (protocol_ref, cohort_ref, window_start, window_end, revision, purpose).
- **Row-local checks.** C153 window_end after window_start. C154 revision positive.
- **Application / coordination invariants.** Only approved scope/consent query. Counts enrol/consent/start/assess/eligible/missing, learner-weighted gain and separate cycle/pair cost. JSONB derived aggregate with schema review, no identifiable payload or duplication of authoritative facts. Nonidentifiability needs approved review, not flag assertion.
- **Lifecycle.** Withdraw/recompute identifiable/pseudonymous report on changes. Only genuinely nonidentifiable previously produced aggregate retained if approved.
- **Primary access patterns.** Approved cohort/window aggregate read and re-run.

#### P073 — evidence.cycle_milestones

- **Owner and kind.** Learning Evidence Engine. derived. Logical groups LE-09. Minimal approved engagement membership evidence.
- **Columns.** id (UUID, R), learner_id (UUID, R), lesson_id (UUID, R), finish_id (UUID, O), feedback_id (UUID, O), recommendation_id (UUID, O), choice_id (UUID, O), milestone_kind (text, R), milestone_key (text, R), occurred_at (timestamptz, R).
- **Primary key.** PK073 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F239 learner_id → identity.learners (id) required, F240 learner_id, lesson_id → teaching.lessons (learner_id, id) required, F241 learner_id, finish_id → assessment.finishes (learner_id, id) conditional/optional, F242 learner_id, feedback_id → assessment.feedback_versions (learner_id, id) conditional/optional, F243 learner_id, recommendation_id → evidence.recommendations (learner_id, id) conditional/optional, F244 learner_id, choice_id → evidence.revision_choices (learner_id, id) conditional/optional
- **Unique rules.** U169 (learner_id, id). U170 (lesson_id, milestone_key).
- **Row-local checks.** C155 milestone_kind in start/assessment_reached/feedback_reviewed/recommendation_viewed/recommendation_acted.
- **Application / coordination invariants.** Record approved factual engagement context. Feedback existence not evidence of review, recommendation existence not view. Assert required corresponding target per milestone kind. Cost association query through approved scope/window, not a stored ledger.
- **Lifecycle.** Withdraw/delete identifiable scope and recompute denominator. No retained summary.
- **Primary access patterns.** Approved cycle membership and scoped reporting.

### 3.7 Accessibility Layer

#### P074 — accessibility.representations

- **Owner and kind.** Accessibility Layer. authoritative. Logical groups AC-01, AC-03, AC-04, AC-06. Versioned accessible derivative envelope including translation narration/static text.
- **Columns.** id (UUID, R), learner_id (UUID, R), representation_key (UUID, R), revision (bigint, R), kind (text, R), source_representation_id (UUID, O), span_id (UUID, O), interpretation_id (UUID, O), content_id (UUID, O), lesson_version_id (UUID, O), reply_id (UUID, O), item_id (UUID, O), feedback_id (UUID, O), issuance_id (UUID, O), object_id (UUID, O), operation_id (UUID, R), language (text, R), task_basis_id (UUID, O), semantic_payload (jsonb, O), status (text, R).
- **Primary key.** PK074 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F245 learner_id → identity.learners (id) required, F246 learner_id, source_representation_id → accessibility.representations (learner_id, id) conditional/optional, F247 learner_id, span_id → doc.spans (learner_id, id) conditional/optional, F248 learner_id, interpretation_id → doc.interpretations (learner_id, id) conditional/optional, F249 learner_id, content_id → clo.content_versions (learner_id, id) conditional/optional, F250 learner_id, lesson_version_id → teaching.lesson_versions (learner_id, id) conditional/optional, F251 learner_id, reply_id → teaching.reply_versions (learner_id, id) conditional/optional, F252 learner_id, item_id → assessment.item_versions (learner_id, id) conditional/optional, F253 learner_id, feedback_id → assessment.feedback_versions (learner_id, id) conditional/optional, F254 learner_id, issuance_id → assessment.issuances (learner_id, id) conditional/optional, F255 learner_id, object_id → runtime.object_versions (scope_learner_id, id) conditional/optional, F256 learner_id, operation_id → runtime.operations (scope_learner_id, id) required, F257 task_basis_id → spend.task_bases (id) conditional/optional
- **Unique rules.** U171 (learner_id, id). U172 (representation_key, revision). U173 (operation_id).
- **Row-local checks.** C156 revision positive. C157 kind in semantic/translation/narration/static_text. C158 exactly one primary content target. C159 translation/narration/static_text requires source_representation_id. C160 static_text requires lesson_version_id. C161 ready narration/static_text requires object_id. C162 language in English/Hindi/Hinglish.
- **Application / coordination invariants.** Owner primary target exact revision, source representation must match owner target/context. Validate semantic payload, timing/equivalence and item exposure before use. Static UTF-8 private object separate from account export. Parent representation staged/published earlier, no required cycle.
- **Lifecycle.** Withdraw/purge linked derivatives and server objects. Independent validated text remains available when audio fails. Local downloaded copies outside custody.
- **Primary access patterns.** Current representation by owner/version/kind, authorized object download.

#### P075 — accessibility.findings

- **Owner and kind.** Accessibility Layer. authoritative. Logical groups AC-02. Accessibility and semantic equivalence finding.
- **Columns.** id (UUID, R), learner_id (UUID, R), representation_id (UUID, O), item_id (UUID, O), objective_id (UUID, O), lesson_version_id (UUID, O), interpretation_id (UUID, O), revision (bigint, R), verdict (text, R), reason (text, R), recorded_at (timestamptz, R), review_key (text, R).
- **Primary key.** PK075 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F258 learner_id → identity.learners (id) required, F259 learner_id, representation_id → accessibility.representations (learner_id, id) conditional/optional, F260 learner_id, item_id → assessment.item_versions (learner_id, id) conditional/optional, F261 learner_id, objective_id → clo.objective_versions (learner_id, id) conditional/optional, F262 learner_id, lesson_version_id → teaching.lesson_versions (learner_id, id) conditional/optional, F263 learner_id, interpretation_id → doc.interpretations (learner_id, id) conditional/optional
- **Unique rules.** U174 (learner_id, id). U175 (learner_id, review_key, revision).
- **Row-local checks.** C163 revision positive. C164 at least one target. C165 verdict in equivalent/limited/blocked/withdrawn.
- **Application / coordination invariants.** Typed targets must agree on related authorized scope, can review before candidate representation. Owner decides readiness and Assessment withholding.
- **Lifecycle.** Supersede findings, propagate owner withdrawal and purge linked scope.
- **Primary access patterns.** Equivalence by typed target/current review.

#### P076 — accessibility.caption_text_units

- **Owner and kind.** Accessibility Layer. authoritative. Logical groups AC-05. Independent transcript or ordered caption segments.
- **Columns.** id (UUID, R), learner_id (UUID, R), narration_id (UUID, R), version (bigint, R), unit_kind (text, R), ordinal (bigint, R), text (text, R), start_time (numeric, O), end_time (numeric, O), status (text, R).
- **Primary key.** PK076 (id).
- **Ownership path.** Required learner_id, owner FK and scoped references below. Current Identity fence and domain checks.
- **Foreign keys.** F264 learner_id → identity.learners (id) required, F265 learner_id, narration_id → accessibility.representations (learner_id, id) required
- **Unique rules.** U176 (learner_id, id). U177 (narration_id, version, unit_kind, ordinal). U178 (narration_id, version), only when unit_kind=transcript.
- **Row-local checks.** C166 version positive. C167 ordinal nonnegative. C168 unit_kind in transcript/caption. C169 caption needs start_time/end_time with nonnegative start and end after start. C170 transcript timing absent.
- **Application / coordination invariants.** Parent must narration kind. Version aligns exact approved text/audio and complete independent transcript, captions validated for timing/meaning.
- **Lifecycle.** Withdraw incompatible units and purge narration dependency.
- **Primary access patterns.** Ordered caption segments or one independent transcript.

### 3.8 Shared execution and object infrastructure

#### P078 — runtime.object_versions

- **Owner and kind.** Shared execution and object infrastructure. technical. Logical groups INF-01. Exact private object/version reference and lifecycle gate.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), store_scope (text, R), object_ref (text, R), object_version (text, R), integrity_digest (text, O), origin_operation_id (UUID, O), owner_domain (text, R), purpose (text, R), state (text, R), cleanup_fenced (boolean, R).
- **Primary key.** PK078 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F266 origin_operation_id → runtime.operations (id) conditional/optional, F267 scope_learner_id, origin_operation_id → runtime.operations (scope_learner_id, id) conditional/optional
- **Unique rules.** U180 (scope_learner_id, id). U181 (store_scope, object_ref, object_version).
- **Row-local checks.** C174 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C175 state in staged/promoted/published/cleanup_pending/removed/unknown.
- **Application / coordination invariants.** Bytes private external store. Scope matches owner, object ref never grants access. Commit exact attachment eligibility and cleanup fence transactionally with owner publication.
- **Lifecycle.** Remove exact versions, scrub private reference according to approved lifecycle. Pending not complete.
- **Primary access patterns.** Exact object lookup, candidate cleanup and live reference check.

#### P079 — runtime.artifact_effects

- **Owner and kind.** Shared execution and object infrastructure. technical. Logical groups INF-02. Candidate stage/promotion/cleanup effect.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), object_id (UUID, R), operation_id (UUID, O), claim_id (UUID, O), purge_id (UUID, O), effect_kind (text, R), effect_key (text, R), state (text, R), verification (jsonb, O).
- **Primary key.** PK079 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F268 object_id → runtime.object_versions (id) required, F269 scope_learner_id, object_id → runtime.object_versions (scope_learner_id, id) conditional/optional, F270 operation_id → runtime.operations (id) conditional/optional, F271 scope_learner_id, operation_id → runtime.operations (scope_learner_id, id) conditional/optional, F272 claim_id → runtime.job_claims (id) conditional/optional, F273 scope_learner_id, claim_id → runtime.job_claims (scope_learner_id, id) conditional/optional, F274 purge_id → recovery.purge_obligations (id) conditional/optional, F275 scope_learner_id, purge_id → recovery.purge_obligations (scope_learner_id, id) conditional/optional
- **Unique rules.** U182 (scope_learner_id, id). U183 (object_id, effect_key).
- **Row-local checks.** C176 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C177 effect_kind in stage/promote/cleanup. C178 state in pending/verified/unknown/failed.
- **Application / coordination invariants.** Serialize cleanup and attach on object row. Check real live refs through owner contracts. No physical erase based on timeout.
- **Lifecycle.** Reconcile ambiguous external object result, minimize proof after purge.
- **Primary access patterns.** Candidate effects and unresolved cleanup by object.

#### P080 — runtime.operations

- **Owner and kind.** Shared execution and object infrastructure. technical. Logical groups INF-03. Durable scoped logical business operation identity.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), scope_key (UUID, R), action_kind (text, R), client_key (text, R), input_binding (text, R), owner_domain (text, R), state (text, R), created_at (timestamptz, R), result_reference (text, O), failure_code (text, O).
- **Primary key.** PK080 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** No live FK proposed for this root or independent/opaque scope.
- **Unique rules.** U184 (scope_learner_id, id). U185 (scope_key, action_kind, client_key).
- **Row-local checks.** C179 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C180 state in accepted/processing/succeeded/failed/cancelled/superseded/revoked/needs_attention.
- **Application / coordination invariants.** Stable scope_key within approved purpose. Same key immutable input binding, reject conflict. Owner result_ref opaque typed application contract. No credentials or raw source payload.
- **Lifecycle.** Minimize replay evidence per policy. On revocation fence all ordinary effects, never recover deleted payload.
- **Primary access patterns.** Same scope/action idempotency and current operation status.

#### P081 — runtime.jobs

- **Owner and kind.** Shared execution and object infrastructure. technical. Logical groups INF-04. PostgreSQL durable job or stage intent.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), operation_id (UUID, O), fact_id (UUID, O), origin_key (text, R), stage_kind (text, R), intended_revision (text, R), queue_class (text, R), state (text, R), due_at (timestamptz, R), priority_bucket (bigint, R), current_generation (bigint, R), created_at (timestamptz, R).
- **Primary key.** PK081 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F276 operation_id → runtime.operations (id) conditional/optional, F277 scope_learner_id, operation_id → runtime.operations (scope_learner_id, id) conditional/optional, F278 fact_id → runtime.outbox_events (id) conditional/optional, F279 scope_learner_id, fact_id → runtime.outbox_events (scope_learner_id, id) conditional/optional
- **Unique rules.** U186 (scope_learner_id, id). U187 (origin_key, stage_kind, intended_revision).
- **Row-local checks.** C181 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C182 operation_id or fact_id required. C183 current_generation nonnegative. C184 state in queued/leased/running/retry_waiting/reconciliation/needs_attention/succeeded/failed/cancelled/superseded/revoked.
- **Application / coordination invariants.** Canonical typed origin key matches operation or fact, if both same valid lineage. Queue role class policies approved, current authorization/prereqs next claim.
- **Lifecycle.** Reclaim eligible work after expiry, fence ordinary job on revoke, retain minimal retry evidence.
- **Primary access patterns.** Due class/priority/age claim, origin lookup, current gen.

#### P082 — runtime.job_claims

- **Owner and kind.** Shared execution and object infrastructure. technical. Logical groups INF-05. Durable lease generation and claimant authority.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), job_id (UUID, R), generation (bigint, R), claimant_ref (text, R), acquired_at (timestamptz, R), expires_at (timestamptz, R), last_renewed_at (timestamptz, R), released_at (timestamptz, O).
- **Primary key.** PK082 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F280 job_id → runtime.jobs (id) required, F281 scope_learner_id, job_id → runtime.jobs (scope_learner_id, id) conditional/optional
- **Unique rules.** U188 (scope_learner_id, id). U189 (job_id, generation). U190 (job_id), only when released_at absent.
- **Row-local checks.** C185 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C186 generation positive. C187 expires_at after acquired_at. C188 last_renewed_at no earlier than acquired_at.
- **Application / coordination invariants.** Reclaim closes old active claim and advances job generation in same transaction. Lease expiry alone doesn't remove unique active row. Clock from DB authority, stale claimant blocked.
- **Lifecycle.** Close/fence expired or revoked claim, retain minimal technical evidence.
- **Primary access patterns.** Current open claim, expired lease scan.

#### P083 — runtime.job_events

- **Owner and kind.** Shared execution and object infrastructure. technical. Logical groups INF-06. Retry, failure, controlled review or replay disposition.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), job_id (UUID, R), claim_id (UUID, O), event_key (text, R), disposition (text, R), policy_revision (text, R), recorded_at (timestamptz, R), next_due_at (timestamptz, O), reason_code (text, R).
- **Primary key.** PK083 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F282 job_id → runtime.jobs (id) required, F283 scope_learner_id, job_id → runtime.jobs (scope_learner_id, id) conditional/optional, F284 claim_id → runtime.job_claims (id) conditional/optional, F285 scope_learner_id, claim_id → runtime.job_claims (scope_learner_id, id) conditional/optional
- **Unique rules.** U191 (scope_learner_id, id). U192 (job_id, event_key).
- **Row-local checks.** C189 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope.
- **Application / coordination invariants.** Classification/counters from durable history plus job current due/state. Enforce approved limits and record reviewed replay. Unknown not normal retry.
- **Lifecycle.** Minimize history, retain pending reconciliation and fences, no replay revoked work.
- **Primary access patterns.** Job history, retry/reconciliation diagnosis.

#### P084 — runtime.publication_guards

- **Owner and kind.** Shared execution and object infrastructure. technical. Logical groups INF-07. Fixed logical result guard co-committed with owner publication.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), operation_id (UUID, R), claim_id (UUID, O), result_kind (text, R), intended_revision (text, R), result_reference (text, O), state (text, R).
- **Primary key.** PK084 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F286 operation_id → runtime.operations (id) required, F287 scope_learner_id, operation_id → runtime.operations (scope_learner_id, id) conditional/optional, F288 claim_id → runtime.job_claims (id) conditional/optional, F289 scope_learner_id, claim_id → runtime.job_claims (scope_learner_id, id) conditional/optional
- **Unique rules.** U193 (scope_learner_id, id). U194 (operation_id, result_kind, intended_revision).
- **Row-local checks.** C190 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C191 state in pending/published/withheld/revoked. C192 published requires result_reference.
- **Application / coordination invariants.** Result reference typed owner identity, no duplicate authoritative result, current claim required for worker. Same transaction as owner result and outbox.
- **Lifecycle.** Return durable authorized existing result on ambiguity, drop private reference on removal while maintaining approved dedup guard.
- **Primary access patterns.** By operation/result identity.

#### P085 — runtime.outbox_events

- **Owner and kind.** Shared execution and object infrastructure. technical. Logical groups INF-08. Durable owner fact and downstream dispatch intent.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), operation_id (UUID, O), publication_id (UUID, O), fact_owner (text, R), fact_kind (text, R), owner_fact_key (text, R), fact_revision (text, R), route (text, R), state (text, R), created_at (timestamptz, R), due_at (timestamptz, R).
- **Primary key.** PK085 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F290 operation_id → runtime.operations (id) conditional/optional, F291 scope_learner_id, operation_id → runtime.operations (scope_learner_id, id) conditional/optional, F292 publication_id → runtime.publication_guards (id) conditional/optional, F293 scope_learner_id, publication_id → runtime.publication_guards (scope_learner_id, id) conditional/optional
- **Unique rules.** U195 (scope_learner_id, id). U196 (fact_owner, owner_fact_key, fact_revision, route).
- **Row-local checks.** C193 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C194 state in pending/dispatched/retired.
- **Application / coordination invariants.** One verified typed committed owner fact, no raw educational payload. App resolves current owner facts. Typed reference opaque to avoid foreign-domain write or blocking purge. Enqueue integrated or transactional outbox.
- **Lifecycle.** Suppress revoked/delayed routes, retain minimum effect/replay proof.
- **Primary access patterns.** Due dispatch scan, fact revision lookup.

#### P086 — runtime.consumer_effects

- **Owner and kind.** Shared execution and object infrastructure. technical. Logical groups INF-09. Idempotent consumer effect guard.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), fact_id (UUID, R), job_id (UUID, O), consumer_kind (text, R), effect_kind (text, R), intended_revision (text, R), effect_reference (text, O), state (text, R).
- **Primary key.** PK086 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F294 fact_id → runtime.outbox_events (id) required, F295 scope_learner_id, fact_id → runtime.outbox_events (scope_learner_id, id) conditional/optional, F296 job_id → runtime.jobs (id) conditional/optional, F297 scope_learner_id, job_id → runtime.jobs (scope_learner_id, id) conditional/optional
- **Unique rules.** U197 (scope_learner_id, id). U198 (fact_id, consumer_kind, effect_kind, intended_revision).
- **Row-local checks.** C195 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C196 state in pending/committed/withdrawn.
- **Application / coordination invariants.** Current applicable owner/consumer checks. Co-commit consumer effect and dependent intent, deduplicate out-of-order events.
- **Lifecycle.** Minimize guard then purge scoped payload per policy, no stale reapply.
- **Primary access patterns.** Fact+consumer effect lookup.

#### P087 — runtime.admission_scopes

- **Owner and kind.** Shared execution and object infrastructure. technical. Logical groups INF-10. Transactional capacity accounting by scope/class/resource policy.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), policy_revision (text, R), admission_key (text, R), queue_class (text, R), resource_kind (text, R), approved_limit (numeric, R), consumed (numeric, R), effective (boolean, R), policy_id (UUID, R), last_served_at (timestamptz, O).
- **Primary key.** PK087 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F298 policy_id → runtime.admission_policy (id) required
- **Unique rules.** U199 (scope_learner_id, id). U200 (admission_key, policy_revision, resource_kind). U201 (admission_key, resource_kind), only when effective true.
- **Row-local checks.** C197 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C198 approved_limit nonnegative. C199 consumed nonnegative.
- **Application / coordination invariants.** Atomic all applicable limits, no invented values. Protect classes and verify current policy, reconcile counters from job allocations. Existing accepted work remains visible on policy changes. Scope keys encode approved resource/class semantics. last_served_at supports learner rotation, not a fixed priority ratio. Current policy guard stabilizes applicable scope set.
- **Lifecycle.** Retire old policy after allocations reconcile, minimize owner scope.
- **Primary access patterns.** Applicable admission limits lock/read.

#### P088 — runtime.job_admissions

- **Owner and kind.** Shared execution and object infrastructure. technical. Logical groups INF-10, INF-04. Job capacity allocation to admission scopes.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), job_id (UUID, R), admission_id (UUID, R), resource_amount (numeric, R), allocation_state (text, R).
- **Primary key.** PK088 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F299 job_id → runtime.jobs (id) required, F300 scope_learner_id, job_id → runtime.jobs (scope_learner_id, id) conditional/optional, F301 admission_id → runtime.admission_scopes (id) required
- **Unique rules.** U202 (scope_learner_id, id). U203 (job_id, admission_id).
- **Row-local checks.** C200 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C201 resource_amount nonnegative. C202 allocation_state in held/released.
- **Application / coordination invariants.** All applicable admission effects in one transaction with acceptance/claim as appropriate, release idempotently. System/learner cap scope verification by authority.
- **Lifecycle.** Reconcile allocations on disposition, preserve protected purge capacity.
- **Primary access patterns.** By job and admission cap.

#### P094 — runtime.review_events

- **Owner and kind.** Shared execution and object infrastructure. technical. Logical groups INF-15. Minimum scoped audit/security/review event metadata.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), event_key (text, R), event_kind (text, R), operation_id (UUID, O), billing_attempt_id (UUID, O), run_id (UUID, O), bounded_code (text, R), recorded_at (timestamptz, R), approved_ref (text, O).
- **Primary key.** PK094 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F317 operation_id → runtime.operations (id) conditional/optional, F318 scope_learner_id, operation_id → runtime.operations (scope_learner_id, id) conditional/optional, F319 billing_attempt_id → spend.billing_attempts (id) conditional/optional, F320 scope_learner_id, billing_attempt_id → spend.billing_attempts (scope_learner_id, id) conditional/optional, F321 run_id → recovery.backup_runs (id) conditional/optional
- **Unique rules.** U214 (scope_learner_id, id). U215 (event_key).
- **Row-local checks.** C214 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope.
- **Application / coordination invariants.** Scoped access purpose, no raw content, answers, prompts, hidden keys, credentials or disability attributes. External qualified observability may supply other signals, no mandatory raw log DB.
- **Lifecycle.** Minimize approved audit/charge/recovery proof under Q-06. Redact/remove private correlates where needed.
- **Primary access patterns.** Authorized operational scope and incident chronology.

#### P107 — runtime.admission_policy

- **Owner and kind.** Shared execution and object infrastructure. technical. Logical groups INF-10. Stable policy guard for concurrent changes of admission scope applicability.
- **Columns.** id (UUID, R), authority_key (text, R), current_policy_revision (text, R), state (text, R), updated_at (timestamptz, R).
- **Primary key.** PK107 (id).
- **Ownership path.** Approved global/policy/aggregate or recovery purpose, no default learner-content entitlement.
- **Foreign keys.** No live FK proposed for this root or independent/opaque scope.
- **Unique rules.** U242 (authority_key).
- **Row-local checks.** C244 state in active/suspended.
- **Application / coordination invariants.** All scope membership/limit changes serialize through this authority. Claim/admission take shared stable guard and applicable resource rows. No unapproved limits.
- **Lifecycle.** Retain policy revision while admitted work remains, reconcile before retirement.
- **Primary access patterns.** Admission policy and stable lock.

#### P109 — runtime.operation_scope_links

- **Owner and kind.** Shared execution and object infrastructure. technical. Logical groups INF-03, AI-05. Typed operation input scope and immutable one-time dispatch authorization scope snapshot.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), operation_id (UUID, R), dispatch_id (UUID, O), fence_key (UUID, R), resource_kind (text, R), resource_version_ref (UUID, O), role (text, R), observed_epoch (bigint, O).
- **Primary key.** PK109 (id).
- **Ownership path.** Typed scope_kind and scope_learner_id. Learner educational authority requires verified owner. Each linked gate must agree with same learner and authorized scope.
- **Foreign keys.** F358 operation_id → runtime.operations (id) required, F359 scope_learner_id, operation_id → runtime.operations (scope_learner_id, id) conditional/optional, F360 fence_key → identity.access_fences (scope_key) required, F361 scope_learner_id, fence_key → identity.access_fences (scope_learner_id, scope_key) conditional/optional, F362 dispatch_id → spend.dispatch_claims (id) conditional/optional, F363 scope_learner_id, dispatch_id → spend.dispatch_claims (scope_learner_id, id) conditional/optional.
- **Unique rules.** U246 (scope_learner_id, id). U247 (operation_id, dispatch_id, fence_key, resource_kind, resource_version_ref, role) null-safe.
- **Row-local checks.** C246 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C247 observed_epoch nonnegative when present. C248 dispatch_id present requires observed_epoch.
- **Application / coordination invariants.** Record typed pre-dispatch operation input scopes, including every authorized source dependency needed to resolve the exact target version through owner contracts, and distinct dispatch-linked rows as the immutable observed scope epoch snapshot at the one-time authorization commit. Verify account and every input scope fence in stable order and bind exact current claim/version under lock. Resource_version_ref is an opaque typed owner-version reference, never a substitute for verified relational owner dependencies or current authority. The dispatch snapshot does not grant later network access. The operation and dispatch records remain distinct and snapshot rows co-commit with dispatch authorization. Current read/worker/publication scope resolved from owner records and complete input dependency set.
- **Lifecycle.** Preserve required minimal authorization/fence proof while allowed. Remove active input/version associations with affected scope under owner policy, retaining only approved minimum accounting/revocation evidence. Delete scope links before removing live gate rows where permitted. Late dispatch claim cannot bypass current revocation.
- **Primary access patterns.** Required scopes by operation; dispatch authorization snapshot; reverse fence-scope dependency tracking on revocation.

### 3.9 Shared recovery infrastructure

#### P089 — recovery.revocation_receipts

- **Owner and kind.** Shared recovery infrastructure. protected infrastructure. Logical groups INF-11. Live minimal receipt referencing independently protected evidence.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), decision_id (UUID, R), scope_key (UUID, R), decision_sequence (bigint, R), confirmed_at (timestamptz, O), independent_ref (text, R), state (text, R).
- **Primary key.** PK089 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F302 decision_id → identity.deletion_decisions (id) required, F303 scope_learner_id, decision_id → identity.deletion_decisions (scope_learner_id, id) conditional/optional
- **Unique rules.** U204 (scope_learner_id, id). U205 (decision_id). U206 (decision_sequence). U207 (independent_ref).
- **Row-local checks.** C203 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C204 state in pending/verified/uncertain. C205 verified requires confirmed_at.
- **Application / coordination invariants.** PG receipt is not independent evidence. External independently protected mechanism must preserve decision scope/sequence/time/choice and actual coverage outside backup rollback. No vendor or second DB selected.
- **Lifecycle.** Preserve minimum independently required coverage. Reapply current external evidence to live receipt/fence on restore.
- **Primary access patterns.** Decision/sequence lookup and coverage verification.

#### P090 — recovery.purge_obligations

- **Owner and kind.** Shared recovery infrastructure. technical. Logical groups INF-12. Owner-specific removal/reconciliation obligation.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), receipt_id (UUID, R), owner_domain (text, R), target_kind (text, R), target_ref (text, R), object_id (UUID, O), effect_key (text, R), state (text, R), deadline_at (timestamptz, O), proof_ref (text, O).
- **Primary key.** PK090 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F304 receipt_id → recovery.revocation_receipts (id) required, F305 scope_learner_id, receipt_id → recovery.revocation_receipts (scope_learner_id, id) conditional/optional, F306 object_id → runtime.object_versions (id) conditional/optional, F307 scope_learner_id, object_id → runtime.object_versions (scope_learner_id, id) conditional/optional
- **Unique rules.** U208 (scope_learner_id, id). U209 (receipt_id, owner_domain, effect_key).
- **Row-local checks.** C206 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C207 state in pending/running/verified/unknown/overdue/exception.
- **Application / coordination invariants.** Opaque target does not require live source row. Delete via owner contract. Scope exact object when applicable. Verified not from mere outage. Deadline only after Q-06.
- **Lifecycle.** Removal-only post revocation, minimal proof, escalate pending. Owner retains own purge responsibility.
- **Primary access patterns.** Outstanding by decision/owner/deadline and object.

#### P091 — recovery.processor_obligations

- **Owner and kind.** Shared recovery infrastructure. technical. Logical groups INF-13. Qualified processor copy and deletion tracking.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), operation_id (UUID, O), billing_attempt_id (UUID, O), purge_id (UUID, O), processor_ref (text, R), external_copy_ref (text, O), effect_key (text, R), status (text, R), evidence_ref (text, O).
- **Primary key.** PK091 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F308 operation_id → runtime.operations (id) conditional/optional, F309 scope_learner_id, operation_id → runtime.operations (scope_learner_id, id) conditional/optional, F310 billing_attempt_id → spend.billing_attempts (id) conditional/optional, F311 scope_learner_id, billing_attempt_id → spend.billing_attempts (scope_learner_id, id) conditional/optional, F312 purge_id → recovery.purge_obligations (id) conditional/optional, F313 scope_learner_id, purge_id → recovery.purge_obligations (scope_learner_id, id) conditional/optional
- **Unique rules.** U210 (scope_learner_id, id). U211 (processor_ref, effect_key).
- **Row-local checks.** C208 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C209 status in tracked/requested/pending/verified/unverifiable/overdue.
- **Application / coordination invariants.** Scoped processor terms, actual deletion evidence separately reviewed. No educational payload or implied proof from billing.
- **Lifecycle.** Track removal even after learner revocation, minimization and approved escalation.
- **Primary access patterns.** Processor outstanding by obligation/attempt.

#### P092 — recovery.backup_runs

- **Owner and kind.** Shared recovery infrastructure. protected infrastructure. Logical groups INF-14. Restricted backup or isolated recovery run evidence.
- **Columns.** id (UUID, R), record_kind (text, R), backup_ref (text, R), scope_ref (text, R), captured_at (timestamptz, O), expiry_at (timestamptz, O), restore_run_key (text, O), state (text, R), coverage_ref (text, O), authorized_at (timestamptz, O).
- **Primary key.** PK092 (id).
- **Ownership path.** Approved global/policy/aggregate or recovery purpose, no default learner-content entitlement.
- **Foreign keys.** No live FK proposed for this root or independent/opaque scope.
- **Unique rules.** U212 (record_kind, backup_ref, restore_run_key) null-safe.
- **Row-local checks.** C210 record_kind in backup/restore. C211 state in restricted/isolated/verifying/blocked/authorized/expired. C212 authorized requires authorized_at and coverage_ref.
- **Application / coordination invariants.** Protected backup bytes external. Isolated restore disabled ordinary serving/jobs/outbound, latest independent coverage and compatibility before authorization. Achieved objectives evidence not guarantee.
- **Lifecycle.** Restricted backup lifecycle per Q-06 and independent coverage. Retain minimal run evidence.
- **Primary access patterns.** Recovery status by backup/run and expiry.

#### P093 — recovery.run_checks

- **Owner and kind.** Shared recovery infrastructure. technical. Logical groups INF-14, INF-12. Recovery run verification and owner purge/coverage proof.
- **Columns.** id (UUID, R), run_id (UUID, R), receipt_id (UUID, O), purge_id (UUID, O), check_kind (text, R), check_key (text, R), result (text, R), evidence_ref (text, O), recorded_at (timestamptz, R).
- **Primary key.** PK093 (id).
- **Ownership path.** Approved global/policy/aggregate or recovery purpose, no default learner-content entitlement.
- **Foreign keys.** F314 run_id → recovery.backup_runs (id) required, F315 receipt_id → recovery.revocation_receipts (id) conditional/optional, F316 purge_id → recovery.purge_obligations (id) conditional/optional
- **Unique rules.** U213 (run_id, check_key).
- **Row-local checks.** C213 result in pending/pass/fail/unknown.
- **Application / coordination invariants.** Exactly applicable check target(s). Latest independent complete history required, receipt inside restore not enough. Compatibility, object, charge, no-resurrection tests recorded.
- **Lifecycle.** Minimize evidence and approve reopen only current complete checks.
- **Primary access patterns.** Run check list, unresolved recovery checks.

### 3.10 Shared INR spending authority

#### P095 — spend.task_bases

- **Owner and kind.** Shared INR spending authority. authoritative. Logical groups AI-01. Qualified immutable task/model/pricing and maximum cost basis.
- **Columns.** id (UUID, R), task_kind (text, R), provider_ref (text, R), model_ref (text, R), template_version (text, R), output_schema_version (text, R), pricing_revision (text, R), original_currency (text, R), terms (jsonb, R), qualified_at (timestamptz, O), state (text, R), basis_revision (bigint, R).
- **Primary key.** PK095 (id).
- **Ownership path.** Approved global/policy/aggregate or recovery purpose, no default learner-content entitlement.
- **Foreign keys.** No live FK proposed for this root or independent/opaque scope.
- **Unique rules.** U216 (task_kind, provider_ref, model_ref, template_version, output_schema_version, pricing_revision, basis_revision).
- **Row-local checks.** C215 state in candidate/qualified/withdrawn. C216 qualified requires qualified_at. C217 basis_revision positive.
- **Application / coordination invariants.** Terms structured versioned rates/usage ceilings/fee rules/FX basis. No provider or price selected. Missing defensible bound blocks dispatch.
- **Lifecycle.** Supersede rates. Retain approved accounting proof only.
- **Primary access patterns.** Qualified basis by task/model/pricing version.

#### P096 — spend.policy_guard

- **Owner and kind.** Shared INR spending authority. authoritative. Logical groups AI-02. Stable spending policy serialization guard.
- **Columns.** id (UUID, R), authority_key (text, R), current_policy_revision (text, R), state (text, R), updated_at (timestamptz, R).
- **Primary key.** PK096 (id).
- **Ownership path.** Approved global/policy/aggregate or recovery purpose, no default learner-content entitlement.
- **Foreign keys.** No live FK proposed for this root or independent/opaque scope.
- **Unique rules.** U217 (authority_key).
- **Row-local checks.** C218 state in active/suspended.
- **Application / coordination invariants.** All cap membership/approval changes serialize through same stable guard. Candidate singleton per authority (single shared policy) prevents scope set races.
- **Lifecycle.** Never delete guard while obligations remain. Policy version changes audited.
- **Primary access patterns.** Checked/locked before each admission or cap policy change.

#### P097 — spend.caps

- **Owner and kind.** Shared INR spending authority. authoritative. Logical groups AI-02. Applicable cap balance and approved scope/window.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), policy_id (UUID, R), operation_id (UUID, O), cap_kind (text, R), cap_scope_namespace (text, R), cap_subject_id (UUID, R), revision (text, R), window_start (timestamptz, R), window_end (timestamptz, R), limit_inr (numeric, R), settled_inr (numeric, R), outstanding_inr (numeric, R), state (text, R).
- **Primary key.** PK097 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F322 policy_id → spend.policy_guard (id) required, F323 operation_id → runtime.operations (id) conditional/optional, F324 scope_learner_id, operation_id → runtime.operations (scope_learner_id, id) conditional/optional
- **Unique rules.** U218 (scope_learner_id, id). U219 (cap_kind, cap_scope_namespace, cap_subject_id, window_start, window_end), all five components required and non-null. Ordinary, unconditional unique-constraint candidate.
- **Row-local checks.** C219 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C220 window_end after window_start. C221 limit_inr and outstanding_inr nonnegative. C222 state in active/suspended/retired. C251 cap_kind in operation/learner/cohort/other_approved. C252 operation cap requires operation_id, other cap kinds require operation_id absent, learner cap requires learner scope with scope_learner_id present. C254 cap_scope_namespace is the exact fixed namespace operation, learner or cohort for the corresponding standard cap kind. For other_approved it is nonempty and distinct from all reserved standard namespaces. C255 operation cap_subject_id equals operation_id, learner cap_subject_id equals scope_learner_id. Both comparisons apply to required non-null references under C252.
- **Application / coordination invariants.** U219 identifies a stable cap balance by explicit typed cap subject and exact approved window. Scope_kind separately expresses access authority. For standard operation and learner caps, the immutable opaque subject ID equals the corresponding explicit scope reference. Cohort and other-approved cap subject IDs must be stable, authoritative IDs assigned to exactly one approved subject in the canonical namespace. The shared spending authority resolves approved subjects under the stable policy guard, rejects unknown kinds/subtypes, aliases and inconsistent scope references, and checks current operation/learner/cohort membership and authorization. C254 enforces namespace shape and C255 enforces the operation/learner reference equality. Approval and canonical identity of cohort/other subjects require owner authority and qualification evidence beyond row-local checks. No caller-generated encoded cap key is authoritative. All U219 fields are non-null, so ordinary unique equality covers the complete cap identity without nullable-scope gaps or a requirement for NULLS NOT DISTINCT. Nullable operation_id and scope_learner_id remain live authority references under their applicable rules, not identity components that can change the cap upon revocation or minimization. Cap subject identity and window are immutable. Limit/policy revision changes update the same cap under policy guard, retaining settled and outstanding amounts and existing reservation/allocation references. No cap check clips actual overage. Overlapping/replacement windows or scope changes require approved carry-forward treatment, so a new cap identity cannot bypass existing outstanding/actual amounts. Counters remain transactional with ledger/allocation, and policy guard stabilizes the complete applicable set. Qualification must test concurrent creation of the same typed scope/window, identical opaque IDs in different allowed namespaces, mismatched operation/learner references, cohort/other alias rejection, policy revision continuity, and attempted overlapping/replacement-window bypasses.
- **Lifecycle.** Retire only after outstanding exposure reconciled. Preserve the immutable typed identity for the lifetime of the approved accounting obligation. Minimize privacy links and retain only permitted accounting evidence. Any later approved unlinking of live scope references must preserve this identity and accounting coverage, under a reviewed retention transition that satisfies the applicable checks. It cannot reset the balance or grant dispatch authority.
- **Primary access patterns.** Applicable caps by scope/window/policy and exact row locks.

#### P098 — spend.billing_attempts

- **Owner and kind.** Shared INR spending authority. technical. Logical groups AI-03. Unique potentially billable internal attempt.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), operation_id (UUID, O), origin_operation_ref (UUID, R), basis_id (UUID, R), application_ref (text, R), immutable_terms (jsonb, R), maximum_inr (numeric, R), state (text, R), prior_attempt_id (UUID, O), created_at (timestamptz, R).
- **Primary key.** PK098 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F325 operation_id → runtime.operations (id) conditional/optional, F326 scope_learner_id, operation_id → runtime.operations (scope_learner_id, id) conditional/optional, F327 basis_id → spend.task_bases (id) required, F328 prior_attempt_id → spend.billing_attempts (id) conditional/optional, F329 scope_learner_id, prior_attempt_id → spend.billing_attempts (scope_learner_id, id) conditional/optional
- **Unique rules.** U221 (scope_learner_id, id). U222 (application_ref).
- **Row-local checks.** C223 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C224 maximum_inr nonnegative. C225 state in unreserved/reserved/dispatch_claimed/unknown/unused/settled/disputed. C226 unreserved/reserved/dispatch_claimed require operation_id.
- **Application / coordination invariants.** Immutable scoped attempt and correlation. Same attempt retry only same terms. Provider ID separately in outcome evidence. New additional potential charge gets new attempt. Active dispatch requires a live authorized originating operation. After deletion, detach optional live operation reference when approved and retain only the opaque original operation ref needed for permitted accounting.
- **Lifecycle.** Keep unknown exposure, reconcile even after revoke, minimize allowed charge evidence.
- **Primary access patterns.** Internal attempt and operation history.

#### P099 — spend.reservations

- **Owner and kind.** Shared INR spending authority. authoritative. Logical groups AI-04. Reservation header for distinct billing attempt.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), billing_attempt_id (UUID, R), maximum_inr (numeric, R), state (text, R), reserved_at (timestamptz, R).
- **Primary key.** PK099 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F330 billing_attempt_id → spend.billing_attempts (id) required, F331 scope_learner_id, billing_attempt_id → spend.billing_attempts (scope_learner_id, id) conditional/optional
- **Unique rules.** U223 (scope_learner_id, id). U224 (billing_attempt_id).
- **Row-local checks.** C227 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C228 maximum_inr nonnegative. C229 state in active/uncertain/settled/released.
- **Application / coordination invariants.** Atomic all-cap allocations and cap updates, immutable maximum covers request. One reservation per attempt and distinct from dispatch.
- **Lifecycle.** Retain exposure unknown, settle/release once, reconcile prior to allowed repeat.
- **Primary access patterns.** Reservation lookup by attempt.

#### P100 — spend.cap_allocations

- **Owner and kind.** Shared INR spending authority. authoritative. Logical groups AI-04. Reservation-to-cap allocation accounting.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), reservation_id (UUID, R), cap_id (UUID, R), reserved_inr (numeric, R), outstanding_inr (numeric, R), settled_inr (numeric, R).
- **Primary key.** PK100 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F332 reservation_id → spend.reservations (id) required, F333 scope_learner_id, reservation_id → spend.reservations (scope_learner_id, id) conditional/optional, F334 cap_id → spend.caps (id) required
- **Unique rules.** U225 (scope_learner_id, id). U226 (reservation_id, cap_id).
- **Row-local checks.** C230 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C231 reserved_inr/outstanding_inr nonnegative. C232 outstanding_inr no greater than reserved_inr.
- **Application / coordination invariants.** Exactly complete applicable cap set under policy guard. One economic reservation counted per cap but report once. Settled may exceed reserve, update cap atomically.
- **Lifecycle.** Keep pending until confirmed evidence, release unused once. Reconcile cap counters.
- **Primary access patterns.** Allocations by reservation or affected cap.

#### P101 — spend.dispatch_claims

- **Owner and kind.** Shared INR spending authority. technical. Logical groups AI-05. One-time committed dispatch authorization and transport disposition.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), reservation_id (UUID, R), claim_id (UUID, O), operation_ref (text, R), authorized_at (timestamptz, R), state (text, R), initiation_state (text, R).
- **Primary key.** PK101 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F335 reservation_id → spend.reservations (id) required, F336 scope_learner_id, reservation_id → spend.reservations (scope_learner_id, id) conditional/optional, F337 claim_id → runtime.job_claims (id) conditional/optional, F338 scope_learner_id, claim_id → runtime.job_claims (scope_learner_id, id) conditional/optional
- **Unique rules.** U227 (scope_learner_id, id). U228 (reservation_id). U229 (operation_ref).
- **Row-local checks.** C233 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C234 state in authorized/in_flight/unknown/reconciled/blocked. C235 initiation_state in not_initiated/initiated/uncertain.
- **Application / coordination invariants.** Committed authorization serialized against applicable revocation. Live claim if worker, current fence and active covering reservation. operation_ref equals internal application correlation, no provider ID required.
- **Lifecycle.** No repeat transfer from old claim after revocation, in-flight uncertainty remains and reconcile charge. Minimize refs.
- **Primary access patterns.** Dispatch recovery by reservation/internal correlation.

#### P102 — spend.provider_evidence

- **Owner and kind.** Shared INR spending authority. technical. Logical groups AI-06. Qualified external status usage response and charge evidence.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), billing_attempt_id (UUID, R), dispatch_id (UUID, O), evidence_key (text, R), provider_request_ref (text, O), outcome (text, R), usage_dimensions (jsonb, O), received_at (timestamptz, R).
- **Primary key.** PK102 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F339 billing_attempt_id → spend.billing_attempts (id) required, F340 scope_learner_id, billing_attempt_id → spend.billing_attempts (scope_learner_id, id) conditional/optional, F341 dispatch_id → spend.dispatch_claims (id) conditional/optional, F342 scope_learner_id, dispatch_id → spend.dispatch_claims (scope_learner_id, id) conditional/optional
- **Unique rules.** U230 (scope_learner_id, id). U231 (billing_attempt_id, evidence_key).
- **Row-local checks.** C236 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C237 outcome in accepted/rejected/unknown/confirmed_unused/verified_usage/disputed.
- **Application / coordination invariants.** Provider identifiers when available, status/replay qualification. Evidence key stable by trusted processor evidence or controlled reconciliation. No invented zero usage.
- **Lifecycle.** Keep unknown exposure, minimize provider refs/content after deletion.
- **Primary access patterns.** Attempt status evidence, scoped provider ref lookup.

#### P103 — spend.ledger_events

- **Owner and kind.** Shared INR spending authority. authoritative. Logical groups AI-07. Economic charge/settlement/release/adjustment event.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), reservation_id (UUID, R), event_key (text, R), economic_effect_key (text, R), event_kind (text, R), original_currency (text, O), original_amount (numeric, O), fx_basis (jsonb, O), actual_delta_inr (numeric, R), outstanding_delta_inr (numeric, R), recorded_at (timestamptz, R).
- **Primary key.** PK103 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F343 reservation_id → spend.reservations (id) required, F344 scope_learner_id, reservation_id → spend.reservations (scope_learner_id, id) conditional/optional
- **Unique rules.** U232 (scope_learner_id, id). U233 (reservation_id, event_key). U234 (reservation_id), only when event_kind=initial_settlement. U235 (reservation_id), only when event_kind=unused_release. U245 (economic_effect_key).
- **Row-local checks.** C238 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope. C239 event_kind in initial_settlement/unused_release/adjustment/verified_charge. C240 original_amount and original_currency jointly present or absent.
- **Application / coordination invariants.** Normalize economic_effect_key across all attempts under shared authority from qualified provider/account/invoice charge or adjustment identity, or unique verified internal effect identity for local settlement/release. Duplicate economic identity presented against a different reservation requires rejection and reconciliation before any additional charge/release. If provider evidence cannot reliably identify or reconcile charges, hold uncertainty for authorized review. Signed delta explicit. Validate verified evidence links and state for settlement, never double release. Actual overage recorded. Adjustment applies net difference once.
- **Lifecycle.** Immutable accounting evidence subject to approved minimal retention. Reconcile before new potential billing.
- **Primary access patterns.** Ledger by reservation, event key and period.

#### P104 — spend.ledger_evidence

- **Owner and kind.** Shared INR spending authority. authoritative. Logical groups AI-07, AI-06. Verified status/charge support for ledger event.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), ledger_event_id (UUID, R), evidence_id (UUID, R).
- **Primary key.** PK104 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F345 ledger_event_id → spend.ledger_events (id) required, F346 scope_learner_id, ledger_event_id → spend.ledger_events (scope_learner_id, id) conditional/optional, F347 evidence_id → spend.provider_evidence (id) required, F348 scope_learner_id, evidence_id → spend.provider_evidence (scope_learner_id, id) conditional/optional
- **Unique rules.** U236 (scope_learner_id, id). U237 (ledger_event_id, evidence_id).
- **Row-local checks.** C241 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope.
- **Application / coordination invariants.** Evidence must match internal attempt. Release based on verified demonstrably unused proof (may be internal proof in approved event). No fabricated usage.
- **Lifecycle.** Minimize accounting evidence under Q-06, preserve reconciliation integrity.
- **Primary access patterns.** Verified event/evidence join.

#### P105 — spend.allocation_events

- **Owner and kind.** Shared INR spending authority. authoritative. Logical groups AI-07, AI-04. Applied per-cap effects of one economic ledger event.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), ledger_event_id (UUID, R), allocation_id (UUID, R), actual_delta_inr (numeric, R), outstanding_delta_inr (numeric, R).
- **Primary key.** PK105 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F349 ledger_event_id → spend.ledger_events (id) required, F350 scope_learner_id, ledger_event_id → spend.ledger_events (scope_learner_id, id) conditional/optional, F351 allocation_id → spend.cap_allocations (id) required, F352 scope_learner_id, allocation_id → spend.cap_allocations (scope_learner_id, id) conditional/optional
- **Unique rules.** U238 (scope_learner_id, id). U239 (ledger_event_id, allocation_id).
- **Row-local checks.** C242 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope.
- **Application / coordination invariants.** All applicable allocation effects atomically same economic delta basis, cap counters update in same transaction. Attribution never sum cap rows as economic cost.
- **Lifecycle.** Preserve approved accounting evidence and reconcile allocations.
- **Primary access patterns.** Ledger transition by cap/allocation.

#### P106 — spend.cost_attribution

- **Owner and kind.** Shared INR spending authority. derived. Logical groups AI-08. Permitted reporting attribution basis without duplicate ledger.
- **Columns.** id (UUID, R), scope_kind (text, R), scope_learner_id (UUID, O), billing_attempt_id (UUID, R), cohort_ref (text, O), material_ref (UUID, O), assessment_ref (UUID, O), billing_window_key (text, R), purpose (text, R).
- **Primary key.** PK106 (id).
- **Ownership path.** Typed scope_kind with opaque scope_learner_id as applicable, trusted service/owner/recovery purpose, current fence for ordinary access.
- **Foreign keys.** F353 billing_attempt_id → spend.billing_attempts (id) required, F354 scope_learner_id, billing_attempt_id → spend.billing_attempts (scope_learner_id, id) conditional/optional
- **Unique rules.** U240 (scope_learner_id, id). U241 (billing_attempt_id, billing_window_key, purpose).
- **Row-local checks.** C243 scope_kind is learner/preauth/system/cohort/recovery/retained. Learner requires scope_learner_id. System/cohort/preauth scope has no learner identity until verified and reclassified. Recovery/retained allow only approved opaque scope.
- **Application / coordination invariants.** Material/assessment refs opaque typed owner scope. Remove private backlinks on deletion, compute actual/unknown amounts from one ledger attempt and distinct report denominator. Shared/fixed costs separate per approved accounting purpose.
- **Lifecycle.** Minimize or unlink identifiable context on withdrawal/deletion. Retain only approved accounting.
- **Primary access patterns.** Approved cohort/window scoped cost aggregate.

## 4. Logical inventory mapping and physical storage decisions

### 4.1 Complete 83-group coverage

A logical group maps to one or more candidate physical representations. A co-resident or derived group need not have its own table. All external references have a transactional metadata representation where required plus appropriate external evidence. No logical entity is silently discarded.

| Inventory ID | Proposed representation(s) | Ownership and important qualification |
| --- | --- | --- |
| ID-01 | identity.learners | Identity and authorization. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| ID-02 | identity.bindings | Identity and authorization. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| ID-03 | identity.login_transactions | Identity and authorization. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| ID-04 | identity.sessions | Identity and authorization. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| ID-05 | identity.learners | Identity and authorization. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| ID-06 | identity.preferences | Identity and authorization. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| ID-07 | identity.consent_choices | Identity and authorization. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| ID-08 | identity.privacy_requests | Identity and authorization. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| ID-09 | identity.privacy_requests | Identity and authorization. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| ID-10 | identity.deletion_decisions, identity.access_fences | Identity and authorization. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| DI-01 | doc.materials | Document Intelligence. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| DI-02 | doc.source_revisions | Document Intelligence. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| DI-03 | doc.intakes | Document Intelligence. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| DI-04 | doc.extractions | Document Intelligence. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| DI-05 | doc.spans, doc.span_locators | Document Intelligence. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| DI-06 | doc.locators, doc.span_locators | Document Intelligence. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| DI-07 | doc.interpretations, doc.evidence_links | Document Intelligence. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| DI-08 | doc.candidates, doc.evidence_links | Document Intelligence. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| DI-09 | doc.quality_findings, doc.evidence_links | Document Intelligence. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| DI-10 | doc.spans, doc.retrieval_profiles | Document Intelligence. Scoped eligible source retrieval derives from doc.spans and current quality. Strategy qualification only, conditional deployment. |
| CLO-01 | clo.topics | Canonical Learning Object Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| CLO-02 | clo.content_versions | Canonical Learning Object Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| CLO-03 | clo.concept_versions, clo.concepts_in_content, clo.concept_edges, clo.objective_concepts, evidence.observation_concepts, clo.blueprint_concepts | Canonical Learning Object Engine, Learning Evidence Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| CLO-04 | clo.objective_versions, clo.objective_concepts, clo.blueprint_objectives | Canonical Learning Object Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| CLO-05 | clo.source_dependencies, clo.dependency_quality | Canonical Learning Object Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| CLO-06 | clo.blueprint_versions, clo.blueprint_objectives, clo.blueprint_concepts | Canonical Learning Object Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| CLO-07 | clo.compatibility_findings, clo.compatibility_targets | Canonical Learning Object Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| T-01 | teaching.lessons, teaching.lesson_objectives | AI Teaching Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| T-02 | teaching.lesson_versions, teaching.lesson_objectives | AI Teaching Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| T-03 | teaching.lesson_events | AI Teaching Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| T-04 | teaching.overrides | AI Teaching Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| T-05 | teaching.turns, teaching.reply_versions | AI Teaching Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| T-06 | teaching.citations | AI Teaching Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| T-07 | teaching.activities | AI Teaching Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| A-01 | assessment.suitability, assessment.suitability_targets | Assessment Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| A-02 | assessment.item_versions, assessment.item_choices, assessment.item_targets | Assessment Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| A-03 | assessment.rubric_versions | Assessment Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| A-04 | assessment.issuances, assessment.exposure_events | Assessment Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| A-05 | assessment.attempts | Assessment Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| A-06 | assessment.responses, assessment.finish_responses | Assessment Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| A-07 | assessment.finishes, assessment.finish_responses | Assessment Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| A-08 | assessment.evaluations | Assessment Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| A-09 | assessment.feedback_versions, assessment.feedback_sources | Assessment Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| A-10 | assessment.corrections, assessment.correction_targets | Assessment Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| A-11 | assessment.retired_summaries | Assessment Engine. Strict inactive summary allowlist, no live attempt/material dependency. |
| LE-01 | evidence.observations, evidence.observation_concepts | Learning Evidence Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| LE-02 | evidence.topic_progress | Learning Evidence Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| LE-03 | evidence.concept_states, evidence.support_links | Learning Evidence Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| LE-04 | evidence.recommendations, evidence.support_links | Learning Evidence Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| LE-05 | evidence.revision_choices, evidence.choice_assessments | Learning Evidence Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| LE-06 | evidence.measurement_pairs, evidence.pair_matches | Learning Evidence Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| LE-07 | evidence.recalculations | Learning Evidence Engine. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| LE-08 | evidence.pilot_reports | Learning Evidence Engine. Derived approved aggregate, no private payload, policy-controlled genuine nonidentifiability. |
| LE-09 | evidence.pilot_reports, evidence.cycle_milestones | Learning Evidence Engine. Approved cycle/pair denominator and accounting associations computed, not second charge authority. |
| AC-01 | accessibility.representations | Accessibility Layer. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| AC-02 | accessibility.findings | Accessibility Layer. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| AC-03 | accessibility.representations | Accessibility Layer. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| AC-04 | accessibility.representations | Accessibility Layer. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| AC-05 | accessibility.caption_text_units | Accessibility Layer. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| AC-06 | accessibility.representations | Accessibility Layer. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| INF-01 | runtime.object_versions | Shared execution and object infrastructure. Exact private object reference in DB. Actual bytes remain private external object storage. |
| INF-02 | runtime.artifact_effects | Shared execution and object infrastructure. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| INF-03 | runtime.operations, runtime.operation_scope_links | Shared execution and object infrastructure. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| INF-04 | runtime.jobs, runtime.job_admissions | Shared execution and object infrastructure. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| INF-05 | runtime.job_claims | Shared execution and object infrastructure. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| INF-06 | runtime.job_events | Shared execution and object infrastructure. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| INF-07 | runtime.publication_guards | Shared execution and object infrastructure. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| INF-08 | runtime.outbox_events | Shared execution and object infrastructure. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| INF-09 | runtime.consumer_effects | Shared execution and object infrastructure. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| INF-10 | runtime.admission_scopes, runtime.job_admissions, runtime.admission_policy | Shared execution and object infrastructure. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| INF-11 | identity.access_fences, recovery.revocation_receipts | Identity and authorization, Shared recovery infrastructure. Independent recoverable evidence outside application rollback boundary is mandatory. PostgreSQL live gate/receipt is a shadow, not independent evidence. |
| INF-12 | recovery.purge_obligations, recovery.run_checks | Shared recovery infrastructure. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| INF-13 | recovery.processor_obligations | Shared recovery infrastructure. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| INF-14 | recovery.backup_runs, recovery.run_checks | Shared recovery infrastructure. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| INF-15 | runtime.review_events | Shared execution and object infrastructure. Only minimum approved audit metadata in PostgreSQL. Qualified external diagnostics remain optional. |
| AI-01 | spend.task_bases | Shared INR spending authority. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| AI-02 | spend.policy_guard, spend.caps | Shared INR spending authority. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| AI-03 | spend.billing_attempts | Shared INR spending authority. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| AI-04 | spend.reservations, spend.cap_allocations, spend.allocation_events | Shared INR spending authority. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| AI-05 | spend.dispatch_claims, runtime.operation_scope_links | Shared INR spending authority. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| AI-06 | spend.provider_evidence, spend.ledger_evidence | Shared INR spending authority. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| AI-07 | spend.ledger_events, spend.ledger_evidence, spend.allocation_events | Shared INR spending authority. Use the owning table rules and relationship catalog. Shared storage retains distinct responsibilities. |
| AI-08 | spend.cost_attribution | Shared INR spending authority. Attribution link and aggregate over actual ledger, no duplicated cap expense. |

### 4.2 Normalization, storage sharing and deliberately redundant information

- Identity account root and profile/eligibility are co-resident (ID-01/05), optional profile stays distinct from assessment. Privacy/access and report requests share a typed envelope (ID-08/09) with purpose-specific fields and owner-bound review. Identity decision plus live scope fence remain distinct from independently protected recovery receipt.
- Source span/locator, evidence/quality links, canonical concept edges/objective/source and blueprint mappings, item target/MCQ/exposure/response/finish snapshots, support/pair/recalculation links and cap allocations use explicit relational components. Typed bridges use exclusive column targets, unique link identities and owner validation. This avoids generic unchecked polymorphic IDs while permitting many-to-many exact revision links. CLO schema/content, Assessment executable version/key/rubric and validated scores remain separately owned.
- Topic/lesson/material current-version pointers are deliberate duplicated navigation metadata, optional during creation. Validate same owner and exact child-root relation under owner lock. Version records are authoritative. Reads verify current pointers and revocation before availability. Optional pointer FKs can be installed after both candidate tables exist and are cleared before purge. No mandatory cyclic insertion dependency.
- DI-10 uses scoped eligible source spans plus strategy qualification. No separate mandatory retrieval store. A lexical query/index projection or comparative strategy implementation requires evidence. Translation/narration/static export share accessibility.representations with typed exact content and source representation, while captions/transcripts retain own timing and independent text. Account export remains Identity request type and owner-supplied content, not static lesson export.
- Lesson event rows preserve immutable end fact and current position derived latest. Assessment finish snapshot components keep the same accepted response revisions. A-08 authoritative points/rubric/evaluation state are the only scoring authority. Normalized value computed from valid points and max. Evidence observations, support links, progress/concept/recommendation, matched pair and pilot metrics are projections/facts of learner choices with current eligibility, not duplicates of authoritative scores.
- Charging uses one ledger event per economic effect (AI-07) with per-cap allocations and applied allocation events. Cap/allocation settled/outstanding counters duplicate sums intentionally for atomic admission and mechanical reconciliation. Count one actual expenditure by ledger event, never by sum of cap allocation rows. No current counter override outside authority transaction. Rebuild and verify counters from authoritative effects and open reservations before authorized recovery. Reporting cost attribution links and pilot aggregates derive from ledger, not alternate accounting.
- Redundant learner scope on live private rows supports composite FK/row-policy/index enforcement. Opaque scope on technical rows covers permitted recovery after deletion. Current state, dirty flags, technical result guard, due/class/status and verified aggregate snapshots intentionally materialize only for bounded query, queue eligibility and safe projection visibility. They are revalidated or rebuilt against authoritative references, not independent domain writers.
- Multi-component JSONB structured learning/representation payloads carry ordered semantic elements and verified meaning with versioned schema/validation. Exact cross-entity dependencies and owner/exposure keys are relational references. Do not store unverified practical FK values solely in JSON. Qualified basis/usage and approved minimal proof may be structured. Monetary amount, currency and cap/attempt keys remain explicit.
- External private object bytes, contracted processor responses/identifiers, backup bytes and protected independent revocation history remain external or separate rollback boundary references. This design cannot make them relationally atomic. The 109-table proposal reflects normalization and separate lifecycle/association effects, not an assumption of one table per inventory ID. Review physical storage sharing (especially job metadata/library integration, owner fact guards, accessibility derivative and typed evidence links) against correctness and measured operational burden before implementation.


## 5. Complete logical relationship-role mapping

All 234 approved roles from [ER Diagram Section 4](ER_DIAGRAM.md#4-domain-diagrams-and-relationship-catalog) appear below. Parent/child cardinalities are carried from the catalog. Path indicates physical candidate FK/association, derived query, typed reference or opaque/external evidence with the approved integrity rationale. A mapping is not a mandate to persist all conceptual links as FKs. Where a relationship is implemented by owner query, role-specific field, or an opaque reference after deletion, enforce the listed guard through application orchestration. FKs in Section 3 cover live relational paths. Every role remains scope/version controlled. Details for typed bridges and cross-record constraints are part of owner commands, not unchecked generic targets.

| Role | Source → dependent | Cardinality (parents/dependents) | Candidate path | Integrity / applicability |
| --- | --- | --- | --- | --- |
| R001 | ID-01 → ID-02 | 1/0..* | identity.bindings.learner_id | Each verified binding belongs to one learner, issuer and subject unique independently. |
| R002 | ID-01 → ID-03 | 0..1/0..* | identity.login_transactions.scope_learner_id after verification. Opaque pre-auth before binding | Pre-auth transaction initially has no learner. Resolved identity can be associated after verification only. |
| R003 | ID-01 → ID-04 | 1/0..* | identity.sessions.learner_id | Current product session belongs to one verified eligible learner. |
| R004 | ID-02 → ID-04 | 1/0..* | identity.sessions.binding_id | Session binding matches the learner and verified issuer and subject. Revocation invalidates access. |
| R005 | ID-03 → ID-04 | 0..1/0..1 | identity.sessions.login_transaction_id, conditional initial sign-in only | Initial login may establish one session from a consumed transaction. Session rotation does not require a new OIDC transaction. |
| R006 | ID-01 → ID-05 | 1/0..* | identity.learners profile_revision and optional profile fields co-resident with root | Versioned optional profile and eligibility owned by learner. One applicable current state. |
| R007 | ID-01 → ID-06 | 1/0..* | identity.preferences.learner_id | Preference revisions scoped to learner, one current applicable choice per setting. |
| R008 | ID-01 → ID-07 | 1/0..* | identity.consent_choices.learner_id | Purpose-specific decisions scoped to learner and notice context. |
| R009 | ID-01 → ID-08 | 1/0..* | identity.privacy_requests.learner_id when access/export | Privacy/export request is verified and belongs to one learner while available. |
| R010 | ID-01 → ID-09 | 1/0..* | identity.privacy_requests.learner_id when report | Report belongs to verified scoped learner, exceptional review restrictions apply. |
| R011 | ID-01 → ID-10 | 1/0..* | identity.deletion_decisions.scope_learner_id opaque, verified through live fence and independent decision | One verified learner at decision. Minimal opaque scope survives removal of the live account, never a dangling mandatory FK. |
| R012 | DI-01 → ID-10 | 0..1/0..* | identity.deletion_decisions.scope_type=material and target_ref. Opaque after purge | Exactly one material target for material deletion. Decision retains opaque scope after purge. |
| R013 | A-11 → ID-10 | 0..1/0..* | identity.deletion_decisions.scope_type=retired_summary and target_ref. Opaque after purge | Independent summary deletion targets opaque summary identity, without live FK after summary removal. |
| R014 | INF-03 → ID-08 | 1/0..1 | identity.privacy_requests.operation_id for accepted access/export | One stable scoped accepted privacy request per originating logical action. |
| R015 | INF-01 → ID-08 | 0..1/0..* | identity.privacy_requests.result_object_id conditional on account_export | When export produced, exact authorized private version associated with request. No object for access-only request. |
| R016 | INF-03 → ID-09 | 0..1/0..1 | identity.privacy_requests.operation_id optional report acknowledgement | Acknowledgement may use durable operation identity. Owner report remains separately scoped. |
| R017 | INF-03 → ID-10 | 1/0..1 | identity.deletion_decisions.operation_id while live and confirmation_key plus independent evidence after minimization | Decision originates in stable confirmation identity. Protected minimal decision must remain recoverable after operation purge. |
| R018 | ID-01 → DI-01 | 1/0..* | doc.materials.learner_id | Each material belongs to one learner. |
| R019 | DI-01 → DI-02 | 1/1..* | doc.source_revisions.material_id and optional doc.materials.current_source_id. Accepted-state owner gate | Accepted material has at least one source revision, each revision belongs to one material. Pending intake kept separately. |
| R020 | INF-01 → DI-02 | 1/0..* | doc.source_revisions.object_id | Accepted revision binds exact durable private original version with matching owner. |
| R021 | ID-01 → DI-03 | 1/0..* | doc.intakes.learner_id | Permission and intake action scoped to verified learner before material exists. |
| R022 | DI-01 → DI-03 | 0..1/0..* | doc.intakes.material_id optional pending acceptance | Intake may have no committed material until durable acceptance. Retries recover same entry. |
| R023 | DI-03 → DI-02 | 1/0..1 | doc.source_revisions.intake_id unique | One accepted source revision for this logical intake after durable bytes and intent. Unaccepted has none. |
| R024 | INF-01 → DI-03 | 0..1/0..* | doc.intakes.candidate_object_id | Private candidate may be staged before acceptance. Exact authorized ref, not readiness. |
| R025 | INF-03 → DI-03 | 1/0..1 | doc.intakes.operation_id | Stable logical acceptance identity prevents duplicate material creation. |
| R026 | DI-02 → DI-04 | 1/0..* | doc.extractions.source_id | One exact source per extraction revision. Retries/new extraction separate from source content. |
| R027 | INF-03 → DI-04 | 1/0..* | doc.extractions.operation_id | Owner extraction publication binds to authorized logical generation. |
| R028 | DI-04 → DI-05 | 1/0..* | doc.spans.extraction_id | Each span belongs to exact extraction. Candidates may have no valid spans. |
| R029 | DI-02 → DI-06 | 1/0..* | doc.locators.source_id | Locators identify one source version independently of conversion output. |
| R030 | DI-06 → DI-05 | 1..*/0..* | doc.span_locators.span_id and locator_id. Same exact source check | Each usable span has at least one original locator, reusable across spans. Typed association in DI-05/06. Same source revision. |
| R031 | DI-04 → DI-07 | 1/0..* | doc.interpretations.extraction_id | Table or visual or notation interpretation belongs to one extraction revision. |
| R032 | DI-05 → DI-07 | 1..*/0..* | doc.evidence_links.interpretation_id and span_id typed bridge | Interpretation references one or more relevant source spans when published. Keep ordered associations and validation. |
| R033 | DI-04 → DI-08 | 1/0..* | doc.candidates.extraction_id | Candidates originate in one extraction, not canonical topic identity. |
| R034 | DI-05 → DI-08 | 1..*/0..* | doc.evidence_links.candidate_id and span_id typed bridge | Every retained candidate has traceable source evidence, via candidate-span bridge within DI-08. |
| R035 | DI-04 → DI-09 | 1/0..* | doc.quality_findings.extraction_id | Quality finding belongs to exact extraction context. |
| R036 | DI-05 → DI-09 | 0..*/0..* | doc.evidence_links.finding_id and span_id | Finding may cover whole extraction or specific spans. Association retains exact affected scope. |
| R037 | DI-07 → DI-09 | 0..*/0..* | doc.evidence_links.finding_id and target_interpretation_id | Quality finding can target table/visual/notation interpretations. No claim of readiness from extraction alone. |
| R038 | DI-06 → DI-09 | 0..*/0..* | doc.evidence_links.finding_id and locator_id | Associate original locations when identifiable. Missing location is limitation, not fabricated locator. |
| R039 | DI-05 → DI-10 | 1/0..* | doc.spans.id and extraction/source/current scope via eligible retrieval view with doc.retrieval_profiles | Scoped representation derived from exact eligible span, strategy/version and current quality gate. |
| R040 | DI-09 → DI-10 | 0..*/0..* | doc.quality_findings plus doc.evidence_links joined by affected extraction/span/interpretation. Retrieval eligibility live recheck | Current quality basis/current withdrawal consulted, rebuild or suppress affected representations. |
| R041 | DI-01 → CLO-01 | 1/0..* | clo.topics.material_id | Canonical topic belongs to authorized material root and consistent learner scope. |
| R042 | CLO-01 → CLO-02 | 1/0..* | clo.content_versions.topic_id and optional clo.topics.current_version_id | Content revision has one topic. Ready topic requires at least one ready revision. |
| R043 | CLO-02 → CLO-03 | 0..*/0..* | clo.concepts_in_content.content_id and concept_id | Revision-to-concept association belongs to CLO-03. Stable scoped concept identity and version context, avoid global concept profile. |
| R044 | CLO-03 → CLO-03 | 0..*/0..* | clo.concept_edges.from_concept_id and to_concept_id under content_id | Typed relationship components within CLO-03. Direction and source basis, reject invalid prerequisite cycles. |
| R045 | CLO-02 → CLO-04 | 1/0..* | clo.objective_versions.content_id | Exact CLO version owns objective revision. Ready CLO includes at least one verified usable objective. |
| R046 | CLO-03 → CLO-04 | 1..*/0..* | clo.objective_concepts.objective_id and concept_id | Each usable objective maps one or more scoped compatible concepts via CLO-03/04 association. |
| R047 | CLO-02 → CLO-05 | 1/0..* | clo.source_dependencies.content_id | Dependency link anchored to exact content revision, can additionally refine objective. |
| R048 | CLO-04 → CLO-05 | 0..1/0..* | clo.source_dependencies.objective_id conditional | Optional for content-level link. Mandatory for essential objective-specific dependencies. |
| R049 | DI-05 → CLO-05 | 0..1/0..* | clo.source_dependencies.span_id conditional source_supported | Each source-supported dependency link identifies specific span. Generated additions may carry no source claim. Many spans via multiple links. |
| R050 | DI-09 → CLO-05 | 0..*/0..* | clo.dependency_quality.dependency_id and finding_id | Link depends on current validated quality evidence where applicable. Exact extraction/source/locator via span. |
| R051 | CLO-02 → CLO-06 | 1/0..* | clo.blueprint_versions.content_id | Blueprint guidance associated to exact CLO version. Published ready CLO needs applicable matching blueprint. |
| R052 | CLO-04 → CLO-06 | 1..*/0..* | clo.blueprint_objectives.blueprint_id and objective_id | Mapping component within CLO-06 records one or more eligible objectives. Concept mappings consistent with objective links. |
| R053 | CLO-03 → CLO-06 | 0..*/0..* | clo.blueprint_concepts.blueprint_objective_id and concept_id. Verify exact objective_concepts mapping | Optional explicit guidance mappings must agree with objective-to-concept context, no independent semantics. |
| R054 | CLO-02 → CLO-07 | 1..*/0..* | clo.compatibility_targets.finding_id and content_id | Readiness can review one revision. Compatibility requires compared exact revisions with role. |
| R055 | CLO-04 → CLO-07 | 0..*/0..* | clo.compatibility_targets.finding_id and objective_id | Findings identify affected objective equivalence context, preserve version and withdrawal scope. |
| R056 | CLO-06 → CLO-07 | 0..*/0..* | clo.compatibility_targets.finding_id and blueprint_id | Blueprint readiness or comparative guidance reviewed against exact version(s). |
| R057 | A-01 → CLO-07 | 0..*/0..* | clo.compatibility_targets.finding_id and suitability_id | Use matching Assessment return through application as readiness evidence. No reciprocal mandatory publication dependency. |
| R058 | AC-02 → CLO-07 | 0..*/0..* | clo.compatibility_targets.finding_id and access_finding_id | Use matching accessibility result as evidence. Owner verifies meaning and current applicability. |
| R059 | ID-01 → T-01 | 1/0..* | teaching.lessons.learner_id | Lesson activity belongs to one learner independent of authentication session. |
| R060 | CLO-02 → T-01 | 1/0..* | teaching.lessons.initial_content_id | Selected compatible exact CLO revision at inception. Later compatible lesson revisions pin their own context. |
| R061 | CLO-04 → T-01 | 1..*/0..* | teaching.lesson_objectives.lesson_id and objective_id with lesson_version_id absent | Select one or more validated compatible objectives. Same owned topic scope. |
| R062 | INF-03 → T-01 | 1/0..1 | teaching.lessons.operation_id | One lesson-start result per durable originating action. |
| R063 | T-01 → T-02 | 1/0..* | teaching.lesson_versions.lesson_id and optional teaching.lessons.current_revision_id | Exact lesson root, one or more verified revisions when available. |
| R064 | CLO-02 → T-02 | 1/0..* | teaching.lesson_versions.content_id | Each lesson revision uses exact compatible CLO version, not an automatic latest lookup. |
| R065 | CLO-04 → T-02 | 1..*/0..* | teaching.lesson_objectives.lesson_version_id and objective_id | Ready lesson covers one or more compatible authorized objectives, validated sequence. |
| R066 | T-02 → T-03 | 1/0..* | teaching.lesson_events.lesson_version_id | Position/end references exact lesson revision. Current projection may resolve compatible revision. |
| R067 | T-01 → T-04 | 1/0..* | teaching.overrides.lesson_id | Effective lesson override versions scoped to learner's lesson. Preferences do not reset progress. |
| R068 | ID-06 → T-04 | 0..1/0..* | teaching.overrides.preference_id conditional rendering basis | Optional current/default preference basis for rendering, no copy of Identity authority. |
| R069 | T-01 → T-05 | 1/0..* | teaching.turns.lesson_id | Owned lesson/topic conversation and ordered questions, distinct action identities. |
| R070 | T-02 → T-05 | 0..1/0..* | teaching.reply_versions.lesson_version_id pending optional, required published | Pending question may precede verified lesson reply context. Published reply pins compatible content. |
| R071 | INF-03 → T-05 | 1/0..1 | teaching.turns.operation_id | One logical turn per durable question identity, distinct follow-ups remain distinct. |
| R072 | T-02 → T-06 | 0..1/0..* | teaching.citations.lesson_version_id exclusive content target | Citation applies to exact lesson revision OR exact reply revision, one typed content target per link. |
| R073 | T-05 → T-06 | 0..1/0..* | teaching.citations.reply_version_id exclusive content target via reply_versions.turn_id | Typed turn/reply revision target when citation belongs to response, exclusive from lesson-level target. |
| R074 | DI-05 → T-06 | 0..1/0..* | teaching.citations.span_id conditional source_supported | Source claim must reference actual validated span, multiple citations through multiple links. Generated claim may omit source reference if labeled. |
| R075 | CLO-04 → T-06 | 1/0..* | teaching.citations.objective_id | Claim belongs to authorized objective context matching lesson/reply version. |
| R076 | T-01 → T-07 | 1/0..* | teaching.activities.lesson_id | Authorized correction/revision activity belongs to owned lesson. |
| R077 | T-02 → T-07 | 0..1/0..* | teaching.activities.lesson_version_id optional | Correction or revision pins exact lesson revision when available. |
| R078 | LE-05 → T-07 | 0..1/0..* | teaching.activities.choice_id optional | Recommendation-directed work follows current learner choice. Independent chosen correction/activity allowed. |
| R079 | CLO-06 → A-01 | 1/0..* | assessment.suitability.blueprint_id | Assessment evaluates exact authorized draft/blueprint context without requiring publication first. |
| R080 | CLO-04 → A-01 | 1..*/0..* | assessment.suitability_targets.suitability_id and objective_id | Finding retains one or more exact objective contexts and validated dependencies. |
| R081 | A-02 → A-01 | 0..*/0..* | assessment.suitability_targets.suitability_id and item_id | Finding may name compatible item versions, blocked finding may lack usable item. No keys exposed to CLO. |
| R082 | A-03 → A-01 | 0..*/0..* | assessment.suitability_targets.suitability_id and rubric_id | Matching scoring contract evidence when available. Readiness references protected context by authorized contract. |
| R083 | AC-02 → A-01 | 0..*/0..* | assessment.suitability_targets.suitability_id and access_finding_id | Use matched access findings through application, Assessment decides executable suitability. |
| R084 | CLO-06 → A-02 | 1..*/0..* | assessment.item_targets.item_id and blueprint_id | Each usable item version maps compatible blueprint context(s), including draft suitability before issuance. |
| R085 | CLO-04 → A-02 | 1..*/0..* | assessment.item_targets.item_id and objective_id | Each usable item version maps one or more validated objectives/concepts. Measured pair selects approved explicit objective. |
| R086 | DI-05 → A-02 | 1..*/0..* | assessment.item_targets.item_id and span_id | Usable item has validated source span dependencies, multiple association links for affected sources. |
| R087 | A-02 → A-03 | 1/0..* | assessment.rubric_versions.item_id | Each executable item scoring version belongs to exact item revision. Issuance eligibility requires valid scoring contract. |
| R088 | ID-01 → A-05 | 1/0..* | assessment.attempts.learner_id | Assessment attempt belongs to one learner. |
| R089 | CLO-06 → A-05 | 1/0..* | assessment.attempts.blueprint_id | Attempt snapshots exact compatible blueprint published context. |
| R090 | T-01 → A-05 | 0..1/0..* | assessment.attempts.lesson_id conditional by role | Following-lesson assessment must link correct lesson. Diagnostic or separate practice may precede/omit lesson. |
| R091 | INF-03 → A-05 | 1/0..1 | assessment.attempts.operation_id | Stable authorized attempt-creation identity with distinct learner attempts. |
| R092 | A-05 → A-04 | 1/0..* | assessment.issuances.attempt_id | Each issued occurrence belongs to one attempt. Record order and exposure. |
| R093 | A-02 → A-04 | 1/0..* | assessment.issuances.item_id | Each issued occurrence snapshots one exact authorized item version. |
| R094 | A-03 → A-04 | 1/0..* | assessment.issuances.rubric_id | Issued valid item has exact compatible key/rubric version, hidden from learner. |
| R095 | A-04 → A-06 | 1/0..* | assessment.responses.issuance_id | Each response state belongs to one issued occurrence, unanswered/skip/unsure explicit. |
| R096 | A-05 → A-07 | 1/0..1 | assessment.finishes.attempt_id unique | At most one logical confirmed submission or explicit finish for attempt, may occur before evaluation. |
| R097 | A-06 → A-07 | 0..*/0..1 | assessment.finish_responses.finish_id and response_id. Response unique across finishes, issuance matches | Finish binds accepted response revisions from the same attempt, possibly empty or all skipped. Each response revision can belong to at most one confirmed finish snapshot. No later silent response change. |
| R098 | A-06 → A-08 | 1/0..* | assessment.evaluations.response_id | Assessment evaluation refers exact accepted response context, may record unscorable outcome. |
| R099 | A-03 → A-08 | 0..1/0..* | assessment.evaluations.rubric_id conditional scorable | Scorable evaluation requires exact compatible key/rubric context. Unscorable/withdrawal can lack applicable scoring contract. |
| R100 | INF-03 → A-08 | 1/0..* | assessment.evaluations.operation_id | Stable owner scoring/correction result context, no duplicate from retry. |
| R101 | A-08 → A-09 | 1/0..* | assessment.feedback_versions.evaluation_id | Feedback links exact evaluation and release/validity context. |
| R102 | A-02 → A-10 | 0..*/0..* | assessment.correction_targets.correction_id and item_id | Scoped correction target link or review context, at least one affected target across supported types. |
| R103 | A-03 → A-10 | 0..*/0..* | assessment.correction_targets.correction_id and rubric_id | Correction may withdraw scoring context. Exact affected rubric versions. |
| R104 | A-05 → A-10 | 0..*/0..* | assessment.correction_targets.correction_id and attempt_id | Attempt review may invalidate affected records. Owner and exact context required. |
| R105 | A-08 → A-10 | 0..*/0..* | assessment.correction_targets.correction_id and evaluation_id typed prior/replacement role | Typed links distinguish prior evaluation and authorized replacement, replacement optional. Versioned withdrawal cannot mutate old score silently. |
| R106 | ID-09 → A-10 | 0..1/0..* | assessment.corrections.report_id conditional | Approved review can originate from scoped report. Not required if source invalidation. |
| R107 | ID-01 → A-11 | 1/0..* | assessment.retired_summaries.learner_id | Retired summary belongs only to current authorized learner while retained. |
| R108 | ID-10 → A-11 | 1/0..* | assessment.retired_summaries.decision_id, no FK to detailed source or attempt. Opaque identifiers only as necessary | Identity confirmed material choice authorizes only permitted summaries, no live attempt/material FK, separate summary/account deletion. |
| R109 | ID-01 → LE-01 | 1/0..* | evidence.observations.learner_id | Scoped derived observation belongs to learner matching Assessment and objective. |
| R110 | A-08 → LE-01 | 1/0..* | evidence.observations.evaluation_id | Each observation derives from exact Assessment outcome revision, eligible only if current valid. |
| R111 | CLO-04 → LE-01 | 1/0..* | evidence.observations.objective_id | Exact compatible objective context of source fact, same learner and source. |
| R112 | CLO-03 → LE-01 | 1..*/0..* | evidence.observation_concepts.observation_id and concept_id | One or more aligned concept contexts through typed support association, not new scores. |
| R113 | ID-01 → LE-02 | 1/0..* | evidence.topic_progress.learner_id | Progress belongs to individual learner. |
| R114 | CLO-01 → LE-02 | 1/0..* | evidence.topic_progress.topic_id | Current scoped topic progress. Remove on material deletion. |
| R115 | T-03 → LE-02 | 0..*/0..* | evidence.topic_progress.end_event_id conditional completion and validated lesson context | Not-started/started may lack end. Completed projection requires confirmed compatible end fact. |
| R116 | A-07 → LE-02 | 0..*/0..* | evidence.topic_progress.finish_id conditional following-lesson completion | Completed projection requires matching following-lesson assessment submit/explicit finish, not evaluation score. |
| R117 | ID-01 → LE-03 | 1/0..* | evidence.concept_states.learner_id | Current concept evidence scoped to learner. |
| R118 | CLO-03 → LE-03 | 1/0..* | evidence.concept_states.concept_id | Compatible authorized concept context for projection. |
| R119 | LE-01 → LE-03 | 0..*/0..* | evidence.support_links.concept_state_id and observation_id | M:N support link components. Unknown can have no eligible observations, current valid support only. |
| R120 | ID-01 → LE-04 | 1/0..* | evidence.recommendations.learner_id | Recommendation is scoped individual and learner-controlled. |
| R121 | CLO-04 → LE-04 | 0..*/0..* | evidence.recommendations.objective_id conditional | Target compatible objective(s) if relevant, at least identifiable permitted concept/objective context. |
| R122 | CLO-03 → LE-04 | 0..*/0..* | evidence.recommendations.concept_id conditional | Target same-owner compatible concepts where relevant, no cross-learner longitudinal profile. |
| R123 | LE-01 → LE-04 | 0..*/0..* | evidence.support_links.recommendation_id and observation_id | Potential gap rationale requires mapped eligible support. Continuation/insufficiency may have no gap evidence. |
| R124 | ID-01 → LE-05 | 1/0..* | evidence.revision_choices.learner_id | Learner owns actual revision choice, independent of suggestion. |
| R125 | LE-04 → LE-05 | 0..1/0..* | evidence.revision_choices.recommendation_id optional | Choice may accept/dismiss suggestion or choose alternate path. If attached must match current recommendation. |
| R126 | A-05 → LE-05 | 0..*/0..* | evidence.choice_assessments.choice_id and attempt_id, later outcome | Optional later owned reassessment association, not a prerequisite to learner choice. |
| R127 | ID-01 → LE-06 | 1/0..* | evidence.measurement_pairs.learner_id | Pair context for one learner and permitted objective, no cross-learner pairing. |
| R128 | CLO-04 → LE-06 | 1/0..* | evidence.measurement_pairs.objective_id | Explicit approved comparable objective context. Other versions require verified equivalence. |
| R129 | A-08 → LE-06 | 0..*/0..* | evidence.pair_matches.pair_id and pre_evaluation_id/post_evaluation_id typed role | Pair item-match components with explicit pre/post sides. Eligible complete pair requires both independent comparable exact facts, exclusions can be incomplete. |
| R130 | LE-01 → LE-06 | 0..*/0..* | evidence.pair_matches.pre_observation_id/post_observation_id optional eligibility context, must match eval | Use current eligibility and withdrawal checks, no independent new grading or inactive summary links. |
| R131 | ID-07 → LE-06 | 0..1/0..* | evidence.measurement_pairs.consent_id conditional research | Where research use requires consent, verify current approved purpose and effective consent context. No research required for study. |
| R132 | INF-08 → LE-07 | 1/0..* | evidence.recalculations.fact_id | Recalculation references authoritative committed change/withdrawal, dedup by target scope/version. |
| R133 | LE-02 → LE-07 | 0..*/0..* | evidence.recalculations.progress_id typed target | Affected projection links when relevant, deletion may suppress/remove rather than recompute. Completion policy independent. |
| R134 | LE-03 → LE-07 | 0..*/0..* | evidence.recalculations.concept_state_id typed target | Affected concept/evidence scope dirty before current eligible rebuild. |
| R135 | LE-04 → LE-07 | 0..*/0..* | evidence.recalculations.recommendation_id typed target | Dependent rationale suppressed/withdrawn and rebuilt from survivors. |
| R136 | LE-06 → LE-07 | 0..*/0..* | evidence.recalculations.pair_id typed target | Pair eligibility or consent/deletion change triggers report recalculation. |
| R137 | LE-06 → LE-08 | 0..*/0..* | evidence.pilot_reports protocol/cohort/window filters join eligible evidence.measurement_pairs and pair_matches, computed membership | Report aggregates valid pairs under approved cohort/time and consent. Eligible contributors may be recomputed. |
| R138 | LE-02 → LE-08 | 0..*/0..* | evidence.pilot_reports same approved window joins current evidence.topic_progress, separate from learning gain | Report progress metric separately from learning-cycle/gain, approved authorized scope only. |
| R139 | LE-09 → LE-08 | 0..*/0..* | evidence.pilot_reports metrics computed through approved evidence.cycle_milestones and pair_matches plus spend.cost_attribution, no durable reverse FK | Aggregate references approved denominator/attribution basis. No mandatory reverse reference to report for each association. |
| R140 | T-01 → LE-09 | 0..*/0..* | evidence.cycle_milestones.lesson_id, start context and approved actual event | Authorized started topic/lesson and approved cohort/time denominator. Not authentication session. |
| R141 | A-07 → LE-09 | 0..*/0..* | evidence.cycle_milestones.finish_id matching same lesson/attempt | Approved engagement cycle assessment milestone from authoritative event, independent of valid pair. |
| R142 | A-09 → LE-09 | 0..*/0..* | evidence.cycle_milestones.feedback_id plus actual feedback_reviewed milestone (not merely feedback existence) | Minimal approved feedback-review milestone, not inference merely from feedback record existence. |
| R143 | LE-04 → LE-09 | 0..*/0..* | evidence.cycle_milestones.recommendation_id plus actual viewed/action milestone | Approved minimal view/action milestone for engagement, distinct from evidence or completion. |
| R144 | LE-05 → LE-09 | 0..*/0..* | evidence.cycle_milestones.choice_id optional acted-on event | Authorized action may satisfy next-step engagement milestone. No forced acceptance. |
| R145 | LE-06 → LE-09 | 0..*/0..* | evidence.measurement_pairs and pair_matches filtered into evidence.pilot_reports denominator separately from cycle milestones | Separate approved valid-pair denominator, not cycle or topic-completion count. |
| R146 | AI-08 → LE-09 | 0..*/0..* | spend.cost_attribution joined through billing_attempt_id and approved reporting scope into evidence.pilot_reports. Ledger economics counted once | Approved accounting association used via app, economic expenditure counted once, no new charge authoring. |
| R147 | DI-05 → AC-01 | 0..1/0..* | accessibility.representations.span_id typed owner target | Typed owner content target can be DI span/revision, exact authorized source context. |
| R148 | DI-07 → AC-01 | 0..1/0..* | accessibility.representations.interpretation_id typed owner target | Typed owner target for validated table/visual/notation equivalent where applicable. |
| R149 | CLO-02 → AC-01 | 0..1/0..* | accessibility.representations.content_id typed owner target | Representation bound to exact authorized CLO context when target is canonical. |
| R150 | T-02 → AC-01 | 0..1/0..* | accessibility.representations.lesson_version_id typed owner target | Typed owner content target exact lesson revision when representation is lesson. |
| R151 | T-05 → AC-01 | 0..1/0..* | accessibility.representations.reply_id exact reply through turn typed target | Typed turn/reply revision target when representation is dialogue. |
| R152 | A-02 → AC-01 | 0..1/0..* | accessibility.representations.item_id typed target | Assessment-owned permitted item fields only. Current issuance/exposure gate at delivery. |
| R153 | A-09 → AC-01 | 0..1/0..* | accessibility.representations.feedback_id typed target | Exact allowed feedback revision, no premature hidden solution exposure. |
| R154 | AC-01 → AC-02 | 0..1/0..* | accessibility.findings.representation_id conditional | Finding may reference exact representation, or evaluate owner candidate before derivation. |
| R155 | A-02 → AC-02 | 0..1/0..* | accessibility.findings.item_id conditional | Alternate or additional typed target for accessibility finding on item content, Assessment owns validity. |
| R156 | CLO-04 → AC-02 | 0..1/0..* | accessibility.findings.objective_id conditional | Finding scoped to objective dependency when essential meaning requires equivalent access. |
| R157 | AC-01 → AC-03 | 1/0..* | accessibility.representations.source_representation_id for translation kind | Translation/notation version bound to exact authorized representation, owner equivalence gate. |
| R158 | AC-01 → AC-04 | 1/0..* | accessibility.representations.source_representation_id for narration kind | Optional narration derived from verified approved text representation. |
| R159 | INF-01 → AC-04 | 0..1/0..* | accessibility.representations.object_id for narration candidate/ready, exact private version | Private exact audio object only after candidate produced. Ready requires valid object and text. |
| R160 | AC-04 → AC-05 | 1/0..* | accessibility.caption_text_units.narration_id plus version/kind/ordinal | Each segment or independent transcript ties to exact narration/text version. |
| R161 | T-02 → AC-06 | 1/0..* | accessibility.representations.lesson_version_id for static_text | Static text export pins exact authorized lesson content version. |
| R162 | AC-01 → AC-06 | 1/0..* | accessibility.representations.source_representation_id for static_text | Export includes validated accessible representation and exact source context. |
| R163 | INF-01 → AC-06 | 0..1/0..* | accessibility.representations.object_id for static_text, current authorized version | Private exact server object only once produced. Current authorization enforced on read. |
| R164 | INF-03 → AC-06 | 1/0..1 | accessibility.representations.operation_id for static_text | One intended export per accepted request, safe retry/revoke. |
| R165 | ID-01 → INF-01 | 0..1/0..* | runtime.object_versions.scope_learner_id typed owner, opaque lifecycle scope. Current verified fence | Learner-owned object must have verified owner path. Scoped nonlearner operational objects require distinct approved purpose, no bypass. |
| R166 | INF-03 → INF-01 | 0..1/0..* | runtime.object_versions.origin_operation_id optional | Originating operation when applicable. Protected backup/operational refs not necessarily a learner action. |
| R167 | INF-01 → INF-02 | 1/0..* | runtime.artifact_effects.object_id | Each staged/promotion/cleanup coordination effect targets exact object version, guarded against current attachment. |
| R168 | INF-03 → INF-02 | 0..1/0..* | runtime.artifact_effects.operation_id optional ordinary processing | Ordinary work relates to current operation. Independent removal reconciliation has scoped obligation instead. |
| R169 | INF-05 → INF-02 | 0..1/0..* | runtime.artifact_effects.claim_id optional worker | If worker-led, link exact current technical claim. Cleanup may use independent removal claim authority. |
| R170 | ID-01 → INF-03 | 0..1/0..* | runtime.operations.scope_kind and scope_learner_id plus runtime.operation_scope_links verified exact scope gates, opaque maintenance scope alternatives | Learner operations require verified owner. System/cohort/removal purpose can be independently authorized with no learner FK. |
| R171 | INF-03 → INF-04 | 0..1/0..* | runtime.jobs.operation_id conditional origin | Job originated from accepted logical operation or committed owner fact. At least one valid origin, never only volatile callback. |
| R172 | INF-08 → INF-04 | 0..1/0..* | runtime.jobs.fact_id conditional alternate origin | Dependent job can originate from committed fact. At least one authorized origin across operation/fact. |
| R173 | INF-04 → INF-05 | 1/0..* | runtime.job_claims.job_id, current_generation and open-claim uniqueness | Each claim belongs to one job, generation monotonic and current lease unique. |
| R174 | INF-04 → INF-06 | 1/0..* | runtime.job_events.job_id | Retry/replay/failure records belong to exact job, state persisted. |
| R175 | INF-05 → INF-06 | 0..1/0..* | runtime.job_events.claim_id optional | Claim-specific events pin actual generation. Queued or approved review may lack claim. |
| R176 | INF-03 → INF-07 | 1/0..* | runtime.publication_guards.operation_id plus result key | Operation may publish one logical result per intended target kind/revision with stable guard. |
| R177 | INF-05 → INF-07 | 0..1/0..* | runtime.publication_guards.claim_id conditional worker | Worker result requires live claim generation when committed. Bounded web result has no worker lease. |
| R178 | INF-03 → INF-08 | 0..1/0..* | runtime.outbox_events.operation_id optional | Originating operation reference where relevant. Authoritative committed owner fact can originate from synchronous owner decision. |
| R179 | INF-07 → INF-08 | 0..1/0..* | runtime.outbox_events.publication_id optional owner result | Fact can be created with result guard or other authoritative owner mutation. Atomic owner/fact commit. |
| R180 | T-03 → INF-08 | 0..1/0..* | runtime.outbox_events fact_owner/fact_kind/owner_fact_key/fact_revision typed teaching.lesson_events.id | Typed teaching position/end fact is an owner origin when relevant, other fact types allowed by owner contract. |
| R181 | A-07 → INF-08 | 0..1/0..* | runtime.outbox_events typed owner fact from assessment.finishes.id | Typed Assessment finish fact triggers durable dependent handling, no score authority in queue. |
| R182 | A-08 → INF-08 | 0..1/0..* | runtime.outbox_events typed owner fact from assessment.evaluations.id | Typed authoritative evaluation revision fact is delivered to LE by app. |
| R183 | A-10 → INF-08 | 0..1/0..* | runtime.outbox_events typed owner fact from assessment.corrections.id | Typed Assessment withdrawal/correction fact overrides stale predecessor. |
| R184 | DI-09 → INF-08 | 0..1/0..* | runtime.outbox_events typed owner fact from doc.quality_findings.id | Typed source quality change fact supports affected downstream withdrawal. |
| R185 | CLO-07 → INF-08 | 0..1/0..* | runtime.outbox_events typed owner fact from clo.compatibility_findings.id | Typed compatibility/withdrawal result, no nested reciprocal call. |
| R186 | ID-10 → INF-08 | 0..1/0..* | runtime.outbox_events typed opaque identity.deletion_decisions.id and protected sequence, no mandatory live origin FK | Typed protected decision identity/scope for purge. No resurrection if live decision record later removed. |
| R187 | INF-08 → INF-09 | 1/0..* | runtime.consumer_effects.fact_id | One or more eligible consumer effects per fact, each deduplicated by intended consumer/revision. |
| R188 | INF-04 → INF-09 | 0..1/0..* | runtime.consumer_effects.job_id optional | Asynchronous consumer may have durable job, synchronous owner effect can still deduplicate through contract. |
| R189 | INF-10 → INF-04 | 0..*/0..* | runtime.job_admissions.job_id and admission_id. All applicable class/resource allocations | Applicable class and per-learner/global resource accounting reflected consistently. No duplicate counter increments on retry. |
| R190 | ID-10 → INF-11 | 1/0..1 | identity.deletion_decisions.id and recovery.revocation_receipts.decision_id with independently protected decision reference/sequence outside DB rollback | One minimal protected decision record per confirmed decision/sequence. Independent of application backup and live-record presence. |
| R191 | INF-11 → INF-12 | 1/0..* | recovery.purge_obligations.receipt_id to live shadow, protected independent decision required | Each scoped removal obligation refers protected decision identity and exact owner scope. Independent evidence required. |
| R192 | INF-01 → INF-12 | 0..1/0..* | recovery.purge_obligations.object_id optional while live and target_ref opaque beyond purge | When obligation removes bytes, target exact opaque version even after object ref purged. Recheck current authorized references. |
| R193 | INF-12 → INF-02 | 0..1/0..* | runtime.artifact_effects.purge_id optional, orphan cleanup separate | Scoped removal coordination can be traced to applicable obligation. Orphan cleanup may be independent. |
| R194 | INF-03 → INF-13 | 0..1/0..* | recovery.processor_obligations.operation_id conditional, detach optional private references under approved retention | Processor copy obligation can refer authorized originating operation minimally even after educational payload purged. |
| R195 | AI-03 → INF-13 | 0..1/0..* | recovery.processor_obligations.billing_attempt_id optional scope | Processor operation/charge correlation when applicable. Removal independent of actual charge resolution. |
| R196 | INF-12 → INF-13 | 0..1/0..* | recovery.processor_obligations.purge_id once deletion obligation exists | Processor copy may exist before revocation. Coordinate scoped removal through corresponding purge obligation. |
| R197 | INF-11 → INF-14 | 0..*/0..* | recovery.run_checks.receipt_id plus recovery.backup_runs.coverage_ref and separately protected latest history verification | Recovery evidence proves coverage/latest sequence from independent history. Not a FK inside restored DB alone. |
| R198 | INF-12 → INF-14 | 0..*/0..* | recovery.run_checks.purge_id for owner-specific backup expiry verification | Restricted backup expiry or restore verification supplies applicable deletion evidence, does not substitute for actual owner purge. |
| R199 | INF-14 → INF-15 | 0..1/0..* | runtime.review_events.run_id optional recovery correlation | Minimized scoped optional operational correlation after authorized recovery. |
| R200 | INF-03 → INF-15 | 0..1/0..* | runtime.review_events.operation_id optional opaque/minimized correlation via operation stub. Detach when approved | Optional opaque operation correlation, not mandatory persistent FK after minimization/deletion. |
| R201 | AI-03 → INF-15 | 0..1/0..* | runtime.review_events.billing_attempt_id optional approved cost correlation | Optional minimized accounting/incident correlation, charge ledger remains authoritative. |
| R202 | AI-01 → AI-03 | 1/0..* | spend.billing_attempts.basis_id exact qualified version | Each attempt pins one qualified immutable request/pricing basis. |
| R203 | INF-03 → AI-03 | 1/0..* | spend.billing_attempts.operation_id while live, origin_operation_ref remains opaque permitted minimum | One operation may produce separately authorized billable attempts. Each attempt scoped to one originating action. |
| R204 | ID-01 → AI-02 | 0..1/0..* | spend.caps.cap_kind, cap_scope_namespace, cap_subject_id and conditional scope_learner_id | Learner-specific cap subject equals the verified learner identity. Operation/cohort/other approved subjects have distinct typed scope, no mandatory learner FK for system scope. U219 prevents duplicate typed subject/window balances. |
| R205 | INF-03 → AI-02 | 0..1/0..* | spend.caps.operation_id for operation cap, matching cap_subject_id in operation namespace | Operation-specific cap has exact operation context, otherwise distinct approved subject scope. Enforce type-specific scope without making live optional references part of the immutable cap key. |
| R206 | AI-03 → AI-04 | 1/0..1 | spend.reservations.billing_attempt_id unique | At most one atomic reservation per immutable billing attempt, unique retry key. |
| R207 | AI-02 → AI-04 | 1..*/0..* | spend.cap_allocations.reservation_id and cap_id, exactly all applicable under policy guard | Each committed reservation covers at least one and every applicable cap via reservation-cap allocations, all atomic. |
| R208 | AI-04 → AI-05 | 1/0..1 | spend.dispatch_claims.reservation_id unique and runtime.operation_scope_links dispatch snapshot | One confirmed active covering reservation can authorize at most one initial dispatch claim. Current revocation serialized. |
| R209 | INF-05 → AI-05 | 0..1/0..* | spend.dispatch_claims.claim_id conditional worker and runtime.operation_scope_links current gate epoch snapshot | Worker call requires current live scope and claim at authorization, web bounded call still needs equivalent authorization and reservation. |
| R210 | AI-03 → AI-06 | 1/0..* | spend.provider_evidence.billing_attempt_id | Provider references/status/usage evidence correlate to internal billing attempt. IDs may be absent until returned. |
| R211 | AI-05 → AI-06 | 0..1/0..* | spend.provider_evidence.dispatch_id optional | Evidence may confirm possible send or unused exposure. Report actual initiation if known, absence ambiguous. |
| R212 | AI-04 → AI-07 | 1/0..* | spend.ledger_events.reservation_id and spend.allocation_events.ledger_event_id/allocation_id | Atomic charge/settlement/adjustments apply to originating reservation and same applicable cap set. |
| R213 | AI-06 → AI-07 | 0..*/0..* | spend.ledger_evidence.ledger_event_id and evidence_id, approved internal unused proof if no provider ID | Use qualified actual charge/status evidence where available, unique reconciliation effects. Verified unused exposure allowed based on documented pre-send proof. |
| R214 | AI-03 → AI-08 | 1/0..* | spend.cost_attribution.billing_attempt_id | One internal billing attempt under allowed operation context, including unsettled exposure. |
| R215 | AI-07 → AI-08 | 0..*/0..* | spend.cost_attribution to billing_attempt_id then reservation and ledger_events economic effect once, not allocation sums | Verified charge/adjustment attribution per approved window, do not duplicate across cap allocations or bundles. |
| R216 | DI-01 → AI-08 | 0..1/0..* | spend.cost_attribution.material_ref opaque conditional minimized | Optional permitted opaque attribution scope, relinquish private backlinks on deletion, not live evidence. |
| R217 | A-05 → AI-08 | 0..1/0..* | spend.cost_attribution.assessment_ref opaque conditional minimized | Optional permitted assessment attribution, no detailed answers or source payload. Minimize on deletion. |
| R218 | LE-01 → LE-07 | 0..*/0..* | evidence.recalculations.observation_id typed target | Identify affected observations from withdrawal/correction, suppress stale observations and recalculate. |
| R219 | T-02 → AC-02 | 0..*/0..* | accessibility.findings.lesson_version_id typed review context | Typed owner review links exact content/revision when evaluating access before/with derivative generation. |
| R220 | DI-07 → AC-02 | 0..*/0..* | accessibility.findings.interpretation_id typed review context | Typed owner review links exact content/revision when evaluating access before/with derivative generation. |
| R221 | ID-04 → INF-08 | 0..1/0..* | runtime.outbox_events typed owner fact from identity.sessions.id | Identity session fact may trigger authorized scoped effects. No token or private credential in event. |
| R222 | ID-07 → INF-08 | 0..1/0..* | runtime.outbox_events typed owner fact from identity.consent_choices.id | Use committed consent choice/withdrawal context for permitted research re-evaluation. |
| R223 | DI-04 → INF-08 | 0..1/0..* | runtime.outbox_events typed owner fact from doc.extractions.id | Committed owner extraction revision fact coordinates validated CLO preparation. |
| R224 | CLO-02 → INF-08 | 0..1/0..* | runtime.outbox_events typed owner fact from clo.content_versions.id | Current published canonical revision event coordinates downstream teaching and assessment context. |
| R225 | CLO-06 → INF-08 | 0..1/0..* | runtime.outbox_events typed owner fact from clo.blueprint_versions.id | Blueprint readiness or withdrawal communicated through owner fact, no executable keys. |
| R226 | AC-02 → INF-08 | 0..1/0..* | runtime.outbox_events typed owner fact from accessibility.findings.id | Shared validation finding routed to owning domain, not an authoritative score or canon. |
| R227 | ID-07 → LE-08 | 0..*/0..* | identity.consent_choices current purpose joined to evidence.pilot_reports approved cohort/window, computed membership | Approved current consent and cohort/window determine eligible report population. Avoid identifiable retention beyond policy. |
| R228 | T-01 → LE-08 | 0..*/0..* | teaching.lessons authorized starts joined to evidence.pilot_reports approved cohort/window | Approved starts from learner-owned lesson context, separate from consent or FR-041 completion. |
| R229 | A-05 → LE-08 | 0..*/0..* | assessment.attempts approved assessed counts joined to evidence.pilot_reports scope/window | Approved assessed counts from authoritative attempt status, no raw response or definitive score duplication. |
| R230 | A-04 → AC-01 | 0..1/0..* | accessibility.representations.issuance_id conditional current item delivery | Item representation delivery for a learner must honor exact issued occurrence and current exposure. Draft validation does not require issuance. |
| R231 | A-07 → A-08 | 1/0..* | assessment.evaluations.finish_id and verify assessment.finish_responses includes response_id under same attempt | A published evaluation of a submitted item must bind the durable confirmed submission or explicit finish of the same attempt and response snapshot. Pending evaluation intent precedes a verified result. |
| R232 | ID-02 → ID-03 | 0..1/0..* | identity.login_transactions.binding_id conditional verified | If a sign-in transaction retains the resolved binding, reference the verified issuer/subject mapping only after validation. No binding is required for unverified or failed transactions. |
| R233 | ID-09 → DI-09 | 0..1/0..* | doc.quality_findings.report_id optional approved review | When an approved scoped report triggers source-quality review, reference the permitted report identity through application coordination. Source owner retains the quality decision. |
| R234 | ID-09 → T-07 | 0..1/0..* | teaching.activities.report_id optional teaching correction | When a learner discrepancy report triggers an approved teaching correction, reference the scoped report without duplicating sensitive payload. Teaching remains authoritative for correction. |

## 6. Transaction, authorization and lifecycle cross-check

[Transaction and Integrity Design](TRANSACTION_AND_INTEGRITY_DESIGN.md) specifies read/write sets and serialization for each workflow. The essential boundaries here are as follows.

- Identity's current scope fence gates every protected read, change, claim, transfer, and publication. Create opaque account/material/summary fence before usable owner state, lock account first and affected scopes in stable order for mutations. Current owner scope also applies to search/retrieval, authorized object read, exports, status and stale cache links. Application and owner contracts enforce typed purpose/exposure. Database roles/row policies provide defense in depth and do not silently accept ADR-012.
- PostgreSQL holds private owner metadata and owner intent, job/outbox, result/consumer guards, transaction and charge evidence. Confirm owner acceptance and durable handoff together, exact object bytes verified before acceptance not atomic with database. Candidates remain private until committed owner reference. Concurrent object cleanup fences attachment using exact object/version and current owner references. Reconcile incomplete/ambiguous object state and late results. No distributed commit.
- Assessment owns executable item/role/key/rubric, issued occurrence and exposure, response versions, confirmed finish and exact snapshot, authoritative evaluation and feedback. Correction records explicit supersession/withdrawal. Learning Evidence consumes committed facts, only eligible current independent comparable pair context and valid supporting observations. Completion under FR-041 requires Teaching end and following-lesson Assessment submit/explicit finish, independent of score eligibility. Evidence withdrawal alone does not reverse valid completion. Deletion removes active progress and dependent detailed history. No LE score authority or inactive summary links.
- Identity decision is irrevocable after confirmation. Shared recovery evidence protects independent history across backup rollback, each domain owner purges its own records and application enforces immediate denial before confirming. Account scope blocks all learner operations and includes summaries. Material default full history removal, only explicitly retained minimal inactive summary (date/type, valid aggregate where scorable, counts scorable/skipped/uncertain/invalidated, necessary opaque retired identifiers. Technical opaque owner/decision/key are policy-minimized). No material/topic/concept/source names or live links, keys or answers, no active learning/evidence/cost-cycle influence. Local static downloads remain learner-controlled. Purge/backup expiries are independently tracked, pending Q-06. Revoked record/account cannot be reconstructed by restored old state or late worker.
- Stable operation and job/claim identities and distinct internal external billing attempt. At-least-once delivery and unique logical publication/consumer effects. Database-authoritative claim expiry and advance fence older generation. Candidate validation requires owner scope/revision and live claim. Restore checks job/claim/session compatibility and replays current revocations before ordinary serving or dispatch, reconciles unknown external outcomes.
- Shared INR authority atomically reserves maximum against every applicable cap using stable policy membership and deterministic locks across typed cap-window identities, immutable request basis and idempotent attempt key. Actual overage recorded and affected dispatch suspended, no duplicate releases/adjustments. One-time pre-dispatch authorization uses current scope/lease and confirmed covering reservation in transaction ordered against revocation. Revocation-first denies new dispatch. Dispatch authorization-first is considered in flight for lifecycle even before physical send. Recheck immediately before transport and suppress a demonstrably uninitiated transfer when revocation is detected. If handoff is uncertain, retain exposure, stop further transfer where feasible and reconcile. Late educational publication remains denied. Locks are released before network I/O. PostgreSQL cannot atomically commit an external network write with a revocation transaction, and the final check cannot eliminate that race or establish exactly-once physical execution. Internal correlation exists before send, provider ID recorded when returned/available. Unknown acceptance/usage retains exposure and requires qualified status/idempotent replay or reviewed separately reserved additional attempt while earlier exposure remains. No revoked educational replay. The conceptual lock order and conflict semantics require implementation qualification under [Transaction and Integrity Design Section 2](TRANSACTION_AND_INTEGRITY_DESIGN.md#2-transaction-isolation-choices-and-lock-ordering).

## 7. Approvals, implementation proof and handoff

| Review dependency | Physical design implication |
| --- | --- |
| Q-01 | Approved STEM corpus, objective and source boundary, representative dependency sizes and evidence fixtures. |
| Q-02 | Genuine PPT/PPTX separate feasibility, approved input/resource limits, capacity/fairness/lease/retry policies. Test queue, indexes and transaction contention. |
| Q-03 | Supported script/terminology/narration and comparable multilingual representations, qualifications and retrieval strategy review. |
| Q-04 | Identity provider/eligibility/session/link/recovery/CSRF and secure credential representation. |
| Q-05 | Qualified provider/model/price/rate, INR precision/FX/budgets, comparable item/rubric and pilot sample/threshold/metric evidence. |
| Q-06 | Existing deletion policy approval including proposed 30/90 days, minimal audit/accounting evidence, active/inactivity and export/consent policy, processor terms, independent revocation mechanism, privacy/legal, restore objectives, protected backup and recovery role evidence. |
| Q-07 | Actual device/AT/network and usability/timing review, accessible status and constrained query evaluation. |
| Q-08 | Authorized report, appeal and correction scope, minimized report/retention. |
| Q-09 | Validated source visual/notation scope and accessible objective/item equivalence/withdrawal. |
| Q-10 | Future prioritization only. No Post-MVP or Advanced model scope proposed. |
| Technical proof | Verify every unique/check/FK, typed target/current state, selected relation decomposition and row policies/transaction scope. Test two learners, cross-owner/cross-version joins, stale workers, duplicate delivery, cap races, exact object staging/cleanup and revocation ordering, provider unknowns, withdrawal and isolated backup restore. Evaluate supported PostgreSQL major, queue library integration and compatible migration without accepted implementation commitments. |
| Performance proof | Measure approved data/corpus/workload, query plans, indexes/write cost, locks, connection pool, cap and queue contention, fair service and purge/restore times. No benchmark, capacity or timing guarantee established. |

The proposal is design-only. No DDL, ORM, migrations, test implementation or physical infrastructure change is authorized by this document. Independent review determines which candidate tables, constraints and storage sharing advance into implementation design.
