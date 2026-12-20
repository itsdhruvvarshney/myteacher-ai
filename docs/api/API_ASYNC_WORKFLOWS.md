# MyTeacher AI — API Async Workflows

**Phase 3.4.4 — Proposed implementation-grade workflow specification for independent review**

**Source baseline:** local `main` commit `07596f3c59bd418d2cc81e1a5b839a7ecca38865`, containing the approved API contract design. The specification consumes the files in this commit. It does not require a remote operation or change the existing ADR register.

## 1. Purpose, scope and authoritative references

Specify the execution semantics that connect existing API contracts to owner-controlled business results, PostgreSQL durable processing, private object handling, external AI operations, accounting, and security/privacy lifecycle. It establishes the required observable behavior of acceptance, status, retries and cancellation and the proposed internal transaction/state protocol needed to implement and test that behavior. It covers both bounded web execution and durable worker continuation. It does not add public routes, physical tables, numeric operational policies, vendors, dependencies or application implementation.

| Authority | Governing documents |
| --- | --- |
| Product | [PRD](../product/PRD.md), [Scope](../product/SCOPE.md), [User Journeys](../product/USER_JOURNEYS.md). All 45 MVP FRs, 16 NFRs and 14 journeys remain required. |
| API | [API Requirements](API_REQUIREMENTS.md), [API Conventions](API_CONVENTIONS.md), [API Contracts](API_CONTRACTS.md). Preserve 34 AR resources, 67 E HTTP routes, 16 I internal contracts, existing schemas and media/status semantics. |
| Architecture | [Architecture Principles](../architecture/ARCHITECTURE_PRINCIPLES.md), [Technology Stack Evaluation](../architecture/TECH_STACK_EVALUATION.md), [Architecture Decisions](../architecture/ARCHITECTURE_DECISIONS.md), [System Architecture](../architecture/SYSTEM_ARCHITECTURE.md), [Component Design](../architecture/COMPONENT_DESIGN.md), [Async Processing](../architecture/ASYNC_PROCESSING.md), [Data Flow](../architecture/DATA_FLOW.md), [Security and Trust Boundaries](../architecture/SECURITY_TRUST_BOUNDARIES.md). |
| Database | [Database Requirements](../database/DATABASE_REQUIREMENTS.md), [ER Diagram](../database/ER_DIAGRAM.md), [Logical Data Model](../database/LOGICAL_DATA_MODEL.md), [Physical Schema Design](../database/PHYSICAL_SCHEMA_DESIGN.md), [Index and Query Design](../database/INDEX_AND_QUERY_DESIGN.md), [Transaction and Integrity Design](../database/TRANSACTION_AND_INTEGRITY_DESIGN.md). |

MVP boundaries are preserved: private individual adults, PDF, genuine legacy PPT and PPTX, UTF-8 TXT, validated source/CLO, independent optional diagnostic, source-grounded teaching, formative assessment and learner-driven revision, English/Hindi/Hinglish accessibility and static offline UTF-8 text. FR-046–FR-049 remain Post-MVP and FR-050–FR-056 Advanced. No longitudinal Genome, forced adaptation, clinical diagnosis, institutional teacher analytics, interactive offline scoring/synchronization or multi-agent educator is introduced. Proposed/deferred architecture decisions have not become accepted through this document.

## 2. Async processing principles and terminology

The source-mandated behavior below is a **required invariant** for any implementation. Protocol sequencing, state aggregation and implementation hints are proposed refinements within the existing architecture for independent review. An approved specification is not evidence of measured concurrency, reliability, recovery time, provider behavior or compliance.

- Acknowledge durable acceptance only when authorized owner intent, operation identity and required durable continuation are committed. Durable state survives ordinary process/worker restart when persistence is intact. Regional/disaster recovery requires tested objectives and protected restoration history.
- Execute admitted stages at least once with short claim and publication transactions, but allow only one logical effect per intended outcome/revision. Repeated client submission or job delivery recovers the existing operation/effect; all authorization is current.
- Separate logical operation, job, claim, owner result, outbox fact, consumer effect, billing attempt, financial reservation and physical purge. Terminal technical work is not proof of a published business result, settled charge or erasure.
- Use the proposed PostgreSQL-backed durable queue and shared transactional persistence; separate web and worker execution within the modular monolith. No Redis, Kafka, Celery broker, new database, external event bus, Kubernetes or independent microservice is a prerequisite. Evaluate maintained libraries and claim mechanism under ADR-006/018 only with evidence.
- Authority is conditional on scope, purpose, current revision/claim and effective revocation; external requests have an independent irreversible/uncertain boundary. Acknowledgement or lease expiry cannot establish absence of an external side effect.
- Owners decide verified educational results, not infrastructure. Accessibility Layer preserves educational meaning, language, source linkage and assessment exposure. Assessment owns authoritative attempt, response, submission/finish, evaluation and feedback facts; Learning Evidence owns eligible derived state and measurement.

| Identity or term | Meaning and persistence boundary |
| --- | --- |
| Transport request | One API request with fresh server request ID; no durable mutation proof. |
| Logical operation | Stable scoped semantic command across acknowledgement loss and continuation (INF-03). Public operation ID distinct from client idempotency key. |
| Job/stage | Durable operation/fact-origin work, intended revision and approved class/dependencies (INF-04). |
| Claim | Current job generation, claimant, acquired/expires/renewal and release disposition (INF-05). Authority is scoped and time-bounded. |
| Job event | Approved retry/replay/review disposition and next due time (INF-06). A timeout is not a known failure. |
| Publication guard and owner fact | Fixed logical effect guard and exact verified revision, co-committed owner result and downstream intent (INF-07/08); duplicate delivery uses consumer effect (INF-09). |
| Billing attempt | Immutable internal potentially billable request terms and application-generated reference (AI-03); active covering reservation AI-04, one-time authorization AI-05, observed provider evidence AI-06 and settled effects AI-07 separately. |
| Independent revocation history | Protected current deletion decision/sequence outside application rollback (INF-11); live receipt is a reference/shadow, not proof by itself. Each purge obligation tracks exact owner/object and removal evidence (INF-12/13/14). |

### 2.1 Execution and ownership boundaries

| Component | Authorized responsibility | Excluded authority |
| --- | --- | --- |
| API web adapter | Parse/validate input, authenticate current actor, enforce CSRF and transport contracts; invoke application, return confirmed business result, accepted operation or safe problem/status. | Direct score, owner-data, queue, claim, budget or deletion writes; accepting work without durable confirmation. |
| Application orchestration / operation coordinator | Bind logical operation, validate owner inputs and complete scope, invoke owner commands, coordinate admission, durable intent, owner publication and downstream facts. Recover same effect and build permitted operation projection. | Deciding learning truth, canonical content quality, consent or financial settlement outside owner command. |
| Runtime job dispatcher / shared persistence | Discover eligible durable stages/outbox, transactionally enqueue/dequeue, claim, maintain queue class/admission/lease/dedup records and reconcile technical effects. | Granting learner access, changing scores or selecting deletion/history choice, direct domain writes. |
| Scoped worker | Execute current authorized stage, recheck claim and scope before protected input/transfer, stage candidate privately, request owner publication through application. | Own independent provider budget or reuse obsolete lease; bypass owner verification, create unchecked dependent job. |
| Domain services | Identity owns local identity, authorization/consent/deletion choice; Document Intelligence owns material/extraction/quality; CLO owns canonical topics/objectives/compatibility; Teaching owns lessons/turns/position; Assessment owns item suitability/exposure and authoritative attempt/finish/evaluation; Evidence owns derived observations/progress/recommendations. | Other domain's authoritative facts. Teaching cannot score; Evidence cannot rewrite Assessment. Identity owns no learning outcome. |
| Accessibility Layer | Checks semantic content, accessible transformations, equivalent item/feedback, narration/caption/transcript and export. Relevant owner retains verified instructional meaning. | Unverified source reconstruction, hidden answer exposure or independent instructional truth. |
| Spend authority and task adapters | Qualify immutable task bounds, atomic cap reservation, dispatch authorization, provider evidence and idempotent accounting. Adapter only sends admitted minimal authorized task and returns candidate/evidence. | Learner authorization or educational publication. External provider has no app/resource/administrative authority. |
| Recovery infrastructure/authorized reconciler | Protect independently recoverable revocation history, coordinate owner purge, exact storage/provider removal, status and verified restore; reconcile scoped owner/charge/technical effects. | Determining deletion scope/history choice; ordinary serving, learner impersonation, new educational dispatch or direct cross-owner writes. |

Use [API Contracts Section 6](API_CONTRACTS.md#6-internal-and-restricted-owner-contracts) for I01–I16 boundaries. Roles above are logical within existing web/worker roles and separately scoped recovery or task interfaces, not new service deployments.

## 3. Durable operation lifecycle and complete state machine

The API operation view in E65 and the physical proposed state list C180 of P080 represent the same logical operation at two boundaries. The job state C184 of P081 is separate; an operation may have multiple dependent stages. Preserve exact physical enums and approved wire values. The following transition profile specifies allowed logical behavior for implementation qualification, without schema changes.

### 3.1 Operation transition table and projection

| Durable operation state (P080) | Public operation_state when currently authorized | Entry and allowed progression |
| --- | --- | --- |
| No accepted record / acceptance unknown | No Operation with invented ID | Reject unaccepted input or return safe unavailable/unconfirmed problem. Recover same key and actual owner/intent records; absent is retryable only when durably established and current authority valid. |
| accepted | queued | Owner intent and durable eligible/waiting stage or outbox confirmed. Proceed to processing under current work; may remain queued during safe retry, capacity or unavailable prerequisite; cancellation/supersession/revocation takes precedence. |
| processing | processing | Current job/action executing, preparing candidate, or confirmed owner prerequisites under work. Continue, return to accepted for known safe waiting, needs_attention for uncertainty/review, succeeded on verified owner commit, failed on terminal safe classification, cancelled/superseded/revoked if applicable fence wins. |
| needs_attention | needs_attention | Unknown external outcome, candidate/commit reconciliation, unavailable prerequisite or explicit review. Suppress unreliable output and expose permitted limitation/check-operation. Resolve committed owner result to succeeded (current authorized publication), confirmed safe continuation to accepted/processing, terminal failed, or cancel/supersede/revoke. No automatic repeat of ambiguous external call. |
| succeeded | succeeded | Declared logical result/effect committed with guard and downstream intent. Duplicate recovers same effect; ordinary retry cannot reopen. Later source/owner withdrawal/supersession or deletion can mark ineligible/deny view, without erasing historical confirmed fact where retention permits. |
| failed | failed | Permanent failure or bounded retry exhausted; no automatic claims. Explicit E66 controlled replay only after reason, current scope/version and proof safe same operation; preserve result key, new claim generation; if result exists recover it. Cancel/supersede/revoke may fence further recovery. |
| cancelled | cancelled | Effective cancellation committed before business publication for this operation. Terminal ordinary work; no retry. Independent technical cleanup and possible cost reconciliation continue. If earlier result won, report committed result rather than falsely cancelled. |
| superseded | superseded | Owner explicitly withdraws/revises the input/effect. No ordinary retry; new compatible authorized work requires distinct identity/revision. Prior confirmed records remain historical only where permitted. |
| revoked | concealed ordinary 404; revoked only in separately permissible status | Terminal ordinary work. Deny using current effective fence, even if a delayed technical job/operation row still says processing/succeeded. Only narrowly authorized removal/reconciliation/status purpose; never reopen ordinary access. |

Status projection must read current authorized owner facts and dependencies in a consistent bounded scope. Derive queued for accepted known wait, processing for actual appropriate execution, and needs_attention for unresolved owner/provider outcome; no fake progress. A pending cancellation transition may be shown as accepted processing/limitation before effective fence is confirmed, without inventing an operation enum; the independent cancellation intent/disposition is decisive. Temporary inability to read current authority is a 401/503 or concealed 404 as appropriate, not a fabricated failed or revoked row. If multiple stages remain, an individually committed stage may be done while operation pending; no succeeded until its declared owner business effect is verified. Unrelated independent work remains independent.

```mermaid
stateDiagram-v2
    state "accepted / queued" as Accepted
    state "processing" as Processing
    state "needs_attention" as Attention
    state "succeeded" as Succeeded
    state "failed" as Failed
    state "cancelled" as Cancelled
    state "superseded" as Superseded
    state "revoked" as Revoked
    [*] --> Accepted: confirmed durable acceptance
    Accepted --> Processing: current authorized stage
    Processing --> Accepted: confirmed safe wait
    Accepted --> Attention: blocked prerequisite or unresolved evidence
    Processing --> Attention: reconcile or review
    Attention --> Accepted: verified safe continuation
    Attention --> Succeeded: recover confirmed owner result
    Processing --> Succeeded: verified owner commit
    Accepted --> Failed: permanent or policy exhausted
    Processing --> Failed: confirmed terminal result
    Attention --> Failed: resolved safe terminal failure
    Failed --> Accepted: explicitly approved safe replay
    Accepted --> Cancelled: cancellation fence wins
    Processing --> Cancelled: cancellation fence wins
    Attention --> Cancelled: cancellation fence wins
    Failed --> Cancelled: fence future replay
    Accepted --> Superseded: owner withdrawal
    Processing --> Superseded: owner withdrawal
    Attention --> Superseded: owner withdrawal
    Failed --> Superseded: owner withdrawal
    Succeeded --> Superseded: explicit owner revision
    Accepted --> Revoked: effective access denial
    Processing --> Revoked: effective access denial
    Attention --> Revoked: effective access denial
    Failed --> Revoked: effective access denial
    Succeeded --> Revoked: deny access, retire under policy
    Cancelled --> Revoked: deletion takes precedence
    Superseded --> Revoked: deletion takes precedence
```

Diagram portrays effective lifecycle, not forced mutation of all old operation rows in one deletion transaction. Terminal ordinary states have no automatic retry transitions. Succeeded -> superseded/revoked denotes later owner invalidation/access withdrawal, never rewriting a committed earlier fact. A lost/unconfirmed response has no operation transition without durable evidence. There is no transition from revoked back to an ordinary state.

### 3.2 Job stage machine

P081 physical states queued, leased, running, retry_waiting, reconciliation, needs_attention, succeeded, failed, cancelled, superseded, revoked correspond to the architecture's conceptual job states. Selection/claim advances P081 generation and opens P082; leased -> running marker uses same claim. Reconciliation state corresponds to reconciliation required, not confirmed failure. Claim expiry is an authority loss (fencing event), not a terminal result.

| Current job state(s) | Transition guard | Next state or disposition |
| --- | --- | --- |
| queued, retry_waiting | Due, current dependency/admission and scope, eligible claim transaction confirmed | leased with new generation. Waiting remains if no eligibility/capacity. |
| leased | Current unexpired claim, validated prerequisites and live scope | running. Current generation may renew in leased/running; no expired revival. |
| leased or running | Claim loss/expiry/release or ambiguous renewal/work | Fence old claim; current recovery examines result/dispatch/objects. Only verified safe unapplied work returns eligible queue; possible external or commit work enters reconciliation. |
| running | Current claim and final quality/access/owner gate plus logical unique effect confirmed | succeeded; owner result/outbox committed atomically. |
| running | Confirmed transient unapplied/safely repeatable local work under bounded policy | retry_waiting with next due/event and closed claim; no repeating unknown provider effects. |
| running, queued, retry_waiting | Permanent invalid input or exhausted policy, classification confirmed | failed or needs_attention if authorized review required; terminal automatic scheduling. |
| reconciliation | Scoped new current reconciliation claim, authoritative outcome verified | recover succeeded guard, safe continuation queued/retry_waiting, needs_attention unresolved/review, or confirmed failed. Do not use lease expiry as nonbillable proof. |
| needs_attention or failed | Explicit authorized safe replay/current compatible inputs and capacity, recorded reason and proven effect state | queued or retry_waiting under same logical result key, fresh claim when due; otherwise blocked. |
| eligible ordinary states | Effective cancellation, supersession or revocation before publication | cancelled, superseded or revoked; gate prevents late effects even before technical staging mark catches up. |
| succeeded | Later correction or deletion | Historical effect remains committed where authorized retention permits; explicit owner withdrawal/new fact and purge. No repeat of succeeded stage. |

```mermaid
stateDiagram-v2
    state "retry_waiting" as RetryWait
    state "reconciliation" as Reconcile
    state "needs_attention" as Attention
    [*] --> Queued
    Queued --> Leased: atomic due claim
    RetryWait --> Leased: due and eligible
    Leased --> Running: same current generation
    Running --> Running: conditional renewal
    Leased --> Reconcile: authority lost / uncertain
    Running --> Reconcile: expiry or ambiguous effect
    Running --> RetryWait: confirmed safe transient
    Running --> Succeeded: owner effect committed
    Running --> Failed: confirmed terminal
    Running --> Attention: review needed
    Reconcile --> Queued: verified unapplied and authorized
    Reconcile --> Succeeded: recover committed effect
    Reconcile --> Attention: uncertainty needs review
    Reconcile --> Failed: verified terminal
    Attention --> Queued: approved safe continuation
    Failed --> Queued: explicit safe replay
    Queued --> Cancelled: cancellation fence
    RetryWait --> Cancelled: cancellation fence
    Leased --> Cancelled: cancellation fence
    Running --> Cancelled: cancellation fence
    Reconcile --> Cancelled: ordinary work cancelled
    Attention --> Cancelled: cancellation fence
    Failed --> Cancelled: fence replay
    Queued --> Superseded: revision changed
    RetryWait --> Superseded: revision changed
    Leased --> Superseded: revision changed
    Running --> Superseded: revision changed
    Reconcile --> Superseded: obsolete ordinary work
    Attention --> Superseded: obsolete ordinary work
    Failed --> Superseded: obsolete replay
    Queued --> Revoked: access denied
    RetryWait --> Revoked: access denied
    Leased --> Revoked: access denied
    Running --> Revoked: access denied
    Reconcile --> Revoked: ordinary scope revoked
    Attention --> Revoked: access denied
    Failed --> Revoked: access denied
    Cancelled --> Revoked: deletion takes precedence
    Superseded --> Revoked: deletion takes precedence
```

Reconciliation and removal work are separately scoped jobs, so cancellation/revocation of ordinary processing never cancels required technical accounting or purge. The diagram shows the conservative uncertain claim-loss branch; if recovery can prove safe non-execution, queue/reclaim with new generation per table. A terminal succeeded stage remains terminal; later owner withdrawal/recovery creates its own fact/work. No diagram transition extends a live claim after expiry.

### 3.3 Independent business states

| Business record | Required semantics |
| --- | --- |
| FR-011 material | queued, processing, ready, needs_attention, failed. Exact source/extraction and independently usable topics; ready only after owner quality/readiness. Do not use operation succeeded or job terminal state as readiness. |
| Lesson/turn | Current verified compatible owner result; preserve confirmed position and optional text while new preparation pending. Pending or invalid candidate cannot replace valid authorized text. |
| Assessment | Issued item/exposure → response revision(s) → unique committed submission/explicit finish → evaluation pending/verified/uncertain/withdrawn/corrected feedback. Confirmed finish independent of scoring; wrong educational answer is a valid input, skip/unsure not definitive incorrect. |
| Evidence and topic progress | FR-041 requires current compatible lesson end and its following-assessment submitted/explicitly finished fact; score/eligibility independent. Diagnostic starting recommendation unknown or observed basis, not confirmed gap/mastery or measurement. Eligible observations/current derived states, recommendation and matched-pair recalculation independent; dirty/withdrawn support suppressed. |
| AI financial | Attempt/reservation/dispatch/provider evidence/ledger and allocation progress separately resolved, not inferred from educational result. |
| Deletion | Pending/independent reconciliation versus effective durable confirmed decision. Product denial first, active-copy/backup/processor purge verified separately. |

## 4. Operation creation and idempotent submission

Follow [Conventions Section 16](API_CONVENTIONS.md#16-idempotency-conventions), E13/E17/E24/E31/E33/E38/E41/E57/E59/E62 and E66/E67. Bounded writes such as E10, E12, E19, E36, E37, E45, E46, E56 may commit their distinct business facts or choices and downstream intent; they do not require asynchronous acceptance for ordinary confirmation. E46 returns 200 FinishResult when authoritative finish committed even if evaluation operation pending. E10 returns the confirmed override plus pending same-lesson preparation ID if necessary, not duplicate lesson.

### 4.1 Atomic acceptance algorithm

1. Verify transport shape, required quoted UUID Idempotency-Key and CSRF/current local session or permitted internal purpose, and exact resource/owner/dependency scope. Pre-auth OIDC E01/E02 is its own one-time login transaction, not an ordinary durable-work key.
2. Canonically bind immutable logical semantics using trusted scope/action, target, validated input/version, actual verified source bytes where applicable, effective qualified immutable terms. Follow API Conventions fingerprint normalization, excluding trace/request IDs/transport values. Client key is no bearer permission. Same scope/action key with changed input is safe 409 idempotency_conflict. No raw fingerprint payload in logs.
3. Recover already accepted U185 P080 identity (scope_key, action_kind, client_key) and confirmed owner effect under current authorization before deciding new action. If same semantic intent, return current permitted result/status (202 pending; confirmed effect 200/appropriate contract status). Do not create another job, charge, assessment finish, material or operation. Retry of accepted key recovers prior effect before evaluating stale original edit precondition. Duplicate in-flight local transaction waits only within approved bound or returns safe unconfirmed/conflict; no accepted claim unless confirmed.
4. For first new valid intent, privately stage required object bytes and verify completion/exact identity/permission/actual format/limits applicable at acceptance. TX-05/TX-11 keep staged bytes inaccessible. Expensive parser work remains restricted after acceptance. If external staging succeeds but commit fails, reconcile orphan/candidate, do not report accepted content.
5. In short owner-coordinated PostgreSQL transaction, recheck Identity gates and current owner/version/consent/scope, stable admission guard and per-class limits, assert immutable operation and dependency binding, create P080/P109 and owner intent, P081 stage or P085 durable outbox, P087/088 admission effects and relevant unique guards. For direct bounded owner commit, record business fact and dependent outbox atomically. Required owner state/intent and durable continuation must commit together (TX-04/05/06/10/12/15/22/25). No acknowledged partial allocation/intent. Exact SQL requires qualification.
6. Only confirmed commit permits 202 Operation + Location/status link, or contract-specific confirmed 200/201. For E17 pending durable deletion coordination, denial remains effective and confirmed deletion cannot be stated until independently protected evidence; safe pending 202 only when accepted. E46 frozen finish 200 does not imply evaluation ready. A job already claimed can make accepted view processing. If response lost, retry same key or query known E65 with current scope.
7. If commit unknown, resolve authoritative P080+owner intent/result and unique effect. Until verified, report 503 outcome_unconfirmed/check_operation (or safe status if existing known authorized operation), never fabricate accepted ID. Durable verified absence permits same authorized safe admission; no blind new key.

```mermaid
sequenceDiagram
    participant C as Learner client
    participant A as API adapter
    participant O as Application coordinator
    participant D as Domain owner
    participant S as Private object storage
    participant B as PostgreSQL
    C->>A: Submit with stable idempotency key
    A->>O: Verified actor and intended action
    O->>B: Resolve same scoped key and owner state
    alt Existing equivalent accepted action
        B-->>O: Current durable operation or result
        O-->>A: Authorized recovery projection
        A-->>C: Existing 202 or confirmed result
    else New authorized action
        opt Intake requires private bytes
            O->>S: Stage and verify exact private bytes
            S-->>O: Verified candidate reference
        end
        O->>D: Validate owner intent and scope
        O->>B: TX commit owner intent, operation, job or outbox, admission
        alt Commit confirmed
            B-->>O: Durable acceptance and reference
            O-->>A: Accepted operation
            A-->>C: 202 and E65 Location
        else Proven rejected or unknown
            B-->>O: Failure or unresolved acknowledgement
            O-->>A: No acceptance claim until resolved
            A-->>C: Safe problem or unconfirmed recovery
        end
    else Conflicting key semantics
        O-->>A: Safe conflict
        A-->>C: 409
    end
```

### 4.2 Identity and replay retention

Distinct learner questions/attempts/replacement content or changed revision use distinct authorized logical action. An explicit E66 retry is itself a new command key for the request, but references the same unchanged authorized business operation/result key; repeated E66 command deduplicates. Only a fresher claim generation or separately approved billing attempt is created where needed. E67 cancellation similarly idempotent against one effective disposition. Use ETag/If-Match M profile and scope authorization before applying fresh mutation, but recover confirmed same-key result first under current visibility.

Retention horizon, semantic canonicalizer/digest custody, server freshness and protected minimized evidence require Q-02/Q-05/Q-06 approval; maintain replay evidence over approved retry/restore horizon and unresolved charge/revocation obligations. After known key expiry without reliable recoverable proof, block repeat or require explicit new authorized intent; design must prove old delayed high-impact retry cannot duplicate effect. Do not retain deleted payload to support replay. Idempotency key/claim generation/financial attempt/economic effect identifiers are independently scoped; a client key never doubles as provider token or payment authority.

## 5. Job dispatch and durable queue behaviour

Use PostgreSQL P081 stage intents and, if needed for the qualified job library/owner handoff, P085 transactional outbox. An in-memory notification may accelerate wake-up but cannot be the durable source of truth. Commit source owner fact + durable intent together, dispatch only committed intent. U187 origin_key/stage_kind/intended_revision prevents duplicate job creation, U196 owner fact route uniqueness prevents duplicate outbox intent. Jobs with operation or fact origin have immutable dependency set and scope. P107 stable admission policy and P087/088 allocations coordinate accepted capacity with current policy. Selection is candidate discovery, not execution authority.

| Queue class (architecture proposed) | Behavioral requirement |
| --- | --- |
| Revocation/purge/required recovery | Protected scheduling capacity independent of educational AI budget, track deadlines, retries/unknown and escalation without granting study access. |
| Interactive assessment and bounded learning continuation | Protect accepted assessment evaluation and learner continuation so uploads cannot starve them. Local deterministic evaluation can remain synchronous when bounded. |
| Batch document/CLO work/reprocessing | Bound queued bytes/jobs, expanded resource limits, parsing slots and CPU/memory/connection use. Rotate learners fairly and age eligible waiting work. |
| Optional representations, exports, recalculation and maintenance | Bound optional media/export separately where needed; give withdrawal/recompute/required privacy work priority over discretionary generation, safe text independent of media. |

At TX-06 and TX-07 evaluate current class/policy and per-owner/global resources, including queued jobs/storage, conversions, DB connections/provider concurrency and unresolved exposure. Enforce all relevant admission allocations in one local transaction where required, not stale counters; no acceptance beyond approved capacity. Backpressure returns permitted problem (429 for temporal limit; 413/415 for supported upload validation where relevant; 503 unavailable). Prior accepted work persists and is neither dropped nor falsely ready if capacity decreases. Preserve required deletion/assessment capacity; do not create ordinary new AI requests to consume it. Retry storms must not starve other owners; use persisted due/backoff and measured fair rotation/aging. Exact class weights, concurrency, time intervals and queue library remain Q-02/Q-05 evidence decisions. Candidate row selection may evaluate SKIP LOCKED for due queue discovery only, never use skipped subsets for authorization, cap completeness, score validity or purge coverage.

No broker/service split. Compare existing PostgreSQL-backed candidates and the mandated managed queue evaluation as evidence, without introducing new infrastructure. See [Async Processing Section 9](../architecture/ASYNC_PROCESSING.md#9-queue-priorities-fairness-and-workload-admission), ADR-006 and deferred ADR-018/020.

## 6. Worker claim protocol, leases, heartbeats and expiry

Use P081 runtime.jobs (INF-04), P082 runtime.job_claims (INF-05) and P083 job_events (INF-06). Proposed claim/renewal qualification follows TX-07 and [Transaction and Integrity Design Section 2](../database/TRANSACTION_AND_INTEGRITY_DESIGN.md#2-transaction-isolation-choices-and-lock-ordering).

| Step | Required transactional behavior |
| --- | --- |
| Discover | Candidate due_at and class eligibility under approved workload policy. No grant until committed claim. |
| Acquire | Short transaction, current account/material/summary fences, stable applicable admission/spend guard when required, operation/job expected state and dependency/revision, then claim; database-authoritative time and generation. If old open claim is expired, conditionally close/release it in same transaction; increment generation monotonically and create current claim (U189 job+generation, U190 one open claim with released_at absent). Never two open authorities. |
| Start | Confirm commit (recover ambiguous claim before execution); receive opaque job/operation, claimant, generation, owner/purpose and exact inputs only. Mark running under same still-current claim. |
| Renew/heartbeat | Independently bounded short conditional transaction: same job/generation/claimant, open claim, unexpired against consistent DB time, authorized current scope and cancellation/revision state; advance expires_at and last_renewed_at only for that claim. Heartbeat not business progress. No extension on ambiguous authority. |
| Release/finalize | Current still-valid claim and owner gate; close/release exact claim and record approved technical disposition with owner effect in appropriate transaction. Cannot release another generation's claim. |
| Expire | At expiry authority immediately lost independently of delayed diagnostic code. Reclaim/stage recovery under new current generation and examine committed owner, candidate, dispatch and economic evidence; do not assume not initiated or safe retry. |

Renewal cadence, lease duration, claim/retry deadlines, database clock semantics and orderly shutdown/drain policy require measured Q-02 evidence. An expired claim must not renew even before a replacement exists. If database unavailable or renewal response unknown, worker cannot establish authority; stop new side effects, interrupt local work where feasible, keep staged candidates private and hand recovery to a newly established/current scoped claim. On orderly worker stop, stop new claims; drain or fence current work under approved policy. A late actual/uncertain charge may still require separately authorized settlement.

## 7. Stale-worker fencing and concurrency protection

TX-07/12/13/18/20/22 serialize against same applicable Identity fences, current operation scope snapshots, expected job generation and owner revision. Use conceptual lock hierarchy from Transaction Design Section 2: account first, exact material/summary scope gates, stable admission/spend policy guards where applicable, operation/job claim/owner roots, resources/caps/object/effect guards and unique owner effects. Spending cap rows ordered ascending stable cap-ID in reserve and settlement. No inversion via implicit foreign key locks or unique-index waits; implementation qualification must establish exact compatible modes/conditional predicates, conflict behavior and whole-local rollback on deadlock/serialization failure. Scope current checks must conflict with effective denial, not merely read old cached epoch. No external I/O while holding transaction locks.

Proposed final publication predicate, applied in one short owner-coordinated transaction:

- Claim belongs to target job/operation, same current claimant/generation, unexpired and unreleased under database time; no ordinary cancellation/supersession/revocation.
- Complete applicable scope from current owner context and P109 links, current Identity gates and compatible source/CLO/lesson/item/rubric/representation, purpose, visibility and exposure. Authoritative validation of candidate and exact private object identity.
- Resolve existing U194 fixed publication guard (operation, result kind, intended revision) before writing. Reject conflict; recover previous verified effect if same authorized semantics. New candidate ID is not a new logical publication key.
- Invoke owning-domain mutation only, commit validated fact/result and guard with unique outbox/consumer effects and downstream intent, appropriate operation/job outcome and claim disposition atomically. Acknowledgement follows confirmed commit. A newer generation or fence winning prevents all stale writes including finalize, attachment, retry event, dependent scheduling or failure flag.

```mermaid
sequenceDiagram
    participant W1 as Worker A
    participant DB as PostgreSQL and fences
    participant W2 as Worker B
    participant O as Domain owner via coordinator
    W1->>DB: TX-07 acquire generation g1
    DB-->>W1: Confirmed lease
    Note over W1: Work or external call may be in flight
    Note over DB: g1 expires; authority lost
    W2->>DB: Close g1 and claim g2
    DB-->>W2: Current g2
    W2->>DB: Inspect publication and dispatch evidence
    alt Possible prior external acceptance
        W2->>O: Reconcile under current scoped authority
        Note over W2: No blind second send
    else Verified safe work
        W2->>O: Validate candidate / recover existing result
        O->>DB: TX-12 gate g2 and commit fixed effect + fact
        DB-->>O: Confirmed effect
    end
    W1->>DB: Late renewal, publish or failure with g1
    DB-->>W1: Rejected stale generation
```

Generation examples g1/g2 indicate ordering, not numeric lease settings. If owner publication wins while current before revocation, later denial hides/withdraws content; no rewrite of historical authoritative result except owner-authorized correction/retirement. Old worker cannot update budget counters by declaring failure; separately scoped Spend may reconcile real/uncertain exposure and current reconciliation may use a verified candidate only with valid authorization and sink checks. Current authority required before protected input and external transport, not only publication. Database failure blocks claims, renewals, new dispatch and protected reads/mutations; available independent authorized information may continue only with authoritative current policy available (see Section 16).

## 8. Retry policy, backoff, retry limits and terminal failures

Record safe reason/disposition, attempt context, approved policy revision, elapsed window, next_due_at and outstanding exposure through INF-06 P083 events and P081 due_at (TX-07/12/21/26). Capped exponential backoff with jitter and qualified retry-after guidance is the proposed policy for confirmed transient safe work, bounded by approved attempt/elapsed/resource/spend ceilings. Proposed abstract schedule is the lesser of approved cap and base multiplied by an exponential function of safe retry ordinal, randomized under approved jitter; provider earliest eligible time respected where qualified. Persist the chosen next due time and checked policy version, not recompute it blindly on restart. Zero numerical values are selected here. Current authority, complete scope, version, dependencies, class and budget must be validated again at new claim. Protect capacity and fair age; no hot spin.

| Classification | Job/action decision | Financial and API behavior |
| --- | --- | --- |
| Proven no committed effect / confirmed transient before transfer | Delay retry_waiting with durable due and new generation when eligible. | Reuse same operation; valid unused reservation only if safely still covering and no prior send, or release on verified unused once; accepted status queued. |
| Confirmed external negative response | Interpret qualified provider acceptance, billing and allowed replay rules; bounded safe continuation only. | Settle actual/release verified unused exposure; separately potentially billable attempt requires new all-cap reservation. No assumption of zero from HTTP error. |
| Unknown local commit, promotion or external acceptance/usage | reconciliation; determine owner result/exact object/provider state under scoped current authority; needs_attention if review needed. | Hold possible exposure, no blind send/release. E65 safe limitation; no auto-repeat by E66 until proven safe. |
| Unsupported/unsafe/malformed/permanent source or meaning | failed or needs_attention with safe quality limitation; quarantine/retire unresolved candidate, keep independently authorized valid content. | No blind regeneration; replacement/current revision explicit new action. No false ready/evaluation. |
| Superseded/cancelled/revoked | Fence ordinary work, terminal no ordinary replay. | Remaining scoped cleanup and accounting independent. |
| Retry limits reached | Stop automatic scheduling, failed if terminal known, needs_attention if unresolved review; escalate safe report route. | Outstanding charges, purge and processor verification stay tracked. No forced success/failure or invented retry promise. |

E66 requires current ETag, verified permitted operation, reason under allowed replay policy and explicit new command key bound to existing operation; same E66 key recovers prior retry disposition. Underlying operation/result identity unchanged for same input. A committed result is recovered, not recreated. If input/version differs, explicit separate authorized operation, not reuse. Unknown prior effect/charge, withdrawn/obsolete or revoked work blocks ordinary retry; safe authorized reconciliation independent. Retry dispositions and events are durable U192 dedup under same job/event key. Claim renewal/expiry and provider acceptance are distinct; retry waiting does not grant a new dispatch.

## 9. Cancellation semantics and cancellation races

Use E67 POST operation cancel with profile M (current authorized Operation ETag, CSRF and idempotency) and TX-22. Browser disconnect, timeout, closing a tab or local button press without confirmed API result is not effective cancellation. Owner decides whether operation remains cancellable. Commit effective ordinary cancellation fence, current operation/job disposition and required cleanup/reconciliation intent before confirming cancelled. If coordination durably accepted but effective cancellation not confirmed, return 202 Operation under existing contract; do not display cancelled until committed fence. No new operation enum needed. No claim of reversing an external side effect or dropping actual committed assessment/lesson-end/delete/fact.

| Race ordering | Required state and action |
| --- | --- |
| Queued or retry-waiting cancellation fence wins | Deny future ordinary claims, close/release eligible execution capacity as policy dictates, record cancelled; no dispatch. |
| Running claim cancellation fence wins before owner publication | Subsequent renew/send authority fails when applicable; stop local work/external transfer if possible, stage stays private and cleanup delegated. Old claimant cannot publish or acknowledge failure. |
| Owner publication already committed first | Recover actual committed authorized result (E67 200 existing outcome) or explicit owner withdrawal/delete where allowed. Never silently undo finish, completion, verified fact or confirmed deletion. |
| Dispatch auth first, transport not initiated or uncertain | Apply same in-flight ordering discipline for cancellation as revocation under TX-20/22: suppress demonstrably unsent transfer when observed; stop further transfer where feasible, request supported cancellation; retain actual/uncertain exposure until verified reconciliation. |
| Cancellation response lost, repeated request | Same key and current permission recover already committed disposition. If ETag changed due to prior same accepted cancel, recover existing; stale new cancel returns appropriate 412/conflict. |
| New revision supersedes work | Owner withdrawal/current dependency gate prevents stale read/publication; obsolete ordinary work superseded, distinct new authorized revision operation if requested. |
| Deletion follows or races cancellation | Current effective denial overrides all ordinary cancellation/retry/status routes. Only separately permitted deletion-status/removal/accounting scope. |

Cancellation can prevent future ordinary business effects but cannot prove nonacceptance or refund. Confirmed pre-dispatch unused reservation may release once on verified evidence. A provider cancellation acknowledgement alone must be qualified for acceptance/usage/charge meaning; not an unconditional nonbillable assertion. Cleanup/reconciliation jobs retain their distinct scope. See Section 12.

## 10. Unknown external outcomes and reconciliation

Unknown is a durable condition requiring authoritative evidence, not an ordinary terminal error. Distinguish transport timeout, ambiguous local commit, provider acceptance unavailable, lost response, delayed usage, object promotion/deletion ambiguity and restore gaps. Neither a local process loss nor expired lease proves absence/nonbillability. Staged response is not an owner result. Mark current operation needs_attention or safe pending depending confirmed work status; record technical job reconciliation and permitted failure/limitation without exposing financial/provider details.

| Unknown boundary | Evidence and safe disposition |
| --- | --- |
| Local acceptance/publication/consumer commit | Lookup stable scoped operation/owner guard/fact/effect under current authorization; verified committed recover, confirmed absent safe local retry, indeterminate unavailable/reconciliation. |
| Private object transfer, promotion or cleanup | Compare exact version/effect and owner references, verified bytes/content/attachment or verified absence; no public readiness until committed owner ref and valid result. Unavailable storage is not proof of absence. Cleanup/attachment fence same exact version. |
| Dispatch authorization commit | Resolve unique reservation/dispatch intent; no send without confirmed authority, current scope and attempt disposition. If authorized but actual initiation not demonstrably absent after interruption, hold exposure. |
| Provider execution/usage/charge | Qualified evidence bound to internal attempt/application reference and optional provider-assigned reference, approved status query or documented safe idempotent replay with billing compatibility and renewed authority. No ordinary replay if revoked. |
| Financial mutation commit | Recover exact economic effect/global identity, ledger and all original allocation deltas before settlement/release retry. Conflicting duplicate across attempts disputed; hold and review. |
| Independent deletion evidence/restore | Reconcile protected decision identity/sequence and current local effective denial; incomplete coverage keeps data denied and normal dispatch blocked. |

Reconciliation runs under a separately established current scoped claim/purpose, records evidence and safe disposition, and calls owner/Spend commands for their own effects. Do not let an expired worker mutate outcome/ledger by reporting it as final. If provider cannot resolve reliable status or safe replay, preserve uncertainty and require approved budget/operations review before a potentially separately billed attempt with independent reservation. Educational output may be lost even while charge is real; reconcile cost independently, do not fabricate a result. Provider status requests/removal are constrained even after revocation. Do not use these to request new educational output.

API E65 returns 200 safe authorized operation status when current visible; e.g. needs_attention with code outcome_unconfirmed, retryable false, recovery_action check_operation. If acceptance not established or status cannot be read, return safe 503 outcome_unconfirmed, no invented ID. Existing HTTP timeout/504 conveys transport bounds, not owner failure or nonbilling. Explicit same-key retry resolves local commit before deciding next work.

## 11. Outbox/inbox patterns and consumer deduplication

Follow existing PostgreSQL transactional fact/intent model. Here the term inbox describes the functional receiver guard in P086 runtime.consumer_effects (INF-09), not a new inbox table, service or external event infrastructure. P085 runtime.outbox_events (INF-08) records the owner fact and downstream route; U196 (fact_owner, owner_fact_key, fact_revision, route), U198 (fact_id, consumer_kind, effect_kind, intended_revision) and U187 job origin/stage/revision candidate uniqueness enforce distinct logical effects subject to qualified transactions and scope.

### 11.1 Algorithm

1. Owner mutation creates committed immutable fact identity, owner reference, exact revision, subject scope and allowed reason. In TX-08/09/10/12/15/16/18/22/25, co-commit output/withdrawal/finish and downstream durable intent. Never publish through volatile callback only. Outbox row payload remains minimal authorized reference, not full learner source or protected grading key.
2. Dispatcher finds committed due pending route under scoped technical authority. Resolve deduplicated stage identity; coordinate TX-06 local admission, durable job insertion and outbox transition pending -> dispatched when durable handoff confirmed. If handoff uncertain, recover committed job by origin/stage/revision rather than blindly add another. If row retired because current owner/revision withdrawn, route only separately authorized retirement/recalc/removal as needed. Outbox dispatched is handoff, not consumer completion.
3. Consumer current claim verifies fact's applicable scope, provenance, source owner current eligibility/revocation, intended revision and previously applied U198 effect. If exact committed effect already present, recover duplicate. If incompatible/delayed/withdrawn, suppress ordinary stale effect and schedule authorized rebuild or scoped cleanup where needed, not a competing old projection. Delivery times/order do not determine current authority.
4. Call only destination domain owner command to change its state. In TX-13, co-commit actual owner mutation, unique consumer effect and any further intent; do not mark committed early. Duplicate or ambiguous acknowledgement resolves same effect and current destination state before next work. Commit then complete technical claim. Failed transaction leaves no partial derived effects. Keep approved revision and minimal consumer guard across retry/recovery; independent revocation history survives backup rollback, not assumed from local outbox alone.

```mermaid
sequenceDiagram
    participant P as Publishing domain owner
    participant B as PostgreSQL
    participant Q as Runtime dispatcher
    participant W as Consumer worker current claim
    participant C as Receiving domain owner
    P->>B: TX-12 owner mutation + fixed guard + fact route
    B-->>P: Committed result and durable outbox intent
    Q->>B: TX-06 enqueue deduplicated stage for fact/revision
    B-->>Q: Confirmed job and dispatched outbox
    W->>B: TX-07 claim and inspect current owner scope
    B-->>W: Current fact and generation
    alt Duplicate already committed effect
        W->>B: Recover effect by stable consumer identity
        B-->>W: Existing destination outcome
    else Current fact and eligible target
        W->>C: Invoke authorized owner command
        C->>B: TX-13 destination mutation + consumer guard + next intent
        B-->>C: Effect committed
    else Obsolete or revoked
        W->>C: Suppress stale ordinary effect / scoped repair only
    end
```

### 11.2 Domain-specific fact handoff and object consistency

| Committed fact | Responsible receiving effect and required checks |
| --- | --- |
| DI source/extraction/quality or late correction | CLO verifies current validated span/locator and objective dependencies, prepares compatible representation. Assessment suitability and Access-equivalence checks before readiness. Teaching/Assessment/Evidence retire or recalc affected old facts/derivatives as applicable. Updated version creates distinct logical work; delayed old candidate cannot overwrite withdrawal. |
| CLO version and blueprint readiness | Teaching and Assessment each consume current compatible context under own owner commands, not direct CLO writes. Accessibility transforms only authorized and validated source/target. |
| Teaching end + Assessment following-lesson finish | Evidence derives FR-041 completed topic only from both compatible authoritative committed facts; pending evaluation, uncertain, skip or invalidated evidence independent. A diagnostic or job success alone never completes. |
| Assessment evaluation/correction/invalidation | Evidence observes current eligible facts and derives conservative concept state, recommendations and measurement; no competing scoring authority. Recalc affected surviving evidence, preserve independently valid topic completion. |
| Learner revision choice and eligible evidence | Teaching can create appropriate authorized learner-selected continuation; Assessment independently issues fresh objective-aligned comparable items. No forced path or false confirmed gap from initial diagnostic/unknown. |
| Identity effective deletion + protected decision | Each affected owner retires/purges own scope; Recovery coordinates exact references, processor/backup obligations and checks. Evidence removes dependent progress and recomputes lawful survivors, retired summary never active. |

For a private source or generated object, P078 object_versions and P079 artifact_effects (INF-01/02) stage/verify private bytes, promote outside DB locks, then use TX-11/12 to attach exact version under owner gate. If promotion succeeds but DB commit fails, recover existing guard or treat candidate as private orphan and reconcile specific reference; never expose object because bytes exist. Cleanup and attachment serialize on exact version/current authority, not the broad filename; duplicate removal checks verified absence, unavailability isn't absence. If deletion starts during promotion, deny use and attach, remove scoped candidate. Candidate references, effect and workflow retries remain deduplicated. See [Async Processing Sections 13–14](../architecture/ASYNC_PROCESSING.md#13-object-storage-coordination-and-reconciliation).

## 12. AI provider calls, spend reservation, settlement and reconciliation

Shared Spend authority and provider-independent task adapters serve both web and worker execution; follow API Contracts I11–I13, AR-33 and the six qualified task contracts. No provider/model or price assumed. Distinguish operation, technical job/claim, distinct potentially billable internal attempt, all-cap reservation, dispatch authorization, observed external status/usage and economic settlement. A verified educational response is separate from provider billing. See [Async Processing Section 12](../architecture/ASYNC_PROCESSING.md#12-external-ai-dispatch-spending-reservation-and-uncertain-outcomes) and [Transactions Sections 5–6](../database/TRANSACTION_AND_INTEGRITY_DESIGN.md#5-atomic-ai-budget-reservation-and-accounting-scenarios).

### 12.1 Reservation and dispatch qualification

1. Owner constructs minimal authorized task input, supported model/task/prompt/pricing versions, maximum input/output/reasoning/modality units, fixed/minimum/increment costs, tax/fees, qualified currency/rate and dated conservative INR conversion/rounding/uncertainty. Missing reliable maximum blocks external call. Bound actual transmitted input and output. Immutable changed terms require distinct attempt; retry of same attempt cannot change model/terms or allocate another exposure.
2. TX-19 validates scope, stable spend.policy_guard (P096), exact applicable cap set. P097 U219 is typed kind, canonical namespace, authoritative subject, start/end window, all non-null; C254 fixes namespace subtype, C255 validates actual operation/learner subject references. Keep same subject/window balance on policy revision, prevent alias/phantom or overlapping/replacement shadow cap; approved carry-forward and original unresolved exposure persist. Resolve canonical subject/approval beyond DB row checks. Stable guard and ascending cap-ID order for reserve/settle/change; re-read complete set and states after locks.
3. For **every** operation, learner, cohort and other approved cap, settled actual + outstanding including uncertainty + new maximum must fit current permitted limit. Entire reserve attempt/basis and P098/P099/P100 allocations plus cap deltas commit atomically or roll back. U222 internal application reference, U224 reservation per attempt, U226 allocation per cap enforce one immutable same-attempt result. Failed or unresolved reserve blocks dispatch. ₹60 and ₹50 racing for ₹100 can both preliminarily read balance but at most one commits; actual current serialized check and rollback prove this in implementation. Numbers illustrative only.
4. TX-20 unique committed dispatch authorization (P101 U228 reservation, U229 reference, P109 exact affected fence snapshots U247) checks confirmed active covering reservation, current scope, claim where worker, version, applicable policy and cancellation. Authorize initial dispatch once. Persist internal billing-attempt and correlation reference before physical network call. Provider-assigned request/operation IDs only recorded when returned/available. Client correlation can serve as provider idempotency reference only if its execution/billing semantics are qualified. No assumed provider ID or replay support.
5. Release database locks before network I/O. Dispatch authorization commit is logical linearization against cancellation/effective deletion. If revocation wins first, authorization denies and no new educational request initiated. If authorization wins first, treat as in flight from commit; recheck current scope immediately before transport. Suppress a demonstrably uninitiated send when revocation or lost authority observed; prevent further transfer where feasible. Old authorization/claim cannot authorize another send. If physical initiation ambiguous, hold exposure and reconcile. PostgreSQL cannot atomically commit actual external network write with revocation; final check reduces exposure but cannot eliminate gap. Reject late educational publication regardless of external success/charge. No exactly-once physical execution claim.

```mermaid
sequenceDiagram
    participant O as Authorized coordinator / worker
    participant S as Spend authority
    participant B as PostgreSQL and Identity fences
    participant P as Qualified external provider
    O->>S: Immutable task terms and attempt reference
    S->>B: TX-19 stable guard and all-cap reserve
    alt Reservation rejected or unconfirmed
        B-->>S: No confirmed covering reservation
        S-->>O: Block dispatch / reconcile
    else Confirmed reservation
        B-->>S: Atomic covering allocation set
        O->>B: TX-20 one-time dispatch authorization
        alt Revocation commits first
            B-->>O: Authorization denied
            O->>S: Reconcile verified unused exposure
        else Authorization commits first
            B-->>O: In-flight lifecycle and fence snapshot
            O->>B: Current authority recheck before handoff
            alt Observed revoked and demonstrably uninitiated
                O->>S: Suppress send; verify unused
            else Current send permitted
                O->>P: Qualified minimal external request
                alt Verified response and usage
                    P-->>O: Candidate and actual evidence
                    O->>S: TX-21 verified economic effect
                else Timeout, ambiguous initiation or lost usage
                    O->>S: Hold uncertain full exposure
                    S->>P: Qualified scoped status when permitted
                    P-->>S: Evidence if available
                end
            end
        end
    end
```

Network and revocation may race after dispatch commit and before/during physical handoff. The sequence's recheck is not an atomic network guard. Even an authorized transport result must pass current scope/generation and owner output validation in TX-12, otherwise no educational publication.

### 12.2 Separate persisted financial states

| Record and existing physical states | Interpretation and transition guard |
| --- | --- |
| P098 billing_attempts (AI-03): unreserved, reserved, dispatch_claimed, unknown, unused, settled, disputed | Internal immutable distinct attempt, only valid reservation permits authorization. Dispatch commit marks lifecycle dispatch_claimed; timeout/ambiguity unknown, verified unused or verified settlement only under evidence. Disputed reviewed; no ordinary replay of revoked work. |
| P099 reservations (AI-04): active, uncertain, settled, released | Active confirmed covering, uncertain exposure retained, verified actual settlement or verified unused release only once. Released/settled cannot authorize new dispatch. |
| P100 cap_allocations (AI-04) | One allocation per original applicable cap, exact reserved/outstanding/settled contribution. Outstanding cannot exceed reserved, actual may exceed reserve; maintain correct cap counters and do not double count financial reporting. |
| P101 dispatch_claims (AI-05): authorized/in_flight/unknown/reconciled/blocked; initiation_state not_initiated/initiated/uncertain | Unique committed authorization separate from physical initiation. In-flight lifecycle from commit; not_initiated marker alone after crash is not proof of absent send. Resolve evidence, suppress uninitiated on detected revoke, unknown until verified. |
| P102 provider_evidence (AI-06): accepted/rejected/unknown/confirmed_unused/verified_usage/disputed | Provider status/ref when available, qualified usage/charge and separately identified evidence. Never infer zeros from missing or late records. |
| P103/P104/P105 economic ledger/evidence/allocation effects (AI-07) | Verified initial_settlement, unused_release, adjustment or verified_charge with global economic_effect_key and per-allocation unique effect. Evidence, actual/outstanding deltas are authoritative Spend effects, no educational rollback. |

```mermaid
stateDiagram-v2
    state "active reservation" as Active
    state "uncertain reservation" as Uncertain
    state "settled" as Settled
    state "released" as Released
    [*] --> Active: atomic all-cap reserve
    Active --> Uncertain: ambiguous dispatch or usage
    Active --> Settled: verified actual settlement
    Active --> Released: confirmed unused and no outstanding ambiguity
    Uncertain --> Settled: verified actual settlement
    Uncertain --> Released: verified entirely unused
    Uncertain --> Uncertain: missing or conflicting evidence
```

The reservation view does not capture each billing/dispatch substate; an active reservation is not itself permission to send. Incremental verified charges and later verified adjustments may change ledger/allocation contributions, including after settlement; duplicate events must not re-settle/re-release. Transition to settled/released is only after eligible remaining exposure resolved. No numerical provider retry or guarantee.

### 12.3 Settlement, reconciliation and reporting

TX-21 resolves verified external event identity under shared authority, original immutable cap allocation set, stable policy guard and same ordered cap rows. Revalidate original allocations/state; economic_effect_key (U245) authority-wide, U234 initial settlement and U235 unused release once per reservation, U239 per ledger-event/allocation. The same verified invoice/charge/adjustment identity on another attempt is dispute, not another economic event. Update ledger/evidence and per-allocation/cap counters atomically. Initial settlement only remaining actual difference versus previously recognized interim charge and outstanding exposure. Verified later adjustment net delta once, no duplicate release, retain uncertainty until reliable. Actual > maximum recorded even if cap breached; suspend affected dispatch until reviewed, never clip/drop actual charge. Credits only according to qualified policy.

If provider accepts but times out, if usage missing, provider status unverified or lease expired after authorization, retain financial exposure on every original cap and enter reconciliation. Resolve qualified status/evidence or documented safe idempotent replay only when it guarantees compatible billed-execution semantics and current authorization. Without qualified support, unresolved exposure remains and controlled review required before separate potentially billed attempt with new covering reservation. Deletion permits only scoped status/removal/accounting reconciliation, never new revoked educational send. Recover lost accounting commit by economic identity; actor retry alone cannot release.

Cost reporting uses AI-08 permitted attribution of unique economic events, not sum across cap allocations. Include ingestion/CLO/teaching/assessment/translation/narration when AI-used, retry, failure and adjustments within approved cohort/purpose. Expose settled actual and unknown exposure separately, distinguish completed topic, completed learning cycle and valid eligible measured pair denominators; zero denominator undefined. Evidence paired measure means normalized valid independent pre-teaching diagnostic versus fresh comparable reassessment of same objective, reviewed comparable scoring/exposure/version, difference in percentage points. Exclude invalid, uncertain, exposed, inaccessible or deleted evidence; no inactive summary effect or causal learning claim. Approval of corpus, sample and pricing/FX/rounding/accounting policy remains Q-05/Q-06.

## 13. Account deletion, access revocation and in-flight work

E17 deletion-requests, E18 minimal decision-status and AR-06/I14 use TX-22/23/24. Preserve Identity scope/choice, Recovery protected evidence coordination, domain owner purge, application enforcing denial before acknowledgement. Independent mechanism not selected; P089 live receipt is only shadow/reference. No external storage or network atomic commit claim.

1. Identity verifies current authorized account/material/summary and explicit confirmation/history choice, approved notice and applicable recent-auth/CSRF. Default remove all associated learning history; only explicit material choice retains strictly minimal inactive Assessment summary (attempt date/type, valid aggregate if scorable and counts of valid scorable/skipped/uncertain/invalidated plus necessary opaque retired IDs). No source link, topic/file/concept names, raw answers/rubrics, active progress/personalization or measurement. Account deletion includes every summary and sessions/bindings; summary independently deletable.
2. Under applicable account/material/summary gates TX-22 establishes stable pending decision and effective conservative denial/epoch. Coordinate permitted capture of summary into restricted inactive state; client cannot see until valid decision/choice. Ordinary reads/claims/publication/new dispatch gated; pending independent coordination remains denied and unconfirmed. Do not claim physical removal.
3. Recovery protects minimal decision/sequence/scope/choice/coverage in independently recoverable mechanism outside application backup rollback. If failed or unknown, recover same decision and keep effective denial. TX-22 under same gates verifies evidence/sequence, current decision and denial, commits durable confirmation, live receipt and owner purge intents. Only then return confirmed E17 200 DeletionStatus with safe separate active/backup/processor progress; durable accepted unconfirmed coordination 202 with accessible status only if permitted. Once confirmed irrevocable. Lost ack resolves same decision; post-revocation account-status proof/credential issue, expiry and recovery remain Q-04/Q-06 qualification gate. Ordinary revoked session has no access; E18 only approved narrow proof or current authorized visible decision context.
4. Fence affected queued/running/retry tasks and stale claims. Suppress affected candidate/owner result/read, including old citations, private downloads, storage promote/attach, retrieval index/caches and downstream events. Dispatch ordering in Section 12; verified unsent suppressed if revoke detected, otherwise stop further transfer where feasible and reconcile actual/unknown amount. No late educational publication, no ordinary retry, no independent owner/learner history choice changes.
5. Owners retire/purge own records through TX-23, Recovery coordinates exact obligations P090/091 and backup verification P092/093. Cleanup fence on exact object identity, confirm bytes absence, track pending/unknown/overdue and approved exception as policy permits. Evidence recalculates surviving eligible observations, removes active progress for deleted material; preserve unrelated learner/material. Optional summary remains inactive and excluded from personalization or measurement. Proposed Q-06 targets maximum 30 days active-copy purge and 90 days backup expiry from confirmation; never invent achieved windows or provider deletion guarantee. Local personal downloaded copies remain learner-controlled.
6. Restore only in isolated authorized recovery TX-24 with serving, sessions, ordinary workers and outbound AI disabled. Verify independently protected history complete through latest decisions (including independent summary deletion), reapply denial and owner purge, obsolete sessions/claims, rebuild only eligible surviving state, reconcile restored source/object/job/consumer/dispatch/ledger with external evidence. Check newer decisions immediately before reopen. Missing later external attempt knowledge or incomplete history remains blocked; authorized recovery owner and evidence required. RTO/RPO, retention/cadence unresolved. No old backups, late job or response can reopen revoked access.

```mermaid
sequenceDiagram
    participant L as Learner
    participant I as Identity via coordinator
    participant DB as PostgreSQL current fences
    participant R as Independent recovery evidence
    participant W as Current ordinary worker
    participant D as Domain owner purge
    L->>I: E17 explicit deletion scope and choice
    I->>DB: TX-22 pending decision and effective denial
    DB-->>I: Durable fenced scope
    I->>R: Protect independent decision / sequence
    alt Protection uncertain
        R-->>I: Unknown or unavailable
        I-->>L: Pending or unconfirmed; denial remains
    else Protected evidence confirmed
        R-->>I: Verified receipt
        I->>DB: TX-22 confirmation and owner purge intents
        DB-->>I: Effective durable confirmation
        I-->>L: Confirmed decision; purge pending
    end
    W->>DB: Old claim attempts protected publication
    DB-->>W: Denied by effective fence
    Note over W: Scoped charge reconciliation only if needed
    R->>D: Coordinate exact owner purge obligations
    D->>DB: TX-23 owner removal/effects
    D-->>R: Verified removal evidence or unresolved obligation
```

The protected evidence service in this sequence is a logical boundary, no vendor/storage deployment commitment. Confirmation does not imply external erasure or physical completion.

## 14. Client polling, status retrieval and recovery behaviour

Use E65 GET `/api/v1/operations/{operation_id}` (profile V, current scope, authorized result links, strong selected edit validator for E66/E67). E66 POST `/api/v1/operations/{operation_id}/retry` and E67 POST `/api/v1/operations/{operation_id}/cancel` use M profile with current If-Match and independent fresh command Idempotency-Key; underlying operation stable. E25 reads current material processing, E18 separately allowed deletion status, E47/E48 assessment evaluation, E51–E55 evidence/progress/choice and related verified result endpoints. Operation result_ref only when actual result currently eligible/authorized, never a direct storage key or possession as entitlement.

Proposed polling baseline: authorized bounded GET with approved safe server guidance if reliably known, exponential bounded delays/jitter where appropriate per workload design, no chosen interval. Prefer visible status recovery across navigation; stop ordinary polling on terminal or hidden/revoked result, or allow explicit refresh/review where permitted. Account current session or narrowly approved status proof separate; do not probe inaccessible scopes. Browser reauth only verified same actor, no auto replay changed context. Preserve confirmed authorized lesson/response/position/text. On status dependency outage show disconnected/unavailable and recover current state after reconnect. Cache-Control private no-store, read-time current fences; no conditional 304 access bypass. Accessible localized machine code and message separate, announce meaningful status change not every poll/heartbeat, no fabricated completion percentage or ETA.

### 14.1 Representative contract patterns

All IDs are synthetic. Success and problem shapes are from API Conventions/Contracts; no route or schema change. Qualified session/CSRF/Accept and applicable header profiles are required.

**Success and duplicate request:** E24 accepts verified private upload and durable job intent. Response:

```http
HTTP/1.1 202 Accepted
Location: /api/v1/operations/11111111-1111-4111-8111-111111111111
Content-Type: application/json
Cache-Control: no-store
X-Request-ID: 22222222-2222-4222-8222-222222222222
```

```json
{"data":{"operation_id":"11111111-1111-4111-8111-111111111111","operation_state":"queued","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"22222222-2222-4222-8222-222222222222"},"links":{"status":"/api/v1/operations/11111111-1111-4111-8111-111111111111"}}
```

Same E24 Idempotency-Key and identical verified input after lost response recovers the same operation, new request ID. After current owner publication E65 returns 200 Operation succeeded with result_ref to authorized E22 material or documented eligible result. E25 status describes exact material readiness; succeeding intake does not itself complete extraction/CLO. Different file bytes or target under same command key conflict (409 idempotency_conflict), not another upload or job.

**Provider unknown outcome:** E38 operation durable accepted, task adapter timeout after possible send. E65 200 safe status (not a transport failure of the polling request):

```json
{"data":{"operation_id":"11111111-1111-4111-8111-111111111111","operation_state":"needs_attention","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:01:00.000Z","limitation":{"code":"outcome_unconfirmed","message":"We are checking the result. Do not submit the same action again.","retryable":false,"recovery_action":"check_operation"}},"meta":{"request_id":"33333333-3333-4333-8333-333333333333"}}
```

This is not permission to E66 automatically, nor financial or educational confirmation. Spend holds exposure and reconciles. If acceptance itself unknown and no confirmed operation can be read, 503 Problem (application/problem+json):

```json
{"type":"urn:myteacher:error:outcome_unconfirmed","title":"Confirmation unavailable","status":503,"detail":"Check the earlier action before trying again.","code":"outcome_unconfirmed","request_id":"44444444-4444-4444-8444-444444444444","retryable":false,"recovery_action":"check_operation"}
```

Recover same scoped key where possible, no invented operation ID. Actual timeout/504 or disconnected browser has same recovery discipline.

**Proven retry and cancellation:** E65 200 failed with permitted retryable failure and current strong ETag, owner detects known safe unapplied work. E66 Profile M uses fresh command Idempotency-Key, current If-Match and optional permitted reason; response 202 same underlying operation ID for accepted continuation, or 200 existing recovered effect. Old ETag with new mutation fails 412; same already accepted retry key recovers current outcome under authority. New claim generation, not new result identity. E67 with current validator and new command key returns 200 Operation cancelled only after effective cancellation (or existing completed outcome if earlier result won); pending durably accepted coordination 202 and never falsely cancelled. Subsequent ordinary retry of cancelled/revoked operation is denied. Cash exposure from prior initiated/unknown external attempt stays reconciled separately.

**Assessment finish:** E45 response save durable 200, E46 current Attempt ETag and finish kind commits frozen response set and authoritative finish; response 200 FinishResult with evaluation_state pending and evaluation_operation_id if durable. E47/E48 query later verified evaluation and exposure-safe feedback; I07 may derive topic completion after committed compatible lesson-end + following-assessment finish, no need to wait for scorable outcome. A duplicate finish key recovers same finish/snapshot, never duplicate evidence. If item inaccessible/withdrawn return safe limitation/current facts; valid completion independent of invalidation.

**Deletion:** E17 with explicit target/history choice and confirmation; return confirmed DeletionStatus only after protected decision receipt and effective denial; pending 202 Operation if confirmed durable coordination but deletion confirmation not yet established, ordinary revoked E65 and content denied. E18 safe minimal status only with permitted proof; ordinary revoked session must not be used.

## 15. Timeouts, deadlines and resource limits

Every boundary must have approved and enforceable time/size/attempt/connection/resource bounds, with duration values tracked separately from business state. Existing PRD draft responsiveness budgets (p95 essential navigation within 2 s, initial wait/progress feedback within 2 s, provisional reviewed normal-length tutor response within 30 s p95 on agreed profile) and proposed 400 kbps down/150 ms RTT remain Q-02/Q-05/Q-07 validation inputs, not concrete transport/lease/processor timeouts or throughput commitments. Use RFC 3339 UTC instants and integer duration/unit fields as API Conventions Section 19; internal database-authoritative time for leases/due ordering, not browser timestamp.

| Policy/value to approve | Scope and invariant |
| --- | --- |
| Web bounded interaction, request/transfer deadline and progress status | Long work transitions to confirmed durable acceptance if possible; timeout does not infer failed commit/dispatch. No unbounded locks or blocking UI. |
| Job due/backoff, lease duration, renewal/heartbeat and shutdown drain | Qualified DB clock/role and job class, fresh generation, no renewal after expiry, persist due state; exact elapsed/attempt cap and jitter Q-02/Q-05. |
| Intake and restricted parser | Actual file sizes/page/slide/expanded archive limits, CPU/memory/scratch/runtime/network denial and private staging; independent PPT/PPTX feasibility gate. |
| Queue/admission and downstream processing | Per-owner/class/global jobs, bytes, active conversions, connection and provider concurrency, priority/age/fair rotation, protected purge and assessment capacity. |
| External task | Provider connect/read/deadline, immutable max units and cost; provider throttling guidance; unknown acceptance retains reservation; no timeout releases billing. |
| Reporting/status | Bounded current scope and paging, approved polling/Retry-After timing if known, no frequency/limit invented; preserve independently usable text and durable progress. |
| Privacy/retention and recovery | Approved idempotency/replay horizon, receipt/processor/purge/backup/retention limits, RTO/RPO by class and recovery/restore cadence. Proposed 30/90-day targets Q-06; no implementation guarantee. |

Backpressure applies before excess ordinary acceptance (429/413/415/503 as applicable). Retry/backoff persists next eligible time and policy; accepted work may remain queued but cannot be silently dropped. Spend caps and workload limits are independent jointly required controls. Protected removal/reconciliation and approved required evidence withdrawal survive discretionary budget exhaustion. Exact numerical limits, provider challenge/call time, UI polling and implementation mechanism remain open; qualify contention and fairness with actual workloads, not hypothetical measurements.

## 16. Failure scenario catalogue with expected system behaviour

Exceptions or outages do not authorize direct cross-owner edits, unchecked retries or optimistic success. Use this catalogue for fault injection with selected PostgreSQL and reviewed storage/provider adapters; assertions are design acceptance expectations. Observe independent current owner state, identity fences, exact references, durable guards and financial effects. No runtime proof claimed.

| Case | Fault injection / ordering | Required durable outcome | Learner and recovery behavior |
| --- | --- | --- | --- |
| F01 | Two simultaneous identical E24/E38/E46 submissions or HTTP replay after commit | One U185 identity and owner effect/finish, durable continuation once, no duplicate material/turn/finish/reservation. | Same authorized operation/confirmed result, independent request IDs. |
| F02 | Same key with changed bytes, target, revision or learner answer | Scoped identity conflict, no changed operation or duplicate effect. | 409 idempotency_conflict; recover original or intentionally new action. |
| F03 | Web process dies before commit vs after commit before HTTP response | Proven rollback no accepted intent; committed records survive intact persistence; ambiguous result resolved. | 503/unconfirmed or recover same key; no fabricated acceptance. |
| F04 | Uploaded bytes succeed but TX-05 fails, or promote succeeds before TX-12 fails | Private staged/promoted orphan, exact artifact reference/effect unknown/unattached, no visible ready content. | Validate exact bytes/committed guard, safely attach or clean orphan. |
| F05 | Two workers select same job or lease race | At most one committed open generation (U189/U190); competing expected predicate fails. | Existing operation status, no duplicate result. |
| F06 | Heartbeat lost, DB outage or expiry before finalization | Old authority absent; new claim inspects guard and dispatch, old claimant cannot publish/fail/renew. | Needs attention/processing or unavailable; no presumed safe retry/nonbilling. |
| F07 | Worker dies after owner publication/outbox commit before job acknowledgement | Owner result, logical publication guard and durable intent persist. Duplicate processing recovers committed effect. | Current authorized result, safe status recovery. |
| F08 | Dispatcher crashes after enqueue before outbox mark, or delivery repeats | Same origin/revision job, dedup consumer and atomic owner effect + downstream intent. | Transparent recovery without duplicated completion/evidence. |
| F09 | Old fact arrives after source/access/evaluation withdrawal | Read current owner eligibility/revision/fence, suppress obsolete dependent effects and recompute surviving states. | Safe current limitation, no reversal of independently valid completion solely due to evidence withdrawal. |
| F10 | Proven safe transient local error then retry | Durable due/reason/policy, closed claim, fresh generation, same result guard. | Queued/pending → processing → confirmed result according to contract. |
| F11 | Unsupported/unsafe/permanent input or approved retry ceiling | Failed or needs_attention for review; restricted candidate cleanup, no fabricated objective/item. | Accessible remedy, safe replacement/report where allowed. |
| F12 | Near-cap concurrent ₹60 and ₹50 against ₹100 or one insufficient subordinate cap | TX-19 hierarchical all-or-nothing, one winner under unchanged shared balance, no partial allocation or policy-window bypass. | Rejected/deferred operation no dispatch, prior authorized content remains. |
| F13 | Reserve or dispatch authorization commit acknowledgement lost | Resolve exact covering reservation and unique dispatch/current authority before send. | Unconfirmed/needs attention, no guessed acceptance or repeat send. |
| F14 | External possible acceptance then timeout, usage missing or lease expiry | Unknown attempt and outstanding all-cap exposure retained, qualified reconciliation. | Needs_attention/check_operation, no duplicate billable call or invented result. |
| F15 | Verified overage, duplicate charge/adjustment or release race | True actual overage captured and dispatch suspended; global economic key and original allocation effects atomic, no double settlement/release. | Safe limit or review, owner result validity independent. |
| F16 | E67 cancellation before publication vs after committed result | Early fence denies late effect; if prior owner commit wins, recover actual permitted result, no silent reversal of assessment. | Confirm cancelled only effective fence; otherwise prior result/pending status. |
| F17 | Revocation before auth, or auth first with unsent/ambiguous physical handoff | First denies authorization; second in-flight, suppress detected unsent transfer, retain uncertainty where initiation unknown, reject late output. | Safe denial/status, independently scoped accounting/removal. |
| F18 | Deletion during promote/attach or delayed object cleanup | Effective deny prevents late attachment, exact object/version cleanup fence, no deletion of new unrelated live reference. | Confirm denial only, track physical purge separately. |
| F19 | Independent evidence protection fails or final deletion commit/ack unknown | Deny stays; reconcile same decision/sequence, confirm only durable protected evidence and denial. | Pending accepted coordination or unconfirmed problem; ordinary hidden status, E18 scoped proof only. |
| F20 | DB outage; web/worker restart | Intact confirmed records survive ordinary restart; authority unavailable blocks protected reads, mutations, claim/renew, new dispatch and publication. | Disconnected/unavailable; recover current state/reconcile and recheck before reauthorizing. |
| F21 | Storage outage, missing/corrupt candidate | Affected object inaccessible; independently authorized state may remain; unavailable not proven absent/purged. | Safe unavailable/needs attention, reconcile exact reference/current permission or approved owner repair. |
| F22 | AI or identity provider outage | No unqualified fallback; confirmed authorized independent text and bounded local MCQ evaluation remain where scope permits. New authentication/AI-dependent work unavailable. | Safe limitation/approved recovery; uncertain usage remains held. |
| F23 | Concurrent response save/finish, duplicate scoring or stale source correction | Expected revision and unique finish snapshot, exact issued item/rubric/exposure, Assessment authoritative; owner invalidation and Evidence recompute. | 412/409 stale new action, existing finish recovered, evaluation uncertainty independent of completion. |
| F24 | Optional narration/caption/export fails or delivery incomplete | No misleading verified equivalent/export; independent valid text remains, inaccessible assessment dependencies withheld. | Accessible fallback, retry/replace/report and verified complete text. |
| F25 | Restore backup predating material/account/summary deletion or later provider attempt | Isolated until latest independent revocation coverage, owner purge, old session/claim fencing and missing later economic state reconciled. | No ordinary access or dispatch while verifying; incomplete coverage remains blocked. |
| F26 | Rollback/deploy incompatible job, source/AI/authorization version | Suspend affected publication, review compatible repair/rollback, reconcile unknowns and current denial before reopen. | Current safe limitation and status; record actual verified recovery. |

## 17. Observability, audit events and privacy-safe logging

Use existing minimal operational evidence INF-15/P094 and approved telemetry. These are event responsibilities, not new tables or public event routes. Durable owner facts, protected decision history and economic ledger remain authority; logs alone cannot prove acceptance, purge or charge.

| Boundary | Event/measure and permitted minimal context |
| --- | --- |
| Web acceptance/recovery | Server request ID, logical operation when verified, scoped action/class and outcome (accepted/rejected/unconfirmed/recovered/conflict), safe reason/time. Observe request/latency/throttle, no raw idempotency key or input fingerprint. |
| Dispatcher/admission | Opaque operation/job reference, queue class, age, due/retry disposition, admitted/refused, approved policy revision. Measure class progress/fairness, pool and protected overdue work, no private learner metric labels. |
| Claim/fencing | Claim generation, acquire/renew/release/expiry, rejected stale publication/cleanup and known rollback versus unknown commit. Minimized actor/purpose under restricted technical access. |
| Owner effect/handoff | Owner, logical result/fact/effect reference, applicable revision, verified outcome/withdrawal/recalculation and dedup state; no raw source or item-answer data as routine telemetry. |
| Spend | Restricted internal attempt/ref, qualified basis and cap/version context, verified/unknown disposition, authorized monetary aggregates and economic effect references. Exact settlement/evidence in Spend ledger; trace nonprivate anomalies/overage and unresolved exposure. |
| Deletion/purge | Protected decision receipt and opaque scope, effective confirmation/pending denial, owner/processor/backup obligation and verified or overdue status. No deleted source payload in logs. |
| Security/recovery | Minimized access denial/safe incident correlation, approved operator purpose, isolated restore verification and authorized reopen evidence, measured actual recovery elapsed/point when verified. |

Keep request IDs fresh while logical operations, claims and economic effects retain distinct identities. Optional qualified trace context per API Conventions Section 22; do not forward raw user-supplied traces/secrets or mix authorization and correlation. Application internal reference before dispatch, provider assigned reference when available, restricted evidence only. Routine logging excludes source files/text, prompts, conversations, raw responses/answers, rubric/key, provider credentials, tokens, session proofs, raw idempotency keys, unnecessary personal data and disability preferences/metadata. Restrict diagnostic and approved retention under Q-06, no raw private payload in monitoring. Alert on stalled job/queue fairness/protected-class age, stale worker and duplicate conflict, overage/unknown exposure, overdue purge/processor removal and blocked recovery. Confirm events with owner authoritative state; no fabricated cause/progress/processor deletion.

## 18. Workflow-specific security requirements

Apply [Security and Trust Boundaries Sections 4–14](../architecture/SECURITY_TRUST_BOUNDARIES.md#4-learner-identity-authentication-and-session-security), including proposed OIDC state/nonce/PKCE/redirect/issuer/audience checks and app-controlled eligible identity, session, CSRF, shared-device logout and recovery. Exact auth/vendor profile not accepted.

| Boundary | Required security behavior |
| --- | --- |
| Public submit/status/result | Derive current actor/purpose and every applicable owner/dependency; validated source/version and exposure. Current ETag and idempotency for E66/E67. Concealed 404 for hidden/foreign/revoked, 401/403 safe where applicable. Old cursor/reference/key/job ID confers no entitlement; check old status, result, download and retry access. |
| Worker and parser | Server-assigned operation purpose and current claim/epoch, not copied browser session or caller owner. Validate at claim, reads, dispatch, publish. Restricted parser permissions/network/scratch/resource bounds, true format and no macros/scripts. Candidate scoped DB roles and pool context reset, RLS defense-in-depth requires qualification, not accepted decision. |
| External model | Minimum task-specific authorized input, source/prompt separation and injection resistance, scoped provider account, qualified cost and current dispatch authority. No account/storage access, arbitrary external actions, unrelated learner content or key/rubric/hidden bank in general teaching. Raw candidate never official result. |
| Assessment/accessibility | Exact current issued role/version/exposure, authorized feedback/score; no held-back items/answers in response, captions/transcripts, logs, model prompt or metadata. Equal validated meaning and text alternatives, uncertain/inaccessible item dependencies withheld. |
| Private storage/transfers | Stage private, verify exact reference, authorize every product-controlled read/range/retry; no reusable bearer URL bypassing revocation. Default mediated delivery, no range baseline in current API Contracts until qualified. Stop further transfer where feasible; local downloaded copies learner controlled. |
| Review/correction | Assigned narrow purpose and field scope, owner commands for source/evaluation correction, current scope/versions and effect audit. No blanket impersonation or teacher dashboard. |
| Delete/recovery/accounting | Explicit Identity decision and current denial; independent receipt and per-owner removal, only restricted removal/status/recovery/billing authority survives ordinary revocation. No scope expansion, ordinary replay or unverified restore. |

Sign-out revokes current local session and old private client status; accepted worker operation continues only under its separate current valid authority and policy; account deletion/explicit cancellation fences ordinary work. Optional research/analytics withdrawal does not prevent study. Honor approved consent and purpose for projections and export; no model training without separate approved explicit opt-in policy. Security requirements include privacy-safe diagnostic/error fields, no unauthorized resource existence leaks, and actual adversarial worker/recovery and two-owner isolation tests.

## 19. Acceptance criteria and test scenarios

The test matrix below specifies future acceptance evidence, not executed experiments. Use real selected PostgreSQL/driver/roles and qualified private object/provider fixtures with competing sessions and fault injection. Inspect current committed owner state, guards, private object refs, financial ledger, protected deletion proof and safe client outcomes. Preserve source requirements from [Async Processing Section 18](../architecture/ASYNC_PROCESSING.md#18-testing-and-verification-strategy), [Security Section 14](../architecture/SECURITY_TRUST_BOUNDARIES.md#14-security-acceptance-tests-and-evidence), [Transaction and Integrity Design Section 11](../database/TRANSACTION_AND_INTEGRITY_DESIGN.md#11-transaction-verification-scenarios-and-release-dependencies) and PRD release criteria.

| Test family | Demonstration and pass criteria |
| --- | --- |
| T01 Durable acceptance and idempotency (F01–F03) | Same concurrent key/intent one accepted operation and owner effect, changed semantics safe conflict, invalid owner no existence leak. Lost ack recovery without duplicate work. No 202 on unconfirmed commit. Restart intact persistence preserves acknowledged owner state. |
| T02 Claim, fencing, fairness and retry (F05/F06/F10/F11) | Competing due claims, open generation uniqueness, DB time expiry/renewal and ambiguity, fresh reclaim only after safe recovery. Stale generation cannot publish, mutate failure, release claim or enqueue. Measure protected purge/assessment capacity, eligible owner rotation/aging and bounded retry. |
| T03 Outbox, dedup and object consistency (F04/F07–F09) | Stage/promote/commit/ack crash points and exact-version cleanup versus attachment; private orphan and no false ready. Duplicate handoff/consumer effect, committed fact + intent atomic, delayed old revision withdrawn. |
| T04 Spend and unknown provider effects (F12–F15) | Concurrent shared-cap ₹60/₹50 against ₹100 and subordinate cap failure, typed U219 identity, policy/window change versus admission, stable original allocations and all-or-nothing. Known/ambiguous authorization commit, external timeout and missing usage; hold exposure; verified actual/overage, duplicate settlement/release/adjustment once globally. |
| T05 Cancellation and revocation races (F16–F19) | Both commit orderings with owner publication and dispatch auth, physical handoff gap before/during transfer, suppress detected unsent, no late output, unknown actual charge retained. Denial before deletion confirmation; no erroneous external reversal or restored session. |
| T06 Privacy/restore (F18–F22/F25/F26) | Both material choices, history/summary/account removal, export/consent, protected independent history through later deletion, restore before old dispatch/decision and stale lease. Verify affected deny, exact owner/object/processor/backup obligations and unrelated owner preserved; incomplete restore remains closed. |
| T07 Assessment and Evidence integrity (F09/F23) | Exact item/exposure/response-rubric, concurrent save/finish and duplicate eval; uncertainty/skip/invalid separated. Source/access/rubric correction withdraws support, recalculates independent survivors. FR-041 completion only end plus following finish, independent of eligible matched pair; fresh comparable measurement and excluded invalids. |
| T08 Accessibility and recovery (F04/F10/F11/F14/F20–F24) | Genuine PPT and PPTX separately qualified plus PDF/TXT, reviewed valid visual/notation, same objective English/Hindi/Hinglish, ready/limited statuses, independent text/captions/transcript and controlled optional narration. Real users and approved AT/device/network complete essential recovery, privacy, assessment and offline UTF-8 tasks. |
| T09 Security and privacy | OIDC/session/CSRF/logout/recovery, IDOR stale operation/result/citation/export, two-owner DB/worker/storage/retrieval, pool reuse, malicious upload, prompt injection and held-back answer leakage, restricted reviewer/charge proof and minimized logs. Concealed visibility and safe field/error. |
| T10 Operational qualification | Exact row-lock/conditional modes, implicit FK/U locks and stable policy guards; known rollback vs ambiguous commit, measured workload contention and queue fairness, compatible restore/migration; only achieved evidence against approved limits. |

Review every E submission/confirmed bounded write against owner response contract and accepted-versus-result state, actual E65 recovery/reference/visibility and E66/E67 current conditional action. A duplicate key cannot duplicate logical operation, expired worker cannot overwrite newer valid owner/claim state, unknown external exposure retained, no revoked result read/published. Verify FR-011 exact material enum and separate Assessment/Evidence/financial/delete semantics. All matching PRD FR/NFR and real-user release gates require actual evidence; no success inferred from these diagrams.

## 20. Traceability

References use the actual E01–E67 and I01–I16 contracts, AR-01–AR-34 resource IDs, TX-01–TX-26, 83 logical database groups and W1–W9. Inclusive ranges below account for all source IDs, including bounded synchronous operations carrying or observing async state. They do not make these operations asynchronous. See [API Contracts Section 4](API_CONTRACTS.md#4-authoritative-34-resource-inventory-and-coverage-matrix) and [Section 7](API_CONTRACTS.md#7-async-workflows-invariants-and-recovery).

### 20.1 API workflow and contract coverage

| Workflow and resource IDs | Existing HTTP and internal contracts | Persistence and async invariant |
| --- | --- | --- |
| W1 Authentication/onboarding (AR-01–AR-07) | E01–E12 auth/profile/preference/consent; E13–E20 privacy, deletion, reporting (W9 also); I01/I14–I16 | TX-01–04 verified single-use OIDC and local authority, choice and report; E10 optional same-lesson preparation, E12 consent downstream effect, E19 committed report with scoped review; E01/E02 not ordinary job. |
| W2 Material intake and processing (AR-08–AR-11, AR-32) | E21–E26, E65–E67, I01/I02/I10 | TX-05–08/11/12 private upload and durable source, verified extraction, current claim, exact FR-011 status. |
| W3 Source/CLO readiness (AR-11–AR-15) | E26–E30, I02/I03/I04/I06/I09 | TX-08/09/12/13 source/location, compatible CLO and owner suitability/equivalence; old dependencies withheld. |
| W4 Teaching, questions and AI (AR-03, AR-14, AR-17–AR-19, AR-33) | E09–E10 override, E30, E32–E40, E65–E67, I04/I05/I09/I11–I13 | TX-10/12/19–21 owner lesson/turn and position/end; all-cap reserve, uncertain transfer reconciliation. |
| W5 Diagnostic, assessment and feedback (AR-15–AR-16, AR-20–AR-24) | E19–E20 reporting, E31, E41–E50, I03/I06/I15 | TX-14–16/18, bounded response/finish and evaluation later if necessary, exact role/exposure/finish membership; no hidden items. |
| W6 Completion and evidence (AR-25–AR-28) | E37/E46 authoritative facts, E51–E55, E47–E48 owner facts; I07/I08/I13 | TX-17/18/21 separate eligible observation/completion/pairs, dirty suppression and recalculation; no broad analytics route. |
| W7 Learner-directed revision (AR-19–AR-20, AR-27) | E33/E38/E41, E54–E56, I05/I06/I07 | TX-10/14/17/18 current eligible suggestion, explicit learner choice and fresh comparable item; no forced path. |
| W8 Accessibility and export (AR-03, AR-05, AR-29–AR-31) | E07–E10, E13–E16, E57–E64, I09/I16/I11–I13 when AI needed | TX-03/12/25 verified equivalence, optional narration and static UTF-8; account export Q-06; current transfer authorization. |
| W9 Delete/recover (AR-06, AR-24, AR-32–AR-34) | E17–E18, E50 retained summary; E65–E67 only when ordinary scope still authorized, I10/I13–I15 | TX-22–24/26 effective denial, protected evidence, per-owner removal, independent charge and restore; no unrestricted operational route. |

### 20.2 Database groups and candidate records

IDs remain those in [Database Requirements Section 4](../database/DATABASE_REQUIREMENTS.md#4-domain-wise-logical-entity-inventory) and [Physical Schema Design Section 4](../database/PHYSICAL_SCHEMA_DESIGN.md#4-logical-inventory-mapping-and-physical-storage-decisions). All 83 logical groups, 234 relationship roles, 109 candidate tables, 363 FKs, 973 proposed enforcement rules (255 row-local checks and 246 unique rules among them), 571 index candidates and 26 transaction cases remain unchanged. Listed physical rules are candidates from the existing catalog, not new DDL or measured implementation proof.

| Logical groups | Existing candidate records/owner | Workflow effect and transaction |
| --- | --- | --- |
| ID-01, ID-02, ID-03, ID-04, ID-05, ID-06, ID-07, ID-08, ID-09, ID-10 | Identity P001–P009 | W1/W9 identity/session/consent, request/report/export, scope decision/fence; TX-01–04/22. |
| DI-01, DI-02, DI-03, DI-04, DI-05, DI-06, DI-07, DI-08, DI-09, DI-10 | DI P010–P020, P077 | W2/W3 private source, extraction, quality and locator, scoped retrieval; TX-05/08/09/11/18. |
| CLO-01, CLO-02, CLO-03, CLO-04, CLO-05, CLO-06, CLO-07 | CLO P021–P033, P108 | W3/W4 canonical revision, objectives, prerequisites/source context and blueprint suitability; TX-09/10/18. |
| T-01, T-02, T-03, T-04, T-05, T-06, T-07 | Teaching P034–P042 | W4/W7 lesson, end/position, override, verified turn/citation and correction; TX-10/12/17/18. |
| A-01, A-02, A-03, A-04, A-05, A-06, A-07, A-08, A-09, A-10, A-11 | Assessment P043–P060 | W3/W5/W7/W9 suitability/exposure, exact responses/finish, evaluation/feedback/correction and inactive summary; TX-14–16/18/22/23. |
| LE-01, LE-02, LE-03, LE-04, LE-05, LE-06, LE-07, LE-08, LE-09 | Evidence P061–P073 | W6/W7 eligible observation, progress, support/choice, pair/report, recalculation and cost associations; TX-17/18/21. |
| AC-01, AC-02, AC-03, AC-04, AC-05, AC-06 | Access P074–P076 and private object refs | W8 verified equivalent text/translation/notation, narration/caption/transcript and export; TX-12/25. |
| INF-01, INF-02 | P078 object_versions, P079 artifact_effects | Exact stage/promote/cleanup and reconcile object, TX-05/11/12/23/25. |
| INF-03 | P080 operations and P109 operation_scope_links | U185 stable semantic key; U247 exact scope/revision/dispatch snapshot; TX-04/05/06/07/12/20. |
| INF-04, INF-05, INF-06 | P081 jobs, P082 job_claims, P083 job_events | U187 stage, U189 generation, U190 single open claim, U192 event disposition; TX-06/07/26. |
| INF-07, INF-08, INF-09 | P084 publication_guards, P085 outbox_events, P086 consumer_effects | U194 owner result, U196 fact/route, U198 destination effect; TX-12/13/18. |
| INF-10 | P087 admission_scopes, P088 job_admissions, P107 admission_policy | U242 stable guard, U200/U201 scopes, U203 per-job allocation; TX-06/07. |
| INF-11, INF-12, INF-13, INF-14 | P089 revocation_receipts, P090 purge_obligations, P091 processor_obligations, P092 backup_runs, P093 run_checks | Independently protected evidence/shadow, exact owner removal and processor/backup coverage; TX-22–24. |
| INF-15 | P094 review_events | Minimal operational/security/review evidence, TX-04/18/26. |
| AI-01, AI-02 | P095 task_bases, P096 policy_guard, P097 caps | Qualified task and typed immutable cap/window U219/C254/C255, complete applicable set, TX-19. |
| AI-03, AI-04 | P098 billing_attempts, P099 reservations, P100 cap_allocations | U222 internal reference, U224 one reservation, U226 one original cap allocation, atomic shared reserve/counters; TX-19/21. |
| AI-05, AI-06 | P101 dispatch_claims, P102 provider_evidence, P109 scope snapshots | U228/U229 authorization, U247 current scope snapshot, U231 evidence key; TX-20–22. |
| AI-07, AI-08 | P103 ledger_events, P104 ledger_evidence, P105 allocation_events, P106 cost_attribution | U245 authority-wide economic effect, U234/235 once per event class, U239 per allocation; cost once, TX-21/17. |

### 20.3 MVP functional requirements

The inclusive ranges below cover 45 FR IDs exactly once as primary workflow mapping. All authoritative names/acceptance criteria remain in PRD, [API Requirements Section 18](API_REQUIREMENTS.md#18-prd-functional-requirement-traceability) and [API Contracts Section 9](API_CONTRACTS.md#9-requirement-journey-and-adr-traceability).

| MVP FRs | Async rule / test families |
| --- | --- |
| FR-001–FR-006 | E01–20 eligibility, app session, choices, consent/export/deletion/report; Sections 4/13/18, T01/T06/T09. |
| FR-007–FR-013 | E21–26/E65–67 actual supported formats, durable private intake, material status, recover/replacement; Sections 3–8/10/11, T01–T03/T08. |
| FR-014–FR-020 | E26–30 validated order/concepts/table/visual alternatives and source revision/quality, withholding/invalidation; Sections 3/11/18, T03/T07/T08. |
| FR-021–FR-023 | E27–30/I03 complete validated CLO and Assessment suitability, exact compatible revision, withdrawal; Sections 7/11, T03/T07. |
| FR-024–FR-030 | E31–40 independent optional diagnostic and verified lesson/turn, context/position, multilingual citations and correction; Sections 3/7/11/12/14, T02/T04/T05/T07/T08. |
| FR-031–FR-033 | E41–48 authoritative issued response/finish and key/rubric feedback, pending/uncertain/invalid; Sections 3/4/11/14, T01/T07/T09. |
| FR-034–FR-035 | E51–56 tentative current supported gaps/revision and fresh reassessment, owner-specific recalculation; Sections 3/11/12, T03/T07. |
| FR-036–FR-040 | E57–61 and all learner status/control paths, verified modality/notation and independent text; Sections 11/14/18/19, T08/T09. |
| FR-041–FR-044 | E37/E46 committed facts, E49–56 topic completion/history/eligible evidence/revision, explicit inactive summary and removal; Sections 3/11/13, T06/T07. |
| FR-045 | E62–64 current authorized complete standalone UTF-8 static export and local copy rights; Sections 10/13/14/18, T06/T08. |

FR-046–FR-049 remain Post-MVP, FR-050–FR-056 Advanced. No future async workflow activated by this document.

### 20.4 Non-functional requirements

| NFR | Async requirement and evidence |
| --- | --- |
| NFR-001 | Accessible status/equivalent content and independently completed real-user tasks; Sections 3/14/18/19, T08. No WCAG claim. |
| NFR-002 | Bounded interaction, progress and durable continuation, eventual measured provisional timing; Sections 5/14/15, T10. |
| NFR-003 | Text-first, interruption/reconnect same durable identity, complete offline static text; Sections 4/14/15, T01/T08. |
| NFR-004 | Durable ack, effect uniqueness, fencing, object and restore recovery; Sections 3–13/16, T01–T06. |
| NFR-005 | Current server-derived scope/ownership/role/exposure, parser/storage/worker and query isolation; Sections 6/7/13/18, T09. |
| NFR-006 | Minimal purpose/consent, scoped external context, telemetry and export; Sections 2/12/13/17/18, T06/T09. |
| NFR-007 | Effective revocation before confirmation, independent receipts and tracked purge/backup, isolated restore; Section 13, T06, Q-06. |
| NFR-008 | Verify reviewed source, objective, rubric, uncertainty, language/quality and accessible output; Sections 3/7/11/12/18, T07/T08 and PRD provisional thresholds. |
| NFR-009 | Untrusted document and prompt injection resistance, restricted task contexts and exposure; Sections 6/12/18, T09. |
| NFR-010 | Pinned revisions, Assessment authority, eligible pair/observation and current withdrawal, separate completion; Sections 7/11/12, T03/T07. |
| NFR-011 | Equivalent English/Hindi/Hinglish instructional meaning, notation and text/audio; Sections 11/14/18, T08. |
| NFR-012 | Minimal protected correlation, failure/queue/usage/cleanup visibility, Section 17, T09/T10. |
| NFR-013 | Atomic INR reserve, unknown exposure, verified single accounting effect and valid separate reporting denominators; Section 12, T04. |
| NFR-014 | Owner boundaries, contracts, transactional downstream intent, compatible revision and deployment; Sections 2/7/11/20, T03/T07/T10. |
| NFR-015 | Actual approved supported AT/device/network combinations and independent equivalent tasks; Sections 14/18/19, T08. |
| NFR-016 | Understandable accessible status/recovery, user-controlled choice, privacy confirmation and safe remediation; Sections 8/9/13/14, T01/T05/T06/T08. |

### 20.5 User journeys

| Journey | Existing workflows and async acceptance |
| --- | --- |
| UJ-01 Registration and onboarding | W1/W9: E01–E20 current single-use login/session, durable settings, privacy/report/recovery. |
| UJ-02 Uploading a PDF | W2/W3: E24–E30/E65–67 actual format, verified source and recoverable material readiness. |
| UJ-03 Uploading PPT/PPTX | W2/W3 same paths; independent genuine format feasibility, ordered locators and safe limitations. |
| UJ-04 Selecting topic and starting lesson | W3–W5 E27–E37/E42–46 optional diagnostic before teaching, skip/unknown and same accepted lesson prep. |
| UJ-05 Asking in-lesson questions | W4 E38–40/E65–67 scoped turn/context/preview only verified result, timeout/duplicate/unknown cost and preserve position. |
| UJ-06 Source-grounded explanations | W3/W4 E28–30/E34/E40 authorized validated references/limits; denied old citation after deletion. |
| UJ-07 Assessment | W5 E41–48 durable response/finish, pending evaluation distinct, current accessible item and safe retry. |
| UJ-08 Receiving feedback | W5/W6 E47–52 verified feedback, uncertain/invalid correction and allowed report, no stale evidence. |
| UJ-09 Identifying gaps and reteaching | W6/W7 E51–56/E33/E41 learner choice and fresh comparable reassessment, eligible support only. |
| UJ-10 Reviewing progress | W6/W9 E49–56/E17–18/E50 current projection/history choice and deletion, no cross-scope resurrection. |
| UJ-11 Blind learner audio-first | W1–W8 applicable routes and E57–61 validated semantic/nonvisual content, accessible controls/status and independent text fallback. |
| UJ-12 Deaf learner text and captions | W4–W8 validated text, transcript/captions and muted assessment path independent of audio. |
| UJ-13 Hindi-preferring learner on English source | W3–W8 equivalent English/Hindi/Hinglish content, original location/notation and compatible assessment/position. |
| UJ-14 Low-connectivity learner with downloaded material | W8/W9 E62–64/E65 complete standalone UTF-8, interrupted transfer recovery, product denial but local copy control. |

### 20.6 ADRs and decision status

All 24 source [ADRs](../architecture/ARCHITECTURE_DECISIONS.md) retain their current status, 20 proposed, 4 deferred, zero accepted.

| ADR | Status | Async dependency |
| --- | --- | --- |
| ADR-001 | proposed | Modular release and web/worker separation; Sections 2/4–6. |
| ADR-002 | proposed | Owner contracts and Assessment/Evidence ownership; Sections 2/7/11. |
| ADR-003 | proposed | Web accessibility/status/reconnect; Sections 14/19. |
| ADR-004 | proposed | Bounded proposed runtime and durable continuation; Sections 4/15. |
| ADR-005 | proposed | PostgreSQL transaction, integrity, role and restore; Sections 4–7/11/16. |
| ADR-006 | proposed | Durable stage, lease/fencing, retries, fairness and dedup; Sections 3–11. |
| ADR-007 | proposed | Private storage, exact current access and reconciliation; Sections 10/11/13. |
| ADR-008 | proposed | Restricted parser and independent PPT/PPTX acceptance; Sections 5/11/18. |
| ADR-009 | proposed | Version, provenance, compatibility and invalidation; Sections 3/7/11. |
| ADR-010 | proposed | Mandatory comparative multilingual retrieval evaluation before selection; Sections 11/12/18. |
| ADR-011 | proposed | Task-specific qualified external AI, verified output, uncertain outcome; Sections 10/12. |
| ADR-012 | proposed | Internal Identity/session, current scoped authority, evaluated database defense; Sections 4/7/13/18. |
| ADR-013 | proposed | Effective revocation, explicit history choice, protected purge/restore, Q-06; Section 13. |
| ADR-014 | proposed | Validated accessible modalities and independent text; Sections 11/18/19. |
| ADR-015 | proposed | Contract, security, expert, real-user and failure evidence; Section 19. |
| ADR-016 | proposed | Restricted parser and candidate runtime packaging; Sections 5/18. |
| ADR-017 | proposed | Hosting/observability, INR and operational recovery evidence; Sections 15–17. |
| ADR-018 | deferred | Dedicated broker/cache only after measured justification, PostgreSQL queue remains proposed; Section 5. |
| ADR-019 | deferred | Vector deployment only after four-way comparative evaluation and isolation/deletion proof. |
| ADR-020 | deferred | Independent services only on measured need; no new service. |
| ADR-021 | deferred | Vendor choice contingent on qualified behavior/terms, no selection. |
| ADR-022 | proposed | Evidence eligibility/withdrawal, FR-041 independent completion and eligible pair; Sections 3/11/12. |
| ADR-023 | proposed | Atomic all-cap INR reserve, distinct attempt/dispatch, verified effects and uncertainty; Section 12. |
| ADR-024 | proposed | Independent restoration history, isolated recovery and compatible rollback; Sections 13/16/19. |

### 20.7 Unresolved questions coverage

The ten open product questions are explicitly tracked in Section 21. All related API authorization/limits and implementation evidence remain dependencies for respective workflows.

## 21. Explicit assumptions, deferred decisions and open questions

The proposed state projection/transaction profile refines existing physical enums and approved API shapes. It does not require new persistent states, schemas, routes, providers or infrastructure. Actual database role setup, selected PostgreSQL/driver/queue library, lock modes or conditional updates, implicit FK/unique waits, stable policy guards, outbox execution and fairness require qualification. U185/U187/U190/U194/U196/U198/U219 and economic effect guards are existing proposed enforcement rules; correctness must be proved under competing transactions and faults. No implemented guarantees asserted.

| ID | Open product decision and required evidence | Async boundary |
| --- | --- | --- |
| Q-01 | Approve STEM subjects/levels and allowed corpus, reviewed source/objective/item fixtures. | DI/CLO/Assessment/Teaching preparation, retrieval and quality gates. |
| Q-02 | Approve exact file/page/slide/expanded bounds, quotas, parser and independent PPT/PPTX spikes, work budgets, queue library and class limits, due/attempt/lease/heartbeat/backoff thresholds. | Intake, admission, worker execution/reclaim, resources/fairness. |
| Q-03 | Approve Hindi/Hinglish scripts, terminology and optional voice, timing/meaning/notation equivalence. | Language representation/narration, localized status/messages. |
| Q-04 | Approve eligibility, identity binding/recovery, shared-device/session and CSRF recent-auth, qualified OIDC provider/profile and narrow access-safe post-account deletion status proof. | Current authority at submit/claim/status/cancel; E18 proof/visibility and lost ack. |
| Q-05 | Approve independent comparable item/pair corpus, valid measurement, rubric/gain/cost threshold and task qualification, maximum billable units/INR/pricing/FX, provider status/idempotent billing, retry/overage policy. | Assessment/Evidence, Spend I11–I13, reserve/settlement/reconciliation and bounded retry. |
| Q-06 | Approve deletion/history policy, active/inactive retention, proposed 30/90-day periods, export/request/replay/audit windows, independent revocation protection/coverage, processor/India processing terms and RTO/RPO/cadence. | Effective denial, protected backup/restore and E18, retained/replayed identities, purge and accounting-only evidence. |
| Q-07 | Approve device/browser/assistive/language/network matrix, real-user evidence and timing/progress/poll thresholds. | Accessible status/reconnect/text/export, measured interactive performance. |
| Q-08 | Approve learner appeals/dispute correction workflow, authorized reviewer/purpose and exposure, replay/manual review authority. | Needs_attention and controlled retry/correction, owner authority. |
| Q-09 | Confirm supported visual/notation boundary, fixture corpus and review/escalation owner. | Source quality and dependent CLO/assessment/evidence withdrawal. |
| Q-10 | Future Post-MVP prioritization without new current API scope. | Future capabilities excluded from async MVP. |

Further implementation qualifications: secure semantic fingerprint/expiry and replay freshness, exact job/lease/heartbeat and next-due semantics, capacity counter reconciliation, object transfer/evidence/cleanup, provider actual status/cancellation/usage and verified removal terms, protected history completeness proof, actual telemetry/runtime role/privacy and restore evidence. Dedicated broker/cache (ADR-018), vector deployment (ADR-019), independent services (ADR-020), vendor commitments (ADR-021) remain deferred. Choose none here. Actual lock behavior, latency, reliability, learning effectiveness, WCAG/security or provider deletion guarantees require implementation and reviewed evidence. API conventions and endpoint contract definitions remain unchanged; future security and acceptance specifications qualify concrete role/exposure, proof and failure-injection suites.

Phase 3.4.4 closes the proposed async workflow design only. Independent review precedes next deliverable and implementation.
