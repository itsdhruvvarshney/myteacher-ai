# MyTeacher AI — Asynchronous Processing Architecture

## 1. Purpose, scope and terminology

This Phase 3.2 specification defines the logical execution, consistency and recovery contracts for long-running MyTeacher AI operations. It refines the proposed PostgreSQL-backed durable processing direction in ADR-006 within the modular monolith of ADR-001, using one backend release with separate web and worker processes. It is a specification for design review and subsequent implementation. Library selection, deployment capacity, numerical policies, database schema, wire contracts and demonstrated feasibility remain open. All 24 ADR statuses and the MVP scope remain unchanged.

Authoritative inputs are the [PRD](../product/PRD.md), [Scope](../product/SCOPE.md), [User Journeys](../product/USER_JOURNEYS.md), [Architecture Principles](ARCHITECTURE_PRINCIPLES.md), [Technology Stack Evaluation](TECH_STACK_EVALUATION.md), [Decision Register](ARCHITECTURE_DECISIONS.md), [System Architecture](SYSTEM_ARCHITECTURE.md), [Component Design](COMPONENT_DESIGN.md) and [Data Flow](DATA_FLOW.md). The execution model elaborates their durable work, spending, revocation, accessible status and recovery contracts.

| Term | Meaning and authority |
| --- | --- |
| Logical operation | Stable identity of a learner or authorized system intent, bound to its owner, purpose, immutable input semantics and relevant revisions. Business outcome is recorded by its owning domain. |
| Job | Durable technical work unit for an operation or its dependent stage. Shared execution infrastructure tracks eligibility, schedule, attempts and terminal disposition. Several jobs may contribute to one operation. |
| Claim | Temporary exclusive execution authority for a job, identified by its lease generation and claimant identity. Expiry or fencing ends publication authority. |
| Billing attempt | Internal identity of one potentially billable external request with frozen request terms, maximum INR exposure and a separate external dispatch claim. Persist the application-generated correlation reference before dispatch. Record any provider-assigned request or operation identifier when the provider makes it available. |
| Publication | Transactional commitment of validated owner result, current references and downstream intent. It makes an eligible result available to authorized consumers. |
| Fact | Committed owner statement about a business event or revision. Consumers identify and deduplicate facts and verify current applicability. |
| Outcome unknown | External acceptance or cost cannot yet be proven. It is a distinct reconciliation condition with outstanding charge exposure. |
| Revocation | Identity-authorized deletion decision and effective access fence. Protected independent evidence and owner purge work establish lifecycle enforcement and recovery coverage. |

Accepted jobs are delivered at least once until a terminal disposition. The application guarantees one authoritative logical result for an unchanged operation identity through transactional publication and consumer deduplication. External processing may occur more than once under authorized retry or ambiguous external acceptance. Billing reconciliation is a separate obligation.

## 2. Operations requiring asynchronous execution

Use the workflow numbers W1–W9 in [Data Flow](DATA_FLOW.md) as the business context. Each row identifies the durable work when execution extends beyond bounded request processing. Independent stages may be resumed from validated committed checkpoints. A downstream stage becomes eligible only after its prerequisites pass their owner gates.

| Work and flow | Owning domain and committed input | Publication or terminal outcome |
| --- | --- | --- |
| Account data access/export, privacy follow-up (W1, W9) | Identity, confirmed request and scope. Application coordinates owner contributions. | Authorized versioned export or status, expiry and removal governed by approved policy. |
| File validation and extraction (W2) | Document Intelligence, accepted original private object and material identity/revision/permission. | Validated extraction, quality states, original locators and usable spans, or accessible remediation. Genuine PDF, PPT, PPTX and UTF-8 TXT are separately gated. |
| Topic/CLO and blueprint preparation or reprocessing (W3) | CLO Engine with current extraction and Assessment's item/blueprint suitability contract. | Versioned canonical topic with eligible objectives and dependencies. Unsupported or uncertain sections are withheld. |
| Lesson preparation, contextual tutoring and correction (W4, W7) | Teaching, owned lesson/question/revision, current authorized CLO, language and allowed context. | Verified lesson or response, source locations, explicit limits or failure. Maintain confirmed position and prior authorized material. |
| Item preparation, assessment evaluation and feedback (W5) | Assessment, compatible objectives, issued item/key/rubric versions and accepted attempt or response. | Validated item set, authoritative evaluation or explicit uncertainty/invalidation, and feedback with provenance. Protect held-back items and answers. |
| Evidence propagation, correction and learning-cycle measurement (W6, W7) | Learning Evidence, committed current Assessment facts, Teaching lesson-end facts, CLO compatibility and Identity access scope. | Rebuilt eligible observations, progress, gap suggestions, measurement pairs and recommendations, with withdrawn dependencies excluded. |
| Accessibility transformations, timed narration and static export (W8) | Accessibility Layer using owner-approved exact content revision. Domain owners validate educational equivalence. | Authorized equivalent representation or standalone UTF-8 lesson export. Keep independent validated text access. |
| Material/history/account retirement, recalculation and purge (W9) | Identity decision, independent revocation evidence and owner-specific removal scope. Shared recovery coordination tracks propagation. | Each owner retires/purges its records, including objects, downstream artifacts and permitted processor requests. Progress and physical evidence remain separately tracked. |
| Reconciliation and authorized recovery (W2–W9) | Shared infrastructure with narrowly scoped authority, committed operation/owner references, revocations, billing and restoration evidence. | Resolve incomplete staging, dispatch, fact delivery, charge, purge or recovery. Owner contracts perform any business writes. |

No background job can make an ineligible source usable, change an Assessment-owned fact by writing a projection, override a retained-history choice, or invoke optional future capabilities. Scheduled operational maintenance is subject to approved purpose and lifecycle rules.

## 3. Synchronous versus asynchronous execution boundaries

The web application coordinates authentication, current authorization, bounded validation, admission, owner reads and short transactional mutations. Provider authentication remains separate from app authorization. OIDC state, nonce, PKCE, callback/redirect validation, issuer/audience verification, rotated/revocable app sessions, CSRF protection and shared-device logout follow [System Architecture's authentication integration](SYSTEM_ARCHITECTURE.md#54-authentication-ai-and-infrastructure-integration). Workers use scoped internal authority and never inherit browser credentials.

| Operation boundary | Synchronous commitment | Durable continuation |
| --- | --- | --- |
| Profile, language, preferences, consent, rename and status | Verify current authorization, commit owner mutation or return bounded current view. | Schedule downstream invalidation or export where applicable. A preference change preserves progress. |
| Upload | Validate permission, admit workload, complete private staging and confirm durable file/metadata/intent before acceptance. | Restricted processing and quality-gated publication. An incomplete transfer remains unaccepted. |
| Lesson, question, export or modality request | Read verified existing compatible artifact or durably accept a new logical request. A bounded interactive wait may return a committed result. | Continue the same operation after disconnect or request wait expiry. Use the same claims, reservations and publication gate even if the web role performs permitted bounded external work. |
| Assessment | Commit response/attempt submission or explicit finish. Deterministic bounded MCQ scoring may commit with its owner context. | Defer long item generation, rubric-based evaluation and feedback. A confirmed submission is distinct from pending evaluation. |
| Deletion | Resolve scope and choice, durably record independent revocation and enforce immediate current denial before confirmation. | Reconciliation, purge and recalculation may continue after confirmation. |

No request or claim holds a database lock while uploading, parsing, synthesizing, waiting for an external model or promoting objects. Web request deadlines bound waiting for the caller. They do not define whether durable accepted work should be cancelled. A disconnected learner can later recover the same operation when authorized. Synchronous and asynchronous execution invoke the same application orchestration and owner contracts. Losing the database authority prevents protected reads, changes, claim, dispatch and publication.

## 4. Durable operation acceptance and acknowledgement

1. The client creates a stable logical operation identity before first submission. Internal originating facts produce deterministic dependent identities from authorized parent intent and stage. The application authenticates the learner or internal purpose and resolves current owner, authorization, permitted action, dependency revision and deletion fence.
2. Validate immutable submission semantics and available prerequisites, perform bounded admission, and stage required original bytes privately using a stable candidate reference. Invalid or conflicting requests return actionable errors. Expensive validation remains in the reserved restricted execution path.
3. In one PostgreSQL transaction, recheck scope, versions, deletion state and applicable admission counters, commit the owner business intent and technical job enqueue or a transactional outbox record for bounded later dispatch. A staged upload must have verified durable private bytes matching the intended reference before this transaction is acknowledged. Duplicate acceptance returns the existing owner outcome. If admission fails, no successful business acceptance or partial enqueue is committed.
4. Acknowledge only after a successful durable commit is confirmed. Return owner-visible acceptance/status and a recoverable operation identity. Acceptance indicates persisted intent, and validated publication is separately reported. Failure before commit can be retried safely with the same identity while inputs and authority remain valid.
5. If commit acknowledgement, HTTP response or browser connection is lost, recover the authoritative operation by identity under current authorization. If the business intent exists, join it and return its current status/result. If durable absence is established, attempt the same acceptance again within applicable scope and capacity. If state is inaccessible or indeterminate, report unavailable/pending confirmation and refrain from issuing duplicate work. A deletion decision may have succeeded even when the confirmation response was lost, and reconciliation uses its stable decision identity without revealing revoked content.

An outbox, if needed for the chosen PostgreSQL job library, is transactional with the owner mutation and is durably scanned with its own deduplicated handoff. It remains within the same deployment and persistence direction. No volatile in-process callback is the only record of confirmed work. Acknowledged work survives ordinary web or worker restart with intact persistence. Disaster recovery remains subject to agreed and tested objectives, independent revocation history and compatible restoration (ADR-024).

## 5. Logical operation identity and idempotency

| Logical identity | Uniqueness and reuse rule |
| --- | --- |
| Learner submission/operation | Owner scope, action and stable identifier. Bind immutable semantic input, material/attempt/conversation and required version context. Same identity and equivalent authorized input recovers prior state. Reject conflicting content or scope rebinding. |
| Job/stage | Originating operation or fact plus intended processing stage, relevant revision and approved dependency set. A duplicate enqueue must refer to the same logical work or its known disposition. |
| Claim | Job plus monotonic lease generation and claimant identity. Each new claim has distinct execution authority. Renew only while current. Old claims cannot publish, finalize or schedule dependent work. |
| Billing attempt | Operation and task with distinct internal attempt identity, application-generated correlation reference, provider/model/pricing version, input limits/modality, cap scope and recorded dispatch intent. Persist the internal reference before dispatch and use it as a client-supplied idempotency reference only where qualified provider support permits. Record provider-assigned request/operation identifiers separately when returned or otherwise made available. Reservation retries reuse the internal attempt identity only for the same immutable terms. Additional potential charges require another identity and reservation. |
| Published result and fact | Owner, logical operation/result kind and intended input/result revision, with a unique logical result guard fixed before competing execution. A generated candidate revision cannot create a second logical publication key. Derived effects bind consumer, source fact identity and applicable revision. Revisions are explicitly superseded. |
| Deletion decision and purge work | Identity-confirmed deletion decision and protected sequence, scoped owner effect and exact affected object/artifact version where applicable. Duplicate work can confirm progress and continue convergence without changing the decision. |

IDs are opaque and ownership is always derived and checked on the server. Storage references, billing IDs and correlation values are not bearer authorization. Distinct learner questions, assessment attempts and choices receive distinct identifiers even when their material or wording matches. A changed semantic input or source revision creates a new logical operation or explicit owner revision. A technical retry of unchanged input preserves operation identity, with fresh claims and separately authorized billing attempts when needed. A retry after cancellation or revocation is refused. Preserve deduplication metadata for the approved replay and restore horizon under Q-06, subject to minimization and deletion. Never retain deleted payloads merely to support deduplication.

## 6. Job lifecycle and state-transition model

The following are conceptual job states and guarded transitions. Physical encoding remains downstream. A job's technical state, owner business status, external billing state, artifact readiness and physical purge progress are independently tracked. Terminal job states do not settle charges or authorize artifact access. Multiple dependent jobs may contribute to one material or lesson. No successful terminal job is sufficient to mark a material ready unless its owner gate is satisfied.

| State | Meaning | Permitted transition and guard |
| --- | --- | --- |
| Queued | Durable accepted job with prerequisite or schedule eligibility evaluated at claim. | Claim transaction to leased if due, admitted, current and authorized. Cancellation, supersession or revocation fences queued work. |
| Leased | A current claim generation has execution authority within its lease. | Running is an execution marker under the same claim. Expired or revoked lease loses authority. |
| Running | Scoped bounded execution, with candidates staged privately. | Renew under current generation, publish under final gate, defer for confirmed retry, fail, cancel or supersede. If an external dispatch might have been accepted, require reconciliation before any approved further execution. |
| Retry waiting | Confirmed transient failure or safe unapplied work with next eligible time and bounded retry policy. | Claim only after due time and refreshed prerequisites/authorization/budget. Terminal on policy exhaustion. |
| Reconciliation required | External outcome, commit, candidate or other execution result uncertain. | Reconcile against authoritative state with separately claimed scoped work. Recover committed owner result, resume demonstrably safe work, require review or fail after allowed resolution. Outstanding charge reconciliation remains independently active. |
| Needs attention | Authorized review, input replacement, unavailable prerequisites or unresolved policy needed. | Approved same-input recovery if revalidated and not cancelled/revoked, or explicit new revision. Otherwise remain blocked or terminally fail. |
| Succeeded | Owner publication or specified technical effect durably committed and result guard satisfied. | Terminal for this job identity. Duplicate delivery returns existing effect. Correction/invalidation is a distinct owner fact and dependent operation. |
| Failed | Permanent failure, or bounded recoverable retries exhausted, with safe reason and allowable next actions. | Terminal for automatic scheduling. Explicit authorized replay may reopen safe work under the same logical result key and new generation, with reason and verified prerequisites. |
| Cancelled | Accepted cancellation fences new claims and late publication. | Terminal for cancelled work. Cleanup and cost reconciliation remain separate jobs. |
| Superseded | Owner has withdrawn applicability of this work due to a new revision/invalidation. | Terminal for obsolete work. Current owner may authorize new revision and retirement/recalculation. |
| Revoked | Identity deletion bars ordinary claims, reads, dispatch and publication. | Terminal for ordinary work. Only narrowly scoped removal, reconciliation and required accounting can proceed. |

Claim expiry is a fencing event, followed by a recovery decision based on durable publication and dispatch state. It does not prove failure before an external call. If a claim is reclaimed, the next generation must inspect confirmed owner effects and dispatch intent before selecting safe continuation. Terminal transitions are conditional on expected generation and current state, except an authorized independent cancellation/revocation fence, which takes precedence. The reconciler can resolve durable facts using its own current scoped authority. An obsolete worker cannot settle owner status through a late acknowledgement.

### 6.1 Learner-visible status projection

| Product state | Meaning and next action |
| --- | --- |
| Queued / pending | Accepted and waiting, including deferred safe retry or dependent work. Show durable acceptance and current stage. |
| Processing | Authorized preparation or evaluation under way. Preserve available confirmed lesson, response, position and text. Avoid fabricated progress or completion estimates. |
| Ready | Current owner-approved usable artifact or verified result. Material may expose only individually confirmed usable topics. |
| Needs attention / recoverable | Uncertain result, unsupported portion, review or safe retry/replacement action. Explain source-quality limits and any independently usable content. Uncertain billing details remain minimized and do not imply learner error. |
| Failed | Permanent error or automatic recovery exhausted. Provide safe reason and permitted retry/replacement/report route. No duplicate ready artifact on retry. |
| Cancelled / superseded | Present cancellation or obsolete status where the learner remains authorized. Allow a separate valid new action when permitted. Deletion blocks old content and exposes only permitted deletion status. |
| Unavailable / disconnected | Current authority or dependency cannot be reached. Explain what is pending confirmation and how to reconnect. Existing authorized independent content or previously downloaded text remains usable where applicable. |

FR-011 material statuses remain queued, processing, ready, needs attention and failed. The additional labels describe other operations, cancellation and connectivity without changing that contract. Announce meaningful status transitions with semantic structure, screen-reader-compatible live status, predictable focus and keyboard-operable retry/cancel/report controls. Retain pending state across navigation through authorized durable queries. Avoid repeated disruptive announcements on every poll or lease renewal. English, Hindi and Hinglish labels and remediation preserve consistent meanings. Optional audio never becomes the only cue. A pending, unavailable, uncertain or skipped assessment does not imply incorrect learning, a gap or mastery. Confirmation of submission and topic completion follow their business rules.

## 7. Job claiming, leases, lease expiry and stale-worker fencing

The PostgreSQL-backed scheduler must support an atomic claim and conditional update. The queue-library evaluation must establish that selection, eligibility, generation advance, lease grant and required admission accounting are consistent across competing workers. A short transaction selects due, authorized and eligible work under the class policy, checks expected status and prerequisite scope, advances the generation and records lease expiry using a consistent database-authoritative time basis. Evaluate transactional row locking and conditional claims. The concrete SQL and library choice remain open. Commit and confirm claim before beginning execution.

Each claim carries only opaque operation/job and scoped owner/resource/purpose/revision context. Application orchestration rechecks current domain scope and revocation at claim, before protected reads or external transfer, and at publication. A worker may renew with a conditional transaction if its claim remains current, unexpired, allowed and not fenced. Renewals and release cannot change another generation's claim. Database unavailability or ambiguous renewal means the worker cannot establish continuing authority. Stop new side effects, terminate local work where feasible, and leave candidates inaccessible until reconciliation. Long processing must tolerate bounded interruptions and observe cancellation checks.

Publication uses one short transaction which serializes against competing publication, revocation and supersession. It verifies live claim generation and expiry, still-current cancellation and revocation fences, current scope, revisions and required owner gates, then conditionally commits the unique result and downstream intent. The final checks and write must share a consistent transaction boundary. If another transaction cancels, deletes or advances the generation first, the publication fails. If publication commits first, a later revocation immediately denies access and the owner retires/purges it. A check performed only when execution started cannot authorize a later write or read.

If a worker disappears, a new claimant or reconciliation task recovers the job after expiry. The earlier generation cannot renew, finalize, attach an object, schedule a dependent stage or mark failure on the new claimant's behalf. Reconciliation examines committed result, staged bytes, external dispatch intent and charge state. Where possible acceptance occurred, it resolves that state under Section 12 before additional billable work. A late returned provider result may be considered by a current authorized reconciliation claim after validation, compatible scope and version checks. The obsolete worker never publishes it. Explicit owner correction or invalidation creates new facts, including when the earlier valid result was already published.

## 8. Worker execution and resource isolation

1. Start compatible separate worker processes from the same proposed backend release. Check schema, job payload, artifact, policy, task/model and deployment compatibility. Stop or drain incompatible work before migration or rollback. Shared technical infrastructure provides claims, private object access, task adapters, spending and recovery under application orchestration.
2. Resolve the operation by its authorized scoped identifiers. Invoke the owning domain contracts for reads, preparation, validation and writes. The application supplies typed owner outputs and coordinates transactions across domains. Workers cannot write another owner's records directly, bypass application coordination, import foreign implementations or use a privileged maintenance role for ordinary learning work. Identity provides authority, Accessibility provides representation and checks, and owning domains retain educational decisions.
3. Every untrusted file decoder, signature/format probe, archive inspector, parser, conversion and converted-output parser runs in a restricted execution boundary. Deny network/external references, macros and scripts, application secrets and ambient storage access. Supply read-only private inputs, disposable scoped scratch, bounded outputs, and approved CPU, memory, wall-time, file count, nesting, expansion bytes and ratio limits. Terminate excess or cancelled processing where possible. Clean scratch on completion/error and reconcile crash remnants. Test genuine legacy PPT and PPTX independently alongside PDF and TXT. No readiness on partial or unsupported content without independent validated objectives.
4. For AI work construct only currently authorized task-specific context from verified spans, allowed preferences, eligible evidence and appropriate items/rubrics. Minimize transfer, restrict retrieval by owner and current versions, treat file content as untrusted data, and keep undisclosed assessment answers out of learner/teaching context. Qualified external requests use the shared atomic INR authority and dispatch claim before transmission. Domain owner and Accessibility checks gate publication. No unapproved model, data processor or failover transfer.
5. Stage artifacts in private scope with exact generation and object version references. Release execution resources in all termination paths. The owner result transaction must pass the gate in Section 14. Observability records minimized identifiers and reasons, without private content, tokens, secrets or disability data.

PostgreSQL connections, object traffic, restricted execution capacity and external-call concurrency are independent resource constraints. Worker processes use non-owner database runtime roles without row-policy bypass, transaction-scoped owner context cleared on pool reuse, and narrowly scoped object/processor authority. Purge maintenance authority survives user revocation only for authorized removal/recovery, not educational use. A single deployment host can still create shared failure modes.

## 9. Queue priorities, fairness and workload admission

ADR-006 requires reserved capacity for purge and interactive assessment, fair learner rotation within each work class and aging of waiting batch work. Apply class eligibility and per-owner/global quotas at acceptance and scheduling. The following class definitions are proposed logical policy, with relative isolation requirements inherited from the foundation. Service weights, thresholds, priority scheduling implementation and sizing require review.

| Work class | Scheduling and isolation responsibility |
| --- | --- |
| Revocation propagation, purge and required recovery | Maintain protected capacity and deadline visibility independent of discretionary generation. Identity decisions and immediate access fences occur synchronously. Purge task retries use removal-only authority. |
| Interactive assessment and bounded learning continuation | Reserve assessment capacity so processing bursts cannot starve accepted learner submissions/evaluations. Short interactive teaching and learner-directed continuation have appropriately bounded admission and real-time status. |
| Batch document/CLO work and reprocessing | Constrain CPU, memory, conversion slots, queued bytes, expansion and connections. Rotate learners and age admitted work so a single large upload or heavy learner does not indefinitely defer others. |
| Optional representations, exports, recalculation and maintenance | Bound synthesis/export and maintenance separately where their resource demands differ. Prioritize eligible evidence withdrawal/recompute and required privacy work over discretionary generation, with current read-time suppression. Reflect pending work and keep independent validated text available. |

The scheduler must apply fair selection among eligible owners within a class and bounded progress for waiting batch work, including recovery traffic. Reserved capacity is protected from discretionary borrow if borrowing would prevent its required service. Distribute attention to large and small learners through measured scheduling, avoid repeatedly retrying one hot failure, and account for actual queued jobs and bytes, active conversions, database pool consumption, provider calls and unsettled spend. Purge and critical reconciliation remain protected even when AI budget caps are exhausted. An advisory learner estimate or cached count cannot grant excess transactional admission.

Enforce backpressure before accepting more work than the approved learner/global capacity. On ordinary admission rejection, preserve prior authorized state, clearly explain temporary capacity or configured limit, and provide suitable retry or replacement. Already accepted work cannot be silently discarded when capacity changes. Record waiting state and schedule it under current constraints. Deletion revocation is not discretionary intake. Its scope and durable decision must be enforced before confirmation even during busy processing. Do not report purge complete when its capacity is delayed.

Compare Procrastinate, PGQueuer, and custom PostgreSQL claims only if needed against the [queue evaluation matrix](TECH_STACK_EVALUATION.md#queue-candidates-and-failure-tests), including the foundation's managed lightweight queue comparison as an evidence exercise. Current proposed runtime remains PostgreSQL-backed. Dedicated brokers/caches and independent services remain deferred under ADR-018/020. Evaluate measured queue age by class, class throughput, claim contention, connections, ownership fairness, bounded progress, recovery and INR impact before choosing a library/mechanism and approved limits through Q-02/Q-05.

## 10. Retry policies, backoff and terminal failures

Record a safe classification, attempt context, elapsed window, next eligible time, approved retry policy/version, current dependencies and charge exposure. Use capped exponential backoff with jitter and qualified provider retry guidance for confirmed transient failures, within approved attempt, elapsed-time, resource and spend ceilings. Persist scheduling state to survive restart. The actual values and failure classifications by qualified processor require review. Avoid automatic repeats of ambiguous commits or external acceptance.

| Failure classification | Required action |
| --- | --- |
| Confirmed pre-acceptance transient (e.g. known local unavailable dependency) | Durable delay/retry after readiness, current claim, version, scope and budget checks. If no external transfer occurred, reuse valid safe reservation/attempt according to its recorded state or release it once when proven unused. |
| Permanent unsupported, malformed, unsafe or invalid input | Stop automatic retry. Quarantine or purge candidate according to policy, record safe learner remediation and source quality limitations. Replacement or changed content starts an explicit new operation/revision. |
| Incompatible, superseded, cancelled or revoked input | Fence and retire obsolete work. No ordinary retry. Explicit owner correction/new revision only when permitted. Deleted scope remains inaccessible. |
| Verified external negative outcome | Follow documented provider semantics and bounded approved retry policy. A new billable attempt requires independent reservation. Settle/release confirmed earlier charge once. |
| Possible dispatch, unknown charge or ambiguous commit | Hold exposure and reconcile durable state. Do not convert timeout or process loss into automatic redelivery of a paid call. See Sections 12–13. |
| Confirmed owner validation or accessibility failure | Withhold candidate, preserve available equivalently accessible verified content, expose limitation or needs attention. A permitted revised validation/generation requires current owner authorization and budget checks. |
| Retry ceiling reached or unresolvable technical failure | Terminal failed or needs attention per whether authorized review can resolve it. Surface recovery/report instructions. Reconciliation of outstanding physical cleanup or cost remains tracked and escalated. |

Controlled replay of a technically failed unchanged operation requires current authority, a recorded reason, version/prerequisite validation, deduplication, an eligible new claim generation and current budget/admission checks. A replay recovers any already committed owner result before new work. Distinct new inputs use new operation/revision identities. Cancelled, superseded and revoked work cannot be replayed as ordinary failure recovery. Required purge reconciliation remains pending or escalated until removal evidence is established. Authorized recovery of failed purge tasks must not alter deletion authorization or reopen access.

## 11. Cancellation and superseded operations

Application orchestration authorizes a cancellation against current operation scope and resolves whether it is still cancellable. Within a short transaction establish the cancellation fence and disposition for queued/current work, serialized with publication and claim transitions. A current or future normal claim cannot publish after that fence. Cancellation is effective even when a running parser or provider cannot be interrupted immediately. Ask supported execution/processor runtimes to stop, isolate late bytes, and reconcile possible charges and cleanup separately. Do not release uncertain reservations simply because the learner cancels.

If publication won the transaction race, return the already committed authorized outcome under the current owner contract. A later withdrawal or deletion uses an explicit domain/Identity decision. Do not quietly reverse a valid submitted assessment, confirmed completion or accepted deletion via job cancellation. A disconnect is not a cancellation. Cancellation of one request does not remove independent jobs or material owned by another scope.

On source or CLO revision, parser correction, assessment invalidation or meaning-changing presentation change, the owner publishes an explicit new revision/withdrawal and application suppresses affected stale results at current reads and publication. Advance applicable generation/fence or mark dependent jobs superseded. Compatible unchanged dependency versions may be reused only after owner checks. A new revision requires a new logical work key. Preserve available authorized historical attempt context under PRD lifecycle policy. Withdrawal removes dependent evidence and causes recalculation without reversing valid completion solely due to withdrawal (ADR-022). Deletion takes precedence over every cancellation, supersession and replay route.

## 12. External AI dispatch, spending reservation and uncertain outcomes

The shared authority in [Technology Stack Evaluation](TECH_STACK_EVALUATION.md#atomic-ai-budget-reservation), SA-02 in [System Architecture](SYSTEM_ARCHITECTURE.md#82-retry-cancellation-publication-and-spending-boundaries) and ADR-023 governs every potentially billable AI call in web and worker execution. Task adapters use the foundation's six task contracts, pinned qualified model/prompt/task versions, scoped input/output verification and restricted context. Retrieval selection remains conditional on mandatory lexical, translated lexical, multilingual vector and hybrid comparative evaluation (ADR-010/019). No provider, model, price or rate is selected here.

### 12.1 Maximum cost and atomic admission

Construct permitted request and conservative maximum INR bound before dispatch. Count or bound all billable inputs, including prompt, authorized context and overhead. Enforce output limits and account for other billable reasoning/modality quantities. Capture qualified provider/model/pricing version, effective schedule and currency, unit rates, fixed/minimum charges, billing increments, taxes/fees and approved uncertainty allowances. Use a dated approved conservative FX conversion where necessary, round upward and avoid relying on unverified discounts or expected short answers. If request terms or defensible maximum are missing/stale, block dispatch. Changes to billable terms require a new billing attempt and updated reservation.

For every applicable cap, require settled actual charges + outstanding reservations (including uncertain exposure) + candidate maximum ≤ current approved cap. Reserve all operation, learner, pilot cohort and other approved caps together in one short transaction. Serialize concurrent admissions and settlements using consistent ordered row locks or equivalent conditional updates in the same transaction, to be evaluated. Roll back all updates if a single cap check or transaction fails. The one reservation counts against each applicable cap while representing a single expenditure in reporting. A web call and a worker call sharing balance cannot both consume the same available amount. With a hypothetical ₹100 balance and concurrent ₹60/₹50 requests, at most one admission succeeds under that balance until capacity changes. These numbers illustrate the invariant only.

Bind the unique reservation to immutable billing attempt terms. Recover the same reservation after duplicate or ambiguous acknowledgement and reject scope/terms conflict. A failed or unresolved commit prevents dispatch. Only a confirmed active covering reservation can authorize initial dispatch. A settled or released reservation cannot authorize another call. Budget exhaustion pauses discretionary generation/retries and retains confirmed authorized work and independent protected removal capacity.

### 12.2 Dispatch boundary and billing-attempt state

The pre-dispatch operation reference required by the architecture foundation is an application-generated correlation reference bound to the internal billing-attempt identity and durable dispatch intent. It exists independently of the provider and can serve as a client-supplied idempotency key only when that behavior is documented, qualified and approved. Provider-assigned request or operation identifiers are recorded and associated with the internal attempt when returned or otherwise made available, including during later reconciliation. Provider qualification must establish which references the provider accepts or returns, when they become available, how status can be resolved and whether replay deduplicates both execution and billing. Provider-assigned identifiers and client-supplied idempotency support are not assumed to be available before acceptance.

**Dispatch and revocation ordering.** The commit of the unique, one-time dispatch-authorization transaction is the logical linearization point for external dispatch initiation. Serialize this transaction against Identity's effective deletion revocation for the same scope, using the current transactional authorization fence. Check the active reservation, current lease, scope, revisions and cancellation within that transaction, as close to network initiation as possible.

- If deletion revocation commits first, dispatch authorization must fail. No new external request may be initiated for the revoked operation.
- If dispatch authorization commits first, treat the attempt as in flight for lifecycle purposes from that commit, even if transport initiation is still pending. After revocation, prevent further transfer where possible, reject educational publication and reconcile actual or uncertain charges. An existing dispatch claim alone grants no permission to start a new network transfer after revocation. Recheck current authorization immediately before starting transport and stop if revocation or loss of authority is detected. No caller may reuse the one-time authorization for a later transfer.
- Distinguish a request demonstrably not yet handed to the transport from one already initiated or whose initiation cannot be established. If revocation intervenes before a demonstrably uninitiated transfer, suppress the send and reconcile unused exposure on verified evidence. If initiation occurred or remains ambiguous, request supported cancellation where feasible and reconcile possible acceptance and charges. A status query or processor removal request under separate scoped reconciliation authority is permitted when required by the lifecycle policy. It cannot initiate a new educational request or replay revoked work.
- Release database locks before network I/O. PostgreSQL orders authorization and revocation commits. It cannot atomically order the external network handoff with those commits. If revocation races with the physical handoff after dispatch authorization won the transaction ordering, apply the in-flight lifecycle rules and preserve uncertainty until resolved. A crash between committed intent and send remains potentially accepted unless demonstrably unsent.

| Logical state | Guard and permitted effect |
| --- | --- |
| Unreserved | No external call. Complete qualified request terms and atomic admission. |
| Reserved | Confirmed active reservation. In the short dispatch-authorization transaction verify current scope/versions, job claim and reservation terms, claim one-time external dispatch authority and persist the internal attempt, application-generated correlation reference and dispatch intent before send. Serialize authorization against revocation and cancellation under the ordering rule above. Concurrent observers recover the existing outcome. A failed or ambiguous authorization commit blocks sending until authority is established. |
| Dispatch claimed / in flight | For lifecycle purposes, in flight from the confirmed dispatch-authorization commit. Track whether transport is demonstrably uninitiated, initiated or uncertain. Release locks before transport and recheck current authorization/cancellation, claim and bounded request immediately prior to initiation. A revoked or lost claim stops any uninitiated send and further transfer where possible. Persist verified response/status evidence and any available provider-assigned identifier using current scoped reconciliation authority. If initiation is uncertain, apply outcome-unknown rules. |
| Outcome unknown | Possible acceptance or missing usage/charge evidence. Keep outstanding reservation counted once, do not send independent duplicate requests. Query status using qualified available references, or use documented idempotent replay only under proven compatible billing semantics and renewed current authorization. Revoked educational work cannot be replayed. |
| Confirmed unused/nonbillable | Authority verifies unused exposure and atomically releases it once, or retains the active reservation for a demonstrably safe retry before dispatch. A released reservation cannot dispatch. |
| Settled | Record uniquely identified verified actual charge, replace outstanding amount with actual cost and release unused balance atomically across all applicable caps. Duplicate/late settlement and release are idempotent. |
| Disputed/adjustment | Account verified subsequent billing difference once using unique adjustment evidence. Keep unresolved exposure and escalate discrepancies. If actual cost exceeds reserved maximum, record actual expenditure and suspend new dispatch against breached caps/unreliable pricing until reviewed. |

External dispatch cannot be made atomic with a database commit. Record intent before transfer, treat ambiguous send as unknown and restrict transport retries to documented idempotency and billing behavior. A lease renewal or retry does not grant additional billing authority. Concurrent reconciliation and settlement/release must serialize on reservation state and all relevant caps. If a provider status or reliable idempotent replay is unavailable, retain unresolved exposure and require authorized budget/operations review before any possible repeat billing. A reviewed additional potentially billed attempt receives a distinct identity and full atomic reservation with the earlier exposure retained. Record approval reason and reconcile both eventual charges. Missing or delayed usage reports never establish zero cost. Cancel, deletion or stale response blocks educational publication even if provider charge is real. Track the minimal cost/removal evidence permitted by lifecycle policy.

Provider output is an untrusted candidate until the owner verifies task schema, meaning, source grounding, accessibility, revision and current eligibility. Assessment rubric/keys and results remain authoritative within Assessment. A successful external call or charge does not imply business publication. Local admission, unique claims, idempotent accounting and publication controls cannot guarantee prevention of independent external double billing.

## 13. Object storage coordination and reconciliation

PostgreSQL is authoritative for committed owner references, accepted work, state and publication. Private object storage holds bytes under exact versioned identities. A candidate's existence or successful promotion cannot grant product access. Application mediates every product read under current scope, revocation, owner publication and version checks. Use private quarantine/staging and authorized promotion of validated outputs. The store, object access mechanism and reconciliation controls must pass ADR-007, ADR-008, ADR-013 and SA-03 in [System Architecture's persistence design](SYSTEM_ARCHITECTURE.md#53-transactional-persistence-and-object-storage) and [Data Flow's object reconciliation](DATA_FLOW.md#42-objectdatabase-reconciliation-sa-03).

| Failure / race | Authoritative observation and recovery |
| --- | --- |
| Upload bytes succeed, DB acceptance fails or commit response is lost | Recover owner intent by stable operation and exact object reference. If committed, return same accepted state and dispatch via durable intent. If absence is proven and stage bytes match current permitted request, resume acceptance. Otherwise privately reclaim orphan after concurrency-safe reference check. Ambiguous acceptance stays inaccessible and unconfirmed. |
| Accepted job commits, worker dies before or during processing | Existing intent remains authoritative. After lease expiry reclaim with advanced generation. Inspect confirmed owner publication, candidate bytes and dispatch intent. Resume safe stages, reconcile unknown external work, never create a second material entry. |
| Candidate stage or promotion interrupted | Record intended exact private reference and relevant operation/revision before side effect. Verify existence, integrity, scope and integrity/validation basis. Reuse matching recoverable bytes if current and authorized, or stage another private candidate and reclaim obsolete bytes. A partial/deformed byte set cannot be published. |
| Promotion succeeds but publication fails or acknowledgement is lost | Query authoritative result and downstream intent. If committed, verify exact referenced bytes. Otherwise current claim may use already verified matching promoted bytes under the final gate, or reconcile as private orphan. Presence of promoted bytes alone remains inaccessible. Do not roll back a confirmed owner result on lost response. |
| Deletion during stage/promotion or stale worker returns | Current protected revocation and owner fence control. Suppress all reads/attachment/publication. Cancel/fence normal work, reconcile late exact object versions, temporary files and external charge/removal. Prevent delayed cleanup from resurrecting references. |
| Duplicate or delayed reconciliation/cleanup | Conditionally claim cleanup under current operation/revision and exact version with a live reference and revocation check synchronized with attachment/promotion. Block new attachment once a version is committed to deletion. Repeat verified-idempotent physical removal, record proof or unresolved status, and preserve unrelated/live referenced objects. |
| Missing/corrupt object referenced by a committed record | Deny affected content and expose accessible unavailable/needs attention state. Recover from permitted compatible source or backup only after current deletion and quality checks, or authorize explicit owner repair/reprocessing. Never reconstruct deleted content or claim successful purge solely because storage cannot be reached. |

No distributed atomic transaction across storage and PostgreSQL is assumed. Promote outside database locks, then publish owner reference in a short transaction. Cleanup authorized by current technical claim cannot race a new live reference because attachment and cleanup-decision state must coordinate on the exact object identity. Crash-safe cleanup recovery must distinguish missing bytes proven absent from unavailable storage. Reconcile versioned objects, incomplete transfers, scratch, indexes and derivative references within approved retention. Reconciliation may request domain correction through application contracts when a business reference is invalid. It cannot mutate foreign domain records or reconstitute revoked content.

## 14. Publication, downstream handoffs and duplicate delivery

The originating owner defines the domain result and validation requirements. Application orchestration coordinates the final transaction, invokes the owner publication command and commits the result and durable downstream intent together. Confirm publication before job acknowledgement, using the logical result key and current claim fence. If the result transaction outcome is ambiguous, recover the existing owner record before any further publication. Conflicting reuse is rejected and routed through authorized review.

Publication must establish all of the following in the same consistency boundary where applicable.

- Current owner/resource scope, authorized purpose, latest revocation, cancellation and supersession, valid claim generation and expiry, and compatible source/payload/artifact/owner versions.
- Validated candidate and exact private object reference or verified structured output, required source provenance and independent objective readiness. Document Intelligence owns extraction/quality and locators. CLO owns representation, objectives and blueprint context. Assessment owns executable items, keys, rubrics, attempts, evaluation and feedback. Teaching owns lessons/dialogue and position/end facts.
- Accessible equivalent content and applicable owner verification, language/notation fidelity, withheld answers and source-quality/exposure controls. Accessibility Layer supplies semantic checks and derivative representation. The domain owner approves meaning and authoritative publication.
- Unique result/effect and durable downstream facts/intents, with status updated atomically. Commit effects under owners' commands only. A result returned by infrastructure, provider or worker is a candidate until owner validation succeeds.

| Owner fact | Application-coordinated consumer and duplicate protection |
| --- | --- |
| Extraction/quality/new source revision | CLO validates dependencies and canonical readiness. Late discovery of unsupported source invalidates affected objective, lesson, item and evidence dependencies. Deduplicate extraction/revision and dependent stage. |
| CLO/blueprint revision and compatibility | Teaching and Assessment use their own records under current compatible objective context. Assessment supplies item suitability and protects executable keys/held-back prompts. Accessibility validates transformed representations. |
| Lesson-end and accepted following-assessment finish/submission | Learning Evidence derives topic completion according to FR-041. Preserve independently valid completion even with skipped, uncertain or invalidated evaluation. Diagnosis alone does not complete a topic. |
| Assessment current evaluation, correction/invalidation or attempt withdrawal | Learning Evidence consumes committed eligible versioned facts, never writes scores back. Exclude skipped, uncertain, inaccessible, invalid or retired observations from conclusive measures. Suppress stale projections promptly and recalculate from current survivors. |
| Eligible evidence/recommendation change | Teaching receives currently authorized rationale for learner-selected revision. Recommendation is tentative, explainable and dismissible. Fresh objective-aligned reassessment uses unseen comparable prompts. |
| Identity deletion decision and independent sequence | Each owner retires/purges its own scope, shared recovery infrastructure coordinates and verifies propagation, learning measures are recalculated. Delayed facts cannot restore access or retired evidence. |

Deliver committed facts through durable PostgreSQL job/intents or a transactional outbox, with at-least-once delivery and consumer effect deduplication by fact, owner and applicable revision. Consumers recheck live source status, access, supersession and revocation before acting. A delayed event representing an old result cannot overwrite a newer withdrawal. Establish current authoritative state independently of delivery order. Commit each consumer effect and dependent durable intent together. There is no separate event bus or direct cross-domain persistence writing.

Maintain the independent pre-teaching diagnostic and fresh comparable reassessment protocol in PRD Section 19 and [Data Flow Workflow 6](DATA_FLOW.md#8-workflow-6--topic-completion-and-learning-evidence). Only eligible matched pairs with same objective, comparable difficulty and scoring, independent exposure and current authorized versions contribute to improvement. Learning Evidence derives percentage-point change, reports invalid or incomplete pairs separately, attributes confirmed and uncertain AI costs according to the established measurement rules, and excludes retained summaries. Repeated delivery cannot create an extra pair, observation, completion or cost entry. A correction recalculates projections without overwriting Assessment-owned facts.

## 15. Deletion and revocation interaction with active jobs

Preserve PRD Section 17, ADR-013/024 and [Data Flow Workflow 9](DATA_FLOW.md#11-workflow-9--material-deletion-account-deletion-and-recovery). Identity owns authorization, deletion scope and learner history-retention choice. Shared recovery infrastructure protects independently recoverable revocation evidence outside the application backup rollback boundary, coordinates propagation and verifies purge/recovery. Each domain owner retires and purges its own records. Application orchestration enforces revocation before confirming deletion. A job scheduler, worker or deletion coordinator cannot choose scope or retain history independently.

1. Identity resolves owned material, summary or account and explicit learner confirmation. Material deletion defaults to removal of all associated learning history. Retain only the approved minimal inactive historical attempt summary when explicitly chosen. Retained summaries have no source link or detailed surviving derived content, and cannot influence personalization, active progress, recommendations or learning measures. Account deletion also removes retained summaries and revokes sessions/bindings. Downloaded local copies remain under learner control, as disclosed before confirmation.
2. Record durable decision with minimal protected scope, sequence, confirmation time and summary choice, enforce current access denial and fence ordinary work before confirming. Serialize current read/publication/attachment checks with the live fence. The protected history must survive the application backup boundary. If the independent and live records cannot yet be reconciled, deny affected scope and report pending confirmation/unavailable. Never claim confirmed deletion unless durable revocation and denial are established. The decision is irrevocable once confirmed.
3. Reject or terminally revoke queued/leased/running/retry/replay work that depends on deleted scope. Advance or invalidate ordinary claim authority. Apply the dispatch-authorization and revocation ordering in Section 12.2. Suppress any demonstrably uninitiated send on detecting revocation, prevent further transfer where possible, request supported local or processor cancellation, suppress reads, and reject late provider outputs, promoted objects and delayed facts. A transfer already in flight may complete externally. No such outcome can restore product access. Independently reconcile real or uncertain charges with permitted minimal evidence.
4. Application coordinates owner retirement and removal intents while shared recovery infrastructure monitors completion, dependent evidence and object versions, quarantine/scratch/caches, retrieval indexes, research/pilot records, export/media and contracted processor copies. Each owner removes or retires its own records under narrowly scoped removal authority that survives learner revocation. Learning Evidence recalculates eligible survivors and excludes summaries. Duplicate or out-of-order dependent work is fenced by latest current decision/revision. Owners preserve unrelated learners and independently supported material/evidence.
5. Reconcile processor deletion requests, exact object versions and backups with policy deadlines. Require verified removal evidence, record overdue/unverifiable progress, and escalate to the authorized operations/privacy owner. Immediate product denial cannot establish external physical erasure. Proposed targets remain maximum 30 calendar days from confirmation for active-copy purge and 90 calendar days from confirmation for backup expiry, both subject to Q-06. Track them independently without extending or asserting achieved guarantees.
6. Restore only in isolated recovery under Section 16. The independent history must cover every restorable copy through latest confirmed decisions, including later retained-summary deletion. Replay owner removals, rebuild only eligible survivors, reconcile jobs/leases and charge state, and deny reopening without complete current evidence. Never reconstruct a summary or material removed by later decisions.

## 16. Worker crashes, process restarts and dependency outages

SA-05 failure-domain rules from [System Architecture](SYSTEM_ARCHITECTURE.md#84-observability-recovery-and-rollback) and [Data Flow](DATA_FLOW.md#13-deployment-and-failure-domain-behavior-sa-05) apply independently and in combinations. An initial host may contain both roles. No continuous availability or achieved recovery point/time is asserted.

| Failure boundary | Durable state and blocked work | Safe recovery |
| --- | --- | --- |
| Browser disconnect or web process restart | Acknowledged owner records and accepted work remain with functioning persistence. Unconfirmed responses remain unconfirmed. Compatible workers may continue. | Reauthenticate if needed, recover same stable identity and current owner state, show authorized status/result. |
| Worker crash, stop or deployment restart | Accepted jobs, committed outcomes and dispatch intents remain. Slow work/purge may wait. Healthy web can serve authorized independent confirmed state. | Stop new claims on orderly shutdown, fence or drain safely within approved policy, reclaim at expiry with advanced generation. Inspect published effects, staged objects and billing before continuing. |
| PostgreSQL outage or ambiguous transaction | Current authority unavailable, so protected serving, new mutation, job acceptance/claim/renewal, new external dispatch and publication blocked. Already dispatched calls may complete. | Restore compatible transactions, recover uncertain commits and current independent revocation history, reconcile jobs, objects, reservation and downstream intents before reauthorizing execution. |
| Private object storage outage | Transactional metadata/attempts and independent validated text may remain if current required authority and dependencies are healthy. Upload acceptance, object reads/promotions, exports/media and physical removal may be unavailable. | Check exact references, resolve candidates/orphans and confirm physical purge evidence after service returns. Revalidate owner authorization and object integrity. |
| External AI/identity dependency outage | Confirmed authorized content, local deterministic scoring and independently available state remain where current authorization permits. Provider-dependent tasks or new authentication may be unavailable. | Follow qualified dependency semantics and bounded retry policy, reconcile unknown acceptance/charge first, suspend unsuitable dispatch and preserve validated text. Sessions/access follow Identity authority. No unapproved fallback. |
| Disaster, corrupted persistence, rollback | Restore may lack post-backup records and revocations. Ordinary consumers, serving, sessions and outbound calls must remain disabled. | Authorized isolated recovery below. Establish recovery evidence and compatibility before permitting any affected capability. |

During normal process restart with intact persistence, proposed objectives protect acknowledged assessments, deletion decisions and consent changes. Recovery for host or regional loss requires approved class-specific RTO/RPO, backup cadence and rehearsal evidence from Q-06/ADR-024. Operations must prioritize current access/deletion policy and authoritative records, authorized reading/assessment, then rebuildable indexes/media. On critical isolation, scoring or migration regression suspend affected publication. Prefer compatible rollback or forward repair for irreversible changes. Never run old workers against incompatible jobs or revert to an obsolete authorization, prompt/model or artifact version without explicit compatibility checks.

An authorized operations owner restores in isolation, obtains independent revocation history through latest confirmed sequence, reapplies removals to all restored scopes and invalidates obsolete sessions/credentials/claim generations. Reconcile accepted jobs and downstream facts, pending external dispatch/charges, source/object references and eligible projection rebuild. Reconcile outstanding external exposure from available durable/provider evidence before new dispatch. A restored job lacking reliable knowledge of a later external call is not automatically safe to replay. Where history is incomplete, keep affected work or spending blocked and escalate. Verify no revival with unrelated learner controls, current scope/version and spend checks, and check for newer revocations just before reopening. Record achieved recovery point, elapsed time and approved reopening authority. Unverified coverage or failed tests keep affected access closed.

## 17. Operational monitoring and failure visibility

Use proposed minimized observability under ADR-017. Correlate opaque operation/job/claim, owner revision, billing attempt and permitted lifecycle identifiers. Access logs/status by authorized purpose. Do not log raw files, source spans, questions, answers, prompts, bearer credentials, hidden keys, disability information or unnecessary identity data. Apply Q-06 retention, deletion and research consent controls. Operational logs are not a substitute for committed owner state, protected revocation history or accounting evidence.

| Signal | Operational response and review evidence |
| --- | --- |
| Accepted backlog, queue age by class/owner, throughput, class wait, admission refusal, connections/locks and parser resource ceilings | Evaluate fairness and class isolation under competing workloads. Alert assigned operations owner on approved threshold breaches, tune measured bottlenecks and retain protected capacity. |
| Lease expiry/renewal failure, stale rejection, retry/exhaustion, duplicate guard and outbox age | Investigate worker restart/claim health, reconcile missed intent and reject stale publication. Report confirmed/unknown states distinctly. |
| Unsupported source, quality/provenance/accessibility failure, stale assessment or evidence | Withhold affected work, preserve independent validated content, route to responsible owner/reviewer, verify retraction/recalc. |
| Reservations, unsettled age, dispatch claim exceptions, actual/uncertain INR cost, overage and adjustment | Escalate to designated budget owner, reconcile before repeat, block breached/unqualified dispatch. Present cost per operation/task/attempt and pilot window without double counting. |
| Orphan/incomplete bytes, cleanup contention, object absence and purge/recovery status by policy deadline | Track independently from access revocation, perform scoped reconciliation, escalate overdue or unverifiable removal. Block restoration without completeness. |
| Cross-owner denial/regression, use of stale authorization, incompatible deployment | Stop affected access or publication, escalate security/operations and follow authorized recovery checks. |

Learner state is an authorized stable operation view through the app, independent of metrics. Reopening sessions and library retrieves the current status after authorization. Provide localized actionable error categories, no internal stack traces, private references or other learners' data. Permit retry/replacement/report where policy and current scope allow. Maintain explicit pending confirmation for lost acknowledgements and distinct pending evaluation or material readiness. Verify accessibility and low-connectivity behavior with real-user release gates. Approved thresholds, alert routes, escalation roles, monitoring retention and support procedures are handoff decisions.

## 18. Testing and verification strategy

These are mandatory architectural acceptance tests for the proposed components. None constitutes executed implementation evidence. Derive fixtures and approved thresholds from PRD Sections 15, 18, 19, 20 and 22, ADR review criteria and Q-01–Q-09. Use the foundation's proposed unit, integration, browser, accessibility, failure-injection, expert and real-user validation strategy (ADR-015).

| Test family / injection | Required observation and evidence |
| --- | --- |
| Acceptance atomicity and acknowledgement loss | Kill request before commit, after commit and before response. Re-send same logical identity, including concurrent duplicate. Verify one business intent/result, accepted bytes/intent and durable handoff. Conflicting payload rejected. Distinct questions/attempts remain distinct. |
| Claim contention and stale execution | Race claimers and renewals, force expiry after work starts, restart worker and return old result. Demonstrate single live generation, one publication/consumer effect, old claimant cannot renew/finalize/attach/schedule, and compatible current job can recover. |
| Retry and provider uncertainty | Inject confirmed pre-send failure, timeout after receipt, lost dispatch outcome, duplicate callbacks/invoices and shutdown before or after send. Include qualified behaviors with no pre-dispatch provider ID, delayed provider IDs and absent client-supplied idempotency or safe reconciliation support. Verify persisted internal attempt/correlation and separate recording of available provider IDs, no blind paid redelivery, retained unknown exposure, qualified status or documented replay, authorized review and independent reservation for any permitted new potentially billed attempt. |
| Atomic spending across roles and caps | Race hypothetical ₹60/₹50 against shared ₹100, fail a subordinate cap and an ambiguous commit, reuse reservation identity, race dispatch and settlement/release. Verify all-or-nothing reservation, no external dispatch on unresolved admission, one accounting transition/adjustment per effect, actual overage recorded and suspension. Test missing and late usage evidence. |
| Parser and resource isolation | Use genuine independent PPT/PPTX, PDF, TXT positive/negative fixtures, malformed/renamed/expanded archive, macros, external references, timeout and forced termination. Verify no unsafe execution/ambient access, bounded resources, scratch cleanup, source fidelity and withheld unsupported objectives/items. |
| Fairness under burst and outage | Compete one learner's conversion batch with another's assessment, purge and retry/reconciliation. Measure class queue age, starvation, connections, contention and recovery against approved limits. Verify backpressure, protected capacity and aging. |
| Object consistency and ambiguous publication | Crash after stage, accepted intent, promotion, result commit and before acknowledgement. Delete during promotion, race duplicate cleanup with live attachment and return delayed candidate. Verify precise private reference, no stale access, no deletion of unrelated/live bytes, orphan convergence, unique owner publication. |
| Cancellation, revision, evidence withdrawal | Cancel queued/running or race cancel with commit. Exercise both commit orders for revocation and dispatch authorization, revocation between authorization and transport initiation, and revocation during transfer or ambiguous initiation. Verify no send when revocation wins authorization, suppression of uninitiated sends on detecting revocation, stopped further transfer where possible, blocked reuse of a prior claim or educational replay, no late publication and correct unused/actual/uncertain charge reconciliation. Supersede CLO/source or invalidate an assessment after scoring. Verify late results fenced, no direct cross-owner write, result/feedback provenance, recalculated eligible survivors and FR-041 completion distinction. Replayed fact cannot revive removed evidence. |
| Access and lifecycle | Test OIDC/session/revocation, non-owner roles and reused pooled connections, two distinct learners, retrieval, old links, exports, stale worker and hidden items. Exercise default and explicit history choices, summary/account deletion and processor tracking. Verify immediate denial and independently measured purge/expiry target evidence. |
| Recovery and compatibility | Stop web, workers, DB, private storage and processor separately, lose host, restore a backup predating material/summary/account deletion and unknown billable work. Verify no access revival, current policy and owner facts, compatible job/artifact versions and independent revocation coverage before authorized reopen. Record achieved recovery and outstanding uncertainty. |
| Accessibility and multilingual recovery | Review English/Hindi/Hinglish status, independent equivalent text, keyboard and screen reader flows, focus, accessible retry/cancel/privacy, muted playback, TTS/translation/notation and unsupported visual access, and interrupted UTF-8 export. Run applicable real-user and WCAG acceptance gates without substituting automation for participant evidence. |
| Learning and cost integrity | Independent diagnostic and fresh comparable unseen reassessment, skipped/uncertain/invalid/incomplete pairs, withdrawn source, duplicate scoring and correction. Verify unchanged authoritative Assessment facts, valid pair gain and cost attribution on completed cycles, unaffected eligible history, no retired-summary influence. |

Capture versioned fixtures, workload and test configurations, failure point, durable before/after states, result counts, lease/claim and cost evidence, access-denial and purge/restore checks, reviewer decisions and unresolved risks. Use test data and approved processor environments. A passing static specification, syntax check or integration test does not establish release suitability, WCAG compliance, learning effectiveness or provider deletion guarantees.

### 18.1 User journey traceability

Section references identify the async-design controls relevant to each journey. They complement the business sequence and release gates in DATA_FLOW.md.

| Journey | Workflow and async acceptance evidence |
| --- | --- |
| UJ-01 — New user registration and onboarding | W1. Sections 3–5, 15–18. Recover confirmed account/preferences after interruption, session/owner checks, accessible privacy decisions and scope enforcement. |
| UJ-02 — Uploading a PDF and processing it | W2–W3. Sections 2, 4, 6–10, 13–14, 18. Real format, ordered source, status, safe retry and one ready owner result. |
| UJ-03 — Uploading a PPT or PPTX and processing it | W2–W3. Sections 2, 8, 13–14, 18. Separate genuine format feasibility, restricted execution, slide provenance, no partial false readiness. |
| UJ-04 — Selecting a topic and starting a lesson | W3–W5. Sections 2–6, 12, 14. Compatible accessible objective, optional diagnostic, preserved position and durable lesson continuation. |
| UJ-05 — Asking questions during a lesson | W4. Sections 4–7, 10–12, 14. Stable question identity, scoped context, bounded wait, unknown charge reconciliation and validated reply. |
| UJ-06 — Receiving source-grounded explanations | W4. Sections 8, 12, 14. Current authorized spans, verified citation and uncertainty, source-linked accessible output. |
| UJ-07 — Taking an assessment | W5. Sections 3–9, 14, 18. Durable submission, fresh items, controlled exposure and accessible assessment capacity. |
| UJ-08 — Receiving assessment feedback | W5–W6. Sections 6, 12, 14, 18. Pending evaluation distinct from accepted response, versioned key/rubric, correction and duplicate guard. |
| UJ-09 — Identifying knowledge gaps and reteaching | W6–W7. Sections 11, 14–15, 18. Eligible evidence and tentative recommendation, learner choice, fresh comparable reassessment, recalculation. |
| UJ-10 — Reviewing learning progress | W6, W9. Sections 11, 14–16, 18. FR-041 completion, active history and explicit retired-summary choice, deletion removes active progress. |
| UJ-11 — Blind learner completing audio-first journey | W1–W9, W8 specifically. Sections 6.1, 8, 12, 14, 17–18. Independent keyboard/screen reader actions/status, validated narration and text alternatives even on failure. |
| UJ-12 — Deaf learner using text and caption-based learning | W1–W9, W8 specifically. Sections 6.1, 12, 14, 17–18. Complete text and captions/transcripts, no essential sound-dependent state. |
| UJ-13 — Hindi-preferring learner studying English material | W3–W8. Sections 6.1, 8, 12, 14, 18. Language revision preserves meaning, source/notation, progress and equivalent status. |
| UJ-14 — Low-connectivity learner accessing downloaded material | W8–W9. Sections 3–6, 13, 15–18. Identifiable incomplete download, same operation recovery, standalone authorized UTF-8 and local-copy boundary. |

### 18.2 MVP functional requirement traceability

| Requirement | Relevant execution boundary and verification |
| --- | --- |
| FR-001 — Account access | Sections 3–5, 8, 16. Adult eligibility and revocable session authority protect acceptance/recovery. |
| FR-002 — Learner profile | Sections 3–5, 14. Confirm owned optional settings, use authorized current context, keep profile separate from assessment evidence. |
| FR-003 — Language preference | Sections 3, 6.1, 14. Persist choice, update presentation without resetting topic/progress. |
| FR-004 — Learning preferences | Sections 3, 8, 14. Confirm optional overrides and use permitted context without undoing progress. |
| FR-005 — Accessibility preferences | Sections 3, 6.1, 14, 17–18. Current optional settings and accessible recovery, no disability disclosure needed. |
| FR-006 — Privacy controls | Sections 2–5, 15–18. Consent, export, history/account deletion and report status with current scope, optional analytics stays optional. |
| FR-007 — PDF upload | Sections 2, 4, 8, 13, 18. Private accepted bytes and intent, text-bearing fixture, safe unsupported/error handling. |
| FR-008 — Presentation upload | Sections 2, 8–10, 13, 18. Separate PPT/PPTX spikes, slide order/reference, resource limits and blocked unsupported dependency. |
| FR-009 — Plain text upload | Sections 2, 8, 10, 13. Ordered UTF-8, reject empty/invalid encoding. |
| FR-010 — File validation | Sections 4, 8–10, 13, 18. Permission, format probing, quarantine, limits, blocked macros/scripts and unsafe content. |
| FR-011 — Processing status | Sections 4, 6.1, 16–18. Queued/processing/ready/needs attention/failed with navigable durable recovery. |
| FR-012 — Material library | Sections 3–5, 13, 15. Owned read/rename/delete, explicit history choice and newly revoked access. |
| FR-013 — Error recovery | Sections 4–7, 10, 13, 16–18. Stable acceptance, safe retry/replacement, one usable entry and no deleted retry. |
| FR-014 — Ordered text extraction | Sections 2, 8, 13–14, 18. Ordered original locators, withheld uncertain notation and validated publication. |
| FR-015 — Heading/topic identification | Sections 2, 14. Owner publishes traceable inferred labels and teaching-ready topics. |
| FR-016 — Concept identification | Sections 2, 8, 14. Traceable concept association and documented/inferred prerequisite separation. |
| FR-017 — Basic table extraction | Sections 8, 14, 18. Verify simple text-bearing associations, values, units and accessible equivalents. |
| FR-018 — Diagram and image handling | Sections 8, 12, 14, 18. Supported validated simple visuals, explicit unsupported limitations and no invented details. |
| FR-019 — Source references | Sections 8, 13–15. Versioned original page/slide/paragraph or section and authorization on every read. |
| FR-020 — Content quality validation | Sections 2, 10–11, 14, 18. Withhold dependencies on uncertain/unsupported source or access. Revalidate/withdraw on correction. |
| FR-021 — Standard learning representation | Sections 2, 8, 14. Validated versioned CLO with usable accessible objective and provenance, gate on owner publication. |
| FR-022 — Assessment blueprint | Sections 2, 8, 14, 18. Assessment suitability, versioned mapping, keys/rubrics and fresh comparable item obligations. |
| FR-023 — CLO versioning | Sections 5, 7, 11, 14–16. Independent revision, incompatible payload blocked, authorized history and delete all source-linked versions. |
| FR-024 — Topic selection and diagnosis | Sections 2–3, 14, 18. Optional independent pre-teaching diagnostic and unknown/skipped path. |
| FR-025 — Structured lesson | Sections 2–4, 12, 14, 16. Durable bounded preparation and ordered accessible validated lesson/recap, preserve position. |
| FR-026 — Examples and analogies | Sections 8, 12, 14. Verify concept alignment, notation, labelled generated additions and limitation. |
| FR-027 — In-lesson conversation | Sections 4–7, 8, 12, 14–15. Distinct questions, same-key reconnect, current owned topic/history and late deletion fence. |
| FR-028 — Multilingual teaching | Sections 6.1, 8, 12, 14, 18. English/Hindi/Hinglish cultural/technical meaning, formulas, terminology and source fidelity. |
| FR-029 — Grounding and uncertainty | Sections 8, 12–15. Qualified retrieval and verified source answer, label additions, withhold unsupported/deleted source claims. |
| FR-030 — Misconception correction | Sections 10–12, 14, 17. Explicit correction/review and reliable source-backed next step, accessible discrepancy report. |
| FR-031 — Formative assessment | Sections 2–3, 9, 14, 18. Objective-aligned accessible items/response types, skip/unsure, finish without forced timing and unseen fresh items. |
| FR-032 — Answer evaluation | Sections 3, 6, 12, 14, 18. Deterministic MCQ, versioned rubric/uncertainty, no double-counting and Assessment authority. |
| FR-033 — Explanatory feedback | Sections 8, 11–12, 14–15. Verify feedback explanation/reference, independent accessible text, uncertainty and invalidation. |
| FR-034 — Knowledge gap identification | Sections 11, 14–15. Eligible mapped evidence yields tentative gap, unknown/retired/withdrawn observations excluded. |
| FR-035 — Adaptive teaching step | Sections 2, 11, 14. Learner choice, bounded allowed targeted reteaching, then fresh comparable reassessment. |
| FR-036 — Assistive navigation | Sections 6.1, 17–18. Semantic pending/failure/status announcements and keyboard-operable retry/cancel/report/privacy. |
| FR-037 — Text-to-speech | Sections 2, 10, 12, 14, 18. Validated on-demand speech and accessible play/pause/replay/stop/rate, maintain position, text fallback. |
| FR-038 — Text, captions and transcripts | Sections 6.1, 12, 14, 18. Verified synchronized narration captions and independent complete text access. |
| FR-039 — Readability and motion controls | Sections 3, 6.1, 17–18. Preserve adjustable presentation and reduced motion for status/recovery in real-user tests. |
| FR-040 — Accessible diagram and notation alternatives | Sections 8, 12, 14, 18. Objective-equivalent verified visual/table/notation alternatives, withheld dependent items. |
| FR-041 — Topic progress | Sections 3, 6.1, 11, 14–15. Lesson end and following-assessment submit/finish, no reversal solely from invalid evidence, delete active progress. |
| FR-042 — Assessment history | Sections 11, 14–16. Distinct authorized attempts and uncertainty, default removal, allowed inactive summary separate and deletable. |
| FR-043 — Concept mastery evidence | Sections 11, 14–15, 18. Source-backed eligible observations with version/time, conflict and unknown, plus recalculation from surviving evidence. |
| FR-044 — Revision recommendations | Sections 11, 14–15. Explain/dismiss/reassess current suggestions, correct withdrawal/deletion and no retired-summary influence. |
| FR-045 — Downloaded lesson text | Sections 2–4, 13–16, 18. Standalone validated UTF-8 with source locations/alternatives, identifiable interruption, local copies and revoked new downloads. |

FR-046–FR-049 remain Post-MVP (expanded documents, Learning Genome, deeper Adaptive Teaching Engine, explain-back). FR-050–FR-056 remain Advanced (virtual AI teacher, interactive diagrams, simulations, multi-agent workflows, advanced offline learning, additional regional languages, advanced sign-language support). No jobs, scheduling commitments or acceptance scope for these are introduced here. Offline MVP is learner-controlled static text reading.

### 18.3 Non-functional requirement traceability

| Requirement | Section controls and acceptance evidence |
| --- | --- |
| NFR-001 — Accessibility quality | Sections 6.1, 8, 14, 17–18. Equivalent verified artifacts, independent real-user core journeys and applicable WCAG checks. |
| NFR-002 — Interactive responsiveness | Sections 3, 7–9, 18. Bounded web waits, slow work isolation, capacity and latency/load evaluation under approved thresholds. |
| NFR-003 — Bandwidth and interruption tolerance | Sections 3–6, 13, 16–18. Same-key reconnect, lightweight status and downloadable static text, failure recovery. |
| NFR-004 — Reliability and recoverability | Sections 4–7, 10, 13–16, 18. Commit-before-ack, restart, bounded retry, duplicate guard and authorized restore. |
| NFR-005 — Security and isolation | Sections 3, 5, 7–8, 12–16, 18. Current ownership, scoped roles, revoked links/jobs and two-learner isolation. |
| NFR-006 — Data minimization and default privacy | Sections 5, 8, 12, 15, 17. Minimized transfer, metadata/logs, private storage and consent/retention scope. |
| NFR-007 — Retention, export and deletion | Sections 2, 4, 13, 15–18. Immediate access revocation, physical and backup reconciliation, scoped export/summary and restore gates. |
| NFR-008 — Educational AI quality | Sections 8, 12, 14, 18. Verified grounding, structured result, separate factual/rubric checks, uncertainty, version and evidence review. |
| NFR-009 — AI and untrusted-content safety | Sections 8, 10, 12–14, 18. Restricted parsing, prompt injection/unsafe input rejection, candidate quality and withheld answers. |
| NFR-010 — Learning data integrity | Sections 4–7, 11, 14–16, 18. Owner transaction, source versions, withdrawal, duplicate prevention and measurement/complete separation. |
| NFR-011 — Multilingual quality | Sections 6.1, 8, 12, 14, 18. Three languages, terminology/source/notation and reviewed equivalents across recovery. |
| NFR-012 — Operational visibility | Sections 6.1, 10, 12, 15–18. Redacted phase/queue/quality/spend/purge/restore signals and alert review. |
| NFR-013 — AI cost control | Sections 9–12, 14, 17–18. Atomic caps, unique dispatch and settlement, unknown exposure and INR attribution. |
| NFR-014 — Maintainability and capability boundaries | Sections 1, 7–8, 13–16. Shared contracts, one release with separate roles, no direct foreign writes or new broker commitment. |
| NFR-015 — Device and assistive-technology compatibility | Sections 6.1, 17–18. Approved browser/device/access matrix and real-user recovery across modes. |
| NFR-016 — Usability and understandable recovery | Sections 4, 6.1, 10–11, 16–18. Clear confirmed/pending/failure, actionable safe recovery and visible access limitations. |

### 18.4 ADR traceability

| ADR | Status | Relevant execution control and review dependency |
| --- | --- | --- |
| ADR-001 — Application structure | proposed | Sections 1–3, 8–9, 16. Separate web/worker roles in modular monolith, load and restart tests. |
| ADR-002 — Domain ownership | proposed | Sections 2–3, 8, 14–15. Owner writes/typed handoffs, distinct Assessment authority. Related ADR-022 policy. |
| ADR-003 — Web experience | proposed | Sections 3–6, 17–18. Accessible multilingual status, stable IDs and constrained-connectivity recovery. |
| ADR-004 — Application runtime | proposed | Sections 3–4, 8. Bounded FastAPI request work, durable continuation and worker separation. |
| ADR-005 — Transactional persistence | proposed | Sections 4–7, 12–14, 16. PostgreSQL atomic intent and claim/publication guards, evaluated transaction and migration compatibility. |
| ADR-006 — Durable dispatch | proposed | Sections 4–11, 13–18. At-least-once delivery, leases, fairness, cancellation/retry, duplicate effects and queue-candidate tests. |
| ADR-007 — Private file access | proposed | Sections 4, 8, 13–16. Private authorized reads, version-specific promotion/purge and old-link denial. |
| ADR-008 — Document formats | proposed | Sections 2, 8, 13, 18. Genuine PDF/PPT/PPTX/TXT, every untrusted parser restricted, separate format feasibility. |
| ADR-009 — Learning content and provenance | proposed | Sections 2, 5, 11, 14. Versioned extraction/CLO/blueprint/items, dependency invalidation and compatibility. |
| ADR-010 — Retrieval baseline | proposed | Sections 8, 12, 14. Comparative multilingual four-strategy evaluation, authorized passages and isolation. |
| ADR-011 — AI execution | proposed | Sections 8, 10, 12, 14. Six adapters, qualified versions, output verification and uncertain acceptance. |
| ADR-012 — Accounts and authorization | proposed | Sections 3–5, 7–8, 15–18. Local session and current scoped workers, two-owner isolation, revocation. |
| ADR-013 — Revocation and retention | proposed | Sections 11, 13–16, 18. Immediate denial, owner purge, independent revocation and processor/backup checks. |
| ADR-014 — Accessible modalities | proposed | Sections 6.1, 8, 12, 14, 17–18. Publication validation, equivalent text, narration/captions, actual real-user gates. |
| ADR-015 — Verification strategy | proposed | Section 18. Failure injection, contract/security/concurrency, reviewer and real-user evidence. |
| ADR-016 — Runtime packaging | proposed | Sections 8, 16, 18. Repeatable separated restricted execution, bounded disposable environment, compatibility. |
| ADR-017 — Hosting and monitoring | proposed | Sections 9, 16–18. Shared host failure possibility, minimized signals, load/recovery and INR review. |
| ADR-018 — Dedicated broker and cache | deferred | Section 9. PostgreSQL-backed current direction, reconsider through measured contention and separate review. |
| ADR-019 — Embeddings and vector index | deferred | Sections 8, 12. Deployment conditional on required comparative retrieval and deletion/isolation evidence. |
| ADR-020 — Independent services | deferred | Sections 1, 8–9, 14, 16. Scale execution roles before measured extraction review. |
| ADR-021 — Vendor commitments | deferred | Sections 8, 12, 15–16. Qualified provider/processing/retention/billing terms before transfer, no automatic fallback. |
| ADR-022 — Evidence eligibility and withdrawal | proposed | Sections 6.1, 11, 14–15, 18. FR-041 completion separate, Assessment facts, invalidation and matched pair rules. |
| ADR-023 — AI spending authority | proposed | Sections 5, 7, 9–12, 17–18. All-cap atomic INR reservations, unique external claims, unknown charge and settlement reconciliation. |
| ADR-024 — Disaster recovery and rollback | proposed | Sections 13, 15–16, 18. Independent revocation coverage, restore isolation, compatible restart and evidence-led reopening. |

The register remains 20 proposed, 4 deferred and 0 accepted. These relationships trace controls and validation requirements without introducing new ADR dependencies.

## 19. Mermaid diagrams for lifecycle, execution and recovery

### 19.1 Logical job lifecycle

This diagram shows normal scheduling and recovery transitions. Cancellation, supersession and revocation can fence any nonterminal ordinary work. Outstanding cost and physical cleanup use separate reconciliation intents.

```mermaid
flowchart TD
    A["Accepted durable intent"] --> Q["Queued"]
    Q -->|Eligible current scope| L["Leased / running"]
    L -->|Verified committed publication| S["Succeeded"]
    L -->|Confirmed transient| W["Retry waiting"]
    W -->|Due and permitted| Q
    L -->|Expiry or ambiguous side effect| R["Reconciliation required"]
    R -->|Confirmed committed effect| S
    R -->|Safe continuation| Q
    R -->|Unresolved or review needed| N["Needs attention"]
    N -->|Authorized safe replay| Q
    L -->|Permanent or exhausted| F["Failed"]
    N -->|Unrecoverable| F
    Q -->|Fence| T["Cancelled / superseded / revoked"]
    L -->|Fence| T
    W -->|Fence| T
    R -->|Fence ordinary work| T
    N -->|Fence| T
    T --> C["Separate cleanup / charge reconciliation"]
```

### 19.2 Durable acceptance and claim fencing

```mermaid
sequenceDiagram
    actor L as Learner
    participant A as Web application orchestration
    participant D as PostgreSQL and owner contracts
    participant W as Worker application orchestration
    participant O as Private object storage
    L->>A: Stable operation identity and authorized request
    A->>D: Commit owner intent and durable job together
    D-->>A: Committed acceptance
    alt Browser acknowledgement lost
        L->>A: Recover same operation identity
        A->>D: Current authorized operation query
        D-->>A: Existing accepted state or result
    else Response received
        A-->>L: Accepted and recoverable status
    end
    W->>D: Conditionally claim and advance generation
    D-->>W: Current lease
    W->>O: Stage validated private candidate
    alt Claim expired or current scope revoked
        W->>D: Attempt conditional publication
        D-->>W: Rejected stale or revoked claim
        W->>O: Leave candidate private for scoped reconciliation
    else Claim current and validated
        W->>D: Commit owner result and downstream intent under gate
        D-->>W: Unique committed result
    end
    L->>A: Query current status
    A->>D: Reauthorize and resolve owner outcome
    D-->>A: Allowed status or result
    A-->>L: Accessible current state
```

### 19.3 External dispatch and uncertain charge resolution

```mermaid
sequenceDiagram
    participant A as Application orchestration in either role
    participant B as Shared INR spending authority
    participant P as Qualified AI processor
    participant D as Domain owner and PostgreSQL
    A->>B: Same billing attempt and bounded INR maximum
    B->>B: Atomic all-cap reservation or rollback
    alt Admission fails or commit unresolved
        B-->>A: Block dispatch and recover state
    else Confirmed active reservation
        A->>B: Serialize one-time dispatch authorization with revocation and persist internal reference
        alt Revocation won, failed, unresolved or stale dispatch authorization
            B-->>A: Block send and recover existing attempt
        else Dispatch authorization committed first
            B-->>A: In flight for lifecycle purposes
            A->>D: Recheck current authorization before transport initiation
            alt Revocation or loss of authority detected before send
                D-->>A: Deny new transfer
                A->>B: Reconcile demonstrably unused or uncertain exposure
            else Current authority confirmed
                D-->>A: Current scope permitted
                A->>P: Initiate bounded task outside locks
                opt Revocation during or racing with transfer
                    A->>P: Stop further transfer and request cancellation where supported
                    A->>D: Fence educational publication
                end
                alt Possible acceptance or unknown usage
                    A->>B: Keep exposure reserved and mark unknown
                    A->>P: Qualified status query or still-authorized idempotent replay
                    alt Verified charge or unused exposure
                        A->>B: Idempotent settlement or release
                    else Unresolved exposure
                        A->>B: Retain reservation and request authorized review
                    end
                else Verified result and charge evidence
                    P-->>A: Candidate output, usage and provider ID if available
                    A->>B: Settle verified charge once and associate available ID
                end
                opt Verified candidate and live current authority
                    A->>D: Owner validation and conditional publication
                    D-->>A: Committed result or withheld candidate
                end
            end
        end
    end
```

### 19.4 Isolated recovery and deletion reconciliation

```mermaid
flowchart TD
    A["Isolated restore: serving, sessions, workers and dispatch disabled"] --> B{"Independent latest revocation history complete?"}
    B -->|No| K["Keep affected scope closed and escalate"]
    B -->|Yes| C["Application coordinates owner purge and retirement"]
    C --> D["Reconcile private objects, jobs and current claim fences"]
    D --> E["Reconcile dispatch intents and outstanding charges"]
    E --> F["Rebuild eligible surviving evidence and indexes"]
    F --> G{"Current scope, compatibility and recovery tests pass?"}
    G -->|No| K
    G -->|Yes| H{"Latest revocations reapplied and reopening authorized?"}
    H -->|No| K
    H -->|Yes| I["Resume permitted reads and eligible jobs"]
```

Diagrams describe logical contracts and failure paths without specifying database structures. Visual rendering requires available Mermaid tooling and is a separate check from structural review.

## 20. Open decisions and implementation handoffs

The following carry forward product questions and technical review requirements. Accountable roles are the proposed reviewers from the baselines, subject to assignment. Numerical parameters, vendor terms, recovery objectives and operating choices require actual evidence and approval.

| Question or decision | Owner/reviewer and evidence needed | Affected implementation detail |
| --- | --- | --- |
| Q-01 — STEM and course scope | Product owner, STEM reviewers. Approved source/learning/assessment corpus and teaching boundaries. | Processing quality gates, task qualification, dependency and test fixtures. |
| Q-02 — Limits, quotas and presentation spike | Product owner, Document Intelligence and operations. Independent PPT/PPTX feasibility, file/byte/page/slide/expansion/resource bounds, queue and contention measurements. | Admission, scheduling fairness, queue library, lease/renewal and retry timing, worker capacity and input ceilings. |
| Q-03 — Language, script/voice | Product owner, Teaching/Accessibility and bilingual reviewers. English/Hindi/Hinglish terminology, notation, timing and equivalent pronunciation/caption evidence. | Task/representation contracts, status localization, modality limits and provider qualification. |
| Q-04 — Adult eligibility, identity and recovery | Product owner, Identity and security reviewer. Approved OIDC/session/recovery/linking/shared-device flow. | Session and worker scope checks, status recovery and account revocation. |
| Q-05 — Quality, learning and cost | Product, budget/operations and Assessment/Evidence owners with experts. Quality/rubric criteria, sample/valid pairs, provider/model prices, usage ceilings, FX assumptions, budget caps, overage and qualified status/idempotency behavior, including client reference support and provider ID availability. | Reservation and settlement mechanism, retry attempt/elapsed/spend budgets, workload thresholds, AI and assessment validation. |
| Q-06 — Retention, export and processor terms | Product owner, security/privacy and assigned operations owner. Approved 30/90-day policy or formal revised scope, independent history coverage, evidence of processor removal/backup handling, retention/export and consent terms, class-specific RTO/RPO and backup/recovery rehearsal. | Deduplication and telemetry retention, purge/restore scope, external charge evidence, recovery authorization and deadline alerts. |
| Q-07 — Device/network/access matrix | Product owner, Accessibility/browser and real-user reviewers. Named configurations, timing limits, status/control, accessible alternatives and constrained-network tests. | Interactive wait budget, accessible status delivery/reconnect, text and export recovery. |
| Q-08 — Disputes and correction | Product owner and authorized domain reviewers. Minimized scope, report/correction permissions, unresolved review disposition and affected dependency evidence. | Controlled replay approvals, unknown-outcome review, correction and revalidation. Budget review for potential repeat charge remains separately required. |
| Q-09 — Visual and notation complexity | Product owner, STEM/accessibility and source quality reviewers. Validated visual/notation boundaries and escalation. | Parser/output quality gates, invalidation and dependent-item withholding. |
| Q-10 — Future priorities | Product owner after separate MVP evidence review. | No additional MVP jobs or runtime commitments. |
| PostgreSQL job mechanism and deployment | Application/operations owners to be assigned. Compare maintained candidates and transaction/outbox, claim fencing, fairness, shutdown, versioning and crash recovery evidence under Section 18. | Queue semantics, transaction/locking mechanism, class admission policy, leases, backoff, operational staffing and deployment. |
| Object and processor reconciliation strategy | Operations, Document Intelligence, security/privacy and budget owners. Exact-version staging/ref integrity, ambiguous outcomes, conservative pricing, deletion evidence and recovery tests. | Private storage design/permissions, cleanup concurrency, independent history protection and provider qualification. |

### 20.1 Downstream design contracts

| Deliverable | Required design outputs from this specification |
| --- | --- |
| Phase 3.2 Security and trust-boundary specification | Define worker/runtime roles, scoped claim credentials, per-owner and row-policy checks, session/CSRF and shared-device controls, protected revocation and recovery access, restricted parsing, external transfer/status minimization, processor erasure and operational review permissions. Include two-owner and stale-worker abuse cases. |
| Phase 3.3 Database Design | Model distinct logical operation/job/claim/billing/fact identities, immutable scope and relevant revision, transactional intent/outbox and unique/result guard, conditional epoch fencing and time basis, all-cap atomic accounting and adjustments, private reference/candidate and cleanup coordination, owner invalidation and eligible evidence, deletion decision/independent history, reconciliation and compatible migration/restore. Choose physical structures only after contract and contention review. |
| Phase 3.4 API Design | Specify idempotency and semantic conflict, acceptance versus result, current status and reconnect, cancellation/supersession, accessible localized pending/error/limitation and permitted retry/report, upload and export readiness, attempt submission vs scoring, deletion confirmation and purge status. Session/current authorization applies to every operation and result read. Define wire shape and delivery mechanism during API design. |
| Implementation, testing and operations | Qualify provider/task/runtime versions and maximum billable bounds, select and exercise queue library, measure contention/fairness, establish approved limits and recovery objectives, run failure-injection/security/accessibility/learning acceptance and operational rehearsals, and review policy/terms before pilot usage. |

The unresolved values and provider guarantees remain explicit review dependencies. This document does not change any ADR status, establish implementation success or authorize future scope. Independent architecture review precedes implementation commitment.
