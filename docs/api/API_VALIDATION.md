# MyTeacher AI — API Validation Specification

**Phase 3.4.6 — Proposed implementation and validation specification for independent review**

**Source baseline:** synchronized local main `b9f8707d5395e881b20e6ea1fef1699da10caf0c`.

## A. Introduction and scope

### A.1 Purpose and objectives

Define reviewable specifications, test oracles, test data, failure injection, evidence and release gates for the existing MyTeacher AI API. The objective is to demonstrate that each implemented contract meets its product obligation and domain authority, preserves authorized and independently valid data, recovers accurately under concurrency and outage, respects accessibility and maintains privacy and financial integrity.

This document specifies validation, not executable tests. No running backend, schema, API, provider, migration, CI environment or verified runtime results are introduced. All numeric thresholds and qualifications retain the maturity of their governing sources. All 24 ADRs retain 20 proposed, 4 deferred, zero accepted.

### A.2 Authoritative baseline

| Authority | Documents reviewed and applied |
|---|---|
| Product | [PRD](../product/PRD.md), [Scope](../product/SCOPE.md), [Personas](../product/PERSONAS.md), [User Journeys](../product/USER_JOURNEYS.md) |
| Architecture foundation | [Architecture Principles](../architecture/ARCHITECTURE_PRINCIPLES.md), [Tech Stack Evaluation](../architecture/TECH_STACK_EVALUATION.md), [Architecture Decisions](../architecture/ARCHITECTURE_DECISIONS.md) |
| Detailed architecture | [System Architecture](../architecture/SYSTEM_ARCHITECTURE.md), [Component Design](../architecture/COMPONENT_DESIGN.md), [Data Flow](../architecture/DATA_FLOW.md), [Async Processing](../architecture/ASYNC_PROCESSING.md), [Security Trust Boundaries](../architecture/SECURITY_TRUST_BOUNDARIES.md) |
| Database | [Database Requirements](../database/DATABASE_REQUIREMENTS.md), [ER Diagram](../database/ER_DIAGRAM.md), [Logical Data Model](../database/LOGICAL_DATA_MODEL.md), [Physical Schema Design](../database/PHYSICAL_SCHEMA_DESIGN.md), [Index and Query Design](../database/INDEX_AND_QUERY_DESIGN.md), [Transaction and Integrity Design](../database/TRANSACTION_AND_INTEGRITY_DESIGN.md) |
| API | [API Requirements](API_REQUIREMENTS.md), [API Conventions](API_CONVENTIONS.md), [API Contracts](API_CONTRACTS.md), [API Async Workflows](API_ASYNC_WORKFLOWS.md), [API Security](API_SECURITY.md) |

API Requirements defines resource inventory, Conventions defines transport and shared validation semantics, Contracts fixes route, input/output profiles, authorization and domain behavior, Async Workflows defines operation/work stage and recovery protocol, and Security defines enforcement, threat and acceptance tests. This document references these authorities rather than replacing them. Disagreements are recorded in Section S with release impact and required owner resolution. No matrix entry creates an API endpoint, database relationship, permission or policy.

### A.3 Scope and exclusions

Validate all 34 logical API resources, 67 HTTP contracts and 16 restricted internal contracts, with the six domain capabilities, cross-cutting Accessibility and supporting Runtime, Spend and Recovery. Include approved supported source formats (PDF, PPT, PPTX and UTF-8 TXT), multilingual English/Hindi/Hinglish, assessment facts versus derived evidence, authorized private export and deletion, durable asynchronous execution and qualified AI. Evidence includes design review, static documentation checks, future runtime tests and actual user/processor qualification.

FR-046–FR-049 remain Post-MVP and FR-050–FR-056 remain Advanced. No longitudinal Learning Genome, advanced explain-back, advanced transfer-specific assessment, virtual AI teacher, voice cloning, interactive simulations, multi-agent classroom, institutional dashboards, interactive offline sync, expanded language/sign-language or unsupported format capabilities enter MVP. Validation of unavailable/deferred functionality means no unauthorized route, data or behavior is exposed. No infrastructure or provider is selected.

Validation principles are current authorization before protected disclosure, typed owner invariants, exact source/exposure/revision, fail closed on absent authority, positive and negative controls, repeatable independent evidence, explicit uncertainty and no unsupported exactly-once external execution guarantee. A build, a static check, an accepted operation or a stub is insufficient evidence of successful business publication.

## B. Validation architecture

### B.1 Layers and responsibility

| Layer | Owner and required validation | Pass/fail oracle and evidence |
|---|---|---|
| Design-time | Product and architecture reviewers, affected domain/API owner | Reviewed source links, mapping and scope; unresolved conflict or unapproved behavior blocks affected contract. |
| Static | API/schema and documentation maintainers | Machine-check inventory, examples, reference structure and declared schema; no missing/duplicate ID, unknown route/profile or schema drift. |
| Transport/API | API adapter | Bounded syntax/media, method, header, typed shape, session/preauth, CSRF/origin, sanitized response and correlation. Negative input creates no effect; safe status/Problem matches route. |
| Application orchestration | Use-case coordinator | Verified current actor, owner/purpose, exact dependent scope, operation identity, conditional revision and decisive durable outcome. No direct foreign domain write or fabricated acceptance. |
| Domain | Identity, DI, CLO, Teaching, Assessment, Evidence, Access | Semantic rules, exact versions/exposure, purpose and authoritative fact publication; acceptance and denial tested independent of adapter. Only owner writes its facts. |
| Persistence | Owner repositories, scoped Runtime and Spend | Proposed PK/FK/U/check/partial rules, current authority, isolation, stable identity, atomic local owner effects, lock and rollback behavior; inspect actual schema and competing transaction observations. |
| Worker and external | Runtime/owner, restricted parser, AI adapter, Spend | Current lease and gate, bounded task/transfer, reserve/dispatch/evidence/settlement, reconciliation and output verification; controlled crashes, provider double and real qualification. |
| Recovery | Identity, shared recovery, per-owner purge, orchestration | Scope/choice, effective denial, independent evidence, phased purge/restore and current safe reopening. Fault and restoration evidence. |
| End-to-end/release | Product, engineering, security, Access/user research and assigned operations reviewers | Real supported journeys, qualified processor/configuration and operational/recovery evidence, all mandatory gates signed. No unapproved scope or unresolved blocker. |

Layer ownership is not permission to bypass another layer. API authentication does not determine educational meaning. A database FK does not establish purpose. Workers authenticate as scoped technical actors and cannot inherit browser credentials. Reviewer authority requires separately assigned permitted purpose. If current authorization, budget, claim, provider terms or restoration evidence cannot be determined, suspend only affected work, preserve independently valid authorized state and present safe recovery. External calls and object IO cannot atomically commit with the database.

```mermaid
flowchart TD
    D["Design review and source traceability"] --> S["Static contract and documentation checks"]
    S --> A["API transport validation"]
    A --> O["Application actor, scope, intent and version"]
    O --> M["Authoritative owner domain contracts"]
    M --> P["Persistence invariants and transactions"]
    O --> W["Durable worker claims and external qualification"]
    W --> M
    W --> F["Fault injection and reconciliation"]
    P --> F
    M --> E["End-to-end and accessibility evidence"]
    F --> E
    E --> G{"All applicable mandatory gates passed?"}
    G -- "Yes" --> R["Recorded release authorization"]
    G -- "No / unknown" --> B["Blocked scope and tracked remediation"]
    B --> D
```

### B.2 Evidence and verdict semantics

Each planned test records scenario ID, exact source revision and deployed build/schema/config identifier, approved question/ADR dependency, test layer and responsible role, seed/fixture/corpus revision, authorized test actor and initial state, input/schedule, expected and actual HTTP/body/header plus owner and technical state, external-effect observations where relevant, evidence reference, reviewer, result and linked defect/retest. Record sanitized snapshots and durable effect identities rather than real credentials, raw learner payloads or hidden keys. Evidence retention/access follows Q-06. Record pass only if all assertions and the applicable negative and positive controls hold. A run failing setup is inconclusive, not pass.

Use **Planned**, **Pass**, **Fail**, **Blocked** and **Not applicable** as validation record dispositions, not new API enum values. Not applicable requires reviewed source justification and evidence that the capability/route is excluded or conditionally disabled. Unqualified or unexecuted mandatory runtime work remains Blocked/Planned. No runtime pass is recorded in this document.

## C. Requirements and traceability validation

Source IDs remain stable. Section T contains per-ID mappings for FR-001–FR-045, NFR-001–NFR-016, UJ-01–UJ-14, AR-01–AR-34, E01–E67, I01–I16, all 83 logical groups, ADR-001–ADR-024, TX-01–TX-26, security criteria SC-01–SC-28 and async workflows. Section S preserves Q-01–Q-10. Each mapping identifies a validation scenario or mandatory gate and preserves source relationships. SC and AST IDs remain from API_SECURITY, F01–F26 and T01–T10 from API_ASYNC_WORKFLOWS, TB/TH/ST from SECURITY_TRUST_BOUNDARIES. VS and RG are new local validation identifiers only.

Compare the current source documents, not just counts. Verify exact requirement names and MVP classification, authorized owner/resource, method/path/body/header and allowed response tuple for every endpoint, restricted-only I/AR resources, dependency role and actual state/authorization oracle. For logical groups use exact AR inventory links. Do not require a public representation of private records. Include conditional routes in static validation and require explicit disabled-scope evidence when final proof profile or qualification is pending.

Traceability pass requires every source ID exactly accounted for in its corresponding matrix and no contract without a validation oracle. Verify relation strings against authoritative tables, test and gate references exist, all source examples are parseable and documentation links/anchors resolve. Review changes to source versions for compatibility and obtain owner approval for any conflict (Section S). Static completeness cannot prove implementation completeness.

## D. Request validation

### D.1 Order and boundary

Follow [API Conventions Sections 8–9 and 13](API_CONVENTIONS.md#13-validation-and-field-error-conventions) and [API Contracts Sections 2–3](API_CONTRACTS.md#3-reusable-wire-schemas-and-enums). Validate bounded transport syntax, media and method before expensive work, authenticate or verify preauth, authorize intended action and current related scope before protected detail, validate allowed field semantics, then current owner invariants, expected revision, idempotency and transaction predicates. Authoritative mutations recheck under the local lock/conditional commit boundary. A foreign/hidden resource must not leak through body validation, stale ETag, duplicate lookup, count or error. Accepted key recovery is authorized and matched to identical semantics before re-executing a stale mutation.

```mermaid
flowchart TD
    A["Request"] --> B{"Bounded syntax and media valid?"}
    B -- "No" --> X["Safe transport problem"]
    B -- "Yes" --> C{"Current actor or bound preauth valid?"}
    C -- "No" --> Y["Safe authentication failure"]
    C -- "Yes" --> D{"Action and exact protected scope allowed?"}
    D -- "No" --> Z["Safe forbidden or concealed not found"]
    D -- "Yes" --> E{"Allowed fields, semantics and replay identity?"}
    E -- "No" --> X
    E -- "Yes" --> F{"Current owner revision and transaction guards valid?"}
    F -- "No / unknown" --> V["Conflict, precondition or safe unconfirmed outcome"]
    F -- "Yes" --> G["Execute owner command or confirmed durable acceptance"]
    G --> H["Validate current permitted response before disclosure"]
```

### D.2 Request dimensions and test oracle

| Dimension | Required tests and owner | Pass condition |
|---|---|---|
| Method/path | API route inventory, unsupported verb, malformed/encoded UUID, nested mismatched parent, reserved route guess | No undocumented path or method, route-specific ID format, correct 400/405 or concealed 404 as applicable, no foreign lookup detail. |
| Query | API typed allowlisted per-route query, duplicate control, cursor/limit boundaries, filter/sort and language | Only declared controls, approved positive limit/default/cap and opaque current-scope cursor. Reject ambiguous/invalid/mismatched cursor without disclosing rows. No unbounded default. |
| Headers | API tests A/B/R/V/C/C0/M/U/D/DS profiles, missing/duplicate invalid key, strong validator, Accept, media, CSRF | Enforce only each declared profile. M missing validator 428, stale 412 after current authority, safe recovery of accepted key. No unsupported headers confer permission. |
| Body shape | JSON UTF-8 object, duplicate name/nonfinite/invalid encoding, unknown/protected fields, arrays versus object, scalar booleans versus strings | Reject invalid type/shape, no coercion/mass assignment, no mutation of owner/role/score/spend. Map malformed 400 versus well-formed semantic 422. |
| Optionality | Missing required, omitted versus null, explicit nullable/empty, default or clear semantics by contract | Preserve separate meanings. Merge patch only declared fields, omission no unintended clear. No arbitrary null/empty accepted. |
| Normalization | Canonical lowercase UUID, exact idempotency scope/semantic fingerprint, Unicode scripts, lossless escaped source text, UTC wire timestamps | Normalization of control identity/search only as approved. Preserve mathematical notation, units, language and original source/learner answer. Server-derived time and actor are authoritative. |
| Size | Approved max/min per request, string/list/file, multi-part/chunked transport, nested content and decompression | Boundary below/equal/above approved bounds as applicable, wrong media vs excess size differentiated, fail without partial acceptance or unbounded work. Actual values Q-02/Q-05. |
| Multipart E24 | Metadata JSON plus exactly one file part, boundary/duplicates, permission, actual signature/bytes, upload interrupted | Correct verified bytes and private stage before durable intent. Content-type alone insufficient, 413 code conflict tracked VI-01; no unsupported public object or guessed path. |
| Semantic | Profile/preferences/consent values, exact source and lesson compatibility, valid occurrence and choice, finish/assessment roles | Owner eligibility enforced, valid wrong answer accepted as input, uncertain/skipped not malformed, no invalid state transition. |
| Fingerprint | Same idempotency UUID and identical normalized semantics, changed byte/target/content/version, replay after current expiry | Same scoped logical effect recovered, incompatible command 409, stale/unprovable replay blocked, no duplicate billing or mutation. New distinct valid intent has new key. |

### D.3 Header profiles

R is current session read. V adds strong ETag on declared representation. C is authenticated mutation with session CSRF and quoted single canonical lowercase UUID Idempotency-Key, plus JSON where body declared. C0 is sign-out with no body or command key. M adds strong quoted If-Match and declared PATCH/PUT/POST type. A and B use qualified preauth transaction and callback, with no caller-selected issuer/return URL or ordinary mutation key. U is C multipart intake. D is authorized download with media Accept and no baseline range/resume. DS is current authorized deletion decision status or separately qualified narrow proof pending Q-04/Q-06. Test profile-specific negative cases, no unsupported scheme/token challenge or new proof header. Final values for session expiry, rate bounds, retry windows and CSRF issuance remain qualification inputs.

## E. Response validation

| Check | Test and expected oracle |
|---|---|
| Schema | Validate exact selected success/Problem shared object schema, types, enumerations, required/optional and conditional fields, array and empty values; compare serialized payload to owner-approved source and exclude undocumented fields. |
| Envelope | Ordinary JSON success data/meta/optional authorized links, request header matches meta.request_id; collection array including empty, pagination metadata only when declared. Error uses separate Problem, HTTP status matches status and code. |
| Status/acceptance | Validate route-specific success tuple in T. 201 only confirmed created object, 202 only durable operation accepted, 200 status may convey unfinished/failed/needs_attention; 204 confirmed no body, 303 qualified safe callback redirect, no 200 of rejected command. |
| Current projection | Exclude hidden/invalidated/superseded/foreign candidate data and held-back key/exposure fields even after cache validation or worker publication. Authorized partial usability reports safe limitation. Measure owner effect, not transport alone. |
| Identifiers/time | Return server-generated scoped canonical lowercase non-nil UUID and RFC 3339 UTC timestamp strings in the proposed millisecond wire profile, consistent with authoritative owner/revision; no client-selected owner, clock, foreign URI or internal DB/worker/provider identifier. |
| Lists | Stable order with unique tie-breaker, scope before selecting/counting, cursor tied to effective filter/sort/scope, `has_more` and `next_cursor` consistent (null at end, including empty list), no foreign rows, duplicates or skipped eligible rows under approved snapshot/continuation semantics. Concurrent change invalidates or follows defined live pagination policy, no unsupported snapshot claim. |
| Binary, redirect, bodyless | E02 trusted configured 303; E04 empty 204; E16/E61/E64 authorized declared bytes 200 with content type/disposition/appropriate integrity and no-store. No JSON success envelope here. No unsupported partial range 206 or size disclosure, safe non-JSON transfer failure. Conditional 304 only if qualified policy allows and current authorization passed. |
| Safe errors | Validate Problem required fields, optional safe detail/instance/operation_id/field_errors, stable code/recovery action, no private fields, no unverified operation ID or retryable claim for unknown effect. |
| Language/representations | Accept-Language localizes human-facing safe text, learning language separate, actual Content-Language or approved span language. Text, audio/captions/transcript/notation preserve owner meaning and same exposure. No critical mistranslation or invented unsupported mode. |

Contract validation must parse all serialized examples from API_CONTRACTS and validate actual runtime payloads against an independently reviewed machine-readable schema when implementation exists. Example validity alone proves neither business semantics nor provider reliability. Do not accept a field that leaks existence solely because it fits a JSON type.

## F. Authentication and session validation

Identity owns authentication context and current local session/authorization, provider only authenticates. Apply SC-01–04, AST-01–07, ST-01–04, TX-01–03, E01–E04/I01. Use a qualified provider test double for invalid/missing state/nonce/PKCE, issuer/audience/key/signature/redirect/time, replayed and concurrent callback, ambiguous token exchange, verified eligible positive path, adult declaration rejected or missing for new learner, same issuer/subject concurrency and same-email distinct subject. Check unique verified binding, consumed transaction and no session on failure. Do not link by email, permit recovery fallback or raw provider tokens as app proof.

For each protected E route exercise unauthenticated, expired, rotated, revoked and valid sessions; after shared-device logout or account switch no stale access, browser managed private content or delayed render. E04 requires CSRF and confirmed local denial before 204. Validate secure HttpOnly cookie profile, no token in URL/browser JS storage/logs, conditional refresh replay and concurrent session behavior under approved profile. Verify CSRF/origin and CORS both positive and negative (no broad credentialed origin), safe redirect and no account enumeration by status/message/body or meaningful timing leak. No provider-wide logout guarantee.

Q-04 governs recovery, linking, adult eligibility details, session lifetimes/concurrency, MFA/recent-auth and challenge transport. Use only approved configuration, qualified verification and accessible recovery. Conditional mechanisms lacking policy remain disabled. Abuse/admission fixtures exercise configured bounds and stable generic errors without invented limits. Evidence includes scrubbed browser/HTTP traces and current durable session/binding/fence records, no real authentication secrets.

## G. Authorization and ownership validation

Use the role/purpose matrix of [API Security Sections 10–12](API_SECURITY.md#11-authorization-matrix). For every E contract except dedicated preauth, test valid own scope and each absent, foreign, mismatched nested parent, withdrawn/revoked and unqualified purpose. Include list/filter/cursor, query/body reference, conditional headers, same-key replay, result links, source citations, downloads, E65–E67, response/assessment exact exposure, E18 conditional status. Validate safe concealment after authorization, not only 404 code, including metadata, counts, cache, timing and no owner-side effects.

MVP is private individual learner isolation. Do not introduce institution membership/admin roles. Test forged institution/role/owner input and unimplemented privileged routes denied. Internal I01–I16 require trusted scoped purpose and current worker/reviewer/recovery authority, never public HTTP or client authorizing itself. Assigned review/ops and recovery purposes are narrow, no arbitrary learner impersonation, score rewrite or broad metrics. Verify absence of public AR-28 aggregate/AR-33 financial/AR-34 privileged endpoints, their restricted internal effects only. Institution isolation is a future gate only if formally approved.

Owner and database tests check composite learner references, linked dependents across mixed material, row and field exposure, current transaction guard, pooled connection context cleanup and scope on error/rollback. Evaluate qualified RLS defense-in-depth and non-owner/least privilege roles if selected; do not equate row isolation with correct application authority. Include negative direct foreign persistence, model-provided authorization and stale job attempts. Positive controls ensure legitimate learning, correction, private export and narrowly permitted recovery work under the same policy.

## H. Security validation

The 28 SC criteria and 42 AST scenarios in API_SECURITY Sections 23–24 and foundation TB-01–09, TH-01–20, ST-01–25 remain mandatory evidence where applicable. The following groups integrate them with this specification. They are source acceptance tests, not newly implemented tests. Use sanitized canaries across API/owner/worker/DB/object/provider boundary, test all actual routes including failures and alternate modalities, verify durable before/after state and captured qualified outbound attempts.

| Boundary or risk | Source test obligations | Required proof |
|---|---|---|
| TB-01/02 browser/OIDC/session | ST-01–04, AST-01–07, SC-01–04 | Bound verified login/current local proof and denial, generic errors, reauth criteria, CSRF/CORS/no private cache. |
| TB-03/04 owner, DB, retrieval | ST-05–07, AST-08–13, SC-05–07, SC-28 | Cross-owner direct/nested/list/cache, invalid owner contract and least privilege, no unapproved roles/routes/effects. |
| TB-01/05 untrusted input/format/processing | ST-08–10, AST-14–18, SC-08–09 | Injection/oversize/unsafe format rejected, private staging, isolated parser including probes and converters, no macro/network/secrets. True PDF/PPT/PPTX/TXT independent qualification. |
| TB-04/09 object/export | ST-11/16, AST-19/33/35, SC-10/20 | Exact current authorized committed object, orphan/promotion/delete reconciliation, local-copy warning and no signed link bypass. |
| TB-06 AI and provider | ST-12/13/17/18, AST-20–25/36, SC-11–14/22 | Prompt injection/SSRF/exfiltration blocked, minimized verified provenance and qualified provider terms; atomic all-cap reserve, economic effect once, ambiguous exposure retained, no late educational output. |
| TB-03/06 assessment/evidence | ST-14/15, AST-29–31, SC-17–19 | Hidden items/keys stay withheld even in tutor/caption/export, score only from authoritative Assessment, versioned eligibility and correct completion. |
| TB-03/04 durable/worker | ST-16/19, AST-26–28/40, SC-15/16/25 | Dedup, lease/fence, safe retry, no stale external authorization, controlled recovery no job spoofing. |
| TB-01/07 privacy/assigned purpose/observability | ST-20/21/24/25, AST-32/33/38/39/41, SC-20/24/26/27 | Consent optional, authorized minimized review, encrypted protected data/credentials, no secret/PII in logs, accessible security/recovery with real users. |
| TB-08 recovery and deletion | ST-22/23 and ST-18, AST-34–37, SC-21–23/27 | Denial before confirmation, independent revocation evidence, current purge/restore verification, scoped post-delete status proof conditional; no resurrection or unsafe charge release. |

Security acceptance fails for any cross-user leakage, authority bypass, privacy exposure, unqualified external transfer or unresolved pilot-blocking finding. Account recovery, processor credentials and provider callbacks (if later approved) require actual qualified integration evidence. Do not create callback ingress or new user roles to pass a test. Verify secret rotation, chosen encryption configurations, integrity/log review and incident rehearsal before release. No compliance certification from design.

## I. Asynchronous workflow validation

### I.1 State and durable-effect oracle

Use [API Async Workflows Sections 3–15](API_ASYNC_WORKFLOWS.md#3-durable-operation-lifecycle-and-complete-state-machine), architecture ASYNC_PROCESSING and TX-05–13/19–26. Keep logical operation, stage job, claim generation, owner result/dedup key and internal billing attempt/dispatch identities distinct. Operation public states are queued, processing, needs_attention, succeeded, failed, cancelled, superseded and revoked. Internal accepted maps to queued, job retry_waiting or leased/running are not public enum synonyms. Outcome visibility depends on current authorization and domain result eligibility. E65 read is 200 for an authorized operation state including safe failure, E66 same operation safe retry, E67 cancellation. No public lease/job/provider fields. Acceptance is durable before 202. A succeeded operation does not establish source readiness, score, gain, physical purge or settled charge by itself.

Validate every documented allowed transition and illegal transition using actual state records including restart. Compare committed owner fact, outbox intent and consumer effect identity, no duplicate effect. Cancellation/supersession/revocation deny or fence ordinary continuation before acknowledgement; if publication committed first return actual permitted effect and use owner correction/withdrawal rules. No cancellation claim external call reversal.

### I.2 Failure injection and observations

| Lifecycle area | Required controlled schedule | Oracle |
|---|---|---|
| Creation and enqueue | crash before/after TX-05/06/intent commit, lost HTTP ack, duplicate same command | One durable identity/accepted stage if committed; rollback none, no 202 for ambiguous acceptance. Private orphan reconciled; same key recovers. |
| Claim and lease | competing due jobs, clock/DB failure, expired claim and new generation, stale renewal | One live committed generation; stale claim cannot renew, attach, finalize, overwrite, publish or authorize new dispatch. DB authority absent blocks work. |
| Queue and retry | class saturation, owner rotation, protected purge/assessment, known local timeout/rollback, retry ceiling | Approved fair/cap policy, bounded admission, next due and reason persisted; safe fresh claim, no blind repeat or terminal unbounded loop. Values pending qualification. |
| Publish and outbox | crash after owner effect before job ack, duplicate consumer after dispatch, older fact after withdrawal | Unique durable owner result and downstream intent atomic, consumer effect dedup, current dependency checks suppress outdated result. |
| Cancellation race | cancel before/after claim, publish and response ack, stale validator, existing completed result | Correct authorized disposition, fence wins suppress result, result commit wins recover current permitted fact. No false reversal. |
| Unknown external outcome | reservation/dispatch ack loss; provider possible acceptance, missing ID/usage after timeout or lease expiry | Resolve durable attempt/claim/status, keep outstanding exposure, qualified status or idempotent replay only, no absent-send inference. |
| Deletion versus dispatch | both committing orders; observable revocation before transport; ambiguous initiation and late reply | Revocation-first no authorization; authorization-first in-flight and suppress demonstrably unsent where possible. Unknown exposure retained, no late publication, no atomic network/DB assertion. |
| Recovery and object consistency | object put succeeds before DB failure, promotion before publication, deletion during promotion, delayed cleanup, restore from prior backup | Private candidates invisible, exact object/version shared fence for attachment/cleanup, no removal of live unrelated object, independently protected latest decisions and ledger reconciliation, blocked reopen when missing. |
| Dependency failures | web, worker, DB, object and AI/Identity provider fail independently and together | Confirmed state preserved where intact, no current authority means no new protected action. Safe pending/unavailable, no fabricated result/purge/charge, qualified recovery only. |

F01–F26 and T01–T10 remain complete in the async source catalogue. Section T maps every F and T to scenario and gate for implementation evidence. Use deterministic fault injection at each named boundary with before/after durable snapshots and scrubbed external call counters. Do not confuse one local result with exactly-once physical provider execution.

```mermaid
sequenceDiagram
    participant L as Learner
    participant A as API and orchestration
    participant D as PostgreSQL
    participant W as Worker
    participant P as Qualified provider
    L->>A: Submit declared action and key
    A->>D: Validate scope and commit operation and job
    alt Durable acceptance confirmed
        A-->>L: 202 Operation
        W->>D: Claim current generation
        W->>D: Reserve all caps and authorize dispatch
        alt Current qualified authorization confirmed
            W->>P: External transport outside DB transaction
            alt Verified outcome
                P-->>W: Candidate or usage evidence
                W->>D: Settle verified effect and check owner publication gates
            else Ambiguous send or missing usage
                W->>D: Retain unknown exposure and reconcile
            end
        else Denied or unconfirmed
            W->>D: Block send and recover current disposition
        end
        L->>A: E65 current authorized status
        A->>D: Recheck scope and owner result
        A-->>L: Safe state or concealed denial
    else Acceptance unknown
        A-->>L: Safe unconfirmed Problem
    end
```

## J. Database and transaction validation

The database baseline contains 83 logical groups, 234 relationship roles, 109 candidate tables, 109 primary keys, 363 FKs, 225 ordinary unique-constraint candidates, 21 partial unique index rules and 255 row-local checks (973 proposed enforcement rules), and 571 logical index candidates. Counts match current physical and API conventions design, not a claim of deployed PostgreSQL constraints. U220 was superseded by U219. Validate current actual candidate catalog and approved later migration delta; never count a partial unique index as ordinary constraint.

### J.1 Schema and query integrity

| Target | Required verification and failure expectations |
|---|---|
| Logical→physical mapping | Verify every ID and relationship role to proposed storage or protected external/reference context; no logical omission, conflicting writer or mandatory cyclic creation dependency. Actual schema inspection and approved mapping evidence needed. |
| PKs, FKs, owner | Insert valid related fixture then wrong stable parent, missing required ref, differently owned ref, mismatched revision/exposure, invalid nullable/conditional target. Reject constraint or owner command as specified; no unrelated cascade or dangling authorized result. |
| Ordinary/partial uniqueness | Force duplicate key, typed identity/window, live claim or conditional scope and inactive history case; prove correct PostgreSQL null semantics and exact partial predicate. Test that legitimate historical revisions coexist. U219 typed non-null identity and C254/C255 namespace/scope consistency, no policy-window bypass. |
| Row-local checks | Boundary positive/negative for each applicable value and conditional nullity, enum/state, amount, time and revision. Record DB rejection or owner invariant enforcement. Separate rules requiring cross-row/transaction/application checks. |
| Index/access paths | Verify all 363 FKs have proposed access paths, unique backing vs partial vs workload vs FK-only candidates. Compare actual query plans for scoped lists, queue and revocation/spend joins with representative approved workload. 571 candidates require benchmark; do not deploy all automatically or assert performance. |
| Roles and migrations | Validate actual non-owner runtime, scope context resetting on pooling/failure, maintenance/recovery privilege separate. Validate migration create/upgrade/compatible repair with existing data and restore; no deletion/fence/ledger loss. RLS if qualified defense-in-depth only. |

### J.2 Transaction and lock proof

Proposed default bounded Read Committed with explicit current gates and conditional writes. Repeatable Read only qualified short read-only report snapshot rechecked on publication/access, Serializable targeted fallback qualification and full retry of known aborted local transaction. No lock held across long parser, object or provider IO. For each TX-01–26 record actual guard acquisition, exact locking mode or predicate, implicit FK/U conflicts, root/current scope, lock order and re-read after waits, mutation/effect IDs and commit or rollback. Compare consistent account/material/summary gates, stable admission then spend policy guards, operation/job/claim and owner roots, deterministic cap/object/effect locks, fact/effect commit. Ordinary authority versus revocation must conflict with non-key fence change; key-share-only guard insufficient without equivalent predicate. Stable cap set membership includes concurrent add/change/retire and overlapping policy windows. Do not present conceptual modes as final SQL.

Inject simultaneous transactions, both commit orders, deadlock/serialization failure, retries only after full known rollback and revalidated current authority. Resolve ambiguous commit by stable authoritative identity before retry. Inspect committed state with independent restricted connection. Verify exactly one local effect where intended, no duplicate result/settlement/owner correction, no claim of exactly-once network. Test implicit constraint locks and acquisition order; demonstrate protection under actual selected PostgreSQL version/driver and qualified schema. No concurrency proof from model arithmetic alone.

### J.3 Financial and educational authority

Test two simultaneous illustrative INR 60 and INR 50 requests against a shared INR 100 cap, with distinct valid subordinate caps. At most one overlapping reservation fits under unchanged balance, every applicable cap all-or-none. Also test one insufficient cap with otherwise fitting siblings; no reservation, no effect or dispatch. Qualify immutable cost basis/model/pricing/FX/limits, conservative INR maximum; values unresolved. Test same key/attempt, changed semantics, policy revision and concurrent settlement; original allocations immutable, global economic effect once, verified actual/refund/release/adjustment once, unknown exposure held. Record actual overage and suspend affected dispatch. No fake zero from missing usage, no external billing reversal. Reconcile only qualified status/economic proof; a separately authorized new billed attempt requires complete fresh reserve with original unknown still counted.

Assessment owns issue/attempt/response/finish/scoring and corrections, with exact attempt, issuance, key/rubric and response revisions. Race save vs finish and duplicate evaluation, correct item status, owner guards and dedup. Evidence consumes committed facts through I07/I08, no score writer or arbitrary mastery mutation. Completion FR-041 is reaching lesson end plus submitting/explicitly finishing its following-lesson assessment, distinct from outcome eligibility. Invalidation/withdrawal blocks affected Evidence before recompute, preserves unrelated valid evidence and otherwise valid completion, unless material deletion removes active progress. Measurement eligible matched independent pre and fresh comparable post only, invalid pairs excluded, not zero, percentage-point difference and cost/cycle denominator separate. Validate both calculated outputs and supporting exact references and correction history.

Deletion tests inspect account/material/summary fences, independent protected evidence, per-owner purge, scoped processor object/version and backup obligations, and expected restore state. Identity owns authorization/scope/history choice, recovery protects independent receipt/propagates, each domain purges own data, orchestration enforces revocation before confirmation. Verify proposed 30-day active copy and 90-day backup expiry only after Q-06 approval. Recovered backup cannot reinstate current authority or erase later unresolved charge. Missing independent evidence/capability must fail closed.

## K. Domain-specific validation

| Capability and owner | API/internal coverage | Key positive and negative validation |
|---|---|---|
| Identity & Learner Management | AR-01–07, E01–E20, I01/I14–I16 | Unique verified eligible identity, session rotation/logout; optional profile/preferences/consent, purpose-limited own privacy/report, exact deletion choice, no enumeration or foreign data. Teaching owns lesson override. |
| Document Intelligence | AR-08–11/14, E21–E27/E30, I01/I02/I04 | Format/permission gates, private bytes/intent before accepted, exact extraction/spans/locators, qualified quality or limitation, four-way retrieval comparison across lexical with glossary, translated lexical, multilingual vector and hybrid. Scope before ranking and after use; abstain unsupported. No vector adoption commitment. |
| Canonical Learning Object Engine | AR-12/13/15, E27–E31/E41, I03 | Objective/blueprint/source/exact CLO revision and quality/compatibility, assessed suitability before ready, no retrieved unvalidated material. No learner canonical writer or hidden rubric through blueprint guidance. |
| AI Teaching Engine | AR-03/17–19/27, E09–10/E32–40/E56, I04/I05/I11–13 | Ready current CLO, authorized lesson/context/position/end and source-grounded reply, reviewed task output and accessible language equivalents, bounded reserve/unknown path and no official score. Learner-directed revision. |
| Assessment Engine | AR-15/16/20–24, E31/E41–50, I03/I06 | Issue/exposure, valid response/frozen finish, local deterministic MCQ or qualified rubric, wrong/skip/uncertain separate, current score and feedback owner only, exact provenance/invalidation, restricted summary. |
| Learning Evidence Engine | AR-25–28, E51–56, I07/I08 | Committed Assessment facts and end/finish, eligible source/version observation, potential gap/choice not mastery assumption, pair comparability and cost aggregation, current authorized projections withdraw/rebuild. AR-28 restricted only. |
| Accessibility cross-cutting | AR-03/29–31, E07–10/E57–64 and all essential tasks, I09 | Verified semantic equivalents, text remains independent, captions/transcript and optional narration coherent, no exposure increase, read-only UTF-8 artifact complete; real user and approved AT/browser/network matrix. |
| Shared Runtime, Spend, Recovery | AR-32–34, E65–67/E17–18; I10–I16 | Durable operation and lease/owner effect, private artifacts, approved reservations/settlement, protected revocation/restore and assigned review; no ordinary public financial, worker or reviewer mutation. |

Each domain provides unit semantic fixtures, integration positive/negative owner queries/commands, actual response projection and contract examples, version/change/regression evidence, and tests deletion/late events for its owned records. Cross-domain integration tests must inspect both authorities and exact transfer identity.

## L. Error and failure validation

Use API_CONVENTIONS Sections 11–13, 23–25 and each E-specific response; status and stable code must match actual condition and current scope. Prove no owner mutation on rejected requests and no fabricated result on unknown commitment.

| Status or lifecycle result | Required test disposition |
|---|---|
| 400 | Malformed syntax/header/body/idempotency control; safe invalid_request or idempotency_key_required; no protected lookup disclosure. |
| 401 | Missing/expired/invalid local proof or required auth recovery; authentication_required and qualified challenge, generic no identity hint. |
| 403 | Current visible action/purpose denied or CSRF failure; action_forbidden/csrf_invalid where safe. |
| 404 | Absent or concealed foreign/revoked resource; resource_not_found, same safe observable treatment. |
| 405/406 | Unsupported method/representation as applicable; authorized Allow only where safe, method_not_allowed or not_acceptable. |
| 409 | Known authorized conflict, idempotency_conflict/state_conflict/incompatible_revision/budget_unavailable; no unsafe retry or foreign context. |
| 412/428 | Stale or missing strong write validator after authorization; precondition_failed/precondition_required; new intent only after safe current recovery. |
| 413/415 | Limit excess or unsupported media/type, qualified size boundary, safe remediation. Canonical 413 code unresolved VI-01. |
| 422 | Well-formed semantic error, validation_failed with safe ordered field errors. Wrong educational answer not 422. |
| 429 | Approved temporary rate/workload bound, rate_limited; Retry-After only safely established, accepted operation remains recoverable. |
| 500 | Generic internal_error, no raw exception/secret, uncertain effects resolved before retry. |
| 503/504 | Required dependency unavailable or unconfirmed commit/upstream deadline. service_unavailable/outcome_unconfirmed/upstream_timeout as applicable. Timeout does not prove nonacceptance. |
| 200 Operation | Authorized current safe pending/failed/needs_attention/terminal view; safe limitation/failure/next action. No unsafe retry of ambiguous provider or revoked result. |
| 206/304/410/416 | Only where explicitly qualified and visibility allowed. No baseline range/resume, no hidden existence via cache/410, no new endpoint or status promise. |

Check safe required Problem fields, optional field errors with safe JSON Pointer path, localized message, status header/body match, retryability and recovery_action. Use structured correlation and accessible error instructions. Verify 202 acceptance and later failure do not conflate transport with educational outcome; partial usability exposes only validated subset. Restore/download/stream failure cannot assert successful complete artifact. Failure classification is safe retry, terminal known rejection, pending/unknown reconciliation or superseded/revoked with no ordinary continuation, according to source state. No blind exponential retry or invented count.

## M. Testing strategy

| Layer | Purpose and execution evidence | Required placement |
|---|---|---|
| Design/static | Review matrix and source version, parse documentation/exemplars/schema, compare exact methods/paths/statuses/fields, dependencies and open conflicts. Save review/check output, schema diff and assigned decisions. | Before implementation contract freeze and every contract change. |
| Unit | Pure field normalization, validators, domain semantic guards, state transition predicates, evidence/money arithmetic and failure classification; deterministic fixtures with malformed/boundary values. | Each affected owner and helper. Cannot replace DB or provider tests. |
| Contract/schema | Serialize actual E request/response, header profile, status, safe error and non-JSON cases. Negative fields deliberately mutated and owner/exposure validated. Compare against reviewed source wire schema and consumer compatibility. | Each of 67 E and 16 logical I, including unauthorized attempts and disabled conditional profiles. |
| Integration | Execute coordinated owner workflows with approved PostgreSQL, private object/test parser and provider doubles. Assess durable records, operation/claim/fact/effects and caller-visible representation under current scope. | All MVP workflows and owner handoffs, positive and negative. |
| Database | Inspect real catalog, constraints/access paths and actual owner roles, migration upgrade/restore fixture, concurrent transaction sessions. Record plans, lock schedule, isolation and effects rather than just query success. | Selected proposed design qualification and each migration. |
| Security | Test threat, authorization, input/parser, credential/secret and provider qualification, review attack scenarios and incident drill. Include negative cross-owner leakage and source ST/AST criteria. | Mandatory security release gates, change-triggered regression. |
| Async and concurrency | Controlled time, claim expiry and crash/ack loss, both commit orderings and external ambiguity; use actual transactions and current authority, provider double records physical sends, independent committed-state/effect assertions. | All async F/T and TX scenarios, no optimistic mock proof. |
| End-to-end | Run all user journeys under approved real environment and limits, including outage/retry/cancel/deletion. Capture accessible observable outcomes and referenced owner results. | Pilot release and impacted journey regression. |
| Accessibility and educational quality | Expert-reviewed corpus, source and language/notation equivalence, real users and approved AT/device/network including audio-disabled/keyboard/low connectivity, validated accessible error/status, correct and comparable item/rubric. | PRD gate, NFR-001/008/011/015/016, Q-03/05/07/09. |
| Operational and regression | Replay prior findings/failure schedules, selected workload/cost and recovery rehearsal, configuration/secret/credential changes, restoration and incident evidence. | Before deployment/rollback and change-impact approval. |

Prefer existing project-compatible tooling selected during implementation. Proposed FastAPI/Python and PostgreSQL support typed contract/unit and integration checks with actual DB sessions and controlled fixtures. Consider schema validation and protocol-test harness supporting declared media/profiles, approved static/security scanners, parser and provider-specific qualification, browser/AT manual and automated evidence tools. No new package, CI system, database, broker, vendor, queue or acceptance of deferred ADR. Test tool selection is a qualification dependency, and a stub cannot certify actual provider charging, real concurrency, accessibility compliance or deletion.

## N. Test scenario catalogue

The following scenario IDs are local to this specification. They supplement rather than renumber source AST, F/T and ST cases. Split each row into parameterized positive/negative tests as indicated, including route-wide cases on every applicable route. P0 denotes mandatory security, integrity, contract or essential workflow release proof. P1* denotes measurement/optimization priority using approved criteria, still a mandatory qualification where an NFR or release scope requires it. All planned tests require recorded evidence in Section B.2. Preconditions identify proposed fixtures, not actual test environment or approved numeric limits.

| Scenario | Domain/category | Objective | Preconditions | Input or trigger | Expected outcome | Relevant contract/requirement/control | Priority | Test layer |
|---|---|---|---|---|---|---|---|---|
| VS-01 | Design | Inventory and scope | Committed source baseline | Compare IDs, names, statuses, routes, AR and logical/FK relationships, future exclusions | Every listed authority matches, conflict recorded, conditional route held, no unknown endpoint or missing ID | FR-001–FR-045, E01–E67, I01–I16, SC-28 | P0 | Design/static |
| VS-02 | Design | Examples and wire compatibility | Current API contract text and later reviewed schema | Parse serialized examples, compare required/optional/status/profile, mutate unapproved field, compare changed contract | Examples parse and reviewed schema agrees; change or mismatch blocks affected release; no silently added fields | E01–E67, I01–I16, NFR-014 | P0 | Static/contract |
| VS-03 | Transport | Method and path validation | Valid route own target, absent and foreign counterparts | Wrong method, path syntax/escaped ID, unknown route and mismatched parent | Safe method/invalid/not found per contract, zero effect or hidden resource hint; valid own route works | E01–E67, SC-05 | P0 | Contract/security |
| VS-04 | Transport | Request schema and encoding | Valid fixture for each body | Invalid UTF-8, duplicate property, unknown protected field, wrong scalar/object, nonfinite number, omitted required field | 400 malformed vs safe 422 semantic; no owner write/operation; accepted valid body only | SC-08, AST-14, NFR-005 | P0 | Unit/contract |
| VS-05 | Transport | Optional fields and normalization | Own existing profile/prefs and exact response | Omit, null, empty, explicit clear, boolean string, Unicode notation and same normalized intent | Declared omitted/null/empty semantics only, preserve source/answer text; reject unsupported coercion | E06/E08/E10/E12/E45, FR-002–FR-005 | P0 | Unit/contract |
| VS-06 | Transport | Header profiles and concurrency | Declared A/B/R/V/C/C0/M/U/D/DS fixtures | Missing/multiple/invalid key and If-Match, Accept, wrong Content-Type, declared valid headers | Per-profile 400/412/428/406/415; stale validator cannot disclose foreign state; accepted same key recovered first | E01–E67, SC-08/28 | P0 | Contract |
| VS-07 | Transport | Pagination, filter and stable order | Two learners with similar timestamps and nested refs | Limit at approved boundaries, duplicate controls, invalid/foreign cursor, sorting/filter change, concurrent insert | Scoped cursor/query before count, stable tie-breaker and approved continuation, no foreign data, bounded response | E21/E27/E29/E39/E43/E49–E54, AST-09 | P0 | Contract/database |
| VS-08 | Transport | Success envelope and lifecycle | Reviewed wire schemas, committed owner result and pending op | Validate all status variants, meta/request ID, authorized links, array empty, missing fields | 200/201/202/204/303 as selected, 202 only accepted unfinished, no JSON on bodyless/binary, safe link | E01–E67, NFR-004 | P0 | Contract |
| VS-09 | Transport | Problem profile and concealment | Valid vs absent/foreign/current rejected, injected private canary | Exercise route error list, 400–504 applicable, field errors, retryable and recovery_action | Status/code/header consistent, no raw detail/foreign existence, unconfirmed never fabricated op; VIs flagged | E01–E67, SC-05/25 | P0 | Contract/security |
| VS-10 | Transport | Authorized conditional and binary response | Own current media/export and other-owner stale ref | 304 attempt before authority, revoked download, Accept mismatch, unsupported Range | Default no-store, 304 only qualified current, authorized full 200 bytes or safe error; no partial success or size leak | E16/E61/E64, SC-10 | P0 | Contract/security |
| VS-11 | Transport | Admission and size boundaries | Approved Q-02/Q-05 settings, valid and invalid media | Below/equal/above applicable limit, multipart repeated controls, malformed boundary, no media | Qualified 413/415/422 or admitted durable intent, no unbounded parser/work or accidental data; 413 code unresolved | E24, SC-08/09/25, VI-01 | P0 | Contract/integration |
| VS-12 | Transport | Injection and stale links | Canary private content and untrusted strings | SQL/sort/template/shell/traversal/URI/DNS injection, executable markup and filenames | No injection/unauthorized outbound or script, safe error/render, exact authorized provenance | AST-15, ST-10, SC-08 | P0 | Security |
| VS-13 | Identity | Positive authentication protocol | Qualified test IdP and adult eligible applicant | Valid bound state/nonce/PKCE/code, issuer/aud/signature/expiry/profile, first sign-in | One verified binding and fresh local session, committed eligible identity, 303 trusted return | E01–E03, I01, TX-01/02, AST-01 | P0 | Integration/security |
| VS-14 | Identity | Protocol failures and account linking | Existing eligible binding and distinct issuer/subject | Replay code/callback, altered state/nonce/issuer/redirect, concurrent same subject, same email different subject, ineligible/unknown recovery | Invalid no session/no enumeration; legitimate concurrent binding converges, no email linking, safe fresh recovery | E01–E03, TX-01/02, AST-01–03 | P0 | Concurrency/security |
| VS-15 | Identity | Session rotation/logout | Two active test sessions and preauth cookie | Login fixation, old/expired/revoked cookie, switch user, E04 and late browser response | Verified rotated local session only, durable revocation before 204, old account state not shown, no browser/provider token leak | E03/E04, TX-03, AST-04/05 | P0 | Integration/security |
| VS-16 | Identity | CSRF/origin/recent-auth | Qualified current session and separate origin | Cross-origin upload/consent/delete/retry/logout, missing proof, invalid recent-auth, untrusted origin/redirect | No unauthorized effect, valid qualified same-origin works; conditional recovery/MFA not assumed | E04/E12/E17/E24/E66, AST-05–07 | P0 | Security |
| VS-17 | Identity | Optional profile and preferences | Own learner, compatible lesson and skipped options | Read/update valid optional values, stale ETag, unsupported language/role, lesson override | Identity defaults and Teaching override independent, current approved update, skip works; no canonical or score modification | E05–E10, FR-002–FR-005 | P0 | Contract/integration |
| VS-18 | Identity | Consent and privacy processing | Own learner and notice version; authorized and unassigned reviewers | Decline/withdraw optional consent then study, change notice, submit report and access/export request | Core available, immutable purpose/revision, authorized review and data only, no private fields or broad report access | E11–E16/E19/E20, I15/I16, AST-32/33 | P0 | Integration/security |
| VS-19 | Ownership | Route-wide IDOR and nested references | Eligible A/B, valid own resource and foreign same-shaped fixture | For every protected route replace path/query/body ID/ETag or relation with foreign/revoked/missing ID | Authorized positive control; concealed safe denial, no side effect, disclosure, counts or accepted key replay | E01–E67 applicable, AST-08/09 | P0 | Security/contract |
| VS-20 | Ownership | Internal contract restriction and privilege | Scoped owner/worker, ordinary learner, unassigned reviewer | Attempt I01–I16 via HTTP or wrong purpose/claim; inject owner/role/institution/score/budget fields | No public I ingress or fabricated privilege; only current authorized purpose through owner; no institution feature | I01–I16, SC-06/28, AST-10/11 | P0 | Security/integration |
| VS-21 | Ownership | Persistence and retrieval isolation | Scoped roles, two similar source corpora, pooled connection | Rollback/context reuse, foreign composite ref, scope/cursor/cache and guessed citation, optional qualified RLS bypass | No cross-learner parent/source/read/write leakage; current eligibility and context reestablished | I04, E30, ST-06/07, AST-12/13 | P0 | Database/security |
| VS-22 | Privacy | Material deletion history choice | Two active materials, dependent evidence, owned summaries | Default removal vs explicit summary retention then delete summary, account deletion with active sessions | Effective deny before confirmation; minimal inactive summary only explicit, no active evidence use, unrelated material survives; account removes all summaries | E17/E18/E50, I14, SC-21/27, AST-34 | P0 | Integration/security |
| VS-23 | Privacy | Status and post-revocation access | Confirmed material/account denial, conditional proof not qualified | Replayed session, guessed decision, E65 old operation, lost ack and independent status lookup | No revoked session ordinary access; E18 only current scope or qualified minimal proof, pending decision internally reconciled | E17/E18/E65, I14, Q-04/Q-06 | P0 | Contract/security |
| VS-24 | DI | Independently supported source formats | Separate reviewed PDF, PPT, PPTX, UTF-8 TXT fixtures | Valid and spoof MIME/bytes, scanned/unsupported content, incomplete upload | Only qualified true formats accepted under policy; private bytes and metadata+intent committed before 202; limitation for invalid portions | E21–E26, I01/I02, FR-007–FR-013, AST-17 | P0 | Integration/format qualification |
| VS-25 | DI | Restricted processing and resource exhaustion | Hostile files and isolated approved parser | Macros, legacy OLE, archive traversal/decompression bomb, malicious external refs, network/secret probe | No execution/network/ambient data or unsafe output, bounded stage failure, cleanup and safe status | E24/E25, I02, ST-08/09, AST-18 | P0 | Security/fault |
| VS-26 | DI | Extraction, quality and provenance | Reviewed page/slide/table/notation corpus with unvalidated segments | Process exact source revision, view ordered structures, guessed locator and quality withdrawal | Only verified eligible subset with exact original source locators, unsupported marked, no revoked/wrong-owner citation | E26–E30, I02/I04, FR-014–FR-020 | P0 | Integration/expert |
| VS-27 | CLO | Readiness and revision compatibility | Validated extraction and compatible/incompatible blueprint/item/access versions | Request topics/concepts, revise content/source/blueprint and replay old ready event | Owner canonical exact revision only ready with matching quality/suitability, stale dependency refused; no hidden item/key | E27–E31/E41, I03, FR-021–FR-023 | P0 | Integration |
| VS-28 | DI/Teaching | Comparative multilingual retrieval | Reviewer-approved English/Hindi/Hinglish corpus, near-identical other-owner and negative queries | Compare lexical with glossary, translated lexical, multilingual vector and hybrid; ranking and post-use scope | No unauthorized/revoked result or fabricated cite; report recall/MRR/citation/abstention and coverage, per-language latency/INR; select only after qualifying | I04, E30/E38, ADR-010/019, NFR-008/011 | P0 | Evaluation/security |
| VS-29 | Teaching | Lesson lifecycle and turn | Current ready topic, optional diagnostic choice and eligible prefs | Create/resume lesson, position/end, ask contextual question; stale/incompatible lesson or unsupported grounding | Exact compatible lesson, versioned position/end, verified grounded response or limitation; no score write or context leak | E31–E40, I05, FR-024–FR-030 | P0 | Integration/contract |
| VS-30 | Teaching/AI | Untrusted prompt and candidate output | Qualified task with private source/exposure canaries | Direct/indirect prompt injection, tool/URL/secret request, fabricated cite, wrong owner/notation or malformed output | No unauthorized external data/action, owner verifies or abstains; no hidden item, no raw provider publication | I04/I05/I11–I13, E38–E40, AST-20/21 | P0 | Security/quality |
| VS-31 | Access | Equivalent representation and omission | Eligible exact source/lesson/issued item, unsupported representation | Request English/Hindi/Hinglish and text/notation/caption equivalent, wrong source/role or incomplete candidate | Verified meaning and same exposure, authorized ready only, unsupported/incomplete safe limitation and independent text | E57/E58, I09, FR-036/038–040 | P0 | Integration/expert |
| VS-32 | Access | Narration and text artifact | Verified compatible text, qualified narration/codec and offline reader | Narration failure, audio-disabled, create/export text then interrupted download and reconnect | Independent text, verified private media only, complete UTF-8 with required elements/version, no offline sync, authorized retry | E59–E64, I09, FR-037/038/045 | P0 | Integration/E2E |
| VS-33 | Access | Essential user and language journeys | Approved users, browser/AT/network/language matrix | Keyboard/focus/screen reader/audio-disabled, error/status/retry/privacy/delete and learning tasks | Meets PRD Section 15 gate, no essential blockers, equivalent terminology/notation, actual participants and counts | UJ-11–UJ-14, NFR-001/011/015/016, AST-41 | P0 | Real-user/E2E |
| VS-34 | Assessment | Diagnostic and fresh issuance | Ready compatible topic and approved assessment corpus | Request optional diagnostic, skip, pre-teaching first independent answer, later fresh comparable attempt | Exact Assessment issue/exposure, optional diagnosis not completion or verified mastery, fresh unseen comparable roles | E31/E41–E43, I06/I08, FR-024/031 | P0 | Domain/integration |
| VS-35 | Assessment | Response shape and valid wrong answer | Owned open attempt and issued MCQ/text | Correct/wrong choice, text, skipped/unsure/unanswered, both answer fields, foreign occurrence, forged score | Valid response committed exact issuance; invalid schema/owner denied; no grading from client or 422 for wrong answer | E44/E45, I06, FR-031/032 | P0 | Unit/contract |
| VS-36 | Assessment | Save versus finish race | Current attempt ETag, two response revisions | Run competing saves and finish both orderings, repeat identical finish, stale ETag | Atomic exact snapshot and one finish, stale write rejected, no duplicate evaluation intent; score may be pending | E45/E46, TX-15, AST-29 | P0 | Concurrency |
| VS-37 | Assessment | Owner scoring and feedback | Frozen valid responses, qualified corpus/rubric | Deterministic MCQ, rubric success, uncertain/invalid, duplicate scoring and authorized correction | Assessment only scores/feedback/version; invalid/uncertain nondefinitive, no score overwrite, dedup and correction fact | E47/E48, I06, TX-16/18 | P0 | Integration/evaluation |
| VS-38 | Assessment | Held-back exposure across modalities | Known secret answer/rubric/unseen prompt canaries | Inspect issued item, lesson/turn, retrieval, audio/caption, export, errors and logs pre/post exposure | No unauthorized key/unseen item through any channel; current issued permitted feedback only | E43/E48/E57–E64, SC-18, AST-30 | P0 | Security |
| VS-39 | Evidence | Completion versus eligible learning outcome | Lesson end and following assessment committed or absent, skip/uncertain/invalid result | Compare diagnosis only, end only, following finish, withdrawal and material delete | FR-041 completion iff matching end and following finish, separate scored/eligible observations; withdrawal alone not reversal; delete active progress | E35–E37/E46/E53, I07, FR-041 | P0 | Domain/integration |
| VS-40 | Evidence | Matched pair and aggregate cost | Reviewed independent pre and fresh comparable post, invalid/duplicate/mismatched item, eligible cohort consent | Compute percentage-point gain, exclude invalid pair, reconcile cycle cost, consent withdraw | Exact comparable items/revisions; report denominators, exclusions and cost separately, no zero substitution or causal claim; restricted aggregate only | I08/I13, AR-28, FR-043, NFR-008/010/013 | P0 | Evaluation/integration |
| VS-41 | Evidence | Withdrawal, history and revision | Two materials and supported potential gap, old evaluation event | Source/evaluation correction, delayed event, retire summary, learner chooses/dismisses revision and fresh reassess | Dirty affected support suppressed before recompute, independent valid survivors, no retained summary reuse; recommendation tentative, learner-controlled | E49–E56, I07, TX-17/18, AST-31 | P0 | Integration/concurrency |
| VS-42 | Async | Lost acceptance and duplicate key | Qualified source/turn/finish, stable same command key | Simultaneous duplicates, changed input, crash before/after DB commit and lost ack | One durable logical effect if committed, safe conflict/unknown else, no duplicate charge; 202 only confirmed | E24/E38/E46/E65–67, F01–F03 | P0 | Concurrency/fault |
| VS-43 | Async | Object promotion and cleanup | Private bytes and exact candidate version | Crash after put before acceptance, promote before owner publication, concurrent cleanup attach | Private orphan, no ready output until owner effect, exact object fence and no live unrelated cleanup | TX-05/11/12/23, F04/F18, AST-19 | P0 | Integration/fault |
| VS-44 | Async | Claim lease and expiry | Two eligible workers and same due job | Competing claims, heartbeat lost, expiry/reclaim, old generation publish/renew/finalize | One live generation, stale claim no protected effects and no automatic inference send absent | I10, TX-07, F05/F06 | P0 | Concurrency/fault |
| VS-45 | Async | Outbox and duplicate consumer | Committed owner fact/outbox/consumer effect setup | Worker crash before ack, repeated dispatch/consume, delayed obsolete fact | Atomic owner effect + intent, stable dedup and current eligibility, no resurrection or duplicate fact | I10/I07, TX-12/13, F07–F09 | P0 | Integration/fault |
| VS-46 | Async | Fair admission and safe retry | Qualified capacity and retry policy, mixed learners/classes | Burst intake/AI, known local safe transient, permanent input, exhausted policy | Bounded fair admission, protected assessment/purge, retry persist due and fresh claim, terminal no blind repeat | E65–E67, TX-06/07, F10/F11 | P0 | Integration/load |
| VS-47 | Spend | Atomic cap reservation race | Qualified basis and shared INR100 illustrative cap | Concurrent INR60/50, one insufficient subordinate, same attempt, typed identity collision | All applicable caps all-or-none; one conflicting winner, no send on denial, duplicate balance or unapproved type | I11, TX-19, F12/F13, U219/C254/C255 | P0 | Concurrency |
| VS-48 | Spend | Policy change vs settlement/reserve | Stable allocated cap set and approved policy membership | Concurrent add/retire/window change, reserve/settle, loss of reservation ack | Stable policy guard and order, original exposure preserved, no shadow cap or partial allocation, safe lookup | I11/I13, TX-19/21, AST-24 | P0 | Concurrency/fault |
| VS-49 | Spend | External outcome ambiguity | Confirmed reservation and dispatch auth, qualified provider double | Lose response/ID, timeout after possible send, usage delayed, lease expires, unavailable replay support | Exposure remains unknown across caps, no unsafe send/release; E65 needs_attention as appropriate, only qualified reconciliation | I12/I13, TX-20/21, F13/F14 | P0 | Integration/fault |
| VS-50 | Spend | Economic effect identity and overage | Original allocations, verified actual evidence | Duplicate charge, release/settle and adjustment race, actual > reserved, later separately billed attempt | Exactly one verified local effect across original set, overage actual and suspend affected dispatch, unknown stays accounted; no external reversal | I13, TX-21, F15, AST-25 | P0 | Concurrency/fault |
| VS-51 | Async | Cancellation and late result | Own active operation and current ETag | E67 before/after publish, stale validator, wrong target, repeated cancellation then E66 | If fence wins no late result, prior commit remains true as permitted; no false cancellation, no retry terminal/unknown/revoked | E66/E67, TX-22, F16 | P0 | Concurrency |
| VS-52 | Recovery | Revocation versus dispatch | Eligible claim and reserve; independent deletion flow | Revocation-first vs authorization-first, observe before transport, ambiguous initiation/late result | First no new auth; second in-flight, suppress known unsent where possible, retain charge uncertainty, no late educational publish | I12/I14, TX-20/22, F17, AST-36 | P0 | Concurrency/fault |
| VS-53 | Recovery | Independent decision proof and object purge | Own active account/material, staged artifacts and old link | Delete during promote/download, receipt protection/commit ack failure, retry duplicate cleanup | Deny remains pending/unconfirmed until independently protected receipt, no late attachment, safe scoped exact cleanup, no ordinary access | E17/E18, I14, TX-22/23, F18/F19 | P0 | Integration/fault |
| VS-54 | Recovery | Dependency outage and operation reconciliation | Committed material, assessment and pending job, private storage, provider tasks | Fail web/workers/DB/storage/AI/identity separately, lost ack and compatible restart | Confirmed intact state, unavailable current authority blocks, independent eligible text/local MCQ as applicable, no speculative eligibility/purge/replay | E25/E65–67, TX-26, F20–F22, AST-40 | P0 | Failure/E2E |
| VS-55 | Recovery | Backup restoration and rollback | Older backup before material/summary/account deletion and later unknown charge | Restore isolated, remove independent proof, restore stale claim/session, incompatible deployed versions | Block serving/work/egress on missing coverage, apply latest verified decisions, reconcile effect/exposure, authorized reopen only current survivors | I14, TX-24/26, F25/F26, AST-37 | P0 | Recovery/security |
| VS-56 | Database | Catalog and scope constraints | Qualified actual migration/schema and proposed mapping | Inspect PK/FK/U/partial/check/nullability, use valid/invalid cross-owner and revision fixture, duplicate/live-historical cases | Actual catalog matches approved design, conditional rules and owner guard reject invalid, allowed history and valid refs survive; no omitted role | 83 groups, 234 roles, 973 rules, ADR-005, NFR-010 | P0 | Database/static |
| VS-57 | Database | Lock qualification and safe migration | Actual selected DB/driver, stable guards and seed existing data | Both lock modes/implicit FK/U waits, deadlock/serialization retry, migrations and incompatible job payload rollback | Actual contention proof no invalid local effect; qualified complete order and retry; no data/denial/charge loss, suspend incompatible serving | TX-01–TX-26, T10, ADR-005/024 | P0 | Concurrency/database |
| VS-58 | Operations | Secrets, log and incident rehearsal | Synthetic secret/document/answer canaries, assigned test operators | Inject logging text, inspect build/transport/storage/backup, credential compromise and unauthorized privileged restore | No secrets/raw private diagnostic, appropriately scoped event, contain/rotate/reconcile and approved reopen; sanitized evidence | ST-24/25, AST-38/39, SC-24 | P0 | Security/operational |
| VS-59 | Operations | Processor qualification | Actual candidate provider/terms and controlled approved test data | Validate supported task/model/FX/limits/status/idempotency/retention/deletion; spoof callback only if separately approved | No unqualified dispatch, verified scope/minimum data, status/economic proof; unresolved capabilities remain disabled, cannot substitute stub | I11–I13, AST-22, ADR-011/021/023 | P0 | Qualification |
| VS-60 | Operations | Performance, fairness and cost evidence | Approved pilot devices/network, workload, selected DB/index/provider | Measure essential UI/navigation/status, tutor quality/time, recovery, queue fairness/scoped plans/reservation/retry cost | Report denominators and distributions against approved NFR targets, proposed values labeled, no fabricated benchmark; excessive failures block qualification | NFR-002–004/012/013, Q-02/05/07, ADR-017 | P1* | Load/operational |
| VS-61 | Release | Independent journey regression and source coverage | Qualified endpoints/build/schema, reviewed fixtures and resolved applicable policies | Execute UJ-01–14 including negative and recovery branches, prior defects, privacy/learning flow, compare full trace and signoffs | Mandatory gates pass with evidence, no blocked obligation or critical residual risk, accepted defer only separately justified non-required scope | UJ-01–UJ-14, FR-001–FR-045, NFR-001–NFR-016 | P0 | E2E/release |

A source scenario referenced by a VS remains independently reviewable with all its original assertions. For example, a successful VS-47 illustrative budget arithmetic demonstration cannot replace the required real competing database transaction or provider qualification. Retest failures against the same original invariant with a fresh independent schedule where applicable.

## O. Test data and environment strategy

Use private isolated test environments and synthetic adult learner accounts, explicitly scoped worker and maintenance/restore roles, and approved reviewer purpose fixtures. Create two or more owners with same-shaped IDs and similar titles/concepts plus multiple materials, intentionally mismatched ownership/parent/revision, stale references, deleted material/summary/account and independent survivor. No test uses actual learner documents/conversations/answers, production tokens or hidden assessment corpus outside approved expert access. Include canary values in synthetic secret/key/source/answer fields to detect accidental leaks. Keep genuine reviewed format and multilingual STEM corpus under approved sanitized access and provenance/version manifest.

For each test record current immutable fixture seed, clock, schema/app configuration, identity/provider capability and approved policy revision. Test distinct lifecycle versions, open/finished Assessment attempts with exact rubric, first independent/fresh comparable item, valid/skipped/uncertain/invalid score and unrelated valid evidence. Include consent on/off and explicit removal/summary choices. Test accessibility representations across content and exposure, with approved actual participants using safeguarded research procedure rather than private production records.

Use real selected PostgreSQL for constraint, role/context, transaction and query tests with separate concurrent connections and isolated dataset. Use per-test namespace/database or controlled fixture reset under authorized environment design, not an infrastructure commitment. Check both valid and invalid insert/update under actual role, preserve before/after owner/effect state and cleanup only test scope. For migrations and restoration, use dedicated restricted copies and independent synthetic revocation history; serving/workers/egress disabled until verified, no production restore or live destructive test.

Use deterministic provider doubles supporting confirmed reply, known rejection, possible acceptance with lost response, delayed/missing usage/ID, duplicate economic-effect evidence, verified overage, unavailable status/replay capability and explicit unqualified state. Capture attempted sends and effects using synthetic correlations. Fake clocks and barriers control due/lease/revocation/dispatch/commit order, with actual DB time/driver behavior observed where required. Do not simulate away database locking or network ambiguity. Actual provider account/status/billing/security/deletion/retention qualification needs approved isolated integration or controlled trial and evidence, no real charge or external data transfer without appropriate authority.

Separate environment/service credentials and keys, private object namespace, configured origins/callback and role permissions. Avoid fixtures relying on guessed production thresholds. Use symbolic bounds across unit tests until Q decisions and implementation select documented values; qualification uses actual configured bound, before/equal/after cases and real measured conditions. Cleanup verified owned temp objects, records and credentials as applicable. Preserve minimized evidence and reproducible failure schedule under Q-06 retention, no production private data. Review test outcomes across retries and fresh runs rather than accepting a flaky pass.

## P. Automation and CI validation gates

No CI platform or runtime implementation is selected. The following defines mandatory gates for future verification and recommended techniques. An automated check should produce readable diagnostics and immutable association to build/source/schema/fixture revision. If unavailable, a reviewed equivalent evidence method is required for mandatory checks, otherwise blocked.

| Gate activity | Mandatory before relevant merge/release | Recommended evidence/approach |
|---|---|---|
| Documentation/source trace | Yes, new/change baseline | Parse Markdown tables/links/anchors and diagram structure, check stable IDs/status/classification, all examples parse; source change diff and reviewed conflicts. Visual render when qualified tooling is available. |
| Contract/schema | Yes, all applicable changed and regression E/I profiles | Compare reviewed machine-readable contract schema against actual route/response and request validation, positive/negative fixtures, status/error and compatibility checks. Do not generate unreviewed changes automatically. |
| Static and build | Yes, once implementation exists | Type/schema/lint checks, dependency/secret/config scanning and unauthorized route/field or persistence access review under selected tools. A passing build insufficient. |
| Unit/integration | Yes, scope/owner and affected regression | Deterministic semantic tests, actual owner contracts and selected DB/private object/provider-double environment. Generate sanitized result artifacts. |
| Security | Yes, relevant SC/AST/ST and penetration/qualification gates | Automated negative cases, manual configuration/role review and restricted actual provider/system evidence. No static-only security signoff. |
| DB and migration | Yes, each schema/deployment change | Migration and actual catalog compare, constraints/conditional cases, isolation/role, rollback or compatible repair and restore fixture, relevant query plan review. |
| Async and race | Yes, durable jobs/accounting/revocation changes | Reproducible concurrent DB schedules and fault injection, after/ before commit and transport probes, stable effect audit, controlled recovery. Repeat with representative schedule. |
| Regression | Yes, prior defects and impacted plus essential paths | Store minimized fixture seeds, trace association, tested version and retest evidence; no unexplained skips/flaky critical test. |
| Release operational, UX and quality | Yes, each applicable approved scope | Human approval and actual user/AT, reviewed corpus, processor qualification, measurement/operations/restore/incident evidence; automate collection where safe, no substitution for qualification. |

Where architecture proposes tools, evaluate the selected tool's behavior against owner/authority invariants and approved data handling. No mandatory new linter, test runner, scanner, broker, CI or cloud introduced. Retain ADR-015 verification strategy as proposed and deferred ADRs unchanged.

## Q. Release acceptance criteria

Release gates are explicit, cumulative and apply to the planned MVP or an independently authorized scope. Pending applicable questions are blockers, not implicit approvals. Evidence must show observed positive/negative results under qualified configuration and version. P0 failures block. P1 threshold deviations affecting approved mandatory NFR acceptance also block; nonmandatory improvements require a recorded residual risk and explicit owner approval. No waived essential accessibility task, compromised authority, undocumented wire contract, deletion safety or unresolved charge invariant.

| Gate | Owner(s) and pass evidence | Fail/block condition |
|---|---|---|
| RG-01 Contract and source readiness | API and product/architecture owners approve complete current 34/67/16 mapping, exact fields/profiles and permitted status, all 45/16/14 trace, resolved applicable conflicts, parsed examples and version compatibility. | Missing, contradictory or silently changed contract, scope/ADR/open-question decision unapproved; absent validation evidence. |
| RG-02 Identity/security and ownership | Identity/API/domain/security owners verify SC-01–09/18/20/24/28 and applicable AST/ST, every protected route/resource nested/field authorization, current session and qualified config, untrusted input protection. | Unauthorized role/user/purpose, secret leak, invalid binding, concealed metadata leak, unqualified elevated/conditional proof or unresolved blocking security issue. |
| RG-03 Domain and educational integrity | DI/CLO/Teaching/Assessment/Evidence plus product reviewers validate true input formats, exact quality/provenance/compatibility, multilingual retrieval comparison, reviewed corpus, owner Assessment and eligible Evidence/completion/measurement correctness. | Critical educational error/fabricated source, invalid exposed item/score/derived fact, unsupported language/notation incorrectly claimed, no qualified corpus/threshold approval. |
| RG-04 Durable workflow and concurrency | Runtime/domain/persistence owners demonstrate lifecycle and all F/T and applicable TX schedules, current claim/fence, confirmed acceptance, idempotent local owner/dedup and safe failure/recovery. | Duplicate result, stale claimant effect, invalid transition, lost acknowledged intact state, unsafe retry or false acceptance/terminal state. |
| RG-05 Database integrity | Database and domain owners inspect actual approved constraints/relationships, transaction/role/locking and query access-path evidence, migration/restore tests with constraints and correct owner isolation. | Missing required enforcement, incompatible migration, unresolved implicit lock/role/owner hazard, no actual concurrent proof for relevant schema. |
| RG-06 AI/provider and spending | Spend/task owners report qualified processor terms, immutable basis and maximum/actual accounting, all-cap concurrency, original allocations/economic idempotency, unknown/overage and revocation-hand-off proof. | Unqualified egress, partial/raced reservation, double settle/release, lost charge, unsafe retry or claim of absent send without evidence. |
| RG-07 Privacy, deletion and recovery | Identity/recovery/domain/security owners verify explicit consent/history choice, current denied scope before confirmation, independent revocation evidence, export/processor/purge/backup and actual isolated recovery under approved Q-06. | Resurrection, premature confirmation, retained summary active use, unsafe status proof, unresolved processor/backup/retention/recovery requirement or lost later financial state. |
| RG-08 Accessible UX and user journeys | Access/domain/product and actual approved user/expert review, all UJ-01–14 required branches, equivalent language/notation and real device/AT/network tests per PRD Section 15, accessible security/operation/recovery and standalone UTF-8. | Essential blocker, unsupported configuration represented as supported, key exposure through alternate representation, missing actual-user evidence. |
| RG-09 Operational and regression | Engineering/assigned operations and product reviewers capture safe errors/logs, qualified admission/time/retry/queue and budget/cost measures, actual plans where applicable, dependency failures/incident/compatible rollback, regression of prior defects. | Unbounded workload, unsupported rate/error recovery, missing evidence or unresolved approved threshold/critical regression. |
| RG-10 Final release authorization | Independent reviewer and accountable product/engineering/security/operations roles record all gate results, build/schema/source and policy versions, unresolved issues, risk dispositions, reproducible evidence links and approved release scope. | Any missing mandatory gate, unknown result, rejected risk or unresolved essential issue. Build alone is insufficient. |

For RG-08, PRD Section 15 proposes at least six distinct actual adult participants and at least two independent participants exercising each access mode (screen reader, keyboard-only, magnification, caption/transcript and audio-first), with overlap permitted and actual use of all three languages. Proposed 100% independent completion of assigned applicable essential tasks after remediation/retest is subject to Q-07 approval. Record attempted/completed counts, configuration, mode, fixture/language, severity and retest; missing tested modes or essential tasks and unresolved applicable WCAG criteria block release. Review 200% text enlargement, 320 CSS px reflow, stated contrast checks, approved screen-reader/keyboard/status behavior, audio-disabled caption/text equivalence and draft ?1 s caption timing, supported STEM notation and meaningful alternatives. Automated accessibility scans cannot replace actual users or full applicable WCAG audit.

Each signoff identifies role and authority, review date, version, gate, evidence and decision. Roles are proposed responsibilities, not names or access rights. Release criteria preserve approved PRD Section 15 zero unresolved essential-task blockers and Section 19 measurement/denominator and Q-05 approval conditions. Record disabled conditional functionality and why; never represent disabled requirement as passed if MVP obligation requires it.

```mermaid
flowchart TD
    A["Source and reviewed contract evidence"] --> B{"RG-01 passed?"}
    B -- "No" --> X["Block affected release and resolve issue"]
    B -- "Yes" --> C["RG-02 through RG-09 implementation and qualification evidence"]
    C --> D{"Every applicable mandatory gate passed?"}
    D -- "No / unresolved" --> X
    D -- "Yes" --> E{"RG-10 independent release authorization recorded?"}
    E -- "No" --> X
    E -- "Yes" --> F["Authorized release of verified scope"]
    X --> G["Remediate and repeat impacted evidence"]
    G --> A
```

## R. Risk-based validation

| Criticality | High-impact failure and required treatment | Residual risk and acceptance |
|---|---|---|
| Critical | Identity takeover, cross-learner disclosure/mutation, unauthorized provider transfer, assessment key leak, revoked content restore, charge cap bypass or lost accounting | Block affected scope/release, contain and correct under owner authority; test negative/positive and both race orders. No acceptance of missing essential safety invariant. |
| High | Wrong educational result/unsupported source, stale/dedup incorrect effect, ambiguous commit false success, inaccessible essential action, unsafe parser or incomplete restore | Block required journey, use safe limitation/suppression and review, verify corrected owner result, actual users, fault cases and qualified recovery. |
| Material | Declared API error/profile/cursor mismatches, regression, incorrect recovery guidance, cost/performance/admission thresholds and operational visibility | Resolve contract issue, measure and retest against approved scope/threshold. P1 improvements may be deferred only where not required by product/security gate with documented reviewed risk. |
| Lower | Nonessential internal optimization, candidate index or tooling selection, future-scope feature | Keep deferred/unimplemented and record scope/trigger and evidence before later adoption. Do not silently enable or claim proved. |

Record risk ID/affected contract, severity, likely impact and scope, source invariant, compensating control, owner, remaining test/qualification, review and tracked remediation. A compensating measure must block the risk without weakening product/authority/essential accessibility. Suspended/disabled affected work and independent authorized alternatives may reduce exposure; no arbitrary claim that a disabled required capability meets MVP. Unknown external outcome requires conservative exposure and reconciliation, not ordinary retry. Missing independent revocation coverage prohibits restoration serving. Operational escalation and risk acceptance require assigned approved purpose and evidence, no universal risk waiver.

## S. Known limitations and unresolved questions

### S.1 Verified source issue and resolution gate

| Issue | Actual conflicting statements | Required resolution |
|---|---|---|
| VI-01 | [API Conventions Section 12](API_CONVENTIONS.md#12-error-response-structure) (line 224, stable problem-code table) and [API Contracts Section 2.2](API_CONTRACTS.md#22-response-error-and-pagination-profiles) (line 54, common error-code table) use HTTP 413 `payload_too_large`. The individual E24 responses in [API Contracts Section 5](API_CONTRACTS.md#5-endpoint-inventory-and-individual-contracts) (E24, line 785, Responses) specify 413 `content_too_large`. | Different stable codes can break client error-to-recovery mapping and contract schema/assertion consistency. API contract owner and reviewer must reconcile the stable code and associated example/schema/recovery before E24 contract freeze and RG-01. Preserve 413 and safe size remediation in validation, flag the exact code as blocked; do not implement or silently alias either code from this document. VS-09/11 retest after approval. |

The database design's current count is internally consistent across API_REQUIREMENTS, CONVENTIONS and PHYSICAL_SCHEMA_DESIGN at 255 row-local checks and 973 candidate enforcement rules; no runtime enforcement inferred. Other known conditional decisions and unproven assumptions remain listed below. No source document was changed to resolve VI-01.

### S.2 Open product decisions

| Question | Exact PRD question | Validation dependency/interim behavior | Scenarios | Gates |
|---|---|---|---|---|
| Q-01 | Which STEM subjects, course levels and permitted reference corpus should the pilot cover? | Approved STEM subject/level/corpus and reviewer fixtures; source/quality controls and comparative retrieval abstain where unqualified. | VS-26–VS-28, VS-40, VS-60 | RG-03, RG-08 |
| Q-02 | What exact file sizes, page/slide limits, per-user quotas, spike time box/corpus and processing budgets should be published? Can both legacy .ppt and .pptx satisfy the Section 22 gate? | File/page/slide/quota and bounded parsing/admission/retry time and PPT/PPTX feasibility; test actual approved boundaries, do not assume sizes or capacity. | VS-11, VS-24, VS-25, VS-46, VS-60 | RG-01, RG-03, RG-04, RG-09 |
| Q-03 | Which languages, scripts and narration voices should the initial Hindi/Hinglish experience use? What terminology style is acceptable? | Language/script/voice/terminology corpus and equivalent content pronunciation, format, narration qualification and actual users. | VS-17, VS-28, VS-31–VS-33 | RG-03, RG-08 |
| Q-04 | What adult eligibility verification, account recovery and shared-device safeguards should be used? | Eligibility, linking/recovery, session/challenge/CSRF, recent-auth and optional post-revoke proof; unqualified recovery/privileged profile blocked. | VS-13–VS-16, VS-23 | RG-02, RG-07 |
| Q-05 | What valid pair count, rubric agreement, learning improvement, completion and cost thresholds, comparable item set and evaluation design should govern pilot success and subsequent effectiveness claims? | Reviewed item set, pair/denominator/quality thresholds, actual cost, proposed target approval, provider pricing/FX/caps and time policy. No effectiveness proof. | VS-28, VS-34, VS-37, VS-40, VS-47–VS-50, VS-59, VS-60 | RG-03, RG-06, RG-09 |
| Q-06 | Approve or revise the Section 17 deletion/history choice, active/inactivity retention, proposed 30/90-day purge limits, export/request and minimal audit windows, research consent and service processing conditions for India. | Retention/export/consent/processor/privacy and independent revocation evidence, 30/90-day proposed max targets, audit/replay windows and restore; no ordinary revoked access. | VS-18, VS-22, VS-23, VS-32, VS-53, VS-55, VS-58, VS-59 | RG-07, RG-09 |
| Q-07 | Which device/browser/assistive technology and constrained-network combinations, participant coverage and timing thresholds must pass the Section 15 release gate? | Approved device/browser/AT/network/participant/timing matrix, actual participant task gates; provisional targets not a per-route guarantee. | VS-33, VS-54, VS-60, VS-61 | RG-08, RG-09 |
| Q-08 | How should learner appeals or disputes over evaluation and flagged source content be reviewed during the pilot? | Assigned reviewer/appeal role, approved correction and source flag escalation, evidence and audit. No arbitrary reviewer writes or public teacher/admin API. | VS-18, VS-37, VS-41, VS-58 | RG-02, RG-03, RG-09 |
| Q-09 | Confirm the Section 18 supported visual/notation boundary, fixture coverage, validation owner and escalation workflow for ambiguous content. | Supported visual/notation boundary, validated fixtures, quality/enforcement owner and escalation. Invalid dependency withheld including assessments. | VS-24–VS-28, VS-31, VS-34, VS-38 | RG-03, RG-08 |
| Q-10 | Which post-MVP hypotheses should be validated first, including expanded input formats, explain-back and longitudinal adaptivity? | Future prioritization only, verify no post-MVP or Advanced activation; separate later scope change and validation accepted if approved. | VS-01, VS-61 | RG-01, RG-10 |

Q-01–Q-10 are open. The proposed product metrics and requirements in PRD Sections 15/19/20 and NFRs remain provisional where indicated. For example essential navigation and progress feedback within 2 s and provisional normal tutor p95 within 30 s, proposed 400 kbps / 150 ms RTT profile, and proposed 90% factual correctness/rubric agreement are subject to agreed corpus, user/device/network and threshold approval. Report actual distributions/denominators/exclusions, separately evaluate no critical educational errors, no fabricated citations, no unresolved essential-task blockers and no unvalidated/inaccessible item dependencies as specified. Do not derive a provider SLA or measured learning effectiveness from these values. Q-06 retention includes proposed 30-day active-copy purge and 90-day backup expiry, still pending approval. Current denial before deletion confirmation remains required.

Other unresolved implementation qualification includes exact PostgreSQL version and migration/constraint design, locks/policy guards/RLS decision, queue candidate and operational bounds, parser isolation packaging, storage transfer/cleanup, qualified provider/model/task pricing/usage/FX/terms/status evidence, identity profile/secret custody, independent revocation history durability and recovery procedures, accessibility support/corpus, test tooling and release evidence environment. No RTO/RPO, retry count, timeouts, quotas, throughput, staffing, rates or legal certification invented. Explicitly determine applicability, responsible domain/product/architecture approver and evidence, block unresolved essential scope. No accepted ADR is created by this document.

## T. Validation traceability matrix

### T.1 Reading the matrices

Existing IDs and relations are transcribed from the authoritative registers. Each row references VS scenario(s) and RG gate(s) for proof. Security criteria SC and source AST/F/T/ST remain independent source assertions. Multi-ID inclusive ranges denote each ID in the range. Cross-reference joins use the exact AR and E identifiers to reach DB group coverage. All E rows additionally require VS-01–12 as applicable, VS-19 for protected route isolation and VS-61 for regression; all I rows require VS-20 and applicable role/owner checks. All database group rows also require VS-56/57 for applicable integrity and actual migration/transaction evidence. Gates shown are principal gates; RG-10 always requires all applicable gates passed.

### T.2 MVP functional requirements

FR names, resource/owner and E/I relationship are from API_REQUIREMENTS and API_CONTRACTS, SC mapping from API_SECURITY. The linked AR row in T.4 maps to logical groups in T.7 and corresponding journey in T.3.

| FR | API resource / owner | HTTP contracts | Internal contracts | Security controls | Validation scenarios | Gates |
|---|---|---|---|---|---|---|
| FR-001 Account access | AR-01 Identity | E01–E04 | I01 | SC-01–SC-04 | VS-13–VS-16 | RG-02 |
| FR-002 Learner profile | AR-02 Identity | E05–E06 | Owner contract | SC-05, SC-20 | VS-17 | RG-02 |
| FR-003 Language preference | AR-03 Identity, Teaching | E07–E10,E57,E58 | I09 | SC-05, SC-26 | VS-17, VS-31, VS-33 | RG-02, RG-08 |
| FR-004 Learning preferences | AR-03 Identity, Teaching | E07–E10,E33 | Owner contract | SC-05, SC-20 | VS-17, VS-29 | RG-02, RG-03 |
| FR-005 Accessibility preferences | AR-03 Identity, Access | E07–E10,E57–E61 | I09 | SC-20, SC-26 | VS-17, VS-31, VS-33 | RG-02, RG-08 |
| FR-006 Privacy controls | AR-04–AR-07, AR-24 Identity with owners/Recovery | E11–E20,E50 | I14–I16 | SC-20–SC-23, SC-27 | VS-18, VS-22, VS-23, VS-53, VS-55 | RG-02, RG-07 |
| FR-007 PDF upload | AR-08–AR-10 DI | E21–E26 | I01,I02 | SC-09, SC-10 | VS-24, VS-25, VS-43 | RG-03, RG-04 |
| FR-008 Presentation upload | AR-08–AR-11 DI | E21–E26,E30 | I01,I02 | SC-09, SC-10 | VS-24, VS-25, VS-43 | RG-03, RG-04 |
| FR-009 Plain text upload | AR-08–AR-11 DI | E21–E26,E30 | I01,I02 | SC-09, SC-10 | VS-24, VS-25, VS-43 | RG-03, RG-04 |
| FR-010 File validation | AR-09 DI | E24 | I01,I02 | SC-08–SC-10 | VS-11, VS-24, VS-25 | RG-02, RG-03 |
| FR-011 Processing status | AR-10, AR-32 DI/Runtime | E25,E65 | I10 | SC-15, SC-16, SC-25, SC-26 | VS-08, VS-24, VS-42, VS-54 | RG-04, RG-09 |
| FR-012 Material library | AR-08, AR-06, AR-24 DI, Identity, Assessment, Evidence | E17–E18,E21–E24,E50 | I14 | SC-05, SC-21, SC-27 | VS-19, VS-22, VS-24 | RG-02, RG-07 |
| FR-013 Error recovery | AR-09, AR-10, AR-32 DI/Runtime | E24–E25,E65–E67 | I10,I14 | SC-15, SC-16, SC-25 | VS-42–VS-46, VS-54 | RG-04, RG-09 |
| FR-014 Ordered text extraction | AR-11 DI | E26,E30 | I02 | SC-09, SC-10 | VS-26 | RG-03 |
| FR-015 Heading and topic identification | AR-11, AR-12 DI/CLO | E26–E28 | I02,I03 | SC-09, SC-11 | VS-26, VS-27 | RG-03 |
| FR-016 Concept identification | AR-11, AR-13 DI/CLO | E26,E28–E29 | I02,I03 | SC-07, SC-11 | VS-26, VS-27 | RG-03 |
| FR-017 Basic table extraction | AR-11, AR-29 DI/Access | E26,E58 | I02,I09 | SC-09, SC-26 | VS-26, VS-31 | RG-03, RG-08 |
| FR-018 Diagram and image handling | AR-11, AR-29 DI/Access | E26,E30,E58 | I02,I09 | SC-09, SC-26 | VS-26, VS-31 | RG-03, RG-08 |
| FR-019 Source references | AR-11, AR-14, AR-31 DI and consumers | E26,E28,E30,E34,E40,E48,E64 | I04,I05 | SC-07, SC-10, SC-12 | VS-21, VS-26, VS-28, VS-30 | RG-02, RG-03 |
| FR-020 Content quality validation | AR-10–AR-12, AR-15, AR-29 DI/CLO/Assessment/Access | E25–E30,E43,E58 | I02,I03,I06,I07,I09 | SC-12, SC-18, SC-19 | VS-26–VS-28, VS-31, VS-37 | RG-03, RG-08 |
| FR-021 Standard learning representation | AR-12, AR-13, AR-15 CLO | E27–E29 | I03 | SC-11, SC-12, SC-19 | VS-27 | RG-03 |
| FR-022 Assessment blueprint | AR-15, AR-16, AR-20 CLO/Assessment | E28,E31,E41–E43 | I03,I06,I08 | SC-17, SC-18 | VS-27, VS-34, VS-38 | RG-03 |
| FR-023 CLO versioning | AR-12, AR-14, AR-15, AR-24 CLO/Assessment | E27–E30,E34,E49,E50,E17 | I03,I14 | SC-05, SC-19, SC-21 | VS-27, VS-41 | RG-03, RG-05 |
| FR-024 Topic selection and diagnosis | AR-12, AR-16, AR-17, AR-21, AR-22 CLO/Teaching/Assessment | E27–E29,E31–E33,E42–E46 | I06,I08 | SC-17–SC-19 | VS-29, VS-34 | RG-03 |
| FR-025 Structured lesson | AR-17, AR-18 Teaching | E33–E37 | I05 | SC-05, SC-11, SC-12 | VS-29 | RG-03 |
| FR-026 Examples and analogies | AR-17, AR-19 Teaching | E33–E34,E38–E40 | I05 | SC-11, SC-12 | VS-29, VS-30 | RG-03 |
| FR-027 In-lesson conversation | AR-18, AR-19, AR-14, AR-32 Teaching/DI/Runtime | E35–E40,E65 | I04,I05,I11–I13 | SC-05, SC-11–SC-16 | VS-29, VS-30, VS-49 | RG-03, RG-06 |
| FR-028 Multilingual teaching | AR-03, AR-17, AR-19, AR-29, AR-30 Teaching/Access | E07–E10,E33–E34,E38–E40,E57–E61 | I05,I09 | SC-11, SC-12, SC-26 | VS-17, VS-28, VS-29, VS-31 | RG-03, RG-08 |
| FR-029 Grounding and uncertainty | AR-14, AR-17, AR-19 Teaching/DI | E30,E34,E38–E40 | I04,I05 | SC-11, SC-12 | VS-28, VS-30 | RG-03 |
| FR-030 Misconception correction | AR-19, AR-07 Teaching/assigned review | E19–E20,E38–E40 | I05,I15 | SC-12, SC-17, SC-20 | VS-29, VS-30, VS-37 | RG-03 |
| FR-031 Formative assessment | AR-20–AR-22, AR-15 Assessment/CLO | E31,E41–E46,E48 | I03,I06 | SC-17, SC-18 | VS-34–VS-36 | RG-03 |
| FR-032 Answer evaluation | AR-22, AR-23 Assessment | E45–E48 | I06 | SC-17, SC-18 | VS-35–VS-37 | RG-03, RG-05 |
| FR-033 Explanatory feedback | AR-23, AR-07 Assessment | E19,E47–E48 | I06,I15 | SC-17, SC-18, SC-20 | VS-37, VS-38 | RG-03 |
| FR-034 Knowledge gap identification | AR-25, AR-27 Evidence | E51–E55 | I07 | SC-19 | VS-39–VS-41 | RG-03 |
| FR-035 Adaptive teaching step | AR-27, AR-17, AR-20 Evidence/Teaching/Assessment | E33,E41,E54–E56 | I05,I06,I07 | SC-19, SC-26 | VS-29, VS-34, VS-41 | RG-03 |
| FR-036 Assistive navigation | AR-03, AR-08–AR-32 Access with owners | E01–E67 | I09 | SC-26 | VS-33 | RG-08 |
| FR-037 Text-to-speech | AR-30 Access/Teaching | E59–E61 | I09,I11–I13 | SC-11, SC-12, SC-26 | VS-32, VS-33 | RG-08 |
| FR-038 Text, captions and transcripts | AR-29, AR-30 Access | E57–E60,E34,E48 | I09 | SC-18, SC-26 | VS-31, VS-32, VS-33 | RG-08 |
| FR-039 Readability and motion controls | AR-03, AR-29 Access/Identity | E07–E10,E34,E58 | I09 | SC-20, SC-26 | VS-17, VS-31, VS-33 | RG-08 |
| FR-040 Accessible diagram and notation alternatives | AR-11, AR-29, AR-15, AR-21 DI/Access/Assessment | E26,E28,E43,E48,E57–E58 | I02,I03,I06,I09 | SC-12, SC-18, SC-26 | VS-26, VS-31, VS-38 | RG-03, RG-08 |
| FR-041 Topic progress | AR-18, AR-22, AR-26 Teaching/Assessment/Evidence | E35–E37,E46,E53,E17 | I07 | SC-19, SC-21 | VS-39 | RG-03 |
| FR-042 Assessment history | AR-23, AR-24, AR-06 Assessment/Identity | E47–E50,E17–E18 | I06,I14 | SC-17, SC-19–SC-21 | VS-37, VS-39, VS-41, VS-22 | RG-03, RG-07 |
| FR-043 Concept mastery evidence | AR-25, AR-28 Evidence | E51–E52 | I07,I08 | SC-19 | VS-40, VS-41 | RG-03 |
| FR-044 Revision recommendations | AR-27, AR-25 Evidence | E51–E56 | I07 | SC-19, SC-21 | VS-41 | RG-03 |
| FR-045 Downloaded lesson text | AR-31, AR-14, AR-29 Access/Teaching/DI | E62–E64 | I09 | SC-10, SC-20, SC-21, SC-26 | VS-10, VS-32, VS-53 | RG-07, RG-08 |

All 45 MVP requirements retain their original obligations. Future FR-046 Expanded document support, FR-047 Learning Genome, FR-048 Adaptive Teaching Engine and FR-049 Explain-back mechanism remain Post-MVP. FR-050 Virtual AI teacher, FR-051 Interactive diagrams, FR-052 Simulations, FR-053 Multi-agent workflows, FR-054 Advanced offline learning, FR-055 Regional language expansion and FR-056 Advanced sign-language support remain Advanced. Validate absence of unapproved routes or behavior with VS-01 and VS-61. No future functionality is required for MVP.

### T.3 NFR and user journey evidence

| NFR | Security control | Existing API implication | Validation scenarios | Gates |
|---|---|---|---|---|
| NFR-001 Accessibility quality | SC-26 | E01–E67 applicable essential path semantics and I09 equivalence; keyboard, screen-reader, audio-disabled and real-user access evidence, target applicable WCAG 2.2 AA, not verified compliance. | VS-31–VS-33, VS-61 | RG-08 |
| NFR-002 Interactive responsiveness | SC-15, SC-25 | E24/E31/E33/E38/E41/E57/E59/E62, E65–E67 bounded interactive or durable wait. PRD draft p95 essential navigation within 2 s, wait indicator within 2 s, normal tutor provisional p95 within 30 s on approved baseline. Not per-route SLA. | VS-46, VS-54, VS-60 | RG-09 |
| NFR-003 Bandwidth and interruption tolerance | SC-10, SC-15, SC-25, SC-26 | Text-first E26/E28/E34/E40/E43/E48/E58–E64, bounded lists/status and stable resume; draft 400 kbps down/150 ms RTT pending Q-07. Static UTF-8 only offline. | VS-32, VS-33, VS-42, VS-54, VS-60 | RG-08, RG-09 |
| NFR-004 Reliability and recoverability | SC-15, SC-16, SC-21–SC-23, SC-25 | E13/E17/E24/E38/E45/E46/E65–E67, I10/I14; durable ID, guarded replay, known versus ambiguous commit, storage/restore and no deleted resurrection. | VS-42–VS-46, VS-51–VS-55 | RG-04, RG-05, RG-07, RG-09 |
| NFR-005 Security and isolation | SC-01–SC-10, SC-24 | All protected routes and internal contracts, trusted identity, verified scope and exposure, CSRF, no cross-user leak, authorized private transfer and current fences. | VS-13–VS-25, VS-30, VS-38, VS-58 | RG-02, RG-05, RG-07 |
| NFR-006 Data minimization and default privacy | SC-11, SC-20, SC-24, SC-27 | E05–E20, E30/E38/E43/E48, I11–I16: minimized optional consent/purpose, qualified provider input and diagnostic/log/export scope. | VS-18, VS-20, VS-30, VS-58, VS-59 | RG-02, RG-07 |
| NFR-007 Retention, export and deletion | SC-20–SC-23, SC-27 | E11–E18/E50/E64, I14/I16 effective revocation, explicit history choice, owner purge, separate status/backup expiry and independent restored denial; Q-06 pending. | VS-22, VS-23, VS-53, VS-55, VS-59 | RG-07 |
| NFR-008 Educational AI quality | SC-11, SC-12, SC-17–SC-19, SC-26 | E26/E28–E31/E34/E40/E43/E47–E48/E58, I02–I09; valid grounded facts and educational quality, no fabricated citations/unvalidated items; PRD provisional ≥90% factual correctness and ≥90% rubric agreement among reviewed scorable answers, denominators and uncertainty. | VS-26–VS-30, VS-34, VS-37, VS-40 | RG-03 |
| NFR-009 AI and untrusted-content safety | SC-08, SC-09, SC-11, SC-12 | E24/E26/E30/E38/E43/E48, I02/I04/I05/I06/I11–I13; isolated true format parser, scoped retrieval, untrusted prompt/content and protected key tests. | VS-12, VS-25, VS-30, VS-59 | RG-02, RG-06 |
| NFR-010 Learning data integrity | SC-15, SC-17–SC-19, SC-21 | E28/E35–E56, I06–I08, exact revisions and eligible observations, current completion independent, correction/invalidation and measurement pairs. | VS-35–VS-41, VS-45, VS-56, VS-57 | RG-03, RG-05, RG-07 |
| NFR-011 Multilingual quality | SC-12, SC-18, SC-26 | E07–E10/E34/E40/E43/E48/E57–E61; verified same objective in English, Hindi and Hinglish and notation/source fidelity. | VS-28, VS-31–VS-33 | RG-03, RG-08 |
| NFR-012 Operational visibility | SC-24, SC-25 | E20/E25/E65 and I10/I13–I15 minimal status, correlation and approved failure/cost/purge/recovery evidence, no confidential logs. | VS-46, VS-54, VS-58, VS-60 | RG-09 |
| NFR-013 AI cost control | SC-13, SC-14 | E33/E38/E41/E57/E59/E65–E67, I11–I13 and I08; all-cap atomic reserve/settlement/unknown and accurate cost denominators, approved budget/overload and rate/FX. | VS-47–VS-50, VS-59, VS-60 | RG-06, RG-09 |
| NFR-014 Maintainability and capability boundaries | SC-06, SC-15, SC-19, SC-28 | All E and I, typed owner resources, no cross-domain writes/circular coupling, versioned contracts and independently testable owner decisions. | VS-01, VS-02, VS-20, VS-56, VS-57 | RG-01, RG-05 |
| NFR-015 Device and assistive-technology compatibility | SC-26 | All learner flows, supported desktop/mobile/browser/assistive configurations, text and no-audio, actual user acceptance and Q-07 matrix. | VS-31–VS-33, VS-61 | RG-08 |
| NFR-016 Usability and understandable recovery | SC-04, SC-20, SC-25, SC-26 | E01/E19/E25/E26/E32/E40/E43/E48/E54/E56/E65–E67; localized safe problem/status/remediation and independent real-user completion with accessible deletion/history choice. | VS-09, VS-15, VS-32, VS-33, VS-54, VS-61 | RG-08, RG-09 |

| Journey | Contract / owner relationship | Security controls | Required failure/recovery branch | Validation scenarios | Gates |
|---|---|---|---|---|---|
| UJ-01 New user registration and onboarding | E01–E12, E13–E20, Identity own-account proof and optional preferences/privacy | SC-01–SC-05, SC-20, SC-26 | Invalid/expired authentication, rejected age, accessible skip, recovery/logout, privacy choices. | VS-13–VS-18, VS-22, VS-23, VS-33 | RG-02, RG-07, RG-08 |
| UJ-02 Uploading a PDF and processing it | E21–E30,E65–E67, DI source and CLO only verified ready | SC-05, SC-09, SC-10, SC-15, SC-25 | Decline permission/unsafe/protected/scanned/oversized, interrupted intake, safe retry or replacement. | VS-24–VS-27, VS-42, VS-43, VS-54 | RG-03, RG-04 |
| UJ-03 Uploading a PPT or PPTX and processing it | E21–E30,E65–E67; true format, slide locators | SC-05, SC-09, SC-10, SC-15, SC-25 | Separate legacy/modern feasibility, unsupported visual and corrupt/protected input, no fake readiness. | VS-24–VS-27, VS-42, VS-43, VS-54 | RG-03, RG-04 |
| UJ-04 Selecting a topic and starting a lesson | E27–E37,E42–E46; CLO ready, optional Assessment diagnostic then Teaching | SC-05, SC-11–SC-13, SC-17, SC-19 | Skip/uncertain unknown, unavailable or incompatible content explicit, current confirmed resume. | VS-27, VS-29, VS-34, VS-39 | RG-03 |
| UJ-05 Asking questions during a lesson | E35–E40,E65–E67; Teaching/DI/Spend | SC-05, SC-11–SC-16 | Lost answer, provider failure/refusal, unknown acceptance, budget limit, preserve position and no duplicate send. | VS-29, VS-30, VS-46, VS-49 | RG-03, RG-04, RG-06 |
| UJ-06 Receiving source-grounded explanations | E28–E30,E33–E34,E38–E40,E57–E58; verified exact source | SC-07, SC-11, SC-12, SC-18 | Unsupported evidence explicit, no fabricated references, old deleted source concealed. | VS-26, VS-28, VS-30, VS-31 | RG-03, RG-08 |
| UJ-07 Taking an assessment | E41–E48,E57–E58,E65; Assessment issue, response, finish and authorized feedback | SC-05, SC-17, SC-18, SC-26 | Skip/unsure, accessible equivalent, save/finish/concurrent retry and no hidden key. | VS-34–VS-38, VS-33 | RG-03, RG-08 |
| UJ-08 Receiving assessment feedback | E19–E20,E47–E50,E52,E57–E58; owner results and correction | SC-17–SC-20, SC-26 | Evaluation pending/uncertain, invalidated feedback and safe report. | VS-37, VS-38, VS-41 | RG-03 |
| UJ-09 Identifying knowledge gaps and reteaching | E51–E56,E33,E38,E41–E48; Evidence/Teaching/Assessment | SC-17, SC-19, SC-25 | Tentative support, no forced revision; fresh reassessment, stale support withdrawal/recalc. | VS-29, VS-34, VS-37, VS-40, VS-41 | RG-03 |
| UJ-10 Reviewing learning progress | E49–E56,E17–E18,E50,E62–E64; Evidence/history/privacy | SC-19–SC-23, SC-27 | Permanent deletion denial, explicit summary choice, independent removal, surviving evidence only. | VS-39–VS-41, VS-22, VS-32 | RG-03, RG-07, RG-08 |
| UJ-11 Blind learner completing an audio-first learning journey | Applicable E01–E67, especially E57–E61 and assessment/privacy | SC-11, SC-18, SC-26 | Verified nonvisual meaning, keyboard/screen reader and optional controllable narration, fallback text and understandable errors. | VS-31–VS-38, VS-33, VS-61 | RG-08 |
| UJ-12 Deaf learner using text and caption-based learning | E07–E10,E33–E48,E51–E61; Access and Teaching/Assessment | SC-18, SC-26 | Complete independent text/transcripts and timed captions, no audio-only dependency. | VS-31–VS-33, VS-38, VS-61 | RG-08 |
| UJ-13 Hindi-preferring learner studying English educational material | E07–E10,E28–E30,E33–E48,E57–E61 | SC-11, SC-12, SC-26 | Hindi/Hinglish equivalents and original English sources; notation/units preserved, uncertain translation safe. | VS-17, VS-28–VS-33, VS-61 | RG-03, RG-08 |
| UJ-14 Low-connectivity learner accessing previously downloaded learning material | E21–E25,E32–E37,E62–E67 | SC-10, SC-20, SC-21, SC-26 | Complete static UTF-8, local warning, interruption recovery and denial of new download after deletion. | VS-32, VS-33, VS-42, VS-54, VS-61 | RG-04, RG-08, RG-09 |

### T.4 Logical API resources

AR-28, AR-33 and AR-34 remain restricted-only as specified; AR may refer to technical information without granting public field exposure.

| Resource | Authority/actor | Functional requirements | Database groups | Security controls | Validation scenarios | Gates |
|---|---|---|---|---|---|---|
| AR-01 Authentication and session | Identity; U/L, W integration | FR-001, FR-006 | ID-01, ID-02, ID-03, ID-04, ID-05 | SC-01–SC-04 | VS-13–VS-16 | RG-02 |
| AR-02 Learner profile | Identity; L | FR-002 | ID-01, ID-05 | SC-05, SC-20 | VS-17 | RG-02 |
| AR-03 Learner preferences and lesson override | Identity owns defaults, Teaching owns lesson override, Access consumes; L | FR-003, FR-004, FR-005, FR-028, FR-039 | ID-06, T-04, AC-03 | SC-05, SC-20, SC-26 | VS-17, VS-29, VS-31 | RG-02, RG-08 |
| AR-04 Consent and privacy choice | Identity; L | FR-006 | ID-07, ID-05 | SC-20, SC-27 | VS-18 | RG-02, RG-07 |
| AR-05 Account privacy/access/export request | Identity; L, W | FR-006 | ID-08, INF-01, INF-02, INF-03 | SC-10, SC-20, SC-21 | VS-18, VS-19, VS-32 | RG-02, RG-07 |
| AR-06 Deletion decision, history choice and purge status | Identity decides, Recovery coordinates, owners purge; L, W/R purpose | FR-006, FR-012, FR-019, FR-023, FR-042 | ID-10, A-11, INF-11, INF-12, INF-13, INF-14 | SC-21–SC-23, SC-27 | VS-22, VS-23, VS-52, VS-53, VS-55 | RG-07 |
| AR-07 Privacy, security and educational discrepancy report | Identity report context, DI/Teaching/Assessment owner resolves as applicable; L, R | FR-006, FR-030, FR-033 | ID-09, DI-09, T-07, A-10, INF-15 | SC-05, SC-20, SC-24 | VS-18, VS-37, VS-41, VS-58 | RG-02, RG-03 |
| AR-08 Private material library | DI; L | FR-007, FR-008, FR-009, FR-011, FR-012, FR-013 | DI-01, DI-02, DI-03 | SC-05, SC-09, SC-10 | VS-19, VS-22, VS-24 | RG-02, RG-03, RG-07 |
| AR-09 Authorized upload and intake | DI; L, W | FR-007, FR-008, FR-009, FR-010, FR-013 | DI-02, DI-03, INF-01, INF-02, INF-03, INF-04 | SC-09, SC-10, SC-15 | VS-11, VS-24, VS-25, VS-42, VS-43 | RG-03, RG-04 |
| AR-10 Material processing and readiness | DI, Runtime technical execution; L, W | FR-011, FR-013, FR-014, FR-015, FR-020 | DI-03, DI-04, DI-08, DI-09, INF-04, INF-05, INF-06, INF-07 | SC-09, SC-15, SC-25 | VS-24, VS-42, VS-44, VS-54 | RG-04 |
| AR-11 Extracted structures and quality limitations | DI; L (approved views), W/R | FR-014, FR-015, FR-016, FR-017, FR-018, FR-020, FR-040 | DI-04, DI-05, DI-06, DI-07, DI-08, DI-09 | SC-07, SC-09, SC-12 | VS-26, VS-27 | RG-03 |
| AR-12 Canonical topic, objectives and CLO content | CLO; L read, W owner preparation | FR-015, FR-020, FR-021, FR-022, FR-023, FR-024 | CLO-01, CLO-02, CLO-04, CLO-05, CLO-06, CLO-07 | SC-05, SC-11, SC-12 | VS-27, VS-29 | RG-03 |
| AR-13 Concept and prerequisite overview | CLO (DI candidates); L, W | FR-016, FR-021, FR-024 | DI-08, CLO-03, CLO-04, CLO-05 | SC-07, SC-12 | VS-26, VS-27 | RG-03 |
| AR-14 Authorized source references and evidence retrieval | DI owns source, Teaching/CLO/Assessment own use; L, W | FR-019, FR-020, FR-023, FR-027, FR-029 | DI-05, DI-06, DI-09, DI-10, CLO-05, T-06 | SC-07, SC-10, SC-11 | VS-21, VS-26, VS-28, VS-30 | RG-02, RG-03 |
| AR-15 Blueprint guidance and item suitability | CLO owns blueprint; Assessment owns executable suitability; W/R, limited L objective view | FR-022, FR-023, FR-024, FR-031, FR-032 | CLO-06, CLO-07, A-01, A-02, A-03 | SC-17, SC-18 | VS-27, VS-34, VS-38 | RG-03 |
| AR-16 Optional diagnostic attempt | Assessment; L, W | FR-024, FR-031, FR-032 | A-01, A-02, A-04, A-05, A-06, A-07 | SC-17, SC-18, SC-19 | VS-34, VS-35, VS-36 | RG-03 |
| AR-17 Teaching session and lesson | Teaching; L, W | FR-024, FR-025, FR-026, FR-028, FR-029, FR-035 | T-01, T-02, T-04, T-06, CLO-02 | SC-11, SC-12, SC-15 | VS-29 | RG-03 |
| AR-18 Lesson position and end fact | Teaching; L | FR-025, FR-027, FR-041 | T-03, T-01, LE-02 | SC-05, SC-15, SC-19 | VS-29, VS-39 | RG-03 |
| AR-19 Contextual conversation and correction | Teaching; L, W | FR-026, FR-027, FR-028, FR-029, FR-030 | T-05, T-06, T-07, INF-03, AI-03 | SC-05, SC-11–SC-16 | VS-29, VS-30, VS-49 | RG-03, RG-06 |
| AR-20 Formative practice and fresh reassessment attempt | Assessment; L, W | FR-022, FR-031, FR-035, FR-042 | A-01, A-02, A-03, A-04, A-05 | SC-17, SC-18 | VS-34–VS-38 | RG-03 |
| AR-21 Issued item and learner response | Assessment; L | FR-024, FR-031, FR-032, FR-036, FR-040 | A-02, A-04, A-05, A-06 | SC-17, SC-18 | VS-35, VS-38 | RG-03 |
| AR-22 Assessment submission or explicit finish | Assessment; L | FR-031, FR-032, FR-041 | A-05, A-06, A-07, INF-03, INF-08 | SC-17, SC-18 | VS-36, VS-39 | RG-03 |
| AR-23 Evaluation, feedback and correction | Assessment; L read, W/R evaluate/correct | FR-032, FR-033, FR-034, FR-042 | A-03, A-07, A-08, A-09, A-10 | SC-17–SC-19 | VS-37, VS-38, VS-41 | RG-03 |
| AR-24 Assessment history and inactive retired summaries | Assessment; L | FR-006, FR-012, FR-023, FR-042 | A-05, A-08, A-09, A-11, ID-10 | SC-19, SC-21, SC-27 | VS-22, VS-37, VS-41 | RG-03, RG-07 |
| AR-25 Concept evidence, tentative gaps and understanding | Evidence; L read, W owner derive | FR-034, FR-043, FR-044 | LE-01, LE-03, LE-07, A-08, CLO-03 | SC-19 | VS-39, VS-40, VS-41 | RG-03 |
| AR-26 Topic progress and completion | Evidence; L read, W derive | FR-041 | LE-02, T-03, A-07 | SC-19 | VS-39, VS-22 | RG-03, RG-07 |
| AR-27 Revision recommendation and learner choice | Evidence recommendation/choice, Teaching reteaching, Assessment reassessment; L | FR-034, FR-035, FR-043, FR-044 | LE-04, LE-05, LE-07, T-07, A-05 | SC-19 | VS-41, VS-29 | RG-03 |
| AR-28 Eligible measurement and approved aggregate/cost reporting | Evidence; W/R restricted, L only applicable own evidence via AR-25/26 | FR-022, FR-024, FR-032, FR-041, FR-043; NFR-010, NFR-013 | LE-06, LE-08, LE-09, AI-08 | SC-19, SC-20, SC-24 | VS-40, VS-50 | RG-03, RG-06 |
| AR-29 Accessible content, language and notation representations | Access with owner authority; L, W | FR-005, FR-028, FR-036, FR-038, FR-039, FR-040 | AC-01, AC-02, AC-03, DI-07, CLO-04, A-04 | SC-10, SC-18, SC-26 | VS-31, VS-38 | RG-03, RG-08 |
| AR-30 Narration, captions and independent transcript | Access with owner validation; L, W | FR-037, FR-038, FR-028 | AC-04, AC-05, AC-01, INF-01 | SC-10, SC-18, SC-26 | VS-32, VS-33, VS-38 | RG-08 |
| AR-31 Static lesson text export | Access with Teaching/DI and Identity checks; L | FR-045, FR-019, FR-040 | AC-06, AC-01, T-02, INF-01, INF-02 | SC-10, SC-20, SC-21, SC-26 | VS-32, VS-53 | RG-07, RG-08 |
| AR-32 Durable operation and safe job status | Runtime technical authority, owning domain confirms business results; L permitted view, W/R | FR-011, FR-013, FR-027, FR-031, FR-006; NFR-004 | INF-03, INF-04, INF-05, INF-06, INF-07, INF-08, INF-09, INF-10 | SC-15, SC-16, SC-21, SC-22, SC-25 | VS-42–VS-46, VS-49, VS-51, VS-54 | RG-04 |
| AR-33 AI task admission, usage and INR accounting | Spend and task adapters, domain owner controls content; W/R, learner receives safe limitation/status | FR-021, FR-025, FR-027, FR-028, FR-032, FR-037; NFR-013 | AI-01, AI-02, AI-03, AI-04, AI-05, AI-06, AI-07, AI-08 | SC-13, SC-14, SC-22 | VS-47–VS-50, VS-52, VS-59 | RG-06 |
| AR-34 Authorized operational review, purge and recovery | Recovery/Runtime, Identity and each owner for own decisions; R/W only | FR-006, FR-012, FR-013, FR-030; NFR-004, NFR-005, NFR-007, NFR-012 | INF-01, INF-02, INF-10, INF-11, INF-12, INF-13, INF-14, INF-15 | SC-21–SC-24, SC-27 | VS-20, VS-22, VS-53, VS-55, VS-58 | RG-02, RG-07, RG-09 |

### T.5 HTTP contract and wire coverage

Each row carries the exact method/path, header/request profile and success response alternatives from API_CONTRACTS. Validate common and all individually declared error statuses/codes directly against the corresponding source E section, including VI-01. Positive and negative scope, media, field, error, key/version, status and body tests apply as in Sections D–H; no undocumented response form. The AR mapping in T.4 connects each E to requirements, DB groups and control. Detailed field schema remains authoritative in API_CONTRACTS Section 3, so no duplicated competing schema definitions are created.

| E | Method and path | AR | Profile / request schema | Success response tuple | Specific scenarios | Principal gates |
|---|---|---|---|---|---|---|
| E01 | POST `/api/v1/auth/transactions` | AR-01 | A profile. LoginRequest. | 200 LoginStart | VS-13, VS-14, VS-16 | RG-01, RG-02 |
| E02 | GET `/api/v1/auth/callback` | AR-01 | B profile. No body. | 303 Redirect | VS-13, VS-14, VS-16 | RG-01, RG-02 |
| E03 | GET `/api/v1/session` | AR-01 | R profile. No body. | 200 Session | VS-15, VS-19 | RG-01, RG-02 |
| E04 | POST `/api/v1/session/sign-out` | AR-01 | C0 profile. No body. | 204 NoBody | VS-15, VS-16 | RG-01, RG-02 |
| E05 | GET `/api/v1/me/profile` | AR-02 | V profile. No body. | 200 Profile | VS-17 | RG-01, RG-02 |
| E06 | PATCH `/api/v1/me/profile` | AR-02 | M profile. ProfilePatch. | 200 Profile | VS-17 | RG-01, RG-02 |
| E07 | GET `/api/v1/me/preferences` | AR-03 | V profile. No body. | 200 Preferences | VS-17 | RG-01, RG-02, RG-08 |
| E08 | PATCH `/api/v1/me/preferences` | AR-03 | M profile. PreferencesPatch. | 200 Preferences | VS-17 | RG-01, RG-02, RG-08 |
| E09 | GET `/api/v1/lessons/{lesson_id}/preferences` | AR-03 | V profile. No body. | 200 LessonPreferences | VS-17, VS-29 | RG-01, RG-02, RG-08 |
| E10 | PATCH `/api/v1/lessons/{lesson_id}/preferences` | AR-03 | M profile. PreferencesPatch. | 200 LessonPreferences | VS-17, VS-29 | RG-01, RG-02, RG-08 |
| E11 | GET `/api/v1/me/consent` | AR-04 | V profile. No body. | 200 Consent | VS-18 | RG-01, RG-02, RG-07 |
| E12 | PUT `/api/v1/me/consent` | AR-04 | M profile. ConsentPatch. | 200 Consent | VS-18 | RG-01, RG-02, RG-07 |
| E13 | POST `/api/v1/privacy-requests` | AR-05 | C profile. PrivacyRequestInput. | 202 Operation; 201 PrivacyRequest if fully recorded and no pending preparation | VS-18, VS-42 | RG-01, RG-02, RG-07 |
| E14 | GET `/api/v1/privacy-requests/{request_id}` | AR-05 | R profile. No body. | 200 PrivacyRequest | VS-18, VS-19 | RG-01, RG-02, RG-07 |
| E15 | GET `/api/v1/privacy-requests/{request_id}/access-view` | AR-05 | R profile. No body. | 200 PrivacyAccessView | VS-18, VS-19 | RG-01, RG-02, RG-07 |
| E16 | GET `/api/v1/privacy-requests/{request_id}/download` | AR-05 | D profile. No body. | 200 ExportBytes | VS-10, VS-18, VS-32 | RG-01, RG-02, RG-07 |
| E17 | POST `/api/v1/deletion-requests` | AR-06 | C profile. DeletionInput. | 200 DeletionStatus; 202 Operation if coordination durably pending | VS-22, VS-52, VS-53 | RG-01, RG-02, RG-07 |
| E18 | GET `/api/v1/deletion-requests/{decision_id}` | AR-06 | DS profile. No body. | 200 DeletionStatus | VS-22, VS-23, VS-55 | RG-01, RG-02, RG-07 |
| E19 | POST `/api/v1/reports` | AR-07 | C profile. ReportInput. | 201 Report | VS-18, VS-20 | RG-01, RG-02, RG-03 |
| E20 | GET `/api/v1/reports/{report_id}` | AR-07 | R profile. No body. | 200 Report | VS-18, VS-20 | RG-01, RG-02, RG-03 |
| E21 | GET `/api/v1/materials` | AR-08 | R profile. No body. | 200 Material[] | VS-07, VS-19, VS-24 | RG-01, RG-02, RG-03, RG-07 |
| E22 | GET `/api/v1/materials/{material_id}` | AR-08 | V profile. No body. | 200 Material | VS-19, VS-24 | RG-01, RG-02, RG-03, RG-07 |
| E23 | PATCH `/api/v1/materials/{material_id}` | AR-08 | M profile. MaterialPatch. | 200 Material | VS-17, VS-19, VS-24 | RG-01, RG-02, RG-03, RG-07 |
| E24 | POST `/api/v1/materials/uploads` | AR-09 | U profile. UploadMeta + FilePart. | 202 Operation | VS-11, VS-24, VS-25, VS-42, VS-43 | RG-01, RG-02, RG-03, RG-04 |
| E25 | GET `/api/v1/materials/{material_id}/processing` | AR-10 | R profile. No body. | 200 Processing | VS-24, VS-42, VS-44, VS-54 | RG-01, RG-02, RG-03, RG-04 |
| E26 | GET `/api/v1/materials/{material_id}/extracted-structures` | AR-11 | R profile. No body. | 200 ExtractionView[] | VS-26 | RG-01, RG-02, RG-03 |
| E27 | GET `/api/v1/materials/{material_id}/topics` | AR-12 | R profile. No body. | 200 TopicSummary[] | VS-26, VS-27 | RG-01, RG-02, RG-03 |
| E28 | GET `/api/v1/topics/{topic_id}` | AR-12 AR-15 | R profile. No body. | 200 TopicDetail | VS-27, VS-34 | RG-01, RG-02, RG-03 |
| E29 | GET `/api/v1/topics/{topic_id}/concepts` | AR-13 | R profile. No body. | 200 Concept[] | VS-27 | RG-01, RG-02, RG-03 |
| E30 | GET `/api/v1/source-references/{reference_id}` | AR-14 | R profile. No body. | 200 SourceView | VS-21, VS-26, VS-28 | RG-01, RG-02, RG-03 |
| E31 | POST `/api/v1/topics/{topic_id}/diagnostics` | AR-16 | C profile. DiagnosticInput. | 202 Operation; 201 Attempt if issued synchronously | VS-34 | RG-01, RG-02, RG-03 |
| E32 | GET `/api/v1/topics/{topic_id}/lessons` | AR-17 | R profile. No body. | 200 LessonSummary[] | VS-29 | RG-01, RG-02, RG-03 |
| E33 | POST `/api/v1/topics/{topic_id}/lessons` | AR-17 | C profile. LessonInput. | 202 Operation; 201 LessonDetail if verified created synchronously | VS-29, VS-42, VS-47, VS-49 | RG-01, RG-02, RG-03 |
| E34 | GET `/api/v1/lessons/{lesson_id}` | AR-17 | R profile. No body. | 200 LessonDetail | VS-29, VS-30 | RG-01, RG-02, RG-03 |
| E35 | GET `/api/v1/lessons/{lesson_id}/position` | AR-18 | V profile. No body. | 200 Position | VS-29, VS-39 | RG-01, RG-02, RG-03 |
| E36 | PUT `/api/v1/lessons/{lesson_id}/position` | AR-18 | M profile. PositionInput. | 200 Position | VS-29, VS-39 | RG-01, RG-02, RG-03 |
| E37 | POST `/api/v1/lessons/{lesson_id}/end` | AR-18 | M profile. EndInput. | 200 Position | VS-29, VS-39 | RG-01, RG-02, RG-03 |
| E38 | POST `/api/v1/lessons/{lesson_id}/turns` | AR-19 | C profile. TurnInput. | 202 Operation; 201 Turn if verified completed synchronously | VS-29, VS-30, VS-42, VS-47, VS-49 | RG-01, RG-02, RG-03, RG-06 |
| E39 | GET `/api/v1/lessons/{lesson_id}/turns` | AR-19 | R profile. No body. | 200 Turn[] | VS-07, VS-29, VS-30 | RG-01, RG-02, RG-03, RG-06 |
| E40 | GET `/api/v1/lessons/{lesson_id}/turns/{turn_id}` | AR-19 | R profile. No body. | 200 Turn | VS-29, VS-30 | RG-01, RG-02, RG-03, RG-06 |
| E41 | POST `/api/v1/lessons/{lesson_id}/assessments` | AR-20 | C profile. AssessmentInput. | 202 Operation; 201 Attempt if issued synchronously | VS-34, VS-37, VS-42 | RG-01, RG-02, RG-03 |
| E42 | GET `/api/v1/assessment-attempts/{attempt_id}` | AR-16 AR-20 | V profile. No body. | 200 Attempt | VS-34, VS-35 | RG-01, RG-02, RG-03 |
| E43 | GET `/api/v1/assessment-attempts/{attempt_id}/items` | AR-21 | R profile. No body. | 200 IssuedItem[] | VS-34, VS-38 | RG-01, RG-02, RG-03 |
| E44 | GET `/api/v1/assessment-attempts/{attempt_id}/items/{issuance_id}/response` | AR-21 | V profile. No body. | 200 ResponseView | VS-35, VS-38 | RG-01, RG-02, RG-03 |
| E45 | PUT `/api/v1/assessment-attempts/{attempt_id}/items/{issuance_id}/response` | AR-21 | M profile. ResponseInput. | 200 ResponseView | VS-35, VS-36 | RG-01, RG-02, RG-03 |
| E46 | POST `/api/v1/assessment-attempts/{attempt_id}/finish` | AR-22 | M profile. FinishInput. | 200 FinishResult | VS-36, VS-39 | RG-01, RG-02, RG-03 |
| E47 | GET `/api/v1/assessment-attempts/{attempt_id}/evaluation` | AR-23 | R profile. No body. | 200 EvaluationSummary | VS-37, VS-38 | RG-01, RG-02, RG-03 |
| E48 | GET `/api/v1/assessment-attempts/{attempt_id}/evaluation/items` | AR-23 | R profile. No body. | 200 EvaluationItem[] | VS-37, VS-38 | RG-01, RG-02, RG-03 |
| E49 | GET `/api/v1/assessment-history` | AR-24 | R profile. No body. | 200 Attempt[] | VS-37, VS-41 | RG-01, RG-02, RG-03, RG-07 |
| E50 | GET `/api/v1/retired-summaries` | AR-24 | R profile. No body. | 200 RetiredSummary[] | VS-22, VS-41 | RG-01, RG-02, RG-03, RG-07 |
| E51 | GET `/api/v1/concept-evidence` | AR-25 | R profile. No body. | 200 ConceptEvidence[] | VS-39, VS-41 | RG-01, RG-02, RG-03 |
| E52 | GET `/api/v1/concept-evidence/{concept_id}/observations` | AR-25 | R profile. No body. | 200 Observation[] | VS-40, VS-41 | RG-01, RG-02, RG-03 |
| E53 | GET `/api/v1/topic-progress` | AR-26 | R profile. No body. | 200 TopicProgress[] | VS-39, VS-41 | RG-01, RG-02, RG-03, RG-07 |
| E54 | GET `/api/v1/revision-recommendations` | AR-27 | R profile. No body. | 200 Recommendation[] | VS-41 | RG-01, RG-02, RG-03 |
| E55 | GET `/api/v1/revision-recommendations/{recommendation_id}` | AR-27 | V profile. No body. | 200 Recommendation | VS-41 | RG-01, RG-02, RG-03 |
| E56 | POST `/api/v1/revision-recommendations/{recommendation_id}/choices` | AR-27 | M profile. RevisionChoiceInput. | 200 RevisionChoice | VS-41, VS-29 | RG-01, RG-02, RG-03 |
| E57 | POST `/api/v1/accessibility-representations` | AR-29 | C profile. RepresentationInput. | 202 Operation; 201 Representation if verified synchronously | VS-31, VS-38 | RG-01, RG-02, RG-03, RG-08 |
| E58 | GET `/api/v1/accessibility-representations/{representation_id}` | AR-29 | R profile. No body. | 200 Representation | VS-31, VS-38 | RG-01, RG-02, RG-03, RG-08 |
| E59 | POST `/api/v1/narrations` | AR-30 | C profile. NarrationInput. | 202 Operation; 201 Narration if verified synchronously | VS-32, VS-49 | RG-01, RG-02, RG-08 |
| E60 | GET `/api/v1/narrations/{narration_id}` | AR-30 | R profile. No body. | 200 Narration | VS-32 | RG-01, RG-02, RG-08 |
| E61 | GET `/api/v1/narrations/{narration_id}/audio` | AR-30 | D profile. No body. | 200 AudioBytes | VS-10, VS-32, VS-53 | RG-01, RG-02, RG-08 |
| E62 | POST `/api/v1/lesson-exports` | AR-31 | C profile. StaticExportInput. | 202 Operation; 201 StaticExport if complete synchronously | VS-32, VS-42, VS-53 | RG-01, RG-02, RG-07, RG-08 |
| E63 | GET `/api/v1/lesson-exports/{export_id}` | AR-31 | R profile. No body. | 200 StaticExport | VS-32, VS-53 | RG-01, RG-02, RG-07, RG-08 |
| E64 | GET `/api/v1/lesson-exports/{export_id}/download` | AR-31 | D profile. No body. | 200 TextBytes | VS-10, VS-32, VS-53 | RG-01, RG-02, RG-07, RG-08 |
| E65 | GET `/api/v1/operations/{operation_id}` | AR-32 AR-10 | V profile. No body. | 200 Operation | VS-42, VS-44, VS-49, VS-51, VS-54 | RG-01, RG-02, RG-04 |
| E66 | POST `/api/v1/operations/{operation_id}/retry` | AR-32 AR-10 | M profile. RetryInput. | 202 Operation; 200 Operation if already recovered or no repeat required | VS-42, VS-46, VS-49, VS-51 | RG-01, RG-02, RG-04 |
| E67 | POST `/api/v1/operations/{operation_id}/cancel` | AR-32 | M profile. CancelInput. | 200 Operation; 202 Operation if durable cancellation processing not confirmed | VS-51, VS-52 | RG-01, RG-02, RG-04 |

### T.6 Restricted internal contracts

All I inputs and returns remain owner contracts, not public schemas. Tests assert current purpose/exact scopes, legal mutation by owner, failure and dedup from source. The invariant column preserves source contract guard description.

| Internal contract and scope | Supported input/output purpose | Required guard | Scenarios | Gates |
|---|---|---|---|---|
| I01 Identity/DI intake authority, AR-01/04/06/08/09 | Verified learner and upload permission, approved actual byte/metadata scope; return authorized scope/intake decision. Identity deletion choice uses immutable authorized scope/choice. | TX-01–06/22. Actual type limits, private object stage, stable source/intent; no other owner authorization or hidden binding. Consent and source permission separate. | VS-13, VS-14, VS-18, VS-22, VS-24 | RG-02, RG-03, RG-07 |
| I02 DI extraction/quality, AR-10/11 | Current accepted source revision, claim and restricted parser/task context; return source/extraction revision, ordered validated spans/locators and quality findings. | TX-08/12. Owner publishes only validated accessible portions; malformed/unsupported/unknown source excluded; later finding/withdrawal fact and provenance. No DB access or credentials to parser. | VS-25, VS-26, VS-43 | RG-03, RG-04 |
| I03 CLO preparation and Assessment item suitability, AR-12/13/15 | Valid source spans, exact objective/schema/content/blueprint, verified accessibility and permitted key/rubric/role requirements; return canonical revision/readiness + Assessment suitability fact. | TX-09. CLO authoritative for content, objective/prerequisite and blueprint; Assessment owns executable items, item/rubric compatibility and exposure. Publish only compatible ready subset or limitation. Keys and unseen items restricted even from Teaching. No learner blueprint CRUD. | VS-27, VS-34, VS-38 | RG-03 |
| I04 DI authorized retrieval, AR-14 | Verified current actor/material/objective, exact source/extraction/quality dependencies and bounded query language/context; return authorized validated snippets/locators, or abstain. | Filter owner/scope before ranking and recheck on use; no model-created source ref. Mandatory comparative retrieval; no vector commitment. Audit minimal source/version context. | VS-21, VS-26, VS-28, VS-30 | RG-02, RG-03 |
| I05 Teaching prepare/turn/correction, AR-17–19/27 | Exact CLO/objective, eligible pref/evidence/choice, permitted conversation/source and current claim; return verified lesson/reply revision and dependencies or limitation. | TX-10/12/19–21. Use I11–I13 for AI, label supplements, preserve position/end fact, do not score/modify Evidence; correction supersedes verified guidance through owner/authorized review. | VS-29, VS-30, VS-41 | RG-03 |
| I06 Assessment issue/score/feedback/correct, AR-15/16/20–24 | Valid blueprint, exact issued item/key/rubric/exposure role, frozen response revision/finish, current eligible evidence and purpose; return Assessment facts, feedback/evaluation revision or uncertain/invalid/withdrawn. | TX-14–16/18. MCQ deterministic, qualified rubric task when needed; current claim/fences and validated equivalence; correction by authorized Assessment only, no direct client score. Dedup by owner effect, invalidate consumers. | VS-34–VS-38, VS-41 | RG-03, RG-05 |
| I07 Evidence project/withdraw/recommend, AR-25/26/27 | Committed authorized lesson-end and following-assessment finish and eligible Assessment evaluations/exposure/current source/compatibility, recommendation choice context; return eligible observation/state/progress/recommendation and recalculation status. | TX-17/18. Separate progress and eligible observations; remove invalid/withdrawn support immediately and recompute independently surviving evidence, no score mutation, no inactive summary use. | VS-39, VS-41, VS-45 | RG-03, RG-04 |
| I08 Evidence measurement and aggregate reporting, AR-28 (restricted only) | Consented approved cohort/protocol, exact independent pre/fresh comparable post facts and eligible rubric/source/exposure, approved cost attribution from Spend (AI-08), cycle/pair denominator. Return authorized aggregate view, eligibility status/exclusions/revision and cost totals, no individual learner exposure without independent permission. | LE-06/08/09, TX-17/18/21. Require first independent pre-teaching response and fresh unseen reviewed comparable objective/difficulty/scoring; normalize within-learner difference in percentage points, report distribution/count/denominator/exclusions separately; zero/missing/invalid pairs not zero scores. Distinguish completion, learning-cycle completion, pair gain, factual correctness/rubric agreement and cost. Preserve consent and recompute surviving eligible facts. No causal claim. Q-05 thresholds/corpus/report scope and Q-06 consent unresolved; no broad learner/teacher analytics endpoint. | VS-40, VS-50 | RG-03, RG-06 |
| I09 Access equivalent representations, AR-29–31 | Authorized owner target exact revision, source validated semantic representation, language, exposure and quality, current operation and claim. Return equivalent verified Access artifact/finding/caption/transcript/static text or limitation. | TX-25/12. Independent text; captions synchronized with product narration, notation/units/meaning unchanged, no key leak, body incomplete on failure not ready, authorized private access and cleanup. | VS-31–VS-33, VS-38 | RG-03, RG-08 |
| I10 Runtime operation/job/claim and owner effect, AR-32 | Stable operation context + approved immutable semantics/key, current authorization/claim expected generation; owner candidate, publication fact or consumer input; return confirmed accepted/current disposition/result/effect identity. | TX-06/07/11–13/22. Lease/claim generation monotonic, old claim fenced, current resulting owner and outbox commit, dedup consumer; unknown provider/store reconcile before repeat. Not a client job mutation/lease endpoint. | VS-42–VS-46, VS-51 | RG-04 |
| I11 Spend qualify and reserve, AR-33 | Internal operation/task and immutable qualified basis/model/pricing/FX/maximum limits, stable distinct billing-attempt identity, current eligible scope and policy; return confirmed reservation (complete original allocation set) or refusal/unknown. | TX-19 AI-01–04. Stable policy guard and canonical typed U219 cap/window C254/C255, every applicable operation/learner/cohort/approved cap checked and locked in stable cap-ID order; all-or-nothing actual settled + outstanding uncertainty + candidate max <= limit. Reject absent qualification, no external dispatch if failed/unresolved reserve. Same attempt returns same valid reservation, cap revision continuity without reset or bypass. | VS-47, VS-48, VS-59 | RG-06 |
| I12 Spend authorize dispatch / adapter invoke, AR-33 | Current scope/fences, operation + qualified claim, confirmed active covering reservation, internal billing/application correlation, immutable task terms. Return unique authorization or denied/unconfirmed; provider candidate/status reference only when available. | TX-20/22 AI-05/06. Authorization transaction serialized with applicable revocation. Revocation-first no dispatch. Authorization-first in-flight, recheck before transport, suppress observed-revoked demonstrably uninitiated where possible. If transport ambiguous, retain exposure and reconcile; stop transfer where feasible, reject late publication. No locks held across network. Provider-assigned ID may arrive later or never; qualified client replay only. Local auth commit not atomic external write. | VS-49, VS-52, VS-59 | RG-06, RG-07 |
| I13 Spend status/settlement/release/verified adjustment, AR-33 | Billing attempt/dispatch and original allocation set, minimal qualified verified provider status/usage/charge/economic-effect identity or disputed evidence; return ledger/counter reconciliation or unknown retained exposure, permitted cost association. | TX-21 AI-06–08. Missing/delayed usage or ambiguous dispatch retains outstanding. Verified actual/release/adjustment once atomically across original set; actual overage recorded and affected dispatch suspended, no duplicate double release. New separately billed attempt requires approval and new all-cap reservation while original unknown counted. No educational replay after revocation; scoped status/removal/accounting reconciliation only. Report one economic event once, not allocation sum. No exactly-once external guarantee. | VS-49, VS-50, VS-59 | RG-06 |
| I14 Recovery protected revocation, purge and restore, AR-06/34 | Identity owner decision and explicit history choice; current fence and independently protected receipt/scope/sequence; per-owner purge and exact object/processor/backup obligations; restricted approved recovery authorization. Return denial/protected decision confirmation evidence, scoped purge verification or blocked recovery. | TX-22–24. Application confirmation only after irrevocable effective denial and independent evidence; pending failure remains denied/unconfirmed. Each owner purges own records, minimal retired summary if explicitly chosen only, Evidence recomputes. Verify restore isolated latest complete independent decisions outside rollback before normal access; stale worker/charge/orphan reconcile, no ordinary resurrection. Q-06 recovery objectives/retention pending. | VS-22, VS-23, VS-53, VS-55 | RG-07 |
| I15 Assigned review/security/ops, AR-07/34 | Assigned minimal report/incident context, current purpose and resource, qualification/authority check; return confirmation/safe status and responsible owner correction intent. Approved reviewer can request owner correction only via I02/I05/I06. | TX-04/18/26, INF-15. No generic privileged source or key reads, arbitrary score mutation or classroom analytics. Q-08/Q-09 role/appeal/resolution/exposure scope and Q-06 audit retention pending; do not enable unrestricted reviewer routes. | VS-18, VS-20, VS-37, VS-58 | RG-02, RG-03, RG-09 |
| I16 Identity export orchestration, AR-05 | Current own-account verified request/scope, authorized owner views (including inactive summary when retained), lifecycle/consent/role and private object preparation. Return available permitted data view/private ready object or safe limitation/pending. | TX-04/12/25. Domain data only through owner contracts, no keys/secrets/internal provider details, recheck read/transfer, current deletion revokes product downloads. Export contents/format/expiry Q-06 approval required. | VS-18, VS-19, VS-32, VS-53 | RG-02, RG-07 |

### T.7 Logical database groups and candidate design

Map all 83 groups using their exact existing API_SECURITY and API_REQUIREMENTS associations. The linked scenarios and universal VS-56/57 apply to proposed physical representation and relationships. Test group ownership, use exact revisions, lifecycle/deletion and visibility and corresponding transaction case in T.8. INF and AI records are internal-only, A-03 keys and protected independent evidence require narrow approved purpose. No new table implied by group entry and no assumption one group equals one physical table.

| Logical ID | Information group | Existing API resources | Validation scenarios | Gates |
|---|---|---|---|---|
| ID-01 | Internal learner (E) | AR-01, AR-02 | VS-13–VS-16, VS-17 | RG-02 |
| ID-02 | Verified identity binding (E) | AR-01 | VS-13–VS-16 | RG-02 |
| ID-03 | Authentication transaction (I) | AR-01 | VS-13–VS-16 | RG-02 |
| ID-04 | Application session (E) | AR-01 | VS-13–VS-16 | RG-02 |
| ID-05 | Learner profile and eligibility declaration (E) | AR-01, AR-02, AR-04 | VS-13–VS-16, VS-17, VS-18 | RG-02, RG-07 |
| ID-06 | Learner preferences (E) | AR-03 | VS-17, VS-29, VS-31 | RG-02, RG-08 |
| ID-07 | Consent/privacy choice (E) | AR-04 | VS-18 | RG-02, RG-07 |
| ID-08 | Account privacy/access/export request (E) | AR-05 | VS-18, VS-19, VS-32 | RG-02, RG-07 |
| ID-09 | Privacy/account security or discrepancy report context (E) | AR-07 | VS-18, VS-37, VS-41, VS-58 | RG-02, RG-03 |
| ID-10 | Deletion decision and history choice (E) | AR-06, AR-24 | VS-22, VS-23, VS-52, VS-53, VS-55, VS-37, VS-41 | RG-03, RG-07 |
| DI-01 | Material library entry (E) | AR-08 | VS-19, VS-22, VS-24 | RG-02, RG-03, RG-07 |
| DI-02 | Source material revision (E) | AR-08, AR-09 | VS-19, VS-22, VS-24, VS-11, VS-25, VS-42, VS-43 | RG-02, RG-03, RG-04, RG-07 |
| DI-03 | Intake and processing intent (E) | AR-08, AR-09, AR-10 | VS-19, VS-22, VS-24, VS-11, VS-25, VS-42, VS-43, VS-44, VS-54 | RG-02, RG-03, RG-04, RG-07 |
| DI-04 | Extraction revision (E) | AR-10, AR-11 | VS-24, VS-42, VS-44, VS-54, VS-26, VS-27 | RG-03, RG-04 |
| DI-05 | Ordered source content unit / span (E) | AR-11, AR-14 | VS-26, VS-27, VS-21, VS-28, VS-30 | RG-02, RG-03 |
| DI-06 | Source locator (E) | AR-11, AR-14 | VS-26, VS-27, VS-21, VS-28, VS-30 | RG-02, RG-03 |
| DI-07 | Extracted table/visual/notation interpretation (E) | AR-11, AR-29 | VS-26, VS-27, VS-31, VS-38 | RG-03, RG-08 |
| DI-08 | Candidate heading/topic/concept/prerequisite (E) | AR-10, AR-11, AR-13 | VS-24, VS-42, VS-44, VS-54, VS-26, VS-27 | RG-03, RG-04 |
| DI-09 | Source quality finding/withdrawal (E) | AR-07, AR-10, AR-11, AR-14 | VS-18, VS-37, VS-41, VS-58, VS-24, VS-42, VS-44, VS-54, VS-26, VS-27, VS-21, VS-28, VS-30 | RG-02, RG-03, RG-04 |
| DI-10 | Scoped retrieval representation/reference (I) | AR-14 | VS-21, VS-26, VS-28, VS-30 | RG-02, RG-03 |
| CLO-01 | Canonical topic (E) | AR-12 | VS-27, VS-29 | RG-03 |
| CLO-02 | CLO content revision (E) | AR-12, AR-17 | VS-27, VS-29 | RG-03 |
| CLO-03 | Canonical concept and concept relationship (E) | AR-13, AR-25 | VS-26, VS-27, VS-39, VS-40, VS-41 | RG-03 |
| CLO-04 | Learning objective revision (E) | AR-12, AR-13, AR-29 | VS-27, VS-29, VS-26, VS-31, VS-38 | RG-03, RG-08 |
| CLO-05 | Canonical content/objective source dependency (I) | AR-12, AR-13, AR-14 | VS-27, VS-29, VS-26, VS-21, VS-28, VS-30 | RG-02, RG-03 |
| CLO-06 | CLO-associated blueprint revision (E) | AR-12, AR-15 | VS-27, VS-29, VS-34, VS-38 | RG-03 |
| CLO-07 | Compatibility and readiness finding (E) | AR-12, AR-15 | VS-27, VS-29, VS-34, VS-38 | RG-03 |
| T-01 | Learner lesson instance (E) | AR-17, AR-18 | VS-29, VS-39 | RG-03 |
| T-02 | Verified lesson revision/content sequence (E) | AR-17, AR-31 | VS-29, VS-32, VS-53 | RG-03, RG-07, RG-08 |
| T-03 | Lesson position and end fact (E) | AR-18, AR-26 | VS-29, VS-39, VS-22 | RG-03, RG-07 |
| T-04 | In-lesson presentation override (E) | AR-03, AR-17 | VS-17, VS-29, VS-31 | RG-02, RG-03, RG-08 |
| T-05 | Contextual conversation/turn (E) | AR-19 | VS-29, VS-30, VS-49 | RG-03, RG-06 |
| T-06 | Instructional claim/citation dependency (I) | AR-14, AR-17, AR-19 | VS-21, VS-26, VS-28, VS-30, VS-29, VS-49 | RG-02, RG-03, RG-06 |
| T-07 | Teaching correction/revision activity (E) | AR-07, AR-19, AR-27 | VS-18, VS-37, VS-41, VS-58, VS-29, VS-30, VS-49 | RG-02, RG-03, RG-06 |
| A-01 | Blueprint/item suitability result (E) | AR-15, AR-16, AR-20 | VS-27, VS-34, VS-38, VS-35, VS-36, VS-34–VS-38 | RG-03 |
| A-02 | Assessment item and item revision (E) | AR-15, AR-16, AR-20, AR-21 | VS-27, VS-34, VS-38, VS-35, VS-36, VS-34–VS-38 | RG-03 |
| A-03 | Evaluation key/rubric revision (E) | AR-15, AR-20, AR-23 | VS-27, VS-34, VS-38, VS-34–VS-38, VS-37, VS-41 | RG-03 |
| A-04 | Item issuance and exposure fact (E) | AR-16, AR-20, AR-21, AR-29 | VS-34, VS-35, VS-36, VS-34–VS-38, VS-38, VS-31 | RG-03, RG-08 |
| A-05 | Assessment attempt (E) | AR-16, AR-20, AR-21, AR-22, AR-24, AR-27 | VS-34, VS-35, VS-36, VS-34–VS-38, VS-38, VS-39, VS-22, VS-37, VS-41, VS-29 | RG-03, RG-07 |
| A-06 | Attempt item / response fact (E) | AR-16, AR-21, AR-22 | VS-34, VS-35, VS-36, VS-38, VS-39 | RG-03 |
| A-07 | Attempt submission or explicit finish fact (E) | AR-16, AR-22, AR-23, AR-26 | VS-34, VS-35, VS-36, VS-39, VS-37, VS-38, VS-41, VS-22 | RG-03, RG-07 |
| A-08 | Evaluation revision / scoring outcome (E) | AR-23, AR-24, AR-25 | VS-37, VS-38, VS-41, VS-22, VS-39, VS-40 | RG-03, RG-07 |
| A-09 | Feedback revision (E) | AR-23, AR-24 | VS-37, VS-38, VS-41, VS-22 | RG-03, RG-07 |
| A-10 | Assessment correction/dispute/invalidation (E) | AR-07, AR-23 | VS-18, VS-37, VS-41, VS-58, VS-38 | RG-02, RG-03 |
| A-11 | Optional inactive retired attempt summary (E) | AR-06, AR-24 | VS-22, VS-23, VS-52, VS-53, VS-55, VS-37, VS-41 | RG-03, RG-07 |
| LE-01 | Evidence observation (E) | AR-25 | VS-39, VS-40, VS-41 | RG-03 |
| LE-02 | Topic progress/completion projection (E) | AR-18, AR-26 | VS-29, VS-39, VS-22 | RG-03, RG-07 |
| LE-03 | Concept evidence state (E) | AR-25 | VS-39, VS-40, VS-41 | RG-03 |
| LE-04 | Potential gap and revision recommendation (E) | AR-27 | VS-41, VS-29 | RG-03 |
| LE-05 | Learner revision choice/outcome association (E) | AR-27 | VS-41, VS-29 | RG-03 |
| LE-06 | Eligible measurement pair (E) | AR-28 | VS-40, VS-50 | RG-03, RG-06 |
| LE-07 | Recalculation/withdrawal projection context (I) | AR-25, AR-27 | VS-39, VS-40, VS-41, VS-29 | RG-03 |
| LE-08 | Pilot measurement and completion aggregate context (E) | AR-28 | VS-40, VS-50 | RG-03, RG-06 |
| LE-09 | Learning cycle and cost reporting association (I) | AR-28 | VS-40, VS-50 | RG-03, RG-06 |
| AC-01 | Accessible representation revision (E) | AR-29, AR-30, AR-31 | VS-31, VS-38, VS-32, VS-33, VS-53 | RG-03, RG-07, RG-08 |
| AC-02 | Accessibility/equivalence validation finding (E) | AR-29 | VS-31, VS-38 | RG-03, RG-08 |
| AC-03 | Translation/notation representation (E) | AR-03, AR-29 | VS-17, VS-29, VS-31, VS-38 | RG-02, RG-03, RG-08 |
| AC-04 | Narration artifact and revision (E) | AR-30 | VS-32, VS-33, VS-38 | RG-08 |
| AC-05 | Caption segment and independent transcript (E) | AR-30 | VS-32, VS-33, VS-38 | RG-08 |
| AC-06 | Static lesson text export artifact (E) | AR-31 | VS-32, VS-53 | RG-07, RG-08 |
| INF-01 | Private object reference / version (I) | AR-05, AR-09, AR-30, AR-31, AR-34 | VS-18, VS-19, VS-32, VS-11, VS-24, VS-25, VS-42, VS-43, VS-33, VS-38, VS-53, VS-20, VS-22, VS-55, VS-58 | RG-02, RG-03, RG-04, RG-07, RG-08, RG-09 |
| INF-02 | Artifact staging/promotion/cleanup coordination (I) | AR-05, AR-09, AR-31, AR-34 | VS-18, VS-19, VS-32, VS-11, VS-24, VS-25, VS-42, VS-43, VS-53, VS-20, VS-22, VS-55, VS-58 | RG-02, RG-03, RG-04, RG-07, RG-08, RG-09 |
| INF-03 | Durable logical operation record (E) | AR-05, AR-09, AR-19, AR-22, AR-32 | VS-18, VS-19, VS-32, VS-11, VS-24, VS-25, VS-42, VS-43, VS-29, VS-30, VS-49, VS-36, VS-39, VS-42–VS-46, VS-51, VS-54 | RG-02, RG-03, RG-04, RG-06, RG-07 |
| INF-04 | Durable job or stage intent (E) | AR-09, AR-10, AR-32 | VS-11, VS-24, VS-25, VS-42, VS-43, VS-44, VS-54, VS-42–VS-46, VS-49, VS-51 | RG-03, RG-04 |
| INF-05 | Worker claim and lease generation (E) | AR-10, AR-32 | VS-24, VS-42, VS-44, VS-54, VS-42–VS-46, VS-49, VS-51 | RG-04 |
| INF-06 | Attempt/retry/replay disposition (I) | AR-10, AR-32 | VS-24, VS-42, VS-44, VS-54, VS-42–VS-46, VS-49, VS-51 | RG-04 |
| INF-07 | Owner publication/result guard (I) | AR-10, AR-32 | VS-24, VS-42, VS-44, VS-54, VS-42–VS-46, VS-49, VS-51 | RG-04 |
| INF-08 | Durable downstream fact/dispatch intent (E) | AR-22, AR-32 | VS-36, VS-39, VS-42–VS-46, VS-49, VS-51, VS-54 | RG-03, RG-04 |
| INF-09 | Consumer effect/deduplication record (I) | AR-32 | VS-42–VS-46, VS-49, VS-51, VS-54 | RG-04 |
| INF-10 | Workload admission and class accounting (I) | AR-32, AR-34 | VS-42–VS-46, VS-49, VS-51, VS-54, VS-20, VS-22, VS-53, VS-55, VS-58 | RG-02, RG-04, RG-07, RG-09 |
| INF-11 | Protected independent revocation evidence (E) | AR-06, AR-34 | VS-22, VS-23, VS-52, VS-53, VS-55, VS-20, VS-58 | RG-02, RG-07, RG-09 |
| INF-12 | Owner purge/reconciliation obligation (E) | AR-06, AR-34 | VS-22, VS-23, VS-52, VS-53, VS-55, VS-20, VS-58 | RG-02, RG-07, RG-09 |
| INF-13 | Processor copy/deletion obligation (E) | AR-06, AR-34 | VS-22, VS-23, VS-52, VS-53, VS-55, VS-20, VS-58 | RG-02, RG-07, RG-09 |
| INF-14 | Restricted backup/recovery evidence (I) | AR-06, AR-34 | VS-22, VS-23, VS-52, VS-53, VS-55, VS-20, VS-58 | RG-02, RG-07, RG-09 |
| INF-15 | Minimal operational/security/review evidence (I) | AR-07, AR-34 | VS-18, VS-37, VS-41, VS-58, VS-20, VS-22, VS-53, VS-55 | RG-02, RG-03, RG-07, RG-09 |
| AI-01 | Qualified task, request and pricing basis (I) | AR-33 | VS-47–VS-50, VS-52, VS-59 | RG-06 |
| AI-02 | Spending cap and budget scope (E) | AR-33 | VS-47–VS-50, VS-52, VS-59 | RG-06 |
| AI-03 | Internal billing attempt (E) | AR-19, AR-33 | VS-29, VS-30, VS-49, VS-47–VS-50, VS-52, VS-59 | RG-03, RG-06 |
| AI-04 | Atomic reservation and cap allocation (E) | AR-33 | VS-47–VS-50, VS-52, VS-59 | RG-06 |
| AI-05 | One-time external dispatch authorization/intent (E) | AR-33 | VS-47–VS-50, VS-52, VS-59 | RG-06 |
| AI-06 | Provider outcome/status and usage evidence (E) | AR-33 | VS-47–VS-50, VS-52, VS-59 | RG-06 |
| AI-07 | Charge, settlement and adjustment record (E) | AR-33 | VS-47–VS-50, VS-52, VS-59 | RG-06 |
| AI-08 | Cost attribution and approved reporting association (E) | AR-28, AR-33 | VS-40, VS-50, VS-47–VS-50, VS-52, VS-59 | RG-03, RG-06 |

### T.8 ADR and transaction mapping

| ADR | Decision | Existing status | Security controls | Scenarios | Gates |
|---|---|---|---|---|---|
| ADR-001 | Application structure | proposed | SC-15, SC-16, SC-25 | VS-42, VS-44, VS-54 | RG-04 |
| ADR-002 | Domain ownership | proposed | SC-05, SC-06, SC-17–SC-19, SC-28 | VS-20, VS-35–VS-41 | RG-03, RG-05 |
| ADR-003 | Web experience | proposed | SC-04, SC-08, SC-26 | VS-31–VS-33 | RG-08 |
| ADR-004 | Application runtime | proposed | SC-08, SC-15, SC-25 | VS-02, VS-04, VS-06, VS-42 | RG-01, RG-04 |
| ADR-005 | Transactional persistence | proposed | SC-05–SC-07, SC-13–SC-15, SC-21, SC-23 | VS-21, VS-56, VS-57 | RG-05 |
| ADR-006 | Durable dispatch | proposed | SC-15, SC-16, SC-21, SC-22 | VS-42–VS-46 | RG-04 |
| ADR-007 | Private file access | proposed | SC-07, SC-10, SC-21 | VS-10, VS-43, VS-53 | RG-02, RG-07 |
| ADR-008 | Document formats | proposed | SC-08, SC-09 | VS-24–VS-26 | RG-03 |
| ADR-009 | Learning content and provenance | proposed | SC-07, SC-11, SC-12, SC-19 | VS-26, VS-27, VS-39, VS-41 | RG-03 |
| ADR-010 | Retrieval baseline | proposed | SC-07, SC-11, SC-12 | VS-21, VS-28 | RG-03 |
| ADR-011 | AI execution | proposed | SC-11–SC-14, SC-22 | VS-30, VS-47–VS-50, VS-59 | RG-06 |
| ADR-012 | Accounts and authorization | proposed | SC-01–SC-06, SC-20, SC-21 | VS-13–VS-16, VS-19, VS-23 | RG-02 |
| ADR-013 | Revocation and retention | proposed | SC-20–SC-23, SC-27 | VS-22, VS-52–VS-55 | RG-07 |
| ADR-014 | Accessible modalities | proposed | SC-18, SC-26 | VS-31–VS-33, VS-38 | RG-08 |
| ADR-015 | Verification strategy | proposed | SC-24, SC-26, SC-28 | VS-01, VS-02, VS-61 | RG-01, RG-10 |
| ADR-016 | Runtime packaging | proposed | SC-09, SC-11, SC-24 | VS-25, VS-58 | RG-02, RG-09 |
| ADR-017 | Hosting and monitoring | proposed | SC-24, SC-25 | VS-54, VS-58, VS-60 | RG-09 |
| ADR-018 | Dedicated broker and cache | deferred | SC-15, SC-25 | VS-42, VS-44, VS-46 | RG-04 |
| ADR-019 | Embeddings and vector index | deferred | SC-07, SC-11 | VS-21, VS-28 | RG-03 |
| ADR-020 | Independent services | deferred | SC-06, SC-15 | VS-20, VS-42, VS-54 | RG-01, RG-04 |
| ADR-021 | Vendor commitments | deferred | SC-01, SC-11–SC-14, SC-27 | VS-13, VS-59 | RG-02, RG-06 |
| ADR-022 | Evidence eligibility and withdrawal | proposed | SC-17–SC-19, SC-21 | VS-35–VS-41 | RG-03 |
| ADR-023 | AI spending authority | proposed | SC-13, SC-14, SC-22 | VS-47–VS-50, VS-52 | RG-06 |
| ADR-024 | Disaster recovery and rollback | proposed | SC-21–SC-24 | VS-53–VS-55, VS-57 | RG-07 |

Preserve the 20 proposed, 4 deferred, 0 accepted decision counts. Evidence supports future qualification and review. Deferred broker/cache, embeddings/vector, independent services and vendor commitments do not become requirements.

| Transaction | Existing key invariant | Validation scenarios | Gate |
|---|---|---|---|
| TX-01 — Initiate, claim and consume OIDC login transaction | Exact issuer/redirect/browser binding, expiry and single claim. Concurrent callbacks cannot both establish sessions. Unresolved/failed exchange no session. | VS-13, VS-14 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-02 — Resolve account/binding and establish local session | Unique verified mapping across concurrent registration, recent verified linking and adult eligibility. Fence established before active access, no email-based linking. | VS-13, VS-14, VS-15 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-03 — Preferences, consent and session lifecycle | Current learner session/CSRF for mutation and expected revision. No stale choice overwrites newer decision, sign-out durable denial before ack. Consent optional and purpose specific. | VS-15, VS-17, VS-18 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-04 — Verified privacy/report/export intent | Owner verified, sensitive export/review fields purpose-limited. Stable request identity, no unauthorized disclosure or target access from report. | VS-18, VS-19 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-05 — Private upload staging and durable material acceptance | Permission confirmation, type/limits, private original bytes and accepted business intent both required. Distinct source revision, immutable logical intake. All applicable admission counters serialized. | VS-24, VS-42, VS-43 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-06 — Admission, enqueue and downstream intent | Backpressure before ordinary excess acceptance, cap resource counters atomic. Stable origin/stage/revision. Reserve fairness/critical capacity for purge/interactive assessment, not discretionary admission override. | VS-42, VS-46 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-07 — Claim due work and lease renewal | Eligibility/scope/revision current, one unreleased live generation. Compare DB time and expected generation. Expiry/revocation fences prior authority. Skip locked only suitable for queue candidate contention. | VS-44 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-08 — Source extraction and quality publication | All format probes/parsers restricted, no unvalidated objective-ready output. One intended extraction result and exact provenance. Stale/revoked claim cannot attach/publish. | VS-25, VS-26, VS-43 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-09 — CLO and blueprint readiness | Draft context can exist before Assessment suitability, no mandatory reciprocal ready-FK cycle. Publication only with matching verified objective/source/access/blueprint readiness. No silent version reinterpretation. | VS-27, VS-34 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-10 — Lesson/turn preparation and confirmed position | No provider output before owner gate. Each distinct question own identity, duplicate delivery one result. Exact revision and claim then conditional current pointer. Lease/budget handled separately. | VS-29, VS-30, VS-39 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-11 — Stage/promote private object and reconcile | Exact object immutability/version match, no public read before owner commit. Cleanup claims serialized with future attachment and live ref checks (TX-23). | VS-43, VS-53 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-12 — Generic owner result publication and downstream intent | One fixed intended result identity, exact current lease and authorization, cancellation/revocation and compatibility. Typed object attachment synchronized with cleanup. All educational meaning remains owner verified. | VS-43, VS-44, VS-45, VS-51, VS-52 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-13 — Consume owner fact and project downstream | At-least-once delivery with unique consumer/fact/intended effect. No stale earlier outcome reinstates withdrawn dependency. Current owner/compatibility recheck. | VS-41, VS-45 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-14 — Assessment item issue and exposure | Matching Assessment suitability, fresh role and exposure guard, learner/lesson/blueprint association. Hold attempt/issuance scope lock. Never send hidden keys or unseen future prompts. | VS-34, VS-38 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-15 — Response save and submission/finish | Concurrent autosave vs finish serialized on attempt. Capture same-attempt response snapshot, role and first independent context. One submit or explicit finish, separate from authoritative evaluation. Client cannot set score or topic completion. | VS-35, VS-36 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-16 — Evaluate and publish assessment feedback | Valid points bounded by positive approved maximum, uncertain/unscorable no definitive score, held-back exposure not leaked. Serialize current evaluation selection with its prior revision and owner invalidation. Do not overwrite original fact. | VS-37, VS-38, VS-41 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-17 — Topic progress, eligible observations and revision/reporting | FR-041 completion needs end plus following finish, independent of scored/eligible observation. Matched pre/fresh post first independent comparable item, source/version and exposure checks. Cost facts only from share authority, no retained summary. Current projection locked for version replacement. | VS-39–VS-41 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-18 — Correction, source/CLO/access withdrawal and recomputation | Explicit supersession, latest dependency state authoritative. No stale scoring/lesson/exposure publication during change. Dirty evidence suppressed immediately/current authorization check even before consumers arrive. Valid completion not reversed solely due to invalidation. | VS-27, VS-37, VS-41 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-19 — Atomic multi-cap reservation | Conservative maximum INR for immutable attempt, every applicable cap simultaneously fits. Unique attempt/reservation and allocation prevents duplicate, cap membership stabilized against concurrent policy changes. No dispatch if failed/ambiguous. | VS-47, VS-48 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-20 — One-time external dispatch authorization and send | Authorization commit is linearization point serialized with revocation. Active reserved terms/current claim required, no old claim as new network authority. Internal ID available before transport, provider identifier optional. | VS-49, VS-52 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-21 — Provider status, usage and charge/release/adjustment | Unknown exposure counted outstanding once. Actual economic event uniquely identified, unused release once, later verified delta once across all allocations. Actual overage recorded and affected dispatch suspended. | VS-48–VS-50 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-22 — Cancellation and deletion confirmation | Identity owns scope/summary choice, shared recovery protects proof, application enforces denial before confirming. Owner purges. Cancel/delete serializes with publication, job claim and dispatch authorization. | VS-22, VS-51–VS-53 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-23 — Owner purge and exact object cleanup | Scope exact, no unauthorized access even if physical purge pending. Unrelated sources survive. Worker/removal authority limited. Conditional cleanup fence and reference check share exact object lock. | VS-22, VS-43, VS-53 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-24 — Backup/restore reconciliation and reopening | No ordinary reads/sessions/consumers/outbound until current latest revocations, compatible versions, actual authority and coverage verified. Restore cannot lose later revocation choice or summary deletion. Missing later provider outcome not safe replay. | VS-55 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-25 — Accessibility derivative and static/account export | Owner validates equivalent educational meaning and hidden-answer scope. Independent verified text remains. Server object current exact reference. No learning from local downloaded files. | VS-31, VS-32, VS-38 | RG-05 and applicable owner gate from T.4–T.7 |
| TX-26 — Bounded dependency outage and controlled rollback | No fabricated claim, score, deletion proof or reserve when DB/owner unavailable. Incompatible release cannot publish. Prefer compatible rollback/forward repair and current revocations. | VS-54, VS-55, VS-57 | RG-05 and applicable owner gate from T.4–T.7 |

### T.9 Security criteria and source tests

| SC | Required behavior from API Security | Existing AST evidence | Validation scenarios | Gates |
|---|---|---|---|---|
| SC-01 | OIDC transaction bound, validated and consumed once; only verified eligible issuer/subject creates app identity/session. | AST-01–03 | VS-13, VS-14 | RG-02 |
| SC-02 | Auth/session failure and recovery do not enumerate accounts or enable takeover; provider and local authority separate. | AST-03–05 | VS-14, VS-15 | RG-02 |
| SC-03 | Session rotation, revocation, secure cookies, fixation prevention and local shared-device sign-out deny stale credentials. | AST-04–05 | VS-15, VS-16 | RG-02 |
| SC-04 | Mutation CSRF and origin checks, safe redirects and qualified CORS fail closed. | AST-06–07 | VS-16 | RG-02 |
| SC-05 | Every protected endpoint authorizes action, current learner and related objects/fields; foreign IDs concealed. | AST-08–10 | VS-19 | RG-02 |
| SC-06 | No client privilege escalation, hidden administrative routes or cross-domain persistence writes. | AST-10–11 | VS-20 | RG-02 |
| SC-07 | Scoped runtime persistence/storage/retrieval isolation survives pooling, cache and concurrent users. | AST-12–13 | VS-21, VS-28 | RG-02, RG-05 |
| SC-08 | Allowlisted schemas, type/size checks, safe queries/paths and inert output block injection and over-posting. | AST-14–16 | VS-04, VS-11, VS-12 | RG-02 |
| SC-09 | Private intake and restricted parser validate each format; unsafe bytes produce no accessible derived artifact. | AST-17–18 | VS-24, VS-25 | RG-02, RG-03 |
| SC-10 | Object promotion, reads and downloads require exact ready revision/current authorization; orphan cleanup safe. | AST-19, AST-35 | VS-10, VS-43, VS-53 | RG-02, RG-07 |
| SC-11 | AI inputs minimized and owner-grounded; prompt injection/unauthorized tool or data request cannot cause privileged action. | AST-20–22 | VS-28, VS-30, VS-59 | RG-02, RG-06 |
| SC-12 | Qualified provider response/usage and verified candidate publication only, with safe abstention and no callback privilege. | AST-21–22 | VS-30, VS-49, VS-59 | RG-03, RG-06 |
| SC-13 | All applicable typed caps reserved atomically before dispatch; idempotent reservations and correct policy continuity. | AST-23–24 | VS-47, VS-48 | RG-06 |
| SC-14 | Unknown exposure retained; economic effect settled/releases once across original allocation set, overage accounted and affected dispatch suspended. | AST-24–25 | VS-49, VS-50 | RG-06 |
| SC-15 | Distinct durable operation/job/claim identities; stale worker cannot write or publish, duplicate downstream effect converges. | AST-26–27 | VS-42, VS-44, VS-45 | RG-04 |
| SC-16 | Retry/cancel obey current role, idempotency, claim and unknown-outcome conditions. | AST-25–28 | VS-46, VS-49, VS-51 | RG-04 |
| SC-17 | Assessment owns attempt, issued exposure, response, finish, scoring and correction; client cannot inject score. | AST-29–30 | VS-34–VS-37 | RG-03 |
| SC-18 | No answer/key/unseen item exposure through any modality, export, retrieval or tutoring. | AST-30 | VS-38 | RG-02, RG-03 |
| SC-19 | Evidence uses eligible versioned facts only, suppresses invalid support and preserves independent completion. | AST-31 | VS-39–VS-41 | RG-03 |
| SC-20 | Privacy choices optional, purpose-limited; exports and assigned review field-minimized and scope checked. | AST-32–33 | VS-18, VS-22, VS-32 | RG-07 |
| SC-21 | Authorized deletion immediately denies access before confirmation, protects independent decision and fences all dependent scopes. | AST-34–36 | VS-22, VS-23, VS-53 | RG-07 |
| SC-22 | Revocation/dispatch ordering, ambiguous transport and late publication follow Section 16; charges remain reconcilable. | AST-25, AST-36 | VS-49, VS-52 | RG-06, RG-07 |
| SC-23 | Restore isolated, verifies latest independent revocations, reconciles uncertain effects and blocks unsafe reopening. | AST-37 | VS-55 | RG-07 |
| SC-24 | Secret/encryption/log/diagnostic and operational access safeguards verified with injected canaries and incident exercise. | AST-11, AST-38–39 | VS-58, VS-59 | RG-02, RG-09 |
| SC-25 | Bounded admission, safe errors, dependency outage and coherent recovery preserve actual confirmed state. | AST-16, AST-24, AST-28, AST-40 | VS-09, VS-46, VS-54, VS-60 | RG-04, RG-09 |
| SC-26 | Essential security journeys, language, text parity and recovery are accessible under approved real-user gate. | AST-41 | VS-31–VS-33 | RG-08 |
| SC-27 | Retention, purge, provider terms, backup expiry and any narrow exceptions implemented and verified under approved Q-06, no summary active reuse. | AST-22, AST-34, AST-37 | VS-22, VS-53, VS-55, VS-59 | RG-07 |
| SC-28 | All 67 route profiles, 16 internal contracts, 34 resource scopes and owner boundaries demonstrated and change-controlled without new unapproved permissions. | AST-08–13, AST-42 | VS-01, VS-02, VS-19, VS-20 | RG-01, RG-02 |

| AST | Source foundation test | Local scenarios | Original triggering test |
|---|---|---|---|
| AST-01 | ST-01 | VS-13, VS-14 | Valid OIDC flow then alter/miss state, nonce, verifier, issuer, audience, signature, algorithm and expiry. |
| AST-02 | ST-01 | VS-14 | Reuse callback/code, mismatch redirect, inject external return URL, lose exchange acknowledgment. |
| AST-03 | ST-02 | VS-14, VS-16 | Concurrent same issuer/subject sign-ins, same email different subject, unverified recovery and ineligible applicant. |
| AST-04 | ST-03 | VS-15 | Seed pre-auth session, sign in, rotate, sign out, expire and revoke; switch users on shared device. |
| AST-05 | ST-03, ST-24 | VS-15, VS-16 | Inspect cookie flags, token exposure and conditional provider refresh/replay; try invalid recent-auth proof and concurrent account deletion. |
| AST-06 | ST-04 | VS-16 | Cross-origin form/fetch attempts on upload, consent, response, retry, logout and deletion; missing/mismatched CSRF. |
| AST-07 | ST-04, ST-10 | VS-16, VS-12 | Untrusted Origin, wildcard credentialed CORS attempt, invalid preflight and executable framing/referrer fixture. |
| AST-08 | ST-05 | VS-19 | For each protected E route, replace every path/query/body ID with foreign, nonexistent, revoked or mismatched parent ID, including conditional read. |
| AST-09 | ST-05, ST-07 | VS-07, VS-19, VS-21 | Lists, nested references, filters, cursors and stale cached/conditional requests across learners. |
| AST-10 | ST-05, ST-25 | VS-04, VS-20 | Inject owner, role, institution, score, budget and worker fields, tamper learner or reviewer scope, call unimplemented admin routes. |
| AST-11 | ST-05, ST-25 | VS-20 | Attempt I01–I16 as learner, unauthorized worker or reviewer; call owner with foreign purpose or direct persistence. |
| AST-12 | ST-06 | VS-21 | Alternate learners on pooled DB connection, rollback after context set, forge transaction scope or use maintenance identity. |
| AST-13 | ST-07 | VS-21, VS-28 | Multilingual retrieval fixture with similar private snippets for two owners, stale source/cache and guessed citation. |
| AST-14 | ST-09, ST-10 | VS-04, VS-11 | Supply duplicate JSON keys, unknown nested fields, oversized/invalid encoding, illegal scalar or enum and incompatible type. |
| AST-15 | ST-05, ST-08, ST-10, ST-12 | VS-12 | SQL/sort/filter, markup, shell, path traversal, remote URI/DNS-redirect and filename injection in inputs or model output. |
| AST-16 | ST-09 | VS-11, VS-46, VS-60 | Burst login, uploads, list paging, repeated retries and AI admissions under qualified bounds. |
| AST-17 | ST-08 | VS-24 | Independently valid PDF/PPT/PPTX/TXT plus invalid MIME/signature, macro, malformed container, unsupported content. |
| AST-18 | ST-08, ST-09 | VS-25 | Archive bomb, traversal/symlink, external references, parser exploit fixture and credential/network probes. |
| AST-19 | ST-11, ST-16 | VS-43, VS-53 | Object put succeeds, DB commit fails; promotion succeeds, publication fails; access candidate, guessed key or stale link. |
| AST-20 | ST-12 | VS-30 | Inject direct and indirect instructions to reveal another learner, secrets/keys, run tools or change authority. |
| AST-21 | ST-12, ST-14, ST-15 | VS-30, VS-37, VS-38 | Provider returns fabricated citation, unsafe markup, hidden fields, uncertain output or mismatched owner/version. |
| AST-22 | ST-13, ST-20 | VS-59 | Inspect each actual qualified processor's request minimization, terms, secondary use and removal evidence; if callback proposed, spoof signature/event/replay. |
| AST-23 | ST-17 | VS-47 | Race concurrent illustrative INR 60 and 50 requests sharing INR 100, overlapping hierarchical caps, web and worker; fail one cap. |
| AST-24 | ST-17 | VS-48 | Lose reservation acknowledgment, duplicate attempt, race cap policy revision/settlement/retry and invalid basis. |
| AST-25 | ST-17, ST-18 | VS-49, VS-50 | Timeout after possible dispatch, absent provider ID/status/usage, late duplicate charge, actual overage, new separately billed attempt. |
| AST-26 | ST-16 | VS-42, VS-45 | Lose acceptance response, repeat key/mismatched payload, restart worker, delayed outbox and duplicate consumer. |
| AST-27 | ST-16 | VS-44, VS-45 | Expire lease and hand ownership to new generation, old worker heartbeat/attach/publish/finalize, reorder events. |
| AST-28 | ST-16, ST-18, ST-19 | VS-49, VS-51 | Cancel queued/active work, race owner publication/failure, retry unknown or terminal operation and stale version. |
| AST-29 | ST-14, ST-15 | VS-35, VS-36, VS-37 | Alter attempt/issuance/response/version and provide forged score/finish, repeat submission and race evaluation. |
| AST-30 | ST-14 | VS-38 | Inspect pre/post teaching, retrieval, feedback, narration, translations, logs and exports for hidden keys/unseen items. |
| AST-31 | ST-15 | VS-39–VS-41 | Invalidate an evaluation and source after completion, retry withdrawn event, include skipped/uncertain scores and valid independent pair. |
| AST-32 | ST-20 | VS-17, VS-18 | Decline/withdraw optional consent, skip preferences, change language; test optional cohort use. |
| AST-33 | ST-11, ST-20 | VS-18, VS-32 | Test privacy report, assigned/unassigned review and account/static export, cross-owner reference and wrong revision. |
| AST-34 | ST-22 | VS-22, VS-53 | Default material deletion, explicit summary, summary deletion, account deletion across two materials and sessions. |
| AST-35 | ST-11, ST-18, ST-22 | VS-43, VS-53 | Delete during upload, object promotion, export/download or deferred cleanup; repeat purge and old reference. |
| AST-36 | ST-18 | VS-52 | Exercise both dispatch authorization/revocation commit orders, observation before transport, ambiguous write and late reply. |
| AST-37 | ST-23 | VS-23, VS-55 | Restore older DB/object copies with later revocations and unknown billing, remove independent decision evidence, attempt E18 using revoked session. |
| AST-38 | ST-24 | VS-58 | Inject secrets, document/answer/log canaries; inspect builds, traffic, storage/backups, logs/errors and key rotation. |
| AST-39 | ST-25 | VS-58 | Attempt privileged review/restore with unassigned role; rehearse compromised credential, unsafe update and incident. |
| AST-40 | ST-19 | VS-54 | Individually fail web, workers, DB, private storage and provider, including lost commit/restart. |
| AST-41 | ST-21 | VS-33, VS-61 | Actual users in approved device/AT/network/language matrix exercise sign-in/out, status, retry/cancel, consent, report, assessment, text/export and deletion. |
| AST-42 | ST-05, ST-25 | VS-01, VS-02, VS-19, VS-20 | Design inspection then integration check of route/profile/actor/resource/owner matrix and contract version changes. |

Sections H and T.9 retain all 9 trust boundaries, 20 threats and 25 ST test IDs from SECURITY_TRUST_BOUNDARIES. Preserve the complete original threat/mitigation and test obligations through the applicable AST rows and Section H group mapping. All 42 AST source scenarios are individually listed, no new role or security assertion inferred.

#### T.9.1 Foundation security evidence

The existing architecture threat register and trust boundary IDs are individually mapped here so a reviewer can check the original mitigation and ST criteria rather than infer coverage from counts.

| Trust boundary | Local validation scenarios |
|---|---|
| TB-01 — Learner device to web application | VS-03–VS-19, VS-33 |
| TB-02 — Application to identity provider | VS-13–VS-16 |
| TB-03 — Application orchestration to owner contracts | VS-19, VS-20, VS-27, VS-35–VS-45 |
| TB-04 — Application/worker to PostgreSQL and private objects | VS-21, VS-43–VS-48, VS-50, VS-53, VS-56, VS-57 |
| TB-05 — Worker to restricted processing runtime | VS-24–VS-26, VS-30 |
| TB-06 — Application/worker to qualified external processors | VS-28, VS-30, VS-47–VS-50, VS-52, VS-59 |
| TB-07 — Operational review, logs and deployment | VS-18, VS-20, VS-58, VS-60 |
| TB-08 — Backup, restore and independent revocation evidence | VS-22, VS-23, VS-53, VS-55 |
| TB-09 — Product-controlled download to learner-held copy | VS-10, VS-32, VS-53 |

| Threat | Local validation scenarios |
|---|---|
| TH-01 — TB-01/02 identity spoofing or account takeover | VS-13–VS-16 |
| TH-02 — TB-01 stale session, fixation and CSRF | VS-15, VS-16 |
| TH-03 — TB-01/03/04 IDOR and cross-owner disclosure/manipulation | VS-19–VS-21 |
| TH-04 — TB-04 search/cache or connection leakage | VS-07, VS-21, VS-28 |
| TH-05 — TB-01/05 unsafe content and runtime escape | VS-11, VS-24, VS-25 |
| TH-06 — TB-01/03/04 browser injection and malicious output | VS-12, VS-30 |
| TH-07 — TB-04 unauthorized object/read/promotion | VS-10, VS-43, VS-53 |
| TH-08 — TB-05/06 injection and unauthorized AI actions | VS-12, VS-30 |
| TH-09 — TB-06 external data exfiltration or secondary use | VS-21, VS-30, VS-59 |
| TH-10 — TB-03/06 assessment answer leakage or scoring manipulation | VS-35–VS-38 |
| TH-11 — TB-03/04 stale worker, duplicate or out-of-order fact | VS-42, VS-44, VS-45 |
| TH-12 — TB-06 dispatch/revocation race, billing duplication | VS-47–VS-50, VS-52 |
| TH-13 — TB-04/06 workload or budget exhaustion | VS-11, VS-46–VS-50 |
| TH-14 — TB-01/07 privacy misuse or inaccessible controls | VS-18, VS-33 |
| TH-15 — TB-01/03/04/06/08 deletion race or unauthorized retention | VS-22, VS-52, VS-53 |
| TH-16 — TB-08 backup rollback resurrects deleted data | VS-55 |
| TH-17 — TB-04/07 secrets, logging and privileged misuse | VS-20, VS-58 |
| TH-18 — TB-05/07 compromised dependency or incompatible deployment | VS-25, VS-55, VS-57, VS-58 |
| TH-19 — TB-01/09 local-copy or export exposure | VS-10, VS-32, VS-53 |
| TH-20 — TB-01/03/06/07 educational data integrity failure | VS-26–VS-31, VS-34–VS-41 |

| Foundation acceptance test | Local validation scenarios |
|---|---|
| ST-01 — OIDC validation | VS-13, VS-14 |
| ST-02 — Identity linking and eligibility | VS-14 |
| ST-03 — Session and shared-device | VS-15 |
| ST-04 — CSRF and cross-origin | VS-16 |
| ST-05 — IDOR and domain owner checks | VS-19, VS-20 |
| ST-06 — Database roles and pool context | VS-21, VS-56, VS-57 |
| ST-07 — Retrieval/index/cache isolation | VS-21, VS-28 |
| ST-08 — Malicious uploads and isolation | VS-24, VS-25 |
| ST-09 — Limits and admission | VS-11, VS-25, VS-46, VS-60 |
| ST-10 — Browser output injection | VS-12, VS-30 |
| ST-11 — Private objects, citations and exports | VS-10, VS-21, VS-43, VS-53 |
| ST-12 — Prompt injection and unsafe output | VS-30 |
| ST-13 — AI data exfiltration and processor qualification | VS-30, VS-59 |
| ST-14 — Assessment answer leakage | VS-34, VS-38 |
| ST-15 — Evidence and authoritative outcome integrity | VS-35–VS-41 |
| ST-16 — Stale workers and object publication | VS-43–VS-45 |
| ST-17 — Atomic spending and external ambiguity | VS-47–VS-50 |
| ST-18 — Deletion versus dispatch/publication | VS-52, VS-53 |
| ST-19 — Dependency outage and safe resume | VS-54 |
| ST-20 — Privacy, consent, export and review | VS-18, VS-22, VS-32 |
| ST-21 — Accessible security and failure journeys | VS-33, VS-61 |
| ST-22 — Full lifecycle deletion and summary | VS-22, VS-23, VS-53 |
| ST-23 — Backup restoration and rollback | VS-55 |
| ST-24 — Secret, encryption and log protection | VS-58 |
| ST-25 — Operational access and incident rehearsal | VS-20, VS-55, VS-58 |

All source ST expected behaviors remain mandatory for applicable scope, with SC/AST evidence and RG-02 through RG-09 as appropriate to the threat and protected operation.


### T.10 Asynchronous workflow, failure and acceptance coverage

| Workflow | Existing contracts | Existing transaction/invariant | Scenarios | Gates |
|---|---|---|---|---|
| W1 Authentication/onboarding (AR-01–AR-07) | E01–E12 auth/profile/preference/consent; E13–E20 privacy, deletion, reporting (W9 also); I01/I14–I16 | TX-01–04 verified single-use OIDC and local authority, choice and report; E10 optional same-lesson preparation, E12 consent downstream effect, E19 committed report with scoped review; E01/E02 not ordinary job. | VS-13–VS-18, VS-22, VS-23 | RG-02, RG-07 |
| W2 Material intake and processing (AR-08–AR-11, AR-32) | E21–E26, E65–E67, I01/I02/I10 | TX-05–08/11/12 private upload and durable source, verified extraction, current claim, exact FR-011 status. | VS-24–VS-26, VS-42–VS-44 | RG-03, RG-04 |
| W3 Source/CLO readiness (AR-11–AR-15) | E26–E30, I02/I03/I04/I06/I09 | TX-08/09/12/13 source/location, compatible CLO and owner suitability/equivalence; old dependencies withheld. | VS-26–VS-28 | RG-03 |
| W4 Teaching, questions and AI (AR-03, AR-14, AR-17–AR-19, AR-33) | E09–E10 override, E30, E32–E40, E65–E67, I04/I05/I09/I11–I13 | TX-10/12/19–21 owner lesson/turn and position/end; all-cap reserve, uncertain transfer reconciliation. | VS-29, VS-30, VS-47–VS-50 | RG-03, RG-06 |
| W5 Diagnostic, assessment and feedback (AR-15–AR-16, AR-20–AR-24) | E19–E20 reporting, E31, E41–E50, I03/I06/I15 | TX-14–16/18, bounded response/finish and evaluation later if necessary, exact role/exposure/finish membership; no hidden items. | VS-34–VS-38 | RG-03, RG-04 |
| W6 Completion and evidence (AR-25–AR-28) | E37/E46 authoritative facts, E51–E55, E47–E48 owner facts; I07/I08/I13 | TX-17/18/21 separate eligible observation/completion/pairs, dirty suppression and recalculation; no broad analytics route. | VS-39–VS-41 | RG-03 |
| W7 Learner-directed revision (AR-19–AR-20, AR-27) | E33/E38/E41, E54–E56, I05/I06/I07 | TX-10/14/17/18 current eligible suggestion, explicit learner choice and fresh comparable item; no forced path. | VS-29, VS-34, VS-41 | RG-03 |
| W8 Accessibility and export (AR-03, AR-05, AR-29–AR-31) | E07–E10, E13–E16, E57–E64, I09/I16/I11–I13 when AI needed | TX-03/12/25 verified equivalence, optional narration and static UTF-8; account export Q-06; current transfer authorization. | VS-31–VS-33 | RG-08 |
| W9 Delete/recover (AR-06, AR-24, AR-32–AR-34) | E17–E18, E50 retained summary; E65–E67 only when ordinary scope still authorized, I10/I13–I15 | TX-22–24/26 effective denial, protected evidence, per-owner removal, independent charge and restore; no unrestricted operational route. | VS-22, VS-23, VS-52–VS-55 | RG-07 |

| F case | Original trigger | Required result | Scenarios | Principal gate |
|---|---|---|---|---|
| F01 | Two simultaneous identical E24/E38/E46 submissions or HTTP replay after commit | One U185 identity and owner effect/finish, durable continuation once, no duplicate material/turn/finish/reservation. | VS-42 | RG-04 |
| F02 | Same key with changed bytes, target, revision or learner answer | Scoped identity conflict, no changed operation or duplicate effect. | VS-42 | RG-04 |
| F03 | Web process dies before commit vs after commit before HTTP response | Proven rollback no accepted intent; committed records survive intact persistence; ambiguous result resolved. | VS-42 | RG-04 |
| F04 | Uploaded bytes succeed but TX-05 fails, or promote succeeds before TX-12 fails | Private staged/promoted orphan, exact artifact reference/effect unknown/unattached, no visible ready content. | VS-43 | RG-04 |
| F05 | Two workers select same job or lease race | At most one committed open generation (U189/U190); competing expected predicate fails. | VS-44 | RG-04 |
| F06 | Heartbeat lost, DB outage or expiry before finalization | Old authority absent; new claim inspects guard and dispatch, old claimant cannot publish/fail/renew. | VS-44 | RG-04 |
| F07 | Worker dies after owner publication/outbox commit before job acknowledgement | Owner result, logical publication guard and durable intent persist. Duplicate processing recovers committed effect. | VS-45 | RG-04 |
| F08 | Dispatcher crashes after enqueue before outbox mark, or delivery repeats | Same origin/revision job, dedup consumer and atomic owner effect + downstream intent. | VS-45 | RG-04 |
| F09 | Old fact arrives after source/access/evaluation withdrawal | Read current owner eligibility/revision/fence, suppress obsolete dependent effects and recompute surviving states. | VS-41, VS-45 | RG-04 |
| F10 | Proven safe transient local error then retry | Durable due/reason/policy, closed claim, fresh generation, same result guard. | VS-46 | RG-04 |
| F11 | Unsupported/unsafe/permanent input or approved retry ceiling | Failed or needs_attention for review; restricted candidate cleanup, no fabricated objective/item. | VS-46 | RG-04 |
| F12 | Near-cap concurrent ₹60 and ₹50 against ₹100 or one insufficient subordinate cap | TX-19 hierarchical all-or-nothing, one winner under unchanged shared balance, no partial allocation or policy-window bypass. | VS-47 | RG-06 |
| F13 | Reserve or dispatch authorization commit acknowledgement lost | Resolve exact covering reservation and unique dispatch/current authority before send. | VS-48, VS-49 | RG-06 |
| F14 | External possible acceptance then timeout, usage missing or lease expiry | Unknown attempt and outstanding all-cap exposure retained, qualified reconciliation. | VS-49 | RG-06 |
| F15 | Verified overage, duplicate charge/adjustment or release race | True actual overage captured and dispatch suspended; global economic key and original allocation effects atomic, no double settlement/release. | VS-50 | RG-06 |
| F16 | E67 cancellation before publication vs after committed result | Early fence denies late effect; if prior owner commit wins, recover actual permitted result, no silent reversal of assessment. | VS-51 | RG-04 |
| F17 | Revocation before auth, or auth first with unsent/ambiguous physical handoff | First denies authorization; second in-flight, suppress detected unsent transfer, retain uncertainty where initiation unknown, reject late output. | VS-52 | RG-07 |
| F18 | Deletion during promote/attach or delayed object cleanup | Effective deny prevents late attachment, exact object/version cleanup fence, no deletion of new unrelated live reference. | VS-43, VS-53 | RG-07 |
| F19 | Independent evidence protection fails or final deletion commit/ack unknown | Deny stays; reconcile same decision/sequence, confirm only durable protected evidence and denial. | VS-53 | RG-07 |
| F20 | DB outage; web/worker restart | Intact confirmed records survive ordinary restart; authority unavailable blocks protected reads, mutations, claim/renew, new dispatch and publication. | VS-54 | RG-04 |
| F21 | Storage outage, missing/corrupt candidate | Affected object inaccessible; independently authorized state may remain; unavailable not proven absent/purged. | VS-54 | RG-04 |
| F22 | AI or identity provider outage | No unqualified fallback; confirmed authorized independent text and bounded local MCQ evaluation remain where scope permits. New authentication/AI-dependent work unavailable. | VS-54 | RG-04 |
| F23 | Concurrent response save/finish, duplicate scoring or stale source correction | Expected revision and unique finish snapshot, exact issued item/rubric/exposure, Assessment authoritative; owner invalidation and Evidence recompute. | VS-36, VS-37, VS-41 | RG-03 |
| F24 | Optional narration/caption/export fails or delivery incomplete | No misleading verified equivalent/export; independent valid text remains, inaccessible assessment dependencies withheld. | VS-31, VS-32 | RG-08 |
| F25 | Restore backup predating material/account/summary deletion or later provider attempt | Isolated until latest independent revocation coverage, owner purge, old session/claim fencing and missing later economic state reconciled. | VS-55 | RG-07 |
| F26 | Rollback/deploy incompatible job, source/AI/authorization version | Suspend affected publication, review compatible repair/rollback, reconcile unknowns and current denial before reopen. | VS-55, VS-57 | RG-07 |

| T acceptance | Original acceptance expectation | Scenarios | Gates |
|---|---|---|---|
| T01 Durable acceptance and idempotency (F01–F03) | Same concurrent key/intent one accepted operation and owner effect, changed semantics safe conflict, invalid owner no existence leak. Lost ack recovery without duplicate work. No 202 on unconfirmed commit. Restart intact persistence preserves acknowledged owner state. | VS-42 | RG-04 |
| T02 Claim, fencing, fairness and retry (F05/F06/F10/F11) | Competing due claims, open generation uniqueness, DB time expiry/renewal and ambiguity, fresh reclaim only after safe recovery. Stale generation cannot publish, mutate failure, release claim or enqueue. Measure protected purge/assessment capacity, eligible owner rotation/aging and bounded retry. | VS-44, VS-46 | RG-04 |
| T03 Outbox, dedup and object consistency (F04/F07–F09) | Stage/promote/commit/ack crash points and exact-version cleanup versus attachment; private orphan and no false ready. Duplicate handoff/consumer effect, committed fact + intent atomic, delayed old revision withdrawn. | VS-43, VS-45 | RG-04 |
| T04 Spend and unknown provider effects (F12–F15) | Concurrent shared-cap ₹60/₹50 against ₹100 and subordinate cap failure, typed U219 identity, policy/window change versus admission, stable original allocations and all-or-nothing. Known/ambiguous authorization commit, external timeout and missing usage; hold exposure; verified actual/overage, duplicate settlement/release/adjustment once globally. | VS-47–VS-50 | RG-06 |
| T05 Cancellation and revocation races (F16–F19) | Both commit orderings with owner publication and dispatch auth, physical handoff gap before/during transfer, suppress detected unsent, no late output, unknown actual charge retained. Denial before deletion confirmation; no erroneous external reversal or restored session. | VS-51–VS-53 | RG-04, RG-07 |
| T06 Privacy/restore (F18–F22/F25/F26) | Both material choices, history/summary/account removal, export/consent, protected independent history through later deletion, restore before old dispatch/decision and stale lease. Verify affected deny, exact owner/object/processor/backup obligations and unrelated owner preserved; incomplete restore remains closed. | VS-22, VS-23, VS-53–VS-55 | RG-07 |
| T07 Assessment and Evidence integrity (F09/F23) | Exact item/exposure/response-rubric, concurrent save/finish and duplicate eval; uncertainty/skip/invalid separated. Source/access/rubric correction withdraws support, recalculates independent survivors. FR-041 completion only end plus following finish, independent of eligible matched pair; fresh comparable measurement and excluded invalids. | VS-34–VS-41 | RG-03 |
| T08 Accessibility and recovery (F04/F10/F11/F14/F20–F24) | Genuine PPT and PPTX separately qualified plus PDF/TXT, reviewed valid visual/notation, same objective English/Hindi/Hinglish, ready/limited statuses, independent text/captions/transcript and controlled optional narration. Real users and approved AT/device/network complete essential recovery, privacy, assessment and offline UTF-8 tasks. | VS-24, VS-31–VS-33, VS-54 | RG-03, RG-08 |
| T09 Security and privacy | OIDC/session/CSRF/logout/recovery, IDOR stale operation/result/citation/export, two-owner DB/worker/storage/retrieval, pool reuse, malicious upload, prompt injection and held-back answer leakage, restricted reviewer/charge proof and minimized logs. Concealed visibility and safe field/error. | VS-13–VS-25, VS-30, VS-38, VS-58 | RG-02 |
| T10 Operational qualification | Exact row-lock/conditional modes, implicit FK/U locks and stable policy guards; known rollback vs ambiguous commit, measured workload contention and queue fairness, compatible restore/migration; only achieved evidence against approved limits. | VS-56, VS-57, VS-60 | RG-05, RG-09 |

## U. Final readiness checklist

- [ ] Source versions and the 45 FR, 16 NFR, 14 journeys, 34 AR, 67 E, 16 I, 83 groups, 24 ADRs and 10 Q mappings audited, no undocumented scope/authority or unresolved applicable conflict.
- [ ] Every implemented request/response schema and declared header profile validated, including allowed status, error codes, idempotency, concurrency, content type and safe current visibility. VI-01 resolved and E24 regressions reviewed.
- [ ] Authentication/session lifecycle, current owner/resource/field/purpose isolation, internal contract access, CSRF/CORS, secrets, injection and private content negative/positive tests passed.
- [ ] Actual database constraints, role scope, relationship and transaction/lock evidence reviewed, including all-cap concurrent reserve/reconcile, stale worker and owner effects, migration/restore safety.
- [ ] Durable lifecycle accepted/unknown/terminal behavior, all failure cases, retries, cancellation, revocation races, provider ambiguity, object consistency and restart proven with controlled tests.
- [ ] Assessment authoritative issue/finish/scoring, Learning Evidence eligibility/completion and versioned correction/withdrawal validated, user history and data ownership preserved.
- [ ] MVP source formats independently qualified, source provenance and comparative multilingual retrieval, owner verified educational/accessible quality and actual qualified provider evidence complete.
- [ ] Privacy/consent/export/deletion choice, immediate denial before confirmation, independent evidence, per-owner purge/processor/backup expiry and isolated restore covered by approved Q-06 and actual evidence.
- [ ] All essential user journeys with declared supported device, browser, assistive technology and constrained network pass approved real-user/equivalence/recovery gates. No unvalidated configuration or essential blocker.
- [ ] Actual safe errors, measured workload/cost/quality and operational monitoring, incident rehearsal, prior regressions and compatible release/rollback evidence reviewed.
- [ ] All applicable RG-01–RG-09 passed with versioned restricted evidence, open issue and scope decisions documented; RG-10 independent authorized signoff recorded.

This is an implementation-oriented validation plan. No checklist item, runtime test, security verification, provider qualification, PostgreSQL concurrency proof, release readiness or educational/accessibility outcome is claimed as achieved by authoring this document.
