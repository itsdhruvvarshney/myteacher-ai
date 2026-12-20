# MyTeacher AI — Logical Data Model

## 1. Scope, source and maturity

This Phase 3.3.2 logical model accounts for all 83 inventory groups in [Database Requirements Section 4](DATABASE_REQUIREMENTS.md#4-domain-wise-logical-entity-inventory). It complements [ER Diagrams and Relationship Catalog](ER_DIAGRAM.md) using identical IDs, ownership and cardinalities. The authoritative [PRD](../product/PRD.md), [Scope](../product/SCOPE.md), [ADR register](../architecture/ARCHITECTURE_DECISIONS.md), [System Architecture](../architecture/SYSTEM_ARCHITECTURE.md), [Component Design](../architecture/COMPONENT_DESIGN.md), [Data Flow](../architecture/DATA_FLOW.md), [Async Processing](../architecture/ASYNC_PROCESSING.md) and [Security and Trust Boundaries](../architecture/SECURITY_TRUST_BOUNDARIES.md) remain unchanged. No physical table, SQL type/DDL, ORM model, Alembic migration, API path, infrastructure service or vendor is selected. Candidate entities/keys/references/associations are logical modeling proposals to review and validate before physical design. Some logical entities may need multiple normalized components, while logical groups may share storage if their distinct integrity, access, lifecycle and ownership remain enforceable.

All entries are MVP-related. E means explicit requirement or existing architectural control from the requirements inventory, I means supporting information inferred to meet the approved behavior. Candidate realization is a proposal. FR-046–FR-049 remain Post-MVP and FR-050–FR-056 Advanced, without model commitments. The 24 existing ADR statuses remain 20 proposed, 4 deferred and 0 accepted. Q-01 through Q-10 remain open. Proposed 30-day active-copy purge and 90-day backup expiry remain pending Q-06.

## 2. Logical key, cardinality and ownership conventions

| Convention | Requirement |
| --- | --- |
| Candidate primary key | Unique stable opaque identity or compound logical identity over an existing identity plus independent intended revision or effect. Names below express key semantics, not PostgreSQL column names or types. Do not derive identity from mutable filename, email, UI position, client timestamp or unavailable provider-generated identifier. A compound identity may be represented physically by a surrogate plus uniqueness after review. |
| Candidate foreign keys | Read the per-entity referenced targets as scoped reference roles (exact identity/version). F is candidate live FK. A is association endpoint/bridge keyed by both exact endpoints plus role/version as applicable. P is conditional typed live reference. Implement type-specific association or checked context. X is opaque/protected/external ref without mandatory live FK across purge or system boundary. D is derivation/validation relationship that can be a derived membership or explicit provenance link. Every candidate live reference enforces same authorized learner and compatible scope. |
| Cardinality | Each incoming or outgoing relationship states parent(s) per dependent and dependent(s) per parent, respectively (1, 0..1, 0..*, 1..*). Catalog R001–R234 in ER_DIAGRAM.md is the common rationale and authoritative proposed relationship listing. Minimum cardinalities for readiness/commit apply only at that required lifecycle gate, not to unpublished, incomplete or withdrawn candidates. Conditional roles never grant authorization through mere presence of a key. |
| Null and absence | Required information means necessary for the indicated applicable committed state. Draft, pending or excluded information can be absent with explicit reason where allowed. Optional field values are distinct from empty, unavailable, withheld, skipped, uncertain or invalid. No manufactured score, zero usage or fabricated source on absence. |
| Scope and writer | Identity establishes current actor and ownership. Domain owner is sole authoritative writer for its records, application coordinates owner commands/transactions. All learner-private links carry an enforceable direct owner or unambiguous owner path. Where owner scope repeated for isolation/performance, it is constrained to match canonical owner. Worker, reviewer, system/cohort and maintenance contexts require narrow purpose, not a general bypass. |
| Versioning | Published content/facts preserve original exact references and meaning until authorized correction/supersession or lifecycle removal. Current pointers/rebuildable views do not rewrite history. Representation schema and semantic/scoring/access equivalence are independent. Effective version/claim/decision fences and stable operation identity guard stale writes. |
| Lifecycle | Current authorization at read/write/transfer/publication, immediate product denial at accepted deletion, distinct owner purge and verified physical removal, protected independent revocation history through restorable-copy horizon. Mixed dependency records must be withdrawn/purged when deleted contribution cannot be separated. No automatic revival by restoration, stale worker, cached reference or late event. |
| Normalization and storage | Preserve functional dependencies and authoritative ownership. Association endpoints, revision keys, order and effect identities must stay addressable. View/cache/derived value may be computed or materialized with invalidation. Store qualified external/object metadata locally as needed, actual bytes or processor evidence held in scoped external storage. No physical normalization strategy or deployment commitment selected. |

## 3. Domain entity specifications

Required and optional attribute lists below describe semantic information in addition to the candidate relationship keys. Each entity carries its owner/purpose and relevant current authorization, version and lifecycle context through the identified paths, so these controls apply whether chosen storage uses separate records or owner-scoped components. Related relationships listed as outbound are references held by a dependent or derivation/association, not an invitation for the source owner to mutate the dependent.

### 3.1 Identity & Learner Management

#### ID-01 — Internal learner

- **Purpose, owner and classification.** Learner identity. Identity & Learner Management. MVP (E). Candidate form is Entity.
- **Candidate primary key.** Opaque learner identity.
- **Required semantic information.** Internal account authority, eligibility/access disposition.
- **Optional or conditional information.** Minimum approved account metadata.
- **Candidate foreign keys / referenced entities and cardinality.** Independent root/controlled reference within its defined scope. No mandatory incoming entity FK in the current logical model.
- **Dependent links.** R001 ID-02 (1/0..*), R002 ID-03 (0..1/0..*), R003 ID-04 (1/0..*), R006 ID-05 (1/0..*), R007 ID-06 (1/0..*), R008 ID-07 (1/0..*), R009 ID-08 (1/0..*), R010 ID-09 (1/0..*), R011 ID-10 (1/0..*), R018 DI-01 (1/0..*), R021 DI-03 (1/0..*), R059 T-01 (1/0..*), R088 A-05 (1/0..*), R107 A-11 (1/0..*), R109 LE-01 (1/0..*), R113 LE-02 (1/0..*), R117 LE-03 (1/0..*), R120 LE-04 (1/0..*), R124 LE-05 (1/0..*), R127 LE-06 (1/0..*), R165 INF-01 (0..1/0..*), R170 INF-03 (0..1/0..*), R204 AI-02 (0..1/0..*).
- **Uniqueness and integrity.** Unique learner identity. One current access state.
- **Versioning, lifecycle and deletion.** Account revocation ends access and owner paths. Purge account data and sessions. Independently protected revocation remains.
- **Authorization and isolation.** Own account only, Identity-controlled. No provider token is account authority.
- **Candidate storage and normalization.** Account root. Eligibility detail can share ID-05's realization if the two states remain distinguishable.

#### ID-02 — Verified identity binding

- **Purpose, owner and classification.** Verified provider binding. Identity & Learner Management. MVP (E). Candidate form is Association.
- **Candidate primary key.** Binding identity.
- **Required semantic information.** Exact trusted issuer, subject, learner reference, verification and binding state.
- **Optional or conditional information.** Minimum verified link/recovery evidence.
- **Candidate foreign keys / referenced entities and cardinality.** R001 ID-01 via learner (F, 1 parent / 0..* dependent).
- **Dependent links.** R004 ID-04 (1/0..*), R232 ID-03 (0..1/0..*).
- **Uniqueness and integrity.** Unique exact issuer/subject across bindings. A binding cannot attach to two learners.
- **Versioning, lifecycle and deletion.** Preserve binding provenance while authorized. Conflicting link rejected. Revoke/retire on account deletion.
- **Authorization and isolation.** Identity only for binding. Proof of both identities and explicit approved linking.
- **Candidate storage and normalization.** Separate association candidate, or scoped credential metadata. Never email identity matching.

#### ID-03 — Authentication transaction

- **Purpose, owner and classification.** Bound sign-in transaction. Identity & Learner Management. MVP (I). Candidate form is Technical record.
- **Candidate primary key.** Unpredictable login transaction identity.
- **Required semantic information.** Trusted issuer, browser binding, expected redirect, protected state/nonce/verifier, expiry, consumption state.
- **Optional or conditional information.** Resolved learner/binding only after verification.
- **Candidate foreign keys / referenced entities and cardinality.** R002 ID-01 via resolved learner (P, 0..1 parent / 0..* dependent), R232 ID-02 via resolved binding (P, 0..1 parent / 0..* dependent).
- **Dependent links.** R005 ID-04 (0..1/0..1).
- **Uniqueness and integrity.** Single-use atomic claim. State and transaction binding unique as required. No session from failed/ambiguous exchange.
- **Versioning, lifecycle and deletion.** Short-lived pending/claimed/consumed/failed/expired. Minimize retained credential materials under approved policy.
- **Authorization and isolation.** Identity/auth integration only. Protected secret material. Pre-auth actor untrusted.
- **Candidate storage and normalization.** Implementation-managed authentication transaction. Not learner profile data.

#### ID-04 — Application session

- **Purpose, owner and classification.** Application session. Identity & Learner Management. MVP (E). Candidate form is Technical record.
- **Candidate primary key.** Opaque revocable session identity.
- **Required semantic information.** Verified learner/binding, establishment, expiry, revocation and protected session-proof context.
- **Optional or conditional information.** Rotation predecessor. Provider session metadata only when needed.
- **Candidate foreign keys / referenced entities and cardinality.** R003 ID-01 via learner (F, 1 parent / 0..* dependent), R004 ID-02 via verified binding (F, 1 parent / 0..* dependent), R005 ID-03 via login transaction (P, 0..1 parent / 0..1 dependent).
- **Dependent links.** R221 INF-08 (0..1/0..*).
- **Uniqueness and integrity.** One identity per issuance. Rotation invalidates predecessor. Current server state authoritative.
- **Versioning, lifecycle and deletion.** Rotate at sign-in/recovery/switch as specified. Logout and account deletion revoke immediately, then retire per policy.
- **Authorization and isolation.** Identity validates current session every protected operation. No worker/customer-token reuse.
- **Candidate storage and normalization.** Session authority managed record. Credential representation reviewed in Q-04.

#### ID-05 — Learner profile and eligibility declaration

- **Purpose, owner and classification.** Profile and eligibility. Identity & Learner Management. MVP (E). Candidate form is Entity.
- **Candidate primary key.** Learner identity plus effective profile revision.
- **Required semantic information.** Adult eligibility declaration/state separate from optional profile.
- **Optional or conditional information.** Optional education level/field and permitted effective versions.
- **Candidate foreign keys / referenced entities and cardinality.** R006 ID-01 via profile learner (F, 1 parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** At most one current applicable profile/eligibility state per learner.
- **Versioning, lifecycle and deletion.** Version changing choices. Declared under-age blocked. Delete with account. Never use as achievement evidence.
- **Authorization and isolation.** Own learner. Scoped context only. No disability inference.
- **Candidate storage and normalization.** May share physical profile/account record with ID-01 while preserving eligibility, optionality and revision.

#### ID-06 — Learner preferences

- **Purpose, owner and classification.** Learner preference. Identity & Learner Management. MVP (E). Candidate form is Entity.
- **Candidate primary key.** Learner identity plus effective preference revision.
- **Required semantic information.** Effective version. Approved defaults for language and optional setting disposition.
- **Optional or conditional information.** English/Hindi/Hinglish choice, depth/pace/examples, narration, text size, reduced motion and permitted resets.
- **Candidate foreign keys / referenced entities and cardinality.** R007 ID-01 via preferences learner (F, 1 parent / 0..* dependent).
- **Dependent links.** R068 T-04 (0..1/0..*).
- **Uniqueness and integrity.** One current choice per learner/preference purpose. Updates compare effective revision.
- **Versioning, lifecycle and deletion.** Preserve topic/progress. Edit/reset. Delete with account.
- **Authorization and isolation.** Own learner. Teaching/Accessibility get permitted choices only.
- **Candidate storage and normalization.** Could be component of current learner profile or versioned preference record. No educational scoring.

#### ID-07 — Consent/privacy choice

- **Purpose, owner and classification.** Consent and privacy decision. Identity & Learner Management. MVP (E). Candidate form is Entity.
- **Candidate primary key.** Consent decision identity.
- **Required semantic information.** Learner, purpose, choice, effective notice/policy version, recorded time.
- **Optional or conditional information.** Withdrawal or predecessor.
- **Candidate foreign keys / referenced entities and cardinality.** R008 ID-01 via consent learner (F, 1 parent / 0..* dependent).
- **Dependent links.** R131 LE-06 (0..1/0..*), R222 INF-08 (0..1/0..*), R227 LE-08 (0..*/0..*).
- **Uniqueness and integrity.** One effective current choice per learner/purpose. Separate opt-in and training policy.
- **Versioning, lifecycle and deletion.** Withdrawal updates current purpose, triggers eligible research removal/recompute. Policy-governed history then delete.
- **Authorization and isolation.** Identity authority. Optional participation. Approved reviewer sees scoped consent only.
- **Candidate storage and normalization.** Distinct lifecycle record from profile or versioned consent decisions. Not generic implicit consent flag.

#### ID-08 — Account privacy/access/export request

- **Purpose, owner and classification.** Privacy/access/export request. Identity & Learner Management. MVP (E). Candidate form is Entity.
- **Candidate primary key.** Privacy request identity.
- **Required semantic information.** Verified learner/scope, request type, durable operation/status.
- **Optional or conditional information.** Authorized account export object/result, deadline per approved policy.
- **Candidate foreign keys / referenced entities and cardinality.** R009 ID-01 via requester (F, 1 parent / 0..* dependent), R014 INF-03 via privacy operation (F, 1 parent / 0..1 dependent), R015 INF-01 via account export object (P, 0..1 parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** Same logical request recovers same outcome. Export not shared with static lesson download.
- **Versioning, lifecycle and deletion.** Pending/fulfilled/failed/revoked. Recheck before assembly/download. Remove scope-dependent result on deletion.
- **Authorization and isolation.** Verified owner or scoped privacy operation only, limited export fields.
- **Candidate storage and normalization.** Request and outcome record may share generic operation metadata but owner remains Identity.

#### ID-09 — Privacy/account security or discrepancy report context

- **Purpose, owner and classification.** Privacy/security or discrepancy report. Identity & Learner Management. MVP (E). Candidate form is Entity.
- **Candidate primary key.** Report identity.
- **Required semantic information.** Verified scoped requester, report category/purpose, permitted acknowledgement/status.
- **Optional or conditional information.** Minimal target/context and assigned reviewer/correction fact.
- **Candidate foreign keys / referenced entities and cardinality.** R010 ID-01 via reporter (F, 1 parent / 0..* dependent), R016 INF-03 via report operation (P, 0..1 parent / 0..1 dependent).
- **Dependent links.** R106 A-10 (0..1/0..*), R233 DI-09 (0..1/0..*), R234 T-07 (0..1/0..*).
- **Uniqueness and integrity.** Request identity deduplicates acknowledgment. No access to arbitrary target.
- **Versioning, lifecycle and deletion.** Authorized review/disposition, scope-limited retention/purge. Correction stays domain owned.
- **Authorization and isolation.** Identity/app routes to approved reviewer only. Avoid sensitive report duplication.
- **Candidate storage and normalization.** Logical request subtype may share ID-08/INF-03 status, preserving review purpose.

#### ID-10 — Deletion decision and history choice

- **Purpose, owner and classification.** Deletion decision and history choice. Identity & Learner Management. MVP (E). Candidate form is Entity.
- **Candidate primary key.** Stable deletion decision identity.
- **Required semantic information.** Verified scope (material/summary/account), explicit confirmation, current decision/fence time, applicable history choice.
- **Optional or conditional information.** Material retention election only when allowed. Approved status reference.
- **Candidate foreign keys / referenced entities and cardinality.** R011 ID-01 via decision owner (X, 1 parent / 0..* dependent), R012 DI-01 via material scope (X, 0..1 parent / 0..* dependent), R013 A-11 via summary scope (X, 0..1 parent / 0..* dependent), R017 INF-03 via deletion operation (X, 1 parent / 0..1 dependent).
- **Dependent links.** R108 A-11 (1/0..*), R186 INF-08 (0..1/0..*), R190 INF-11 (1/0..1).
- **Uniqueness and integrity.** One effective decision for repeated same logical confirmation. Default remove history. Irrevocable after confirmation.
- **Versioning, lifecycle and deletion.** Coordinate protected independent evidence and live fence before ack. Keep minimal coverage per Q-06.
- **Authorization and isolation.** Identity decides scope/history. Application enforces, shared recovery coordinates, owners purge.
- **Candidate storage and normalization.** Authoritative decision cannot be replaced by job or recovery record. Independent evidence separately protected.

### 3.2 Document Intelligence

#### DI-01 — Material library entry

- **Purpose, owner and classification.** Material library entry. Document Intelligence. MVP (E). Candidate form is Entity.
- **Candidate primary key.** Opaque material identity.
- **Required semantic information.** Learner owner, safe display name, format/upload time, accepted/current status.
- **Optional or conditional information.** Current source pointer only after accepted durable revision.
- **Candidate foreign keys / referenced entities and cardinality.** R018 ID-01 via owner (F, 1 parent / 0..* dependent).
- **Dependent links.** R012 ID-10 (0..1/0..*), R019 DI-02 (1/1..*), R022 DI-03 (0..1/0..*), R041 CLO-01 (1/0..*), R216 AI-08 (0..1/0..*).
- **Uniqueness and integrity.** One current applicable source per material. Same accepted upload identity cannot duplicate library entry.
- **Versioning, lifecycle and deletion.** Rename does not change bytes. Queued/processing/ready/needs attention/failed. Revoke all linked versions.
- **Authorization and isolation.** Current owning learner, no foreign material metadata. Permission confirmation in DI-03.
- **Candidate storage and normalization.** Root material record, may project status from accepted owner states without duplicate technical authority.

#### DI-02 — Source material revision

- **Purpose, owner and classification.** Source material revision. Document Intelligence. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Material identity plus revision identity.
- **Required semantic information.** Parent material, exact original private object reference, integrity/format context, immutable content meaning.
- **Optional or conditional information.** Superseded revision reference, verified quality context.
- **Candidate foreign keys / referenced entities and cardinality.** R019 DI-01 via source revisions (F, 1 parent / 1..* dependent), R020 INF-01 via original object version (F, 1 parent / 0..* dependent), R023 DI-03 via accepted revision (F, 1 parent / 0..1 dependent).
- **Dependent links.** R026 DI-04 (1/0..*), R029 DI-06 (1/0..*).
- **Uniqueness and integrity.** Unique revision within material. Accepted revision has verified durable bytes and intent.
- **Versioning, lifecycle and deletion.** Changed bytes produce new source revision or explicit new material. Current only if permitted. Purge all on deletion.
- **Authorization and isolation.** Same owner as material and object scope. Bytes alone cannot grant access.
- **Candidate storage and normalization.** Separate source version from library entry and extraction. Object bytes external/private.

#### DI-03 — Intake and processing intent

- **Purpose, owner and classification.** Accepted intake/processing intent. Document Intelligence. MVP (E). Candidate form is Technical record.
- **Candidate primary key.** Stable intake operation identity.
- **Required semantic information.** Owner/permission confirmation, format and bounded candidate reference, lifecycle/status, stable operation.
- **Optional or conditional information.** Accepted material/revision once committed. Recovery reason.
- **Candidate foreign keys / referenced entities and cardinality.** R021 ID-01 via intake owner (F, 1 parent / 0..* dependent), R022 DI-01 via accepted material (P, 0..1 parent / 0..* dependent), R024 INF-01 via staged candidate (P, 0..1 parent / 0..* dependent), R025 INF-03 via intake operation (F, 1 parent / 0..1 dependent).
- **Dependent links.** R023 DI-02 (1/0..1).
- **Uniqueness and integrity.** Same operation and equivalent input returns existing result. One material acceptance per intake acting scope.
- **Versioning, lifecycle and deletion.** Quarantine before accepted bytes plus durable intent. Public processing status tracks owner readiness. Reject stale/deleted retries.
- **Authorization and isolation.** Learner and scoped DI worker. No input permission inference.
- **Candidate storage and normalization.** May share INF-03 and DI owner acceptance metadata, retaining domain-specific permission/acceptance.

#### DI-04 — Extraction revision

- **Purpose, owner and classification.** Extraction revision. Document Intelligence. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Source revision plus extraction revision identity.
- **Required semantic information.** Source version, parser/converter/task context, extraction status and validation basis.
- **Optional or conditional information.** Predecessor/correction, committed result ref.
- **Candidate foreign keys / referenced entities and cardinality.** R026 DI-02 via extraction revisions (F, 1 parent / 0..* dependent), R027 INF-03 via extraction operation (F, 1 parent / 0..* dependent).
- **Dependent links.** R028 DI-05 (1/0..*), R031 DI-07 (1/0..*), R033 DI-08 (1/0..*), R035 DI-09 (1/0..*), R223 INF-08 (0..1/0..*).
- **Uniqueness and integrity.** Unique version per source. Fixed logical publication identity for unchanged operation.
- **Versioning, lifecycle and deletion.** Candidate until validated, publish or withdraw. New extraction can differ on same source. Purge all dependent versions.
- **Authorization and isolation.** Scoped restricted execution then DI owner validation. Source owner and current revision verified.
- **Candidate storage and normalization.** Separate revision candidate. Parser result does not overwrite original source.

#### DI-05 — Ordered source content unit / span

- **Purpose, owner and classification.** Ordered source span. Document Intelligence. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Extraction revision plus span identity.
- **Required semantic information.** Extraction, meaningful ordered content/structure, readable notation provenance and source locator.
- **Optional or conditional information.** Unsupported or unavailable detail represented explicitly.
- **Candidate foreign keys / referenced entities and cardinality.** R028 DI-04 via ordered spans (F, 1 parent / 0..* dependent), R030 DI-06 via span locator links (A, 1..* parent / 0..* dependent).
- **Dependent links.** R032 DI-07 (1..*/0..*), R034 DI-08 (1..*/0..*), R036 DI-09 (0..*/0..*), R039 DI-10 (1/0..*), R049 CLO-05 (0..1/0..*), R074 T-06 (0..1/0..*), R086 A-02 (1..*/0..*), R147 AC-01 (0..1/0..*).
- **Uniqueness and integrity.** Stable sequence/identity in extraction. Each span resolves to exact valid locator and quality, never mutable current version.
- **Versioning, lifecycle and deletion.** Immutable published span meaning, superseded/withdrawn through quality or extraction correction. Purge on source deletion.
- **Authorization and isolation.** Same DI/source owner. Only validated eligible spans usable for retrieval or objectives.
- **Candidate storage and normalization.** Ordered child record or structured component of extraction. Addressable provenance kept.

#### DI-06 — Source locator

- **Purpose, owner and classification.** Original source locator. Document Intelligence. MVP (E). Candidate form is Association.
- **Candidate primary key.** Source revision plus locator identity.
- **Required semantic information.** Exact source revision, locator kind and readable original page/slide/paragraph or section.
- **Optional or conditional information.** Range/offset/sequence when reliably applicable.
- **Candidate foreign keys / referenced entities and cardinality.** R029 DI-02 via original locators (F, 1 parent / 0..* dependent).
- **Dependent links.** R030 DI-05 (1..*/0..*), R038 DI-09 (0..*/0..*).
- **Uniqueness and integrity.** Distinct scoped original locator/range. Span-to-locator mappings preserve original order, including multiple locators where needed.
- **Versioning, lifecycle and deletion.** Stable within source. Preserve through authorized extraction, conversion/translation. Remove linked source locations on deletion.
- **Authorization and isolation.** Owner-authorized lookup only. No locator is bearer access.
- **Candidate storage and normalization.** Canonical locator record or structured locator with association to DI-05. No duplicated authority.

#### DI-07 — Extracted table/visual/notation interpretation

- **Purpose, owner and classification.** Extracted interpretation. Document Intelligence. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Extraction revision plus interpretation identity.
- **Required semantic information.** Source span/locator association, interpretation kind, verified text-bearing meaning or explicit limitation.
- **Optional or conditional information.** Simple table headings/relations/cells/units, caption, verified visual/notation equivalents per kind.
- **Candidate foreign keys / referenced entities and cardinality.** R031 DI-04 via interpretations (F, 1 parent / 0..* dependent), R032 DI-05 via interpretation spans (A, 1..* parent / 0..* dependent).
- **Dependent links.** R037 DI-09 (0..*/0..*), R148 AC-01 (0..1/0..*), R220 AC-02 (0..*/0..*).
- **Uniqueness and integrity.** Preserve associations/order and required original context. Exclude complex/unvalidated meaning.
- **Versioning, lifecycle and deletion.** Revisioned validation changes affected dependents. Uncertain interpretations withheld/purged with source.
- **Authorization and isolation.** DI and permitted accessibility/owner consumers. No unsupported inference from readable caption.
- **Candidate storage and normalization.** Structured child components may share DI-05. Independent validation/provenance and associations retained.

#### DI-08 — Candidate heading/topic/concept/prerequisite

- **Purpose, owner and classification.** Candidate heading/topic/concept/prerequisite. Document Intelligence. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Extraction revision plus candidate identity.
- **Required semantic information.** Kind, description, order, evidence-span association, documented/inferred distinction.
- **Optional or conditional information.** Candidate prerequisite/heading relationships when justified.
- **Candidate foreign keys / referenced entities and cardinality.** R033 DI-04 via candidate topics (F, 1 parent / 0..* dependent), R034 DI-05 via candidate evidence (A, 1..* parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** Candidate and evidence associations scoped to extraction. No canonical identity inferred merely by extraction.
- **Versioning, lifecycle and deletion.** Candidate only, supersede/revalidate by DI correction. Purge with source.
- **Authorization and isolation.** Owner-scoped source evidence through DI contracts. CLO decides canonicalization.
- **Candidate storage and normalization.** May share extraction structures. Keep candidate separate from CLO meaning.

#### DI-09 — Source quality finding/withdrawal

- **Purpose, owner and classification.** Source quality finding/withdrawal. Document Intelligence. MVP (E). Candidate form is Technical record.
- **Candidate primary key.** Quality finding identity or target plus review revision.
- **Required semantic information.** Source/extraction and affected dependency, class, reason, review/version and time.
- **Optional or conditional information.** Specific span/locator/interpretation or withdrawal predecessor.
- **Candidate foreign keys / referenced entities and cardinality.** R035 DI-04 via quality findings (F, 1 parent / 0..* dependent), R036 DI-05 via affected spans (A, 0..* parent / 0..* dependent), R037 DI-07 via affected interpretations (A, 0..* parent / 0..* dependent), R038 DI-06 via quality locations (A, 0..* parent / 0..* dependent), R233 ID-09 via source review report (P, 0..1 parent / 0..* dependent).
- **Dependent links.** R040 DI-10 (0..*/0..*), R050 CLO-05 (0..*/0..*), R184 INF-08 (0..1/0..*).
- **Uniqueness and integrity.** Current effective quality per assessed target. Withdrawal cannot be overwritten by stale result.
- **Versioning, lifecycle and deletion.** Validated/uncertain/unsupported. Review correction publishes withdrawal fact and triggers dependent review. Purge source payload.
- **Authorization and isolation.** DI owner/review purpose. No unverified span promoted on stale classification.
- **Candidate storage and normalization.** Append revisioned quality finding. Current view derived, not independent second authority.

#### DI-10 — Scoped retrieval representation/reference

- **Purpose, owner and classification.** Scoped retrieval representation. Document Intelligence. MVP (I). Candidate form is Projection.
- **Candidate primary key.** Eligible span plus strategy/version identity.
- **Required semantic information.** Source/extraction/span provenance, owner scope, eligibility and strategy version.
- **Optional or conditional information.** Rank or query evidence when approved/minimized.
- **Candidate foreign keys / referenced entities and cardinality.** R039 DI-05 via eligible retrieval span (F, 1 parent / 0..* dependent), R040 DI-09 via quality basis (D, 0..* parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** Index key unique per eligible representation and version. Filter before/after rank.
- **Versioning, lifecycle and deletion.** Rebuildable. Suppress stale/withdrawn immediately and purge deleted entries. Published only after qualifying strategy.
- **Authorization and isolation.** Scope owner/material/version in every lookup. No held-back keys, retired data or foreign content.
- **Candidate storage and normalization.** Derived index/reference, deployment conditional ADR-010/019. No vector engine commitment.

### 3.3 Canonical Learning Object Engine

#### CLO-01 — Canonical topic

- **Purpose, owner and classification.** Canonical topic. Canonical Learning Object Engine. MVP (E). Candidate form is Entity.
- **Candidate primary key.** Opaque topic identity.
- **Required semantic information.** Owner material and stable topical identity, navigation and current readiness.
- **Optional or conditional information.** Current applicable revision pointer derived/guarded.
- **Candidate foreign keys / referenced entities and cardinality.** R041 DI-01 via material topics (F, 1 parent / 0..* dependent).
- **Dependent links.** R042 CLO-02 (1/0..*), R114 LE-02 (1/0..*).
- **Uniqueness and integrity.** Unique scoped topic identity. No ready topic without independently usable objective.
- **Versioning, lifecycle and deletion.** Stable root over revisions. Withdraw/retire material-dependent scope. Purge on deletion.
- **Authorization and isolation.** Owned material and current compatibility checked. DI candidates are not authoritative topic.
- **Candidate storage and normalization.** Topic root candidate. Ready status may derive from revision and objective gates.

#### CLO-02 — CLO content revision

- **Purpose, owner and classification.** CLO content revision. Canonical Learning Object Engine. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Topic identity plus content revision.
- **Required semantic information.** Schema version independently identified, title, objectives/concepts/prerequisites, explanations/examples/glossary, quality/provenance.
- **Optional or conditional information.** Applicable explicit empty fields, predecessor. Labeled generated additions if present.
- **Candidate foreign keys / referenced entities and cardinality.** R042 CLO-01 via content revisions (F, 1 parent / 0..* dependent).
- **Dependent links.** R043 CLO-03 (0..*/0..*), R045 CLO-04 (1/0..*), R047 CLO-05 (1/0..*), R051 CLO-06 (1/0..*), R054 CLO-07 (1..*/0..*), R060 T-01 (1/0..*), R064 T-02 (1/0..*), R149 AC-01 (0..1/0..*), R224 INF-08 (0..1/0..*).
- **Uniqueness and integrity.** Unique revision per topic. Valid complete fields and at least one verified accessible testable objective for readiness.
- **Versioning, lifecycle and deletion.** Immutable published meaning, draft/ready/blocked/superseded/withdrawn. Source-linked versions purge.
- **Authorization and isolation.** CLO owner validates exact current dependencies and authorized source. No stale reinterpretation.
- **Candidate storage and normalization.** Version record. Rich ordered content components possible, independent schema/content identities retained.

#### CLO-03 — Canonical concept and concept relationship

- **Purpose, owner and classification.** Canonical concept and relationship. Canonical Learning Object Engine. MVP (E). Candidate form is Entity + association.
- **Candidate primary key.** Scoped concept identity. Relation key = ordered endpoints plus role/revision.
- **Required semantic information.** Concept description and canonical context, topic/objective associations. Documented/inferred relation provenance.
- **Optional or conditional information.** Prerequisite/related concept edges if evidence supports.
- **Candidate foreign keys / referenced entities and cardinality.** R043 CLO-02 via scoped concepts (A, 0..* parent / 0..* dependent), R044 CLO-03 via concept prerequisite links (A, 0..* parent / 0..* dependent).
- **Dependent links.** R044 CLO-03 (0..*/0..*), R046 CLO-04 (1..*/0..*), R053 CLO-06 (0..*/0..*), R112 LE-01 (1..*/0..*), R118 LE-03 (1/0..*), R122 LE-04 (0..*/0..*).
- **Uniqueness and integrity.** Unique identity and distinct relation endpoint/role/revision. Edges same authorized compatible scope, no unjustified prerequisite cycles.
- **Versioning, lifecycle and deletion.** Versioned concept meaning/relations tied to canonical revisions, revalidate or retire on source/meaning change.
- **Authorization and isolation.** CLO owns canon. Evidence uses authorized concept references rather than global learner genome.
- **Candidate storage and normalization.** Concept and topic/objective association and prerequisite edge components may be separately normalized under one inventory group.

#### CLO-04 — Learning objective revision

- **Purpose, owner and classification.** Learning objective revision. Canonical Learning Object Engine. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Stable objective identity plus revision.
- **Required semantic information.** Exact CLO revision, concept/skill, independently testable meaning, readiness and validation evidence.
- **Optional or conditional information.** Incompatible predecessor/withdrawal reason.
- **Candidate foreign keys / referenced entities and cardinality.** R045 CLO-02 via objective revisions (F, 1 parent / 0..* dependent), R046 CLO-03 via objective concepts (A, 1..* parent / 0..* dependent).
- **Dependent links.** R048 CLO-05 (0..1/0..*), R052 CLO-06 (1..*/0..*), R055 CLO-07 (0..*/0..*), R061 T-01 (1..*/0..*), R065 T-02 (1..*/0..*), R075 T-06 (1/0..*), R080 A-01 (1..*/0..*), R085 A-02 (1..*/0..*), R111 LE-01 (1/0..*), R121 LE-04 (0..*/0..*), R128 LE-06 (1/0..*), R156 AC-02 (0..1/0..*).
- **Uniqueness and integrity.** Unique objective/version. Map one or more compatible concepts and complete essential source/access dependencies for readiness.
- **Versioning, lifecycle and deletion.** Immutable published objective meaning. Changing semantics requires new revision, affected descendants withheld and purged on material removal.
- **Authorization and isolation.** CLO decides objective readiness. Assessment/Accessibility provide scoped evidence, not independent owner.
- **Candidate storage and normalization.** Revision candidate. Distinguish objective identity from per-version dependency associations.

#### CLO-05 — Canonical content/objective source dependency

- **Purpose, owner and classification.** Canonical dependency link. Canonical Learning Object Engine. MVP (I). Candidate form is Association.
- **Candidate primary key.** Dependent content/objective revision plus target evidence revision and dependency role.
- **Required semantic information.** Exact source/extraction/span/quality evidence and source-supported/generated distinction.
- **Optional or conditional information.** Objective link for objective-specific dependency. Content component reference and validation reason.
- **Candidate foreign keys / referenced entities and cardinality.** R047 CLO-02 via canonical dependencies (F, 1 parent / 0..* dependent), R048 CLO-04 via objective dependency (P, 0..1 parent / 0..* dependent), R049 DI-05 via evidence span (A, 0..1 parent / 0..* dependent), R050 DI-09 via dependency quality (A, 0..* parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** Unique dependent/target/role. Essential dependency must be validated/current. Full provenance for multi-span evidence.
- **Versioning, lifecycle and deletion.** Versioned link set and withdrawal. Preserve authorized historical lineage, purge scope-linked links/content on deletion.
- **Authorization and isolation.** CLO records links via DI contract. Same learner and permitted source, no foreign writes.
- **Candidate storage and normalization.** Explicit M:N bridge between canonical revisions/objectives and source evidence. Can use multiple typed relation components.

#### CLO-06 — CLO-associated blueprint revision

- **Purpose, owner and classification.** Associated blueprint revision. Canonical Learning Object Engine. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Blueprint identity plus revision.
- **Required semantic information.** Exact CLO revision, objective/concept guidance, item types, evaluation criteria and readiness.
- **Optional or conditional information.** Compatible Assessment item/key/rubric references and matching suitability when available.
- **Candidate foreign keys / referenced entities and cardinality.** R051 CLO-02 via blueprint revisions (F, 1 parent / 0..* dependent), R052 CLO-04 via blueprint objectives (A, 1..* parent / 0..* dependent), R053 CLO-03 via blueprint concepts (A, 0..* parent / 0..* dependent).
- **Dependent links.** R056 CLO-07 (0..*/0..*), R079 A-01 (1/0..*), R084 A-02 (1..*/0..*), R089 A-05 (1/0..*), R225 INF-08 (0..1/0..*).
- **Uniqueness and integrity.** Unique blueprint revision. Ready publication requires matching suitable Assessment context and validated objectives.
- **Versioning, lifecycle and deletion.** Draft before suitability checks. Publish and supersede/withdraw with dependency changes. Remove source-linked versions.
- **Authorization and isolation.** CLO owns guidance/readiness. Teaching access only pedagogical fields. No solution content duplicated.
- **Candidate storage and normalization.** Version candidate with mapping associations. Assessment-owned executable metadata remains separate.

#### CLO-07 — Compatibility and readiness finding

- **Purpose, owner and classification.** Compatibility/readiness finding. Canonical Learning Object Engine. MVP (E). Candidate form is Technical record.
- **Candidate primary key.** Finding identity or compared revision pair plus review identity.
- **Required semantic information.** Compared contexts, schema compatibility distinct from educational/access/scoring equivalence, verdict/reason/revision.
- **Optional or conditional information.** Matched suitability/accessibility review references, affected dependencies.
- **Candidate foreign keys / referenced entities and cardinality.** R054 CLO-02 via compared content (A, 1..* parent / 0..* dependent), R055 CLO-04 via compared objectives (A, 0..* parent / 0..* dependent), R056 CLO-06 via compared blueprints (A, 0..* parent / 0..* dependent), R057 A-01 via suitability basis (D, 0..* parent / 0..* dependent), R058 AC-02 via equivalence basis (D, 0..* parent / 0..* dependent).
- **Dependent links.** R185 INF-08 (0..1/0..*).
- **Uniqueness and integrity.** Unique review result per scoped comparison purpose. No implicit equivalence across versions.
- **Versioning, lifecycle and deletion.** Findings revisioned/withdrawn. Changed meaning triggers descendant revalidation. Source-linked findings purge.
- **Authorization and isolation.** CLO owner receives typed findings, no direct writes into Assessment or Accessibility.
- **Candidate storage and normalization.** Can share review metadata with readiness state, preserve comparison facts and owner verdict.

### 3.4 AI Teaching Engine

#### T-01 — Learner lesson instance

- **Purpose, owner and classification.** Learner lesson instance. AI Teaching Engine. MVP (E). Candidate form is Entity.
- **Candidate primary key.** Opaque lesson identity.
- **Required semantic information.** Learner owner, selected material/topic/CLO/objective context, preparation state and stable action identity.
- **Optional or conditional information.** Language/presentation selections, current verified lesson revision pointer.
- **Candidate foreign keys / referenced entities and cardinality.** R059 ID-01 via lesson owner (F, 1 parent / 0..* dependent), R060 CLO-02 via initial clo context (F, 1 parent / 0..* dependent), R061 CLO-04 via selected objectives (A, 1..* parent / 0..* dependent), R062 INF-03 via lesson operation (F, 1 parent / 0..1 dependent).
- **Dependent links.** R063 T-02 (1/0..*), R067 T-04 (1/0..*), R069 T-05 (1/0..*), R076 T-07 (1/0..*), R090 A-05 (0..1/0..*), R140 LE-09 (0..*/0..*), R228 LE-08 (0..*/0..*).
- **Uniqueness and integrity.** One lesson instance per logical start/resume operation as applicable. Distinct learner actions remain distinct.
- **Versioning, lifecycle and deletion.** Pending/available/failed/revoked. Exact compatible lesson context and source dependencies. Delete with linked scope.
- **Authorization and isolation.** Teaching owner, current learner/material/CLO gate. Service job scoped to lesson.
- **Candidate storage and normalization.** Stable lesson root, not authentication session or learning-evidence projection.

#### T-02 — Verified lesson revision/content sequence

- **Purpose, owner and classification.** Verified lesson revision/content sequence. AI Teaching Engine. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Lesson identity plus revision.
- **Required semantic information.** Exact compatible CLO and source dependency context, ordered objectives/prerequisites/concepts/steps/example/recap, meaning validation.
- **Optional or conditional information.** Labeled supplementary explanations, compatible predecessor, task version if generated.
- **Candidate foreign keys / referenced entities and cardinality.** R063 T-01 via lesson revisions (F, 1 parent / 0..* dependent), R064 CLO-02 via lesson clo revision (F, 1 parent / 0..* dependent), R065 CLO-04 via lesson objectives (A, 1..* parent / 0..* dependent).
- **Dependent links.** R066 T-03 (1/0..*), R070 T-05 (0..1/0..*), R072 T-06 (0..1/0..*), R077 T-07 (0..1/0..*), R150 AC-01 (0..1/0..*), R161 AC-06 (1/0..*), R219 AC-02 (0..*/0..*).
- **Uniqueness and integrity.** Unique intended result per lesson revision. Ordered structured steps. Publish only validated accessible content.
- **Versioning, lifecycle and deletion.** Private candidate then verified publication, immutable meaning, supersede/withdraw on incompatible revision. Purge linked scope.
- **Authorization and isolation.** Same learner as lesson and source, owner decides meaning and publication.
- **Candidate storage and normalization.** Versioned structured lesson. Components may be normalized or grouped with stable step and citation identities.

#### T-03 — Lesson position and end fact

- **Purpose, owner and classification.** Lesson position and lesson-end fact. AI Teaching Engine. MVP (E). Candidate form is Technical fact.
- **Candidate primary key.** Lesson identity plus position revision or stable end-fact identity.
- **Required semantic information.** Exact compatible lesson revision, confirmed position/order, effective timestamp, end reached state.
- **Optional or conditional information.** Prior position or end context as applicable.
- **Candidate foreign keys / referenced entities and cardinality.** R066 T-02 via position end context (F, 1 parent / 0..* dependent).
- **Dependent links.** R115 LE-02 (0..*/0..*), R180 INF-08 (0..1/0..*).
- **Uniqueness and integrity.** One current confirmed position for applicable lesson, deduplicate logical end fact. No standalone topic completion.
- **Versioning, lifecycle and deletion.** Durable resume/end facts survive disconnect, preserve when presentation compatible, revoke/purge with lesson.
- **Authorization and isolation.** Owner Teaching. Learner sees own position. LE consumes end fact only via app.
- **Candidate storage and normalization.** Current position and immutable end fact may share metadata but keep end identity and revision distinguishable.

#### T-04 — In-lesson presentation override

- **Purpose, owner and classification.** In-lesson presentation override. AI Teaching Engine. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Lesson identity plus override revision.
- **Required semantic information.** Applicable lesson scope and choice revision.
- **Optional or conditional information.** Language, depth/pace/examples and authorized personal access override values.
- **Candidate foreign keys / referenced entities and cardinality.** R067 T-01 via presentation overrides (F, 1 parent / 0..* dependent), R068 ID-06 via default basis (D, 0..1 parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** One current applicable override per lesson/preference dimension. Do not change source meaning without review.
- **Versioning, lifecycle and deletion.** Change/reset preserves compatible progress. Purge with lesson. Defaults remain ID-06.
- **Authorization and isolation.** Only learner's lesson. No competency inference.
- **Candidate storage and normalization.** May store with lesson settings while keeping effective override version separate from default.

#### T-05 — Contextual conversation/turn

- **Purpose, owner and classification.** Contextual conversation/turn. AI Teaching Engine. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Conversation identity plus turn identity and reply revision.
- **Required semantic information.** Owned lesson/topic, ordering, learner question, stable operation and candidate/verified reply state.
- **Optional or conditional information.** Validated reply text/context/revision and allowed uncertainty.
- **Candidate foreign keys / referenced entities and cardinality.** R069 T-01 via conversation turns (F, 1 parent / 0..* dependent), R070 T-02 via reply context (P, 0..1 parent / 0..* dependent), R071 INF-03 via question operation (F, 1 parent / 0..1 dependent).
- **Dependent links.** R073 T-06 (0..1/0..*), R151 AC-01 (0..1/0..*).
- **Uniqueness and integrity.** Unique distinct question/turn and fixed logical answer key. No duplicate turn on retry.
- **Versioning, lifecycle and deletion.** Pending, verified, failed/limited, superseded or revoked. Remove source-dependent conversation on deletion.
- **Authorization and isolation.** Owner-scoped current lesson/turn. No other learner history or hidden item context.
- **Candidate storage and normalization.** Conversation and turn/reply components in one logical group. Split if needed for order and revision.

#### T-06 — Instructional claim/citation dependency

- **Purpose, owner and classification.** Instructional claim/citation dependency. AI Teaching Engine. MVP (I). Candidate form is Association.
- **Candidate primary key.** Lesson-or-reply revision plus claim/dependency identity and evidence role.
- **Required semantic information.** Dependent content context, source-supported/generated label, exact source/extraction/span and objective references when applicable.
- **Optional or conditional information.** Validation/limitation for supplementary explanation, multiple evidence refs.
- **Candidate foreign keys / referenced entities and cardinality.** R072 T-02 via lesson claim (P, 0..1 parent / 0..* dependent), R073 T-05 via reply claim (P, 0..1 parent / 0..* dependent), R074 DI-05 via claim source span (A, 0..1 parent / 0..* dependent), R075 CLO-04 via claim objective (F, 1 parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** Unique typed dependency per exact content revision/evidence/role. Source claim requires valid source.
- **Versioning, lifecycle and deletion.** Immutable claim lineage while authorized. Withdraw dependent claims/artifact on changed/deleted source.
- **Authorization and isolation.** Teaching owner resolves DI locator and CLO objective through scoped contracts.
- **Candidate storage and normalization.** Explicit M:N bridge. Typed lesson versus answer associations preserve target identity.

#### T-07 — Teaching correction/revision activity

- **Purpose, owner and classification.** Teaching correction/revision activity. AI Teaching Engine. MVP (E). Candidate form is Technical fact.
- **Candidate primary key.** Revision activity or correction identity.
- **Required semantic information.** Owned lesson and actual chosen/authorized teaching activity, permitted version/context and resulting fact.
- **Optional or conditional information.** Recommendation/choice reference if applicable, corrective explanation, follow-up attempt ref supplied via app.
- **Candidate foreign keys / referenced entities and cardinality.** R076 T-01 via teaching activities (F, 1 parent / 0..* dependent), R077 T-02 via activity revision (P, 0..1 parent / 0..* dependent), R078 LE-05 via learner choice context (P, 0..1 parent / 0..* dependent), R234 ID-09 via teaching correction report (P, 0..1 parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** One result per logical activity, authorized recommendation is not auto-executed.
- **Versioning, lifecycle and deletion.** Version activity/correction and retain authorized history until deletion. Stale rationale withheld.
- **Authorization and isolation.** Teaching owns activity. LE owns recommendation/choice, Assessment owns subsequent fact.
- **Candidate storage and normalization.** Activity/lesson revision metadata or fact record. Preserve identity for evidence handoff.

### 3.5 Assessment Engine

#### A-01 — Blueprint/item suitability result

- **Purpose, owner and classification.** Blueprint/item suitability result. Assessment Engine. MVP (E). Candidate form is Technical record.
- **Candidate primary key.** Suitability result identity or draft-context plus review identity.
- **Required semantic information.** Exact authorized blueprint/draft and objective/source/access context, verdict/limitations and review revision.
- **Optional or conditional information.** Compatible executable item/key/rubric version refs when available.
- **Candidate foreign keys / referenced entities and cardinality.** R079 CLO-06 via blueprint suitability (F, 1 parent / 0..* dependent), R080 CLO-04 via suitability objectives (A, 1..* parent / 0..* dependent), R081 A-02 via reviewed item versions (A, 0..* parent / 0..* dependent), R082 A-03 via reviewed scoring versions (A, 0..* parent / 0..* dependent), R083 AC-02 via access suitability (D, 0..* parent / 0..* dependent).
- **Dependent links.** R057 CLO-07 (0..*/0..*).
- **Uniqueness and integrity.** Unique applicable result per reviewed context/version. Must match the draft published by CLO.
- **Versioning, lifecycle and deletion.** Draft finding, vetted, superseded/withdrawn on changed dependencies. Purge linked source.
- **Authorization and isolation.** Assessment reviews suitability, CLO decides blueprint readiness. No secret keys exposed.
- **Candidate storage and normalization.** Review record can share Assessment validation lifecycle. Do not mutate CLO blueprint from this row.

#### A-02 — Assessment item and item revision

- **Purpose, owner and classification.** Assessment item and item revision. Assessment Engine. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Item identity plus version.
- **Required semantic information.** Prompt/type, objective/blueprint/concept context, source/access dependencies, role/difficulty/validity and response contract.
- **Optional or conditional information.** Ordered choices for MCQ, permissible response text rules. Compatible predecessor.
- **Candidate foreign keys / referenced entities and cardinality.** R084 CLO-06 via item blueprint contexts (A, 1..* parent / 0..* dependent), R085 CLO-04 via item objectives (A, 1..* parent / 0..* dependent), R086 DI-05 via item source dependencies (A, 1..* parent / 0..* dependent).
- **Dependent links.** R081 A-01 (0..*/0..*), R087 A-03 (1/0..*), R093 A-04 (1/0..*), R102 A-10 (0..*/0..*), R152 AC-01 (0..1/0..*), R155 AC-02 (0..1/0..*).
- **Uniqueness and integrity.** Unique item revision, MCQ choice identities unique within item version. Item version must map to validated accessible objective.
- **Versioning, lifecycle and deletion.** Candidate/validated/issued-eligible/withdrawn. New version for meaning change, fresh prompt exposure separate. Delete linked items.
- **Authorization and isolation.** Assessment owns restricted item bank. No premature reveal or general retrieval indexing.
- **Candidate storage and normalization.** Separate stable executable item/revision and optional choice components, no need for public item-bank feature.

#### A-03 — Evaluation key/rubric revision

- **Purpose, owner and classification.** Evaluation key/rubric revision. Assessment Engine. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Item revision plus key/rubric version.
- **Required semantic information.** Appropriate key or approved rubric/scoring guidance with maximum where scorable, review context.
- **Optional or conditional information.** Qualifying rubric dimensions or compatible version evidence.
- **Candidate foreign keys / referenced entities and cardinality.** R087 A-02 via key rubric versions (F, 1 parent / 0..* dependent).
- **Dependent links.** R082 A-01 (0..*/0..*), R094 A-04 (1/0..*), R099 A-08 (0..1/0..*), R103 A-10 (0..*/0..*).
- **Uniqueness and integrity.** Unique version per applicable item scoring contract. Positive max and allowable points for scorable context.
- **Versioning, lifecycle and deletion.** Versioned restricted key/rubric, incompatibility triggers item/score review. Purge dependent scope.
- **Authorization and isolation.** Restricted Assessment scoring purpose. No general tutor/accessibility/client exposure.
- **Candidate storage and normalization.** Keep separately privilege-gated even if metadata shares item storage.

#### A-04 — Item issuance and exposure fact

- **Purpose, owner and classification.** Item issuance and exposure fact. Assessment Engine. MVP (E). Candidate form is Technical fact.
- **Candidate primary key.** Issued occurrence identity (attempt plus issue ordinal).
- **Required semantic information.** Exact attempt and item version, role, issue time and relevant exposure/independence evidence.
- **Optional or conditional information.** Prior exposure/hints/translation/accessibility issues and item replacement disposition.
- **Candidate foreign keys / referenced entities and cardinality.** R092 A-05 via issued occurrences (F, 1 parent / 0..* dependent), R093 A-02 via issued item version (F, 1 parent / 0..* dependent), R094 A-03 via issued scoring context (F, 1 parent / 0..* dependent).
- **Dependent links.** R095 A-06 (1/0..*), R230 AC-01 (0..1/0..*).
- **Uniqueness and integrity.** Unique issued occurrence, ordered within attempt. Unseen-role eligibility verified, not inferred by distinct ID alone.
- **Versioning, lifecycle and deletion.** Issue/exposure fact persists authorized history. Later exposure/invalidity recorded explicitly and withdraw pair. Purge linked scope.
- **Authorization and isolation.** Assessment controls issue. Clients receive only allowed item/response fields.
- **Candidate storage and normalization.** Issuance/exposure fact can group with attempt-item occurrence, retain exposure identity/timing.

#### A-05 — Assessment attempt

- **Purpose, owner and classification.** Assessment attempt. Assessment Engine. MVP (E). Candidate form is Entity.
- **Candidate primary key.** Stable learner attempt identity.
- **Required semantic information.** Owner, material/CLO/blueprint context, attempt role, state and time, permitted language.
- **Optional or conditional information.** Lesson association where applicable. Voluntarily supplied access mode if approved.
- **Candidate foreign keys / referenced entities and cardinality.** R088 ID-01 via attempt owner (F, 1 parent / 0..* dependent), R089 CLO-06 via attempt blueprint (F, 1 parent / 0..* dependent), R090 T-01 via lesson association (P, 0..1 parent / 0..* dependent), R091 INF-03 via attempt operation (F, 1 parent / 0..1 dependent).
- **Dependent links.** R092 A-04 (1/0..*), R096 A-07 (1/0..1), R104 A-10 (0..*/0..*), R126 LE-05 (0..*/0..*), R217 AI-08 (0..1/0..*), R229 LE-08 (0..*/0..*).
- **Uniqueness and integrity.** One attempt per logical learner action. Following-lesson completion role explicitly distinguished from diagnostic/practice/fresh roles.
- **Versioning, lifecycle and deletion.** Issued/in progress, durable submitted/finished, evaluation pending separately. Revoke/purge dependent detailed records.
- **Authorization and isolation.** Assessment owner current learner/CLO/role. No mandatory disclosure or forced timer.
- **Candidate storage and normalization.** Attempt root. Do not combine with score or LE progress.

#### A-06 — Attempt item / response fact

- **Purpose, owner and classification.** Attempt item/response fact. Assessment Engine. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Issued occurrence plus response revision/identity.
- **Required semantic information.** Exact attempt/issued item, response state, time and first independent response context.
- **Optional or conditional information.** Selected choice ID or authorized text. Skip/unsure/unanswered explicit. Later revision/history.
- **Candidate foreign keys / referenced entities and cardinality.** R095 A-04 via response revisions (F, 1 parent / 0..* dependent).
- **Dependent links.** R097 A-07 (0..*/0..1), R098 A-08 (1/0..*).
- **Uniqueness and integrity.** One effective response per issued occurrence and revision, deduplicate logical submit, choice belongs to exact item.
- **Versioning, lifecycle and deletion.** Draft/saved/accepted revised response, first independent fact preserved. Not editable after finish unless explicitly authorized correction. Purge linked scope.
- **Authorization and isolation.** Current owned attempt issued fields only. Client cannot supply authoritative score.
- **Candidate storage and normalization.** May combine attempt-item occurrence metadata with A-04 while preserving independent issuance/exposure vs response.

#### A-07 — Attempt submission or explicit finish fact

- **Purpose, owner and classification.** Attempt submission or explicit finish fact. Assessment Engine. MVP (E). Candidate form is Technical fact.
- **Candidate primary key.** Attempt identity (or stable finish fact key unique per attempt).
- **Required semantic information.** Accepted finish/submit disposition, exact response revision context and confirmed time.
- **Optional or conditional information.** Logical submission reference for recovery.
- **Candidate foreign keys / referenced entities and cardinality.** R096 A-05 via finish fact (F, 1 parent / 0..1 dependent), R097 A-06 via finished response snapshot (A, 0..* parent / 0..1 dependent). Every snapshot member must belong to that same attempt.
- **Dependent links.** R116 LE-02 (0..*/0..*), R141 LE-09 (0..*/0..*), R181 INF-08 (0..1/0..*), R231 A-08 (1/0..*).
- **Uniqueness and integrity.** At most one confirmed finish/submission fact per attempt. Same action returns existing authorized fact.
- **Versioning, lifecycle and deletion.** Durable once even when responses skipped or evaluation pending. Preserve authorized history, purge linked attempts.
- **Authorization and isolation.** Assessment owner validates current attempt/role, LE consumes committed fact.
- **Candidate storage and normalization.** May share attempt terminal metadata but must be addressable immutable logical fact.

#### A-08 — Evaluation revision / scoring outcome

- **Purpose, owner and classification.** Evaluation revision/scoring outcome. Assessment Engine. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Attempt item/response context plus evaluation version.
- **Required semantic information.** Authoritative outcome, exact evaluation basis, scoring validity/uncertainty and rationale context, scoring version.
- **Optional or conditional information.** Key/rubric and evaluator model/template where applicable. Awarded/max/normalized when validly scorable.
- **Candidate foreign keys / referenced entities and cardinality.** R098 A-06 via evaluation revisions (F, 1 parent / 0..* dependent), R099 A-03 via evaluation scoring basis (P, 0..1 parent / 0..* dependent), R100 INF-03 via evaluation operation (F, 1 parent / 0..* dependent), R231 A-07 via confirmed finish basis (F, 1 parent / 0..* dependent).
- **Dependent links.** R101 A-09 (1/0..*), R105 A-10 (0..*/0..*), R110 LE-01 (1/0..*), R129 LE-06 (0..*/0..*), R182 INF-08 (0..1/0..*).
- **Uniqueness and integrity.** Unique logical evaluation revision, valid points within positive max for scorable context. Unscorable/uncertain not definitive zero. Deterministic MCQ.
- **Versioning, lifecycle and deletion.** Pending separate. Validated outcome, correction/suspension/invalidation/supersession remain explicit. No stale reinstatement. Purge dependent records.
- **Authorization and isolation.** Assessment sole score writer. Evaluator scoped. LE derives only current eligible fact.
- **Candidate storage and normalization.** Versioned outcome. Normalized score derivable from points/max, materialized only with consistency.

#### A-09 — Feedback revision

- **Purpose, owner and classification.** Feedback revision. Assessment Engine. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Evaluation context plus feedback revision.
- **Required semantic information.** Permitted explanation/correction, accessible language/source or explicit uncertainty, validation and exposure state.
- **Optional or conditional information.** Equivalent representation ref, predecessor.
- **Candidate foreign keys / referenced entities and cardinality.** R101 A-08 via feedback revisions (F, 1 parent / 0..* dependent).
- **Dependent links.** R142 LE-09 (0..*/0..*), R153 AC-01 (0..1/0..*).
- **Uniqueness and integrity.** One intended feedback result per authorized action/revision. Exposure gate protects solutions.
- **Versioning, lifecycle and deletion.** Pending/published/withdrawn/superseded. Invalidate dependent feedback and delete with scope.
- **Authorization and isolation.** Assessment controls release. Accessibility/Teaching see permitted fields only.
- **Candidate storage and normalization.** Could share evaluation detail storage with separate feedback version/publication semantics.

#### A-10 — Assessment correction/dispute/invalidation

- **Purpose, owner and classification.** Assessment correction/dispute/invalidation. Assessment Engine. MVP (E). Candidate form is Technical fact.
- **Candidate primary key.** Review/correction or invalidation identity.
- **Required semantic information.** Authorized affected item/rubric/eval/attempt context, reason and review disposition/fact revision.
- **Optional or conditional information.** Replacement evaluation or report ref if applicable.
- **Candidate foreign keys / referenced entities and cardinality.** R102 A-02 via affected items (A, 0..* parent / 0..* dependent), R103 A-03 via affected rubrics (A, 0..* parent / 0..* dependent), R104 A-05 via affected attempts (A, 0..* parent / 0..* dependent), R105 A-08 via prior or replacement eval (A, 0..* parent / 0..* dependent), R106 ID-09 via discrepancy report (P, 0..1 parent / 0..* dependent).
- **Dependent links.** R183 INF-08 (0..1/0..*).
- **Uniqueness and integrity.** Unique review/event and affected revision, stale old evaluation cannot reverse current withdrawal.
- **Versioning, lifecycle and deletion.** Suspend disputed/invalid evidence, publish supersession/withdrawal and replacement only if validated, purge dependent private records.
- **Authorization and isolation.** Assessment review under Q-08 and application-coordinated source facts.
- **Candidate storage and normalization.** Explicit correction/fact with typed affected-target associations. Not overwrite of historical results.

#### A-11 — Optional inactive retired attempt summary

- **Purpose, owner and classification.** Optional inactive retired attempt summary. Assessment Engine. MVP (E). Candidate form is Entity.
- **Candidate primary key.** Opaque independent summary identity.
- **Required semantic information.** Owner, attempt date/type, counts scorable/skipped/uncertain/invalidated, explicit allowed inactive retention decision context.
- **Optional or conditional information.** Aggregate score only from valid scorable items. Necessary opaque retired attempt/version identifiers.
- **Candidate foreign keys / referenced entities and cardinality.** R107 ID-01 via summary owner (F, 1 parent / 0..* dependent), R108 ID-10 via explicit retention decision (X, 1 parent / 0..* dependent).
- **Dependent links.** R013 ID-10 (0..1/0..*).
- **Uniqueness and integrity.** At most one summary per explicitly selected distinguishable retired attempt effect. Never a live source or detailed attempt FK.
- **Versioning, lifecycle and deletion.** Capture permitted minimum under material-deletion choice, separately delete/expire. Account deletion removes every summary.
- **Authorization and isolation.** Only learner and scoped authorized export/removal. No active measurement, recommendations, teaching or progress.
- **Candidate storage and normalization.** Isolated inactive summary candidate with strict field allowlist. Do not share active attempt payload or live links.

### 3.6 Learning Evidence Engine

#### LE-01 — Evidence observation

- **Purpose, owner and classification.** Evidence observation. Learning Evidence Engine. MVP (E). Candidate form is Projection.
- **Candidate primary key.** Source evaluation fact plus derivation context/observation identity.
- **Required semantic information.** Owner, exact authoritative Assessment evaluation/item/attempt context, objective/concept and source/CLO versions, eligibility and time.
- **Optional or conditional information.** Withdrawal/uncertainty reason, provenance fact and review revision.
- **Candidate foreign keys / referenced entities and cardinality.** R109 ID-01 via observation owner (F, 1 parent / 0..* dependent), R110 A-08 via authoritative evaluation (F, 1 parent / 0..* dependent), R111 CLO-04 via observed objective (F, 1 parent / 0..* dependent), R112 CLO-03 via observed concepts (A, 1..* parent / 0..* dependent).
- **Dependent links.** R119 LE-03 (0..*/0..*), R123 LE-04 (0..*/0..*), R130 LE-06 (0..*/0..*), R218 LE-07 (0..*/0..*).
- **Uniqueness and integrity.** Deduplicate source fact and derivation role. No new awarded score. Invalid/retired/incompatible source excluded.
- **Versioning, lifecycle and deletion.** Eligible/unknown/withdrawn with revision linkage. Suppress/rebuild from current surviving facts. Purge dependent deleted scope.
- **Authorization and isolation.** Same learner/objective and verified current compatible dependencies. No direct grading.
- **Candidate storage and normalization.** Derived durable observation/projection plus support links. Assessment result stays authoritative.

#### LE-02 — Topic progress/completion projection

- **Purpose, owner and classification.** Topic progress and completion. Learning Evidence Engine. MVP (E). Candidate form is Projection.
- **Candidate primary key.** Learner plus scoped topic/progress context.
- **Required semantic information.** Topic/current compatible lesson context, not-started/started/completed disposition, exact lesson-end and following-assessment finish fact if complete.
- **Optional or conditional information.** Prior progress/effective revision where authorized.
- **Candidate foreign keys / referenced entities and cardinality.** R113 ID-01 via progress owner (F, 1 parent / 0..* dependent), R114 CLO-01 via progress topic (F, 1 parent / 0..* dependent), R115 T-03 via lesson end basis (D, 0..* parent / 0..* dependent), R116 A-07 via following assessment finish (D, 0..* parent / 0..* dependent).
- **Dependent links.** R133 LE-07 (0..*/0..*), R138 LE-08 (0..*/0..*).
- **Uniqueness and integrity.** One current projection per learner/topic context. Complete only both FR-041 facts (evaluation eligibility independent).
- **Versioning, lifecycle and deletion.** Rebuild current compatible view. No reversal solely from withdrawing evidence. Delete active progress on material deletion.
- **Authorization and isolation.** Owners' confirmed current facts only. Current scope checked.
- **Candidate storage and normalization.** Derived current projection, can materialize or evaluate from facts after review.

#### LE-03 — Concept evidence state

- **Purpose, owner and classification.** Concept evidence state. Learning Evidence Engine. MVP (E). Candidate form is Projection.
- **Candidate primary key.** Learner plus authorized concept context and derivation revision.
- **Required semantic information.** Concept state unknown/needs review/evidence of understanding, eligible support links and version/time.
- **Optional or conditional information.** Conflict/uncertainty reason and prior derivation context.
- **Candidate foreign keys / referenced entities and cardinality.** R117 ID-01 via concept state owner (F, 1 parent / 0..* dependent), R118 CLO-03 via concept context (F, 1 parent / 0..* dependent), R119 LE-01 via support observations (A, 0..* parent / 0..* dependent).
- **Dependent links.** R134 LE-07 (0..*/0..*).
- **Uniqueness and integrity.** One effective projection per scoped concept/version. M:N distinct supporting observations.
- **Versioning, lifecycle and deletion.** Suppress when dirty/withdrawn. Recompute from eligible independent surviving observations (unknown if none).
- **Authorization and isolation.** Authorized same learner and compatible concept associations, no retained summary.
- **Candidate storage and normalization.** Projection and support association. Avoid duplicate score storage.

#### LE-04 — Potential gap and revision recommendation

- **Purpose, owner and classification.** Potential gap and revision recommendation. Learning Evidence Engine. MVP (E). Candidate form is Projection.
- **Candidate primary key.** Recommendation identity plus revision.
- **Required semantic information.** Scoped concept/objective, rationale, current eligible observation support and recommended action/state.
- **Optional or conditional information.** Priority within scope, insufficiency/withdrawal reason, compatible replacement.
- **Candidate foreign keys / referenced entities and cardinality.** R120 ID-01 via recommendation owner (F, 1 parent / 0..* dependent), R121 CLO-04 via recommended objectives (A, 0..* parent / 0..* dependent), R122 CLO-03 via recommended concepts (A, 0..* parent / 0..* dependent), R123 LE-01 via gap support (A, 0..* parent / 0..* dependent).
- **Dependent links.** R125 LE-05 (0..1/0..*), R135 LE-07 (0..*/0..*), R143 LE-09 (0..*/0..*).
- **Uniqueness and integrity.** Unique logical recommendation effect per governing facts. Not confirmed failure from unknown/skip.
- **Versioning, lifecycle and deletion.** Tentative/current/dismissed/accepted/reassessed/withdrawn as applicable. Recalc on affected evidence, purge deleted links.
- **Authorization and isolation.** Same owner. Rationale and authorized current evidence only, learner controls choice.
- **Candidate storage and normalization.** Recommendation projection plus support associations, preserve actual learner choice separately.

#### LE-05 — Learner revision choice/outcome association

- **Purpose, owner and classification.** Learner revision choice. Learning Evidence Engine. MVP (E). Candidate form is Association.
- **Candidate primary key.** Choice/action identity.
- **Required semantic information.** Learner, authorized recommendation/context and action accepted/dismissed/alternate/reassess, time.
- **Optional or conditional information.** Related Teaching activity and Assessment reassessment refs once available.
- **Candidate foreign keys / referenced entities and cardinality.** R124 ID-01 via choice owner (F, 1 parent / 0..* dependent), R125 LE-04 via recommendation choice (P, 0..1 parent / 0..* dependent), R126 A-05 via later reassessment (A, 0..* parent / 0..* dependent).
- **Dependent links.** R078 T-07 (0..1/0..*), R144 LE-09 (0..*/0..*).
- **Uniqueness and integrity.** Unique logical choice per action, independent repeated choices only if intentional.
- **Versioning, lifecycle and deletion.** Durable choice, later related activity/assessment outcomes linked without overwriting them. Revoke when scope withdrawn.
- **Authorization and isolation.** Owner controlled. No automatic gap decision or cross-learner action.
- **Candidate storage and normalization.** Choice fact with optional association components. References later activity as observation, not prerequisite.

#### LE-06 — Eligible measurement pair

- **Purpose, owner and classification.** Eligible measurement pair. Learning Evidence Engine. MVP (E). Candidate form is Association + projection.
- **Candidate primary key.** Measurement pair identity plus item-match identities within learner/objective/protocol.
- **Required semantic information.** Same learner/objective, exact first independent pre/post evaluation/item contexts when eligible, role, compatibility, inclusion/exclusion basis.
- **Optional or conditional information.** Missing/excluded side explicitly for incomplete comparison, voluntary mode/approved consent and comparable score derivation.
- **Candidate foreign keys / referenced entities and cardinality.** R127 ID-01 via measured learner (F, 1 parent / 0..* dependent), R128 CLO-04 via measured objective (F, 1 parent / 0..* dependent), R129 A-08 via pre post evaluation links (A, 0..* parent / 0..* dependent), R130 LE-01 via eligible observation context (D, 0..* parent / 0..* dependent), R131 ID-07 via measurement consent (P, 0..1 parent / 0..* dependent).
- **Dependent links.** R136 LE-07 (0..*/0..*), R137 LE-08 (0..*/0..*), R145 LE-09 (0..*/0..*).
- **Uniqueness and integrity.** Unique matched item pair per approved protocol/learner/objective, no duplicate normalized item contribution. No missing-as-zero.
- **Versioning, lifecycle and deletion.** Record eligible or excluded/incomplete reason, withdraw/recalc on consent/version/access/invalidation/deletion. Purge identifiable linked pairs.
- **Authorization and isolation.** Owner and consent/purpose if research. Approved reviewer only aggregate/minimum. No retired summaries.
- **Candidate storage and normalization.** Pair/group and matched-item association components may normalize separately. Scored facts remain Assessment owned.

#### LE-07 — Recalculation/withdrawal projection context

- **Purpose, owner and classification.** Recalculation/withdrawal context. Learning Evidence Engine. MVP (I). Candidate form is Technical record.
- **Candidate primary key.** Source fact plus consumer scope and intended derivation revision.
- **Required semantic information.** Affected target scope, triggering fact/version, dirty/suppressed/rebuilt status.
- **Optional or conditional information.** Prior effect, retry/review reason.
- **Candidate foreign keys / referenced entities and cardinality.** R132 INF-08 via trigger fact (F, 1 parent / 0..* dependent), R133 LE-02 via affected progress (A, 0..* parent / 0..* dependent), R134 LE-03 via affected evidence (A, 0..* parent / 0..* dependent), R135 LE-04 via affected recommendation (A, 0..* parent / 0..* dependent), R136 LE-06 via affected pairs (A, 0..* parent / 0..* dependent), R218 LE-01 via affected observations (A, 0..* parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** Deduplicate by fact/consumer/target revision. Stale older effect cannot reverse later withdrawal.
- **Versioning, lifecycle and deletion.** Current scope immediately suppressed until rebuilt. Reconcile after restart, purge obsolete private dependency context.
- **Authorization and isolation.** LE owner current scope and facts. App delivers withdrawal, not foreign writes.
- **Candidate storage and normalization.** May share INF-09 effect guard/LE projection metadata while distinct suppression semantics persist.

#### LE-08 — Pilot measurement and completion aggregate context

- **Purpose, owner and classification.** Pilot measurement and completion aggregate context. Learning Evidence Engine. MVP (E). Candidate form is Projection.
- **Candidate primary key.** Approved cohort/window/purpose and report revision.
- **Required semantic information.** Approved population/purpose, enrolment/consent/start/assess/pair counts, missingness/exclusions, score distribution and outcome/engagement definitions.
- **Optional or conditional information.** Permitted language/mode breakdown and genuinely non-identifiable aggregate, uncertainty as approved.
- **Candidate foreign keys / referenced entities and cardinality.** R137 LE-06 via approved pair membership (D, 0..* parent / 0..* dependent), R138 LE-02 via topic progress context (D, 0..* parent / 0..* dependent), R139 LE-09 via cycle cost reporting basis (D, 0..* parent / 0..* dependent), R227 ID-07 via consenting population basis (D, 0..* parent / 0..* dependent), R228 T-01 via starting population basis (D, 0..* parent / 0..* dependent), R229 A-05 via assessed population basis (D, 0..* parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** One intended aggregate result per report revision/window and definition. Equal learner weighting and objective results separate.
- **Versioning, lifecycle and deletion.** Recompute eligible identifiable/pseudonymous records on withdrawal/deletion. Only approved already non-identifiable results may persist.
- **Authorization and isolation.** Authorized approved reporting purpose. Consent where applicable, prevent identifiable small-group disclosure.
- **Candidate storage and normalization.** Derived aggregate/projected analysis, no additional research entitlement or authoritative score duplicate.

#### LE-09 — Learning cycle and cost reporting association

- **Purpose, owner and classification.** Learning cycle and cost reporting association. Learning Evidence Engine. MVP (I). Candidate form is Association + projection.
- **Candidate primary key.** Report context plus denominator definition and approved scope association.
- **Required semantic information.** Approved completed-cycle/valid-pair denominator, permitted scope/window, minimal eligible start/assessment/feedback-review/recommendation view-or-action milestone references per approved metric, qualified spend reference.
- **Optional or conditional information.** Scoped learner/operation attribution only where allowed, current eligibility/report revision.
- **Candidate foreign keys / referenced entities and cardinality.** R140 T-01 via cycle start context (D, 0..* parent / 0..* dependent), R141 A-07 via cycle assessment context (D, 0..* parent / 0..* dependent), R142 A-09 via feedback review context (D, 0..* parent / 0..* dependent), R143 LE-04 via recommendation view context (D, 0..* parent / 0..* dependent), R144 LE-05 via recommendation action context (D, 0..* parent / 0..* dependent), R145 LE-06 via valid pair denominator (D, 0..* parent / 0..* dependent), R146 AI-08 via cost attribution basis (D, 0..* parent / 0..* dependent).
- **Dependent links.** R139 LE-08 (0..*/0..*).
- **Uniqueness and integrity.** Count each eligible cycle/pair and actual expenditure once. Separate FR-041 progress, engagement, pair denominators.
- **Versioning, lifecycle and deletion.** Recalculate on corrections/deletion/verified ledger adjustments. Zero denominator undefined. No summary influence.
- **Authorization and isolation.** Approved owner-coordinated reporting and eligible consent/purpose. Spending authority owns charges.
- **Candidate storage and normalization.** Derived report/link, may share LE-08 views. Never parallel INR ledger.

### 3.7 Accessibility Layer

#### AC-01 — Accessible representation revision

- **Purpose, owner and classification.** Accessible representation revision. Accessibility Layer. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Typed owner content revision plus representation identity/version.
- **Required semantic information.** Authorized source/owner revision, semantic order/headings/language/script, meaning/notation/association and equivalent access context.
- **Optional or conditional information.** Validated simple visual alternatives, explicit limitations, predecessor.
- **Candidate foreign keys / referenced entities and cardinality.** R147 DI-05 via source span representation (P, 0..1 parent / 0..* dependent), R148 DI-07 via interpretation representation (P, 0..1 parent / 0..* dependent), R149 CLO-02 via canonical representation (P, 0..1 parent / 0..* dependent), R150 T-02 via lesson representation (P, 0..1 parent / 0..* dependent), R151 T-05 via reply representation (P, 0..1 parent / 0..* dependent), R152 A-02 via item representation (P, 0..1 parent / 0..* dependent), R153 A-09 via feedback representation (P, 0..1 parent / 0..* dependent), R230 A-04 via issued item exposure context (P, 0..1 parent / 0..* dependent).
- **Dependent links.** R154 AC-02 (0..1/0..*), R157 AC-03 (1/0..*), R158 AC-04 (1/0..*), R162 AC-06 (1/0..*).
- **Uniqueness and integrity.** Unique intended representation version. Exact owner content scope and compatible meaning required.
- **Versioning, lifecycle and deletion.** Candidate/validated/withheld/superseded/revoked. Owner confirms meaning. Purge source-linked representation.
- **Authorization and isolation.** Accessibility and current owning domain. No hidden answers or unnecessary preference data.
- **Candidate storage and normalization.** Derivative metadata/structured representation, may store with owner artifact only if ownership and version retained.

#### AC-02 — Accessibility/equivalence validation finding

- **Purpose, owner and classification.** Equivalence/access finding. Accessibility Layer. MVP (E). Candidate form is Technical record.
- **Candidate primary key.** Finding identity or representation/owner revision plus review identity.
- **Required semantic information.** Structural/meaning/access review, affected objective/dependency and verdict/reason/version.
- **Optional or conditional information.** Prior finding/withdrawal and owner review context.
- **Candidate foreign keys / referenced entities and cardinality.** R154 AC-01 via representation review (P, 0..1 parent / 0..* dependent), R155 A-02 via item access review (P, 0..1 parent / 0..* dependent), R156 CLO-04 via objective access review (P, 0..1 parent / 0..* dependent), R219 T-02 via lesson access review (A, 0..* parent / 0..* dependent), R220 DI-07 via source access review (A, 0..* parent / 0..* dependent).
- **Dependent links.** R058 CLO-07 (0..*/0..*), R083 A-01 (0..*/0..*), R226 INF-08 (0..1/0..*).
- **Uniqueness and integrity.** One applicable finding per review context, not a blanket readiness flag for all items.
- **Versioning, lifecycle and deletion.** Revalidate changes, report limitations/withdrawal to owning domain. Purge linked scope.
- **Authorization and isolation.** Shared Accessibility validates, owner decides publication/assessment invalidation.
- **Candidate storage and normalization.** Review finding may share AC-01 validation metadata while keeping meaning decision owner controlled.

#### AC-03 — Translation/notation representation

- **Purpose, owner and classification.** Translation and notation representation. Accessibility Layer. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Representation identity plus transformation revision.
- **Required semantic information.** Exact authorized source/owner revision, supported lesson language, translation/template context and notation/source equivalence.
- **Optional or conditional information.** Terms/pronunciation cues, limitation or compatible predecessor.
- **Candidate foreign keys / referenced entities and cardinality.** R157 AC-01 via translation versions (F, 1 parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** Unique intended language/transform result, preserved signs/units/order/source. No implied scoring equivalence without validation.
- **Versioning, lifecycle and deletion.** Versioned verified/limited/withdrawn representation. Retain independent validated text. Purge linked scope.
- **Authorization and isolation.** Accessibility with owner validation, limited transfer and hidden item protection.
- **Candidate storage and normalization.** May share AC-01 structured payload by modality/version. Distinct transform identity retained.

#### AC-04 — Narration artifact and revision

- **Purpose, owner and classification.** Narration artifact revision. Accessibility Layer. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Approved text revision plus narration revision identity.
- **Required semantic information.** Approved representation/text, locale, narration/task version and readiness.
- **Optional or conditional information.** Private exact audio reference once produced, pronunciation guidance and limitation.
- **Candidate foreign keys / referenced entities and cardinality.** R158 AC-01 via narration versions (F, 1 parent / 0..* dependent), R159 INF-01 via audio object version (P, 0..1 parent / 0..* dependent).
- **Dependent links.** R160 AC-05 (1/0..*).
- **Uniqueness and integrity.** One intended narrative result version. Audio presence alone not validated readiness.
- **Versioning, lifecycle and deletion.** Pending/ready/failed/withdrawn. Independent validated text maintained. Remove audio and metadata with scope.
- **Authorization and isolation.** Current authorized content, optional modality, no keys or unnecessarily sensitive profile transfer.
- **Candidate storage and normalization.** Derivative artifact metadata with INF-01 object reference. No independent audio-only content authority.

#### AC-05 — Caption segment and independent transcript

- **Purpose, owner and classification.** Caption segment and transcript. Accessibility Layer. MVP (E). Candidate form is Revision entity.
- **Candidate primary key.** Narration revision plus transcript revision/segment identity.
- **Required semantic information.** Approved associated text, complete transcript or caption segment sequence/timing and meaning validation.
- **Optional or conditional information.** Explicit timing limitation, prior compatible revision.
- **Candidate foreign keys / referenced entities and cardinality.** R160 AC-04 via captions transcript (F, 1 parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** Unique sequence within transcript/caption version. Segments match exact audio/text context, independent full text.
- **Versioning, lifecycle and deletion.** Validate completeness/sync, withhold flawed equivalent, purge dependent narration/source. Independent text available.
- **Authorization and isolation.** Owned content exposure. No unreleased answers in alt text/audio/captions.
- **Candidate storage and normalization.** May hold ordered caption component + transcript metadata together or separately. Preserve independent text.

#### AC-06 — Static lesson text export artifact

- **Purpose, owner and classification.** Static lesson text export. Accessibility Layer. MVP (E). Candidate form is External reference + entity.
- **Candidate primary key.** Export artifact identity plus revision.
- **Required semantic information.** Authorized lesson/representation version, UTF-8 validated contents revision, private exact object and status where produced.
- **Optional or conditional information.** Incomplete transfer/recovery status, previous compatible export or operation reference.
- **Candidate foreign keys / referenced entities and cardinality.** R161 T-02 via export lesson version (F, 1 parent / 0..* dependent), R162 AC-01 via export representation (F, 1 parent / 0..* dependent), R163 INF-01 via export object version (P, 0..1 parent / 0..* dependent), R164 INF-03 via export operation (F, 1 parent / 0..1 dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** Unique intended export result per operation. Exact current published owner refs before download.
- **Versioning, lifecycle and deletion.** Private staged/validated/readiness/failed/revoked. Purge server copy on deletion. Learner-held local copy remains outside product control.
- **Authorization and isolation.** Reauthorize every download, user reads own export. Distinguish Identity account export.
- **Candidate storage and normalization.** Logical export metadata and object ref. UTF-8 bytes external/private. No offline tutoring or sync.

### 3.8 Shared infrastructure and application coordination

#### INF-01 — Private object reference / version

- **Purpose, owner and classification.** Private object reference/version. Shared infrastructure and application coordination. MVP (I). Candidate form is External reference.
- **Candidate primary key.** Opaque exact object identity and version.
- **Required semantic information.** Qualified private object location/reference, owner or authorized technical scope, origin and candidate/publication reference state.
- **Optional or conditional information.** Format/integrity/size evidence, removal status.
- **Candidate foreign keys / referenced entities and cardinality.** R165 ID-01 via private object owner (P, 0..1 parent / 0..* dependent), R166 INF-03 via object origin (P, 0..1 parent / 0..* dependent).
- **Dependent links.** R015 ID-08 (0..1/0..*), R020 DI-02 (1/0..*), R024 DI-03 (0..1/0..*), R159 AC-04 (0..1/0..*), R163 AC-06 (0..1/0..*), R167 INF-02 (1/0..*), R192 INF-12 (0..1/0..*).
- **Uniqueness and integrity.** Exact object version unique in store scope. No reference ambiguity, no ownership inferred from locator.
- **Versioning, lifecycle and deletion.** Private staging/promotion/attachment and verified cleanup. Source/owner revocation denies every read before physical purge.
- **Authorization and isolation.** Application-mediated current owner authorization. Scoped object adapter only.
- **Candidate storage and normalization.** DB reference and lifecycle metadata, bytes in approved private storage. No public direct object access.

#### INF-02 — Artifact staging/promotion/cleanup coordination

- **Purpose, owner and classification.** Staging/promotion/cleanup coordination. Shared infrastructure and application coordination. MVP (I). Candidate form is Technical record.
- **Candidate primary key.** Exact object version plus intended effect/coordination identity.
- **Required semantic information.** Object version, operation/claim where applicable, intended effect, attachment/cleanup fence and verification state.
- **Optional or conditional information.** Failure/unknown commit evidence, authorized cleanup status.
- **Candidate foreign keys / referenced entities and cardinality.** R167 INF-01 via exact object effect (F, 1 parent / 0..* dependent), R168 INF-03 via artifact operation (P, 0..1 parent / 0..* dependent), R169 INF-05 via artifact claim (P, 0..1 parent / 0..* dependent), R193 INF-12 via cleanup obligation (P, 0..1 parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** Conditional exact-version effect. Cleanup claim fencing synchronized with live attachment. No double-delete of different version.
- **Versioning, lifecycle and deletion.** Stage, validate, promote privately, confirm committed ref or reconcile orphan. Revoke/cleanup after deletion. No resurrection.
- **Authorization and isolation.** Scoped technical adapter via owner/application. Current reference/claim/revocation checks.
- **Candidate storage and normalization.** Can share object state/history but preserve conditional cleanup guard and ambiguous commit evidence.

#### INF-03 — Durable logical operation record

- **Purpose, owner and classification.** Durable logical operation. Shared infrastructure and application coordination. MVP (E). Candidate form is Technical record.
- **Candidate primary key.** Stable scoped operation identity.
- **Required semantic information.** Server-verified actor/owner or maintenance scope and purpose, immutable semantic input/version binding, originating owner, acceptance/status.
- **Optional or conditional information.** Business result reference, failure/recovery status. Minimal equivalence fingerprint.
- **Candidate foreign keys / referenced entities and cardinality.** R170 ID-01 via operation learner (P, 0..1 parent / 0..* dependent).
- **Dependent links.** R014 ID-08 (1/0..1), R016 ID-09 (0..1/0..1), R017 ID-10 (1/0..1), R025 DI-03 (1/0..1), R027 DI-04 (1/0..*), R062 T-01 (1/0..1), R071 T-05 (1/0..1), R091 A-05 (1/0..1), R100 A-08 (1/0..*), R164 AC-06 (1/0..1), R166 INF-01 (0..1/0..*), R168 INF-02 (0..1/0..*), R171 INF-04 (0..1/0..*), R176 INF-07 (1/0..*), R178 INF-08 (0..1/0..*), R194 INF-13 (0..1/0..*), R200 INF-15 (0..1/0..*), R203 AI-03 (1/0..*), R205 AI-02 (0..1/0..*).
- **Uniqueness and integrity.** Unique scoped action/key, reject conflicting input or another scope. Separate actions/attempts.
- **Versioning, lifecycle and deletion.** Acceptance committed with owner intent and dispatch. Resolve lost ack, cancel/supersede/revoke fences. Minimize replay evidence under Q-06.
- **Authorization and isolation.** Web/worker resolve current authorization. No browser token in job payload.
- **Candidate storage and normalization.** Shared operation metadata, owner intent/result stays owner-authoritative.

#### INF-04 — Durable job or stage intent

- **Purpose, owner and classification.** Durable job/stage intent. Shared infrastructure and application coordination. MVP (E). Candidate form is Technical record.
- **Candidate primary key.** Job identity or origin+stage+intended revision stable key.
- **Required semantic information.** Operation or originating fact, stage/prerequisite/revision and class, due/state/admission.
- **Optional or conditional information.** Dependency references, retry/unknown disposition.
- **Candidate foreign keys / referenced entities and cardinality.** R171 INF-03 via operation jobs (P, 0..1 parent / 0..* dependent), R172 INF-08 via fact jobs (P, 0..1 parent / 0..* dependent), R189 INF-10 via capacity admission links (D, 0..* parent / 0..* dependent).
- **Dependent links.** R173 INF-05 (1/0..*), R174 INF-06 (1/0..*), R188 INF-09 (0..1/0..*).
- **Uniqueness and integrity.** Unique stage per applicable logical work. All dependencies current. No enqueue race duplicating result.
- **Versioning, lifecycle and deletion.** Queued/leased/running/retry/reconciliation/needs attention/terminal, dependent intent atomic with source fact. Cancel/revoke superseded work.
- **Authorization and isolation.** Scoped worker purpose/operation/owner and live lease, no educational authority from job state.
- **Candidate storage and normalization.** PostgreSQL-backed job or library-managed intent/outbox with required transaction semantics.

#### INF-05 — Worker claim and lease generation

- **Purpose, owner and classification.** Worker claim and lease generation. Shared infrastructure and application coordination. MVP (E). Candidate form is Technical record.
- **Candidate primary key.** Job identity plus monotonic generation.
- **Required semantic information.** Current claimant, generation, granted/expiry and renewal state, database-time basis.
- **Optional or conditional information.** Expiry/fencing reason and minimal historical claim evidence.
- **Candidate foreign keys / referenced entities and cardinality.** R173 INF-04 via claim generations (F, 1 parent / 0..* dependent).
- **Dependent links.** R169 INF-02 (0..1/0..*), R175 INF-06 (0..1/0..*), R177 INF-07 (0..1/0..*), R209 AI-05 (0..1/0..*).
- **Uniqueness and integrity.** At most one live generation. Renewal conditional on same current generation. Stale claim cannot write/publish.
- **Versioning, lifecycle and deletion.** Grant/reclaim only eligible live job. Expiry or revocation fences old worker, no network I/O while locked.
- **Authorization and isolation.** Scoped runtime and current operation. Generation not authorization after revocation.
- **Candidate storage and normalization.** Queue library lease/claim metadata can share job storage if generations durably distinguishable.

#### INF-06 — Attempt/retry/replay disposition

- **Purpose, owner and classification.** Attempt/retry/replay disposition. Shared infrastructure and application coordination. MVP (I). Candidate form is Technical record.
- **Candidate primary key.** Job/claim context plus attempt or disposition identity.
- **Required semantic information.** Classification, approved retry policy/version, attempts/elapsed/due state and reason.
- **Optional or conditional information.** Authorized review/replay reason, unknown reconciliation reference.
- **Candidate foreign keys / referenced entities and cardinality.** R174 INF-04 via retry dispositions (F, 1 parent / 0..* dependent), R175 INF-05 via failed claim (P, 0..1 parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** One effect per technical attempt/disposition. No automatic retry of unknown or cancelled/revoked work.
- **Versioning, lifecycle and deletion.** Confirmed transient bounded backoff, terminal failure or needs attention, controlled permitted replay. Retention minimized.
- **Authorization and isolation.** Scoped job/recovery authority. Current owner/version/cap checks before permitted retry.
- **Candidate storage and normalization.** Can share job/claim retry metadata with necessary disposition history.

#### INF-07 — Owner publication/result guard

- **Purpose, owner and classification.** Owner publication/result guard. Shared infrastructure and application coordination. MVP (I). Candidate form is Technical record.
- **Candidate primary key.** Owner scope plus fixed logical result/revision key.
- **Required semantic information.** Intended operation/result kind and revision, current owner authorizing and committed effect reference when published.
- **Optional or conditional information.** Staged candidate/result disposition, downstream fact identity.
- **Candidate foreign keys / referenced entities and cardinality.** R176 INF-03 via result guards (F, 1 parent / 0..* dependent), R177 INF-05 via publishing claim (P, 0..1 parent / 0..* dependent).
- **Dependent links.** R179 INF-08 (0..1/0..*).
- **Uniqueness and integrity.** Fixed pre-execution logical result uniqueness. One committed result, no candidate-generated second key.
- **Versioning, lifecycle and deletion.** Candidate/private until current owner/claim gate. Atomic publication plus intent, return existing on ambiguity. Retire after lifecycle withdrawal.
- **Authorization and isolation.** Owning domain writes own effect through app. Technical guard does not authorize read or result.
- **Candidate storage and normalization.** Could integrate unique constraint in owner record, no duplicate authoritative result row needed.

#### INF-08 — Durable downstream fact/dispatch intent

- **Purpose, owner and classification.** Durable downstream fact/dispatch intent. Shared infrastructure and application coordination. MVP (E). Candidate form is Technical record.
- **Candidate primary key.** Origin owner fact identity plus intended handoff identity.
- **Required semantic information.** Origin scope, owner fact/version, authorized routing and durable delivery state.
- **Optional or conditional information.** Origin operation/publication, consumer job links/context where permitted.
- **Candidate foreign keys / referenced entities and cardinality.** R178 INF-03 via fact operation (P, 0..1 parent / 0..* dependent), R179 INF-07 via published effect fact (P, 0..1 parent / 0..* dependent), R180 T-03 via lesson fact origin (P, 0..1 parent / 0..* dependent), R181 A-07 via submission fact origin (P, 0..1 parent / 0..* dependent), R182 A-08 via evaluation fact origin (P, 0..1 parent / 0..* dependent), R183 A-10 via invalidation fact origin (P, 0..1 parent / 0..* dependent), R184 DI-09 via source quality fact origin (P, 0..1 parent / 0..* dependent), R185 CLO-07 via compatibility fact origin (P, 0..1 parent / 0..* dependent), R186 ID-10 via revocation fact origin (X, 0..1 parent / 0..* dependent), R221 ID-04 via session revocation origin (P, 0..1 parent / 0..* dependent), R222 ID-07 via consent change origin (P, 0..1 parent / 0..* dependent), R223 DI-04 via extraction publish origin (P, 0..1 parent / 0..* dependent), R224 CLO-02 via clo publication origin (P, 0..1 parent / 0..* dependent), R225 CLO-06 via blueprint publication origin (P, 0..1 parent / 0..* dependent), R226 AC-02 via access finding origin (P, 0..1 parent / 0..* dependent).
- **Dependent links.** R132 LE-07 (1/0..*), R172 INF-04 (0..1/0..*), R187 INF-09 (1/0..*).
- **Uniqueness and integrity.** Unique originating fact and dependent intent, committed with approved domain effect. Each intent binds exactly one typed authoritative owner fact and authorized scope. The catalog shows major owner fact variants. Any additional origin must use a defined owner contract. Delivery is at least once and consumer effects deduplicated.
- **Versioning, lifecycle and deletion.** Persist until safe consumer handling per policy, recheck live authority/version. Withdraw/retire stale payloads on deletion.
- **Authorization and isolation.** Application routes typed scoped facts, no foreign repository write, minimal payload.
- **Candidate storage and normalization.** Transactional job or outbox/library integration, not external event bus.

#### INF-09 — Consumer effect/deduplication record

- **Purpose, owner and classification.** Consumer effect/deduplication record. Shared infrastructure and application coordination. MVP (I). Candidate form is Technical record.
- **Candidate primary key.** Consumer+source fact+intended effect/revision key.
- **Required semantic information.** Consumer ownership/scope, originating fact, applicable revision and committed effect state.
- **Optional or conditional information.** Withdrawal and derived projection/result reference.
- **Candidate foreign keys / referenced entities and cardinality.** R187 INF-08 via consumer effects (F, 1 parent / 0..* dependent), R188 INF-04 via consumer job (P, 0..1 parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** Unique effect key across redeliveries. Current applicability guards against out-of-order older facts.
- **Versioning, lifecycle and deletion.** Commit consumer effect and next intent together, mark superseded/reconciled. Remove scope content, retain minimum dedup evidence per Q-06.
- **Authorization and isolation.** Current scoped owner consumer. Never treat existence as authority over foreign record.
- **Candidate storage and normalization.** May be unique domain-effect guard/receipt, can support LE-07 without second authority.

#### INF-10 — Workload admission and class accounting

- **Purpose, owner and classification.** Workload admission/class accounting. Shared infrastructure and application coordination. MVP (I). Candidate form is Projection + technical record.
- **Candidate primary key.** Policy revision+class/scope+resource accounting identity.
- **Required semantic information.** Approved learner/global/class scope, bounds and active/queued consumption state or consistent derivation.
- **Optional or conditional information.** Fairness/age/protected capacity counters, measured reconciliation context.
- **Candidate foreign keys / referenced entities and cardinality.** Independent root/controlled reference within its defined scope. No mandatory incoming entity FK in the current logical model.
- **Dependent links.** R189 INF-04 (0..*/0..*).
- **Uniqueness and integrity.** All applicable admitted resource counters consistent under concurrent intake. No learner overrun through race. No unapproved limits.
- **Versioning, lifecycle and deletion.** Admission before acceptance, release/advance on disposition and recover after crash, derive/reconcile from durable intent. Minimize owner-specific metadata on deletion.
- **Authorization and isolation.** Shared admission authority, scoped operation/cap evidence, not a cross-learner read grant.
- **Candidate storage and normalization.** Counters or transactional derived state, queue library may supply. Evaluate lock contention/fairness.

#### INF-11 — Protected independent revocation evidence

- **Purpose, owner and classification.** Protected independent revocation evidence. Shared infrastructure and application coordination. MVP (E). Candidate form is Independent external reference / authority evidence.
- **Candidate primary key.** Opaque independent decision sequence/identity.
- **Required semantic information.** Minimal decision identity and scope, confirmation time, applicable choice, current protection/coverage evidence.
- **Optional or conditional information.** Permitted purge progress metadata.
- **Candidate foreign keys / referenced entities and cardinality.** R190 ID-10 via protected revocation (X, 1 parent / 0..1 dependent).
- **Dependent links.** R191 INF-12 (1/0..*), R197 INF-14 (0..*/0..*).
- **Uniqueness and integrity.** Stable unique decision/sequence and idempotent reconciliation. Independent coverage through every restorable copy.
- **Versioning, lifecycle and deletion.** Durably protect outside application rollback, retains approved minimal evidence until coverage requirement met. Cannot restore deleted content.
- **Authorization and isolation.** Shared recovery protects Identity-authorized decision. Removal/recovery-only access.
- **Candidate storage and normalization.** Independent recoverable store/control not a table within same backup rollback boundary. No new provider/database selection.

#### INF-12 — Owner purge/reconciliation obligation

- **Purpose, owner and classification.** Owner purge/reconciliation obligation. Shared infrastructure and application coordination. MVP (E). Candidate form is Technical record.
- **Candidate primary key.** Decision+owner scope+target/version+effect identity.
- **Required semantic information.** Protected decision ref, owner-specific removal scope and state, exact target/version where needed, verified removal or pending reason.
- **Optional or conditional information.** Deadline/exception under approved policy, processor/object references, retry/escalation.
- **Candidate foreign keys / referenced entities and cardinality.** R191 INF-11 via owner purge obligations (X, 1 parent / 0..* dependent), R192 INF-01 via purge object version (X, 0..1 parent / 0..* dependent).
- **Dependent links.** R193 INF-02 (0..1/0..*), R196 INF-13 (0..1/0..*), R198 INF-14 (0..*/0..*).
- **Uniqueness and integrity.** Deduplicate owner effects, no live reference lost due to unrelated cleanup, latest revocation overrides stale work.
- **Versioning, lifecycle and deletion.** Pending/claimed/verified/overdue/exception. Removal-only after ordinary access revoked, approved evidence retention.
- **Authorization and isolation.** Shared coordination tracks. Each owner performs own record purge.
- **Candidate storage and normalization.** Technical obligation and evidence record, may integrate durable job with separate lifecycle status.

#### INF-13 — Processor copy/deletion obligation

- **Purpose, owner and classification.** Processor copy/deletion obligation. Shared infrastructure and application coordination. MVP (E). Candidate form is External reference + technical record.
- **Candidate primary key.** Qualified processor scoped copy/operation obligation identity.
- **Required semantic information.** Authorized processor purpose/reference, copy/operation association and deletion/request status/evidence.
- **Optional or conditional information.** Available processor request IDs, verification/overdue details.
- **Candidate foreign keys / referenced entities and cardinality.** R194 INF-03 via processor operation (X, 0..1 parent / 0..* dependent), R195 AI-03 via processor attempt (X, 0..1 parent / 0..* dependent), R196 INF-12 via processor removal obligation (P, 0..1 parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** Unique processor/scope effect for confirmed decision. No claim of removal without evidence.
- **Versioning, lifecycle and deletion.** Track pending/requested/confirmed/unverifiable/overdue. Scoped provider cooperation and reconciliation. No private educational payload retained.
- **Authorization and isolation.** Privacy/operations scoped processor status/removal authority only after revocation.
- **Candidate storage and normalization.** Qualified processor references and evidence external, limited local status metadata.

#### INF-14 — Restricted backup/recovery evidence

- **Purpose, owner and classification.** Restricted backup/recovery evidence. Shared infrastructure and application coordination. MVP (I). Candidate form is External reference + technical record.
- **Candidate primary key.** Backup identity plus isolated restore/review run identity as applicable.
- **Required semantic information.** Restricted backup reference/scope/time/version, coverage/expiry status and verification/authorization context.
- **Optional or conditional information.** Restore run, latest applied decision sequence, compatibility, achieved recovery evidence and reopening record.
- **Candidate foreign keys / referenced entities and cardinality.** R197 INF-11 via verified revocation coverage (X, 0..* parent / 0..* dependent), R198 INF-12 via backup expiry evidence (D, 0..* parent / 0..* dependent).
- **Dependent links.** R199 INF-15 (0..1/0..*).
- **Uniqueness and integrity.** Each restore check linked to exact backup/recovery run. Completeness through latest confirmed sequence required before reopening.
- **Versioning, lifecycle and deletion.** Restricted backup expiry per Q-06, isolated disabled runtime restore and apply independent revocation, fence/verify, retain approved proof.
- **Authorization and isolation.** Authorized recovery operators and separate protected backup access, no routine learner reads.
- **Candidate storage and normalization.** Backup bytes external/restricted. Recovery evidence and independent coverage references, not live content duplicate.

#### INF-15 — Minimal operational/security/review evidence

- **Purpose, owner and classification.** Minimal operational/security/review evidence. Shared infrastructure and application coordination. MVP (I). Candidate form is Technical record / external reference.
- **Candidate primary key.** Opaque event/review identity.
- **Required semantic information.** Purpose/scope, bounded correlation/status/reason, required security/quality/charge/purge/recovery evidence.
- **Optional or conditional information.** Approved review reference and minimized timing/count/incident evidence.
- **Candidate foreign keys / referenced entities and cardinality.** R199 INF-14 via recovery review signal (X, 0..1 parent / 0..* dependent), R200 INF-03 via operation signal (X, 0..1 parent / 0..* dependent), R201 AI-03 via billing signal (X, 0..1 parent / 0..* dependent).
- **Dependent links.** No separate outbound dependency modeled. Use owner contract and lifecycle evidence where applicable.
- **Uniqueness and integrity.** Event identity for required dedup/audit only. No claim that arbitrary logs are authoritative business facts.
- **Versioning, lifecycle and deletion.** Retain minimal policy-approved diagnostics, purge private payloads and applicable identifiable records. Isolate restore/audit access.
- **Authorization and isolation.** Assigned reviewer purpose, no raw prompts/answers/documents/keys/tokens/disability data.
- **Candidate storage and normalization.** Qualified observability records or protected audit metadata, not a mandatory DB log table.

### 3.9 Shared INR spending authority

#### AI-01 — Qualified task, request and pricing basis

- **Purpose, owner and classification.** Qualified task/request/pricing basis. Shared INR spending authority. MVP (I). Candidate form is Revision entity / external reference.
- **Candidate primary key.** Qualification version identity.
- **Required semantic information.** Task/provider/model/template/schema versions, effective rate basis, currency, usage ceilings and qualified bounds/FX assumptions.
- **Optional or conditional information.** Applicable fee/increment/tax/uncertainty terms, evidence and approval reference.
- **Candidate foreign keys / referenced entities and cardinality.** Independent root/controlled reference within its defined scope. No mandatory incoming entity FK in the current logical model.
- **Dependent links.** R202 AI-03 (1/0..*).
- **Uniqueness and integrity.** Unique qualified terms revision. Missing/stale/unbounded cost blocks authorization.
- **Versioning, lifecycle and deletion.** Supersede on rate/model/task changes, preserve attempt-pinned basis for permitted accounting. Minimize provider terms/evidence.
- **Authorization and isolation.** Budget/adapter authority. No educational payload or vendor selection.
- **Candidate storage and normalization.** Qualification/pricing metadata with external evidence, may reference approved config. Actual values pending.

#### AI-02 — Spending cap and budget scope

- **Purpose, owner and classification.** Spending cap and budget scope. Shared INR spending authority. MVP (E). Candidate form is Entity.
- **Candidate primary key.** Cap scope/window/policy revision identity.
- **Required semantic information.** Applicable scope type/key, approved maximum INR, effective window/version and consistent current settled/outstanding amounts or basis.
- **Optional or conditional information.** Suspension/overage state and approved revision context.
- **Candidate foreign keys / referenced entities and cardinality.** R204 ID-01 via learner cap scope (P, 0..1 parent / 0..* dependent), R205 INF-03 via operation cap scope (P, 0..1 parent / 0..* dependent).
- **Dependent links.** R207 AI-04 (1..*/0..*).
- **Uniqueness and integrity.** Unique applicable cap/scope/window revision, concurrent all-cap admissions serialize on shared cap. Actual overage not clipped.
- **Versioning, lifecycle and deletion.** Current revision/expiry/suspend, reconcile outstanding exposure and permitted financial retention after deletion.
- **Authorization and isolation.** Shared spend authority, authorized budget reviewer only. Optional learner scope is not global access.
- **Candidate storage and normalization.** Cap authority and consistent counters/derived balance. Exact lock strategy evaluated.

#### AI-03 — Internal billing attempt

- **Purpose, owner and classification.** Internal billing attempt. Shared INR spending authority. MVP (E). Candidate form is Entity.
- **Candidate primary key.** Distinct internal billing attempt identity.
- **Required semantic information.** Parent operation/task, immutable qualified request terms and internal correlation/idempotency reference, attempt state.
- **Optional or conditional information.** Provider-assigned request ID only if available (canonical association via AI-06), approved prior attempt review link.
- **Candidate foreign keys / referenced entities and cardinality.** R202 AI-01 via qualified basis (F, 1 parent / 0..* dependent), R203 INF-03 via logical operation attempts (F, 1 parent / 0..* dependent).
- **Dependent links.** R195 INF-13 (0..1/0..*), R201 INF-15 (0..1/0..*), R206 AI-04 (1/0..1), R210 AI-06 (1/0..*), R214 AI-08 (1/0..*).
- **Uniqueness and integrity.** Unique internal attempt/references bound to same immutable terms. Separately billed retry gets new identity/reservation.
- **Versioning, lifecycle and deletion.** Unreserved/reserved/dispatch/unknown/settled as applicable, reconcile independently of educational cancellation/deletion.
- **Authorization and isolation.** Shared authority current owner purpose. No external request without valid covering reservation.
- **Candidate storage and normalization.** Attempt root metadata. Provider identifiers external and optional, no per-provider assumed pre-acceptance ID.

#### AI-04 — Atomic reservation and cap allocation

- **Purpose, owner and classification.** Atomic reservation and cap allocation. Shared INR spending authority. MVP (E). Candidate form is Association + entity.
- **Candidate primary key.** Reservation identity unique per billing attempt. Allocation key reservation+applicable cap.
- **Required semantic information.** Internal attempt and immutable maximum INR basis, all applicable cap allocations and committed reserve state.
- **Optional or conditional information.** Verified release/settlement status and evidence links.
- **Candidate foreign keys / referenced entities and cardinality.** R206 AI-03 via attempt reservation (F, 1 parent / 0..1 dependent), R207 AI-02 via cap allocations (A, 1..* parent / 0..* dependent).
- **Dependent links.** R208 AI-05 (1/0..1), R212 AI-07 (1/0..*).
- **Uniqueness and integrity.** All cap effects commit or rollback together. Unique allocation per cap. One exposure in report. Retries do not double-consume.
- **Versioning, lifecycle and deletion.** Reserved/uncertain/settled/confirmed-unused, actual settlement/release idempotent. Keep unresolved exposure after deletion.
- **Authorization and isolation.** Shared web/worker authority, no client-side admission. Current scope checks.
- **Candidate storage and normalization.** Reservation header plus required M:N cap-allocation association (logical group). May share state with charge ledger if invariants preserved.

#### AI-05 — One-time external dispatch authorization/intent

- **Purpose, owner and classification.** One-time external dispatch authorization/intent. Shared INR spending authority. MVP (E). Candidate form is Technical record.
- **Candidate primary key.** One-time dispatch authorization identity unique per billing attempt.
- **Required semantic information.** Current committed covering reservation, current scoped authorization/claim and revision, internal reference, intent and lifecycle state.
- **Optional or conditional information.** Proved physical send/not-sent evidence, cancellation/revocation context.
- **Candidate foreign keys / referenced entities and cardinality.** R208 AI-04 via one time dispatch (F, 1 parent / 0..1 dependent), R209 INF-05 via dispatch worker claim (P, 0..1 parent / 0..* dependent).
- **Dependent links.** R211 AI-06 (0..1/0..*).
- **Uniqueness and integrity.** One-time dispatch authorization serializes with applicable revocation, no re-use of claim for new transfer, failed/ambiguous commit blocks send.
- **Versioning, lifecycle and deletion.** Authorization commit linearization, in flight for lifecycle. Recheck before handoff, suppress on detected revocation, reconcile unknown or actual separately.
- **Authorization and isolation.** Shared authority and current app/worker execution. No educational replay for revoked operation.
- **Candidate storage and normalization.** Durable dispatch intent may share attempt record while retaining unique claim and uncertainty separation.

#### AI-06 — Provider outcome/status and usage evidence

- **Purpose, owner and classification.** Provider outcome/status and usage evidence. Shared INR spending authority. MVP (E). Candidate form is External reference + technical record.
- **Candidate primary key.** Internal attempt plus qualified evidence event/identity.
- **Required semantic information.** Internal attempt, verified or uncertain acceptance/status and receipt context, qualified usage evidence disposition.
- **Optional or conditional information.** Provider-assigned request/operation ID when returned/available, usage quantities, evidence refs.
- **Candidate foreign keys / referenced entities and cardinality.** R210 AI-03 via provider evidence (F, 1 parent / 0..* dependent), R211 AI-05 via dispatch evidence (P, 0..1 parent / 0..* dependent).
- **Dependent links.** R213 AI-07 (0..*/0..*).
- **Uniqueness and integrity.** Evidence dedup and scoped provider correlation. Absent usage not zero, absent provider ID allowed.
- **Versioning, lifecycle and deletion.** Unknown exposure retained, later status/receipt reconciled, minimize charge/removal evidence after deletion. No educational publication.
- **Authorization and isolation.** Qualified processor adapter/status reconciliation under current scoped authority, no unauthorized retry.
- **Candidate storage and normalization.** External outcome reference and local evidence metadata. No assumption provider supports keys or safe replay.

#### AI-07 — Charge, settlement and adjustment record

- **Purpose, owner and classification.** Charge/settlement/adjustment record. Shared INR spending authority. MVP (E). Candidate form is Technical record / ledger.
- **Candidate primary key.** Unique verified charge, settlement or adjustment effect identity.
- **Required semantic information.** Billing attempt, reservation/cap effects, settled/uncertain/release/adjustment state, actual original currency and conversion when verified.
- **Optional or conditional information.** Provider invoice/event reference if available, overage/suspension evidence, later adjustment.
- **Candidate foreign keys / referenced entities and cardinality.** R212 AI-04 via reservation settlement effects (F, 1 parent / 0..* dependent), R213 AI-06 via verified provider evidence (A, 0..* parent / 0..* dependent).
- **Dependent links.** R215 AI-08 (0..*/0..*).
- **Uniqueness and integrity.** Unique identified effects, atomic idempotent cap transitions. Release unused once, adjustments apply difference, actual overage recorded.
- **Versioning, lifecycle and deletion.** Keep outstanding unknown until reconciled, verified settlement and authorized adjustment evidence. Privacy-minimized retention per Q-06.
- **Authorization and isolation.** Shared spend authority only for accounting. Approved budget review, no learning result authority.
- **Candidate storage and normalization.** Ledger/event and consistent balance state may be separate. No duplicated expenditure across caps.

#### AI-08 — Cost attribution and approved reporting association

- **Purpose, owner and classification.** Cost attribution and approved reporting link. Shared INR spending authority. MVP (E). Candidate form is Association + projection.
- **Candidate primary key.** Billing attempt/economic effect plus reporting context association key.
- **Required semantic information.** Operation/task and qualified model/provider basis, charge/exposure context and approved billing/cohort window.
- **Optional or conditional information.** Permitted material/assessment references, separate fixed/shared cost, tax/credit evidence where approved.
- **Candidate foreign keys / referenced entities and cardinality.** R214 AI-03 via attempt attribution (F, 1 parent / 0..* dependent), R215 AI-07 via economic effect attribution (D, 0..* parent / 0..* dependent), R216 DI-01 via material cost context (X, 0..1 parent / 0..* dependent), R217 A-05 via assessment cost context (X, 0..1 parent / 0..* dependent).
- **Dependent links.** R146 LE-09 (0..*/0..*).
- **Uniqueness and integrity.** One actual expenditure counted once. Separate reservations/unknown. Scoped attribution not duplicate ledger.
- **Versioning, lifecycle and deletion.** Update/reconcile reports after verified adjustment, consent/deletion where applicable. Retain only approved financial evidence.
- **Authorization and isolation.** Authorized purpose and owner scope. LE consumes permitted cost summaries, cannot change charges.
- **Candidate storage and normalization.** Derived/reporting association or query, authoritative charge in AI-07. Do not persist unnecessary private links.

## 4. Explicit associative components and normalization review

The following logical components resolve M:N relationships. Their candidate keys include exact endpoint identities/revisions and type/role, with owner consistency and applicable lifecycle guards. They are subgroups of existing inventory IDs rather than new inventory IDs or fixed table commitments. A connector can use an owner-managed association, checked reference structure or qualified projected membership. A many-to-many edge never grants access to the endpoint simply because a link exists.

| Existing group | Candidate association / component keys and functional dependency | Integrity / storage decision |
| --- | --- | --- |
| ID-02 | verified issuer + subject identifies one binding to internal learner. | Preserve mapping uniqueness separate from profile, no email-derived key, recover conflicting links through approved Identity procedure. |
| DI-05/06 | extraction span + original locator + sequence/range role. | Link exact extraction to original source. Locator is original document coordinate, not converted offset alone. Multiple spans/locators allowed, no cross-version leakage. |
| DI-07/08/09 | interpretation/candidate/finding revision + target span/locator/interpretation + role. | Normalize repeated evidence membership where required, preserve order/table header-cell associations, uncertainty/affected scope, avoid duplicating source meaning. |
| CLO-03/04 | canonical content revision + concept. Objective revision + concept. Directed concept relation + endpoint pair + relationship role/version. | Preserve stable scoped canonical concepts, explicit documented/inferred prerequisite basis, validate no unjustified prerequisite cycle. |
| CLO-05 | dependent content revision/component or exact objective revision + exact source/extraction/span association + dependency role. | Required source dependencies explicit. Labels for generated material and source-supported content. Scope/deletion reachability remains complete even if components share content store. |
| CLO-06/07 | blueprint revision + objective/concept guidance context. Comparison finding + typed reviewed version(s) and their roles. | Assessment-compatible references via matching suitability, no duplicate executable keys/rubrics. Separate schema readability from semantic/access/scoring equivalence. |
| T-01/02, T-06 | lesson/revision + objective mapping. Typed claim/reply/lesson revision and exact span/objective/evidence role. | Reuse authoritative canonical/version data, preserve exact authorized sources and generated label without copying a mutable current concept. |
| A-01/02/03 | suitability result + exact reviewed executable item/key/rubric version. Item version + compatible blueprint/objective/source mapping. Item-version + ordered choice identity. | Separate candidate review and final issued validity. One owner for keys/rubrics and exact MCQ choice identity. Scoring context versioned independently. |
| A-04/06/07 | issued occurrence within attempt + exact item version. Response version per occurrence. Finish-fact + accepted response revision membership. | Preserve issued snapshot, first independent exposure and response, immutable finish fact. Can co-locate occurrence and response state with separate history/facts. |
| A-10 | correction/invalidation identity + typed affected item/evaluation/attempt/rubric version + prior/replacement role. | Explicit old/withdrawn and optional new evaluation context, no silent rewriting of authoritative history. |
| LE-01/03/04 | observation derivation/evaluation version + concept/objective. Projection or recommendation revision + contributing observation identity. | Projection supports valid evidence only, many observations per concept, eligibility checked every use, recompute from survivors. |
| LE-05 | revision choice + typed later Teaching activity or Assessment reference with permitted role. | Actual choice remains learner fact, late outcomes do not retroactively authorize recommendation. Optional later links avoid mandatory cyclic creation. |
| LE-06 | approved learner/objective/protocol pair group + matched pre-item/evaluation revision + matched post-item/evaluation revision, or explicit missing/excluded side. | Each eligible item match binds first independent comparable response versions, exact valid scoring, no duplicate contribution, no retained summary. |
| LE-07 | source fact + target projection scope/revision + intended recalculation effect. | Consumer deduplication and dirty/withdrawal fence ensure stale event cannot restore withdrawn evidence. |
| LE-08/09, AI-08 | approved reporting purpose/cohort/window + pair or progress/cycle/event membership, and permitted economic-effect attribution. | Approved reports can query rather than persist membership, consent/deletion recompute and minimize identifiable links. |
| AC-01/02/03/04/05/06 | typed owner content revision + representation version. Review target + finding identity. Narration revision + caption sequence or transcript revision. | Exact owner target, modality version, ordered components, independent verified text and current exposure. Only owner decides educational validity. |
| INF-02/07/08/09/10 | exact object version + coordination effect. Owner/intended result key. Owner fact + handoff. Consumer + source fact + effect/revision. Applicable scope/class/resource accounting. | Transactional idempotency and publication/dedup gates. Candidates may share existing owner/job/claim/library records if invariant kept. |
| INF-11/12/13/14 | protected decision identity/sequence + owner removal scope + exact target/version. Contracted processor evidence. Backup/recovery run and independent coverage. | External/historical scope references survive purge only as approved, not mandatory live FKs to removed educational records. |
| AI-04/07 | reservation identity per billing attempt + cap allocation keyed reservation/cap. Verified charge/adjustment identity and affected reservation/cap effects. | Reservation header and allocation components represent required M:N between attempts and applicable caps. Atomic all-cap admission/release/settle, no double charge/overcount across caps. |

### 4.1 Normalization and permissible physical sharing

Target clear functional dependencies and remove duplicate **authoritative** facts. The database design should evaluate relational normalization for identity/binding, material and independent source/extraction versions, exact dependency links, item/key/rubric versions, attempt occurrences/response/evaluation snapshots and shared budget accounting. A derived normalized score can be computed from authoritative valid awarded and maximum points, or materialized with integrity checks, without replacing the underlying Assessment fact. Progress, concept evidence, recommendations and eligible pair reports are projections derived from authorized records and withdrawal decisions. Do not materialize stale or ineligible rows as authoritative truth. Identity consent, owner deletion scope and shared recovery protection remain independent from job processing metadata/progress.

| Sharing candidate (P) | Required preserved boundary |
| --- | --- |
| ID-01/05, ID-06 profile/preference components | Separate effective revision, adult eligibility and optional profile/preferences. No profile data treated as evidence. Consent ID-07 independently purpose/version scoped. |
| DI-03 with INF-03, DI-05/06/07/08 with extraction children | Owner durable acceptance and permission, exact source/extraction versions and addressable provenance, order and quality relationships. Private object references and physical bytes remain distinct. |
| CLO-02/03/04 with structured canonical revision components | Stable concept/objective identities, exact schema/content and essential dependency mappings. CLO-05 links independently queryable for invalidation. Blueprint guidance and Assessment executable facts separate. |
| T-01/04 and T-02 sequenced content, T-03 position/end, T-05 grouped conversation/turns | Distinct version/choice/end-result and unique question identity, current resumable position, independently consumable end fact, scoped citation associations. |
| A-04/A-06 occurrence and response, A-05/A-07 attempt/finish, A-08/A-09 evaluation/feedback | Issue/exposure before response, explicit confirmed finish independent of scoring, exact version and item/rubric, audience-specific restricted content. Distinct authorized facts despite shared storage. A-11 isolated inactive data only. |
| LE-01/03/04/06/07 with rebuildable projection/association materialization | Underlying Assessment facts separate, current scope/eligibility, complete support links, dirty/withdrawn suppression and no duplicate contribution. LE-02 completion independently derived from end/finish. |
| AC-01/03, AC-04/05 representation metadata and ordered parts | Owner retains meaning/publication authority, independent modality versions, exact audio/text relationship and complete independent transcript. No keys in exposed derivatives. INF-01 private bytes separate. |
| INF-01/02, INF-03/04/05/06/07/08/09 with technical library and owner transaction metadata | Exact object version and cleanup/attachment fence, distinct operation/job/claim/effect/fact identities, current generation and durable owner intent/handoff. Separate business authority from queue status. |
| INF-11, INF-12–INF-14 and INF-15 | Independent revocation history cannot share application backup rollback boundary. Purge and recovery status distinct from original decision, minimal evidence only. Logs not a substitute for owner/ledger records. |
| AI-03/05, AI-04 allocation components, AI-07 ledger and AI-08 report | Identity and one-time dispatch unique, all-cap reservation atomic, unknown exposure tracked, verified charge/adjustment idempotent, report expenditure once. Sharing state cannot erase ledger evidence or conflate multiple potential billing attempts. |

No physical table count is proposed. A table-like entity candidate could split into root/version or child associations, several logical groups could share one compatible record, technical records may be managed by the selected supported PostgreSQL job mechanism, and derived references/reports may be computed. Evaluate query plans, FK/role enforcement, write contention, precise lifecycle/deletion traversal, minimization and restore compatibility before selecting physical structures.

## 5. Cross-domain ownership, consistency and safety checks

### 5.1 Ownership and dependency propagation

Use verified internal learner identity on all private aggregates and exact owner paths on descendants. ID-01 owns identity, ID-02 maps trusted issuer/subject, app session ID-04 remains revocable. System/cohort/admission and recovery roles may have typed purpose scope without learner owner, with separate reviewed privileges. Owner fields or duplicate scope used for PostgreSQL row policy must be checked against the authoritative path. Enforce scope on joins, association traversal, lists/counts, retrieval, object references, response/feedback, status and exports. A candidate key or locator is not a capability token. Use current server-authorized scope, non-owner runtime roles without row-policy bypass, transaction-scoped context and pool reset. Maintenance/recovery-only access separately restricted. No direct cross-domain writes. Source/owner validity is checked at every applicable use even when a FK is valid.

Owner dependencies flow from authorized Document Intelligence source/extraction, through CLO content/blueprint and objective readiness, into Teaching lessons and Assessment item/attempt/evaluation, then derived Learning Evidence. The application orchestrates typed handoffs. Assessment suitability and accessibility findings may be generated before CLO publication. Their consuming readiness decisions are later explicit results, not mandatory mutually dependent row creation. Revision choice can precede optional later activity/outcomes, never depend on them to be committed. Versioned references and conditional typed links break execution and insertion cycles. Owner relation directions express data dependencies, not module imports. Current pointers are derived/optional or guarded only after the target exists. Every mandatory live parent (F, exactly one parent) can be checked without a cyclic required-parent dependency. Self-referential concept associations are validated for legitimate relationship meaning and prerequisite direction.

### 5.2 Provenance, exposure and evidence

A material rename is not source replacement. Original private source reference and source revision remain independent from extraction and exact spans/locators, then CLO schema/content/meaning, objective, blueprint, lesson, executable item/key/rubric, evaluation and accessible representation revisions. All essential source links must resolve to authorized validated exact context, and generated additions are labeled. Any withdrawal, uncertainty, incompatible revision or deletion suppresses affected downstream usage. Multi-source mixed artifacts that cannot be safely separated must be revoked/purged. Preserve original authorized historical revision data while permitted. Never silently reinterpret past attempts using current source or rubric.

A-02, A-03 and A-04 control permitted item exposure, protected keys/rubrics and previously unseen fresh reassessment. A-06 responses and A-07 finish are independent from A-08 scores. A-08/09/10 preserve authoritative assessment facts and explicit correction/invalidation. Learning Evidence LE-01/03/04/06 uses eligible mapped facts only. Unknown/skipped/inaccessible/uncertain/invalid/withdrawn observations cannot imply deficit/mastery/learning gain. LE-02 completion follows FR-041 (Teaching lesson end + following-lesson Assessment submitted or explicitly finished), independent from evaluation eligibility. Diagnosis alone does not complete a topic. Evidence withdrawal alone does not reverse valid completion. Material deletion removes active progress. Valid matched pre/post measurement uses same learner, objective, qualified comparable item/rubric/access role, exact first independent responses before exposure. Preserve exclusion reasons and never treat missing as zero. Aggregate learner-level gains with equal learner weighting under approved Q-05/Q-06 measurement protocol. LE-09/AI-08 reporting separates topic progress, learning cycle (assessment reached, feedback reviewed, recommendation viewed/acted on among usable-topic starts) and valid pair. Minimal approved engagement facts are needed for membership, not mere existence of feedback or recommendation. Actual charges come from AI-07 once, and unknown exposure remains disclosed. No retained summary contributes.

### 5.3 Durable operations and atomic AI accounting

INF-03 operation identity immutable for semantic input, INF-04 technical job distinct, INF-05 monotonic generation and expiry, INF-07 unique preassigned logical result key and INF-08/09 owner fact/consumer effect. Owner intent and queue/outbox commit atomically, acknowledgment follows confirmed commit. Duplicate/restart recovers same logical result, new claim advances generation. Old generation cannot renew/attach/publish/finalize/schedule. Long parsing/provider/IO happens outside locks, candidate bytes remain private. Current scope, version, lease, cancellation/revocation and validation checked in owner publish transaction with dependent durable intent. Distinct user actions use distinct operation identities. Cancellation, revision or deletion overrides replay. Controlled failed replay only on authorized unchanged scope, qualified limits and recorded reason. Protect queue fairness/admission, purge and assessment capacity, no retry of unknown external acceptance simply because claim expired.

One shared spending authority for web and worker execution. AI-01 qualified maximum cost inputs (versioned task/prices, usage limits, conservative INR conversion and uncertainty), AI-02 applicable caps and AI-04 reservation/allocation with all-or-nothing transaction. For every approved applicable cap, settled actual + outstanding/uncertain reservations + candidate maximum must fit available cap. Evaluate ordered locking or conditional updates, preserve same internal AI-03 reservation identity for same attempt/terms. Repeated reservation cannot consume capacity twice. AI-05 unique one-time dispatch authority requires confirmed active covering reservation, current scope/lease/revision and internal attempt/correlation reference persisted before transfer. Provider-assigned IDs recorded when available under AI-06, not assumed pre-dispatch. Client idempotency support and reliable status/charge reconciliation require provider qualification.

Serialize dispatch authorization commit against Identity's effective revocation for the same scope. Revocation commits first: reject authorization and block new educational request. Dispatch authorization commits first: lifecycle treats as in flight, recheck authority just before physical initiation, suppress demonstrably uninitiated send on detecting revocation, stop further transfer where possible, reject late educational result. Old claim never authorizes new transfer after revocation or repeated send. Distinguish demonstrably uninitiated, initiated or ambiguous. PostgreSQL cannot make external network handoff atomic with decision. Hold unknown exposure until reliable reconciliation. Do not infer zero from missing usage. No revoked educational replay. Approved separate potential billing attempt has distinct reservation while earlier unresolved exposure counted. AI-07 settlement, release and verified later adjustment uniquely identified and atomic across every applicable cap, actual overage recorded and affected dispatch suspended. Shared-cap allocations not duplicate expenditure in AI-08 reporting. External provider double billing remains external risk to reconcile.

### 5.4 Deletion and restoration

Identity owns authorization/scope/history choice (ID-10). Shared recovery protects INF-11 independently outside application backup rollback and coordinates INF-12/13/14 evidence. Each domain owner retires/purges own records. Application orchestration enforces revocation before deletion confirmation. Default material deletion removes all associated history. A-11 permitted only explicit prior choice. Exact summary fields: date, type, valid aggregate when scorable, counts scorable/skipped/uncertain/invalidated and necessary opaque retired attempt/version IDs. No source/file/topic/concept names, snippets, answers, rubrics, locators or live links, no inferred definitive score for unscorable. Never used in active personalization, progress/mastery, recommendations or measurement. Account/summary deletion purges applicable summaries. Server exports and derived objects revoked. Local downloaded files remain learner-controlled.

Coordinate candidate, count, stage, object version, cached/search/retrieval and processor purge over precise scope. On ambiguous upload/promote/publication, resolve current committed owner reference and exact object. Private candidate never authorizes read. Exact cleanup fencing excludes live attachments and stale worker cannot restore references. Independent evidence records minimal scope/sequence/time/choice and purge status under Q-06. Proposed maximum 30 calendar days active copies and 90 calendar days remaining backups from confirmation pending approval. Actual charge reconciliation and approved minimal evidence remain purpose restricted without deleted educational payload. Optional identifiable/pseudonymous research data removed/recalculated, genuine already non-identifiable aggregates only under approved policy.

Isolated restore blocks ordinary sessions/serving/jobs/outbound, verifies latest independent revocation sequence through every restorable copy, reapplies owner purge and invalidates old credentials/claims, reconciles object/dispatch/charge/fact state and rebuilds only eligible survivors. No restored summary, content or evidence resurrection. Incomplete decision history, unknown external status without safe authority or failed version/access checks blocks affected access/dispatch and reopening. Verify latest decisions and authorized recovery evidence before reopening. No achieved RTO/RPO or deletion guarantee asserted.

## 6. Open modeling decisions and review handoff

| Existing question | Modeling impact and unresolved review |
| --- | --- |
| Q-01 | Approved STEM corpus and source/assessment objective fixture shapes. Product/STEM reviewers validate canonical concept and objective semantics. |
| Q-02 | True PPT/PPTX fixtures, size/expansion/admission and queue resource limits, workload/lease/retry behavior. Measure dependency and processing cardinalities and capacity. |
| Q-03 | English/Hindi/Hinglish scripts, terminology and voices. Equivalent modality and assessment meaning, representation/version shape. |
| Q-04 | OIDC, adult eligibility, approved linking/recovery, local session/CSRF and shared-device controls. Secure credential/expiry realization. |
| Q-05 | Pilot protocols/valid pair count, rubric/quality and cost targets, qualified prices/caps/FX/status/replay. Choose atomic transaction mechanism after contention tests. |
| Q-06 | Active/inactivity, privacy/export/audit/research/processor terms. Proposed 30/90-day active-copy/backup limits, minimal history, independent revocation protection and RTO/RPO require approval. |
| Q-07 | Supported device/access/network, actual users and timings. Validate representation, status and constrained queries. |
| Q-08 | Approved discrepancy/review permissions, correction and withdrawal scope. |
| Q-09 | Supported table/visual/notation and source quality escalation. Owner validation evidence. |
| Q-10 | Future priorities require separate product/review commitment, no additional MVP model groups. |
| Physical realization review (P) | Evaluate PostgreSQL key types, reference/association/constraint shape, row policies, pool ownership, role isolation, exact object cleanup, current pointers, reservation/lease lock order, queue library, index/retrieval and projection strategy. No DDL, schema, vendor or numeric policy selected. |

Before physical design, review every candidate identifier/association against the full source requirements and current data-flow/async/security contracts. Validate graph reachability for material/account deletion including mixed dependencies, owner scope, live FK integrity versus approved protected historical metadata, current-version transitions, relational normalization, access and exposure, independent restoration, idempotent jobs and atomic accounting. Exercise two learners, source/version correction, invalid and skipped assessment, eligible pair, duplicate delivery, stale claimant, shared cap race, deletion during object promotion/dispatch and backup pre-dating deletion. Record observed outcomes using the agreed future fixtures. These are logical contracts and review criteria, not evidence of PostgreSQL implementation or proven feasibility.

## 7. Completeness record

| Coverage | Count |
| --- | ---: |
| Identity & Learner Management | 10 |
| Document Intelligence | 10 |
| Canonical Learning Object Engine | 7 |
| AI Teaching Engine | 7 |
| Assessment Engine | 11 |
| Learning Evidence Engine | 9 |
| Accessibility Layer | 6 |
| Shared infrastructure and application coordination | 15 |
| Shared INR spending authority | 8 |
| Total inventory groups | 83 |
| Unique relationship roles in ER catalog | 234 |

This document covers all required MVP logical information groups from the prior requirements. Stable FR-001–FR-045, NFR-001–NFR-016, all 14 learner journeys and ADR-001–ADR-024 remain mapped in [Database Requirements Section 15](DATABASE_REQUIREMENTS.md#15-requirements-and-architecture-traceability). This modeling deliverable preserves those obligations and all 24 existing ADR statuses. It does not introduce a new requirement or approve a pending decision. Work stops at conceptual and logical modeling for independent review.
