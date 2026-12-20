# MyTeacher AI — Security and Trust Boundaries

## 1. Purpose, scope and authority

This Phase 3.2 specification defines the security boundaries, authorization contracts, data protection controls, threat model and verification obligations for the MVP pilot. It applies equally to interactive requests, durable processing, AI-assisted operations, accessibility representations, administration and recovery. It elaborates the proposed modular monolith with separate web and worker execution, PostgreSQL-backed durable processing and private object storage. It specifies intended controls and acceptance evidence. Implementation, provider qualification, security assurance and release approval remain outstanding.

Authoritative inputs are the [Product Requirements Document](../product/PRD.md), [Product Scope](../product/SCOPE.md), [Personas](../product/PERSONAS.md), [User Journeys](../product/USER_JOURNEYS.md), [Architecture Principles](ARCHITECTURE_PRINCIPLES.md), [Technology Stack Evaluation](TECH_STACK_EVALUATION.md), [Architecture Decisions](ARCHITECTURE_DECISIONS.md), [System Architecture](SYSTEM_ARCHITECTURE.md), [Component Design](COMPONENT_DESIGN.md), [Data Flow](DATA_FLOW.md) and [Async Processing](ASYNC_PROCESSING.md). In particular, PRD Sections 15–18 define accessibility, AI behavior, privacy and supported source quality. Section 19 defines learning effectiveness measurement and cost attribution. This document supplies the security implementation handoff for those requirements.

The decision register remains 20 proposed, 4 deferred and 0 accepted. Managed OIDC, the application/session lifecycle, database role and row-policy isolation, private object storage, restricted parser execution, qualified task adapters, atomic INR reservations and isolated restore remain the proposed foundation. No vendor, provider, model, hosting location, dedicated broker, microservice, platform, or numerical security/operational limit is selected here. The recommendations are proposed technical controls to validate against the existing ADRs, Q-01–Q-10 and the product review gates. Legal obligations and processor terms require Q-06 review. Neither this design nor a static document audit constitutes evidence of implementation, security certification, WCAG conformance, learning effectiveness or provider erasure.

## 2. Security objectives, assets and actors

### 2.1 Objectives

- Give each eligible adult learner private, independently usable access to their own learning materials, settings, study records and privacy controls. Authenticate identity, authorize current scope and purpose and enforce ownership at every product-controlled read, mutation, transfer and publication.
- Preserve the confidentiality, educational integrity, provenance, meaningful accessible representation and availability of authorized content. Treat files, prompts, model outputs, client state, IDs and external responses as untrusted until validated. Assessment remains authoritative for assessment results, and Learning Evidence derives eligible projections.
- Bound untrusted computation and external AI expenditure, prevent replay from duplicating authoritative results, and fail safely when authority, prerequisites or charge exposure are uncertain.
- Enforce irrevocable deletion with immediate product denial, separate physical purge and backup reconciliation, and minimal independently protected revocation evidence. Preserve the learner's explicit history choice and unrelated authorized data.
- Make privacy, account recovery, error, cancellation, report and deletion actions accessible in the supported language and access modes, including shared devices and intermittent connectivity. Use the real-user release gates and approved test corpus.

### 2.2 Assets and handling classes

The classification below is a proposed logical handling model for design and inventory review. A derivative inherits the strongest relevant restrictions of the source data, including scope, purpose, revision and deletion dependencies. A public-facing format or opaque identifier alone cannot relax them.

| Asset / handling category | Authority and required handling |
| --- | --- |
| Authentication credentials, session and service secrets | Identity owns app sessions and account binding. Authentication integration handles provider credentials in backend scope. Service credentials are restricted technical material. Encrypt/protect as appropriate, avoid browser storage and diagnostic exposure, rotate/revoke and minimize persistence. |
| Learner account, profile, language/preferences and consent | Identity. Private, purpose-limited, optional where specified, editable through authorized operations. No mandatory disability or sensitive demographic disclosure. Explicit consent and local eligibility cannot be inferred from uploaded documents. |
| Original source and extraction | Document Intelligence. Private file bytes, identifying metadata, captions, spans, locations, extraction and quality revisions. Treat all original and decoded input as potentially hostile, preserve provenance, authorize every read and purge all dependent copies. |
| Canonical and instructional content | CLO and AI Teaching Engine own separate canonical/blueprint context and verified lesson/dialogue records. Keep authorized spans, semantic/locale revisions, source claims and generated additions distinct. Candidate responses and unpublished artifacts inaccessible. |
| Assessment restricted material and facts | Assessment owns issued items, keys/rubrics, exposure facts, assessment responses, evaluation and feedback. Held-back prompts and solutions are restricted even within the learner's own learning scope until the applicable release gate. |
| Active learning evidence, progress, recommendations and measurements | Learning Evidence consumes committed owner facts and retains scoped eligible projections. Private and version-linked. Exclude withdrawn/ineligible observations and retained summaries from active analysis. Research use requires optional approved consent. |
| Accessibility and export artifacts | Accessibility Layer and domain owners validate representation and meaning. Audio, captions, transcripts, semantic derivatives and static UTF-8 exports inherit the same content restrictions. Learner-held files are outside product-controlled erasure after download. |
| Jobs, reservations, dispatch and operational metadata | Shared technical infrastructure. Opaque purpose-scoped references, current generations, cost/charge and status evidence. Avoid educational source, prompts and answers in technical records when references suffice. Logs and metrics must be minimized and access controlled. |
| Revocation, purge and recovery evidence | Identity decision with independent evidence protected by shared recovery infrastructure. Keep minimal scope, sequence, confirmation time, history choice and purge status per policy, separately protected from application rollback. Restore copies remain restricted from ordinary usage. |
| Approved research outputs | Only previously produced genuinely non-identifiable aggregates may remain under approved research policy. Identifiable or pseudonymous study records remain subject to consent, access, withdrawal/deletion and recalculation. |

Public static frontend assets and approved public help text may be served separately from protected data. A private object locator, source citation, account identifier, export reference or supposedly pseudonymous learning record remains scope-controlled.

### 2.3 Actors and adversary assumptions

| Actor / source | Expected access and attack capability |
| --- | --- |
| Eligible adult learner | May create, update, read, export and delete only permitted records for their own account. Can supply hostile content, tamper with requests, guess IDs, replay operations or attempt cost abuse. |
| Unauthenticated or ineligible visitor | Public entry, authentication/eligibility and permitted recovery paths only. Could attempt credential stuffing, account enumeration, CSRF, callback injection or resource exhaustion. |
| Shared-device user / malicious browser context | May access local browser state, cached response or downloaded file left behind. May initiate cross-site requests, tamper with inputs or induce unsafe navigation. Do not trust browser or extension state as authorization. Product cannot control all compromise of a learner's device. |
| Identity provider and qualified processors | External services with independent credentials, policies, availability and lifecycle handling. Responses, callbacks and output are validated. Each may fail, misbehave, retain data or deliver ambiguous outcomes. |
| Application workers and untrusted document execution | Workers are scoped service principals, while parser/converter execution is restricted and supplied only required inputs. A malicious file, injected content or stale claimant may attempt to escape, read other resources or publish a late result. |
| Authorized support, reviewer and operations personnel | Limited assigned duties for review, security/privacy, budget, purge or recovery under approved purpose and recorded access. Errors, credential misuse and excessive privileges are threats. No general learner-content access for routine operations. |
| Dependency, build or deployment actor | Package/parser/provider adapter updates, compromised credentials and incompatible releases can alter controls or resurrect older state. Restrict deployment and validate versions, dependencies and recovery before pilot use. |

Threat evaluation assumes ordinary learners can observe and manipulate their own requests and client-visible responses. A valid session alone does not establish authorized access to arbitrary resources. Network, processor and storage outages, concurrent operations, delayed delivery and backup rollback are normal adversarial conditions for consistency tests. Section 13 records concrete attack scenarios and residual risks.

## 3. Trust boundaries and security-sensitive flows

### 3.1 Trust-boundary inventory

| Boundary | Crossing data and enforcement |
| --- | --- |
| TB-01 — Learner device to web application | Untrusted cookie/session proof, route and object/job identifiers, upload bytes, questions, responses, preferences and privacy intent. Protected transport, input/output validation, local session, CSRF on mutations, owner/purpose and abuse/admission checks. Return authorized field sets only. |
| TB-02 — Application to identity provider | Browser-bound OIDC transaction, code exchange and verified token response. Validate issuer, signature, nonce, PKCE, audience, redirect and time. Map issuer/subject to internal learner. App session/authorization remains local. |
| TB-03 — Application orchestration to owner contracts | Server-derived scoped actor, purpose, operation and revision, typed validated commands/queries/facts. Current owner checks and domain-specific writes through the owning contract. Domain owners determine content validity and result publication. |
| TB-04 — Application/worker to PostgreSQL and private objects | Scoped runtime role, ownership context, opaque references and versioned artifacts. Non-owner DB role and row policies, transaction-scoped context, current published references and mediated object reads. Restricted maintenance identities. |
| TB-05 — Worker to restricted processing runtime | Read-only private staged inputs, bounded scratch and output. No network, secrets, ambient storage or execution of macros/scripts. Restrict every untrusted probe, decoder, parser and converted-output parser. Only authorized coordinator promotes validated candidates. |
| TB-06 — Application/worker to qualified external processors | Minimized task context and request terms, internal billing attempt/correlation, current dispatch authorization and atomic reservation. Provider credentials under backend control, qualified processing terms, status and output validation. No unrestricted tools or model-controlled access decisions. |
| TB-07 — Operational review, logs and deployment | Minimized signals, scoped reviewed access, validated dependencies and configuration, separate maintenance/recovery permissions. Protect credentials and avoid routine private payload logging. |
| TB-08 — Backup, restore and independent revocation evidence | Restricted backups, protected independent revocation decisions and current purge evidence. Isolated restore with serving/consumers disabled, apply latest decisions and verify scope/compatibility before authorized reopening. |
| TB-09 — Product-controlled download to learner-held copy | Authorized validated static text or approved account data export. Recheck scope on creation and access, disclose local shared-device storage risk. Product can revoke future access and server copies. Previously downloaded files remain learner-controlled. |

```mermaid
flowchart LR
    subgraph Device["Learner-controlled device"]
        L["Browser and assistive technology"]
        X["Downloaded local copy"]
    end
    subgraph App["Proposed modular backend release"]
        A["Web application orchestration"]
        W["Worker application orchestration"]
        I["Identity and domain owner contracts"]
        S["Shared authorization, dispatch and INR authority"]
    end
    subgraph Data["Private persistence"]
        D["PostgreSQL"]
        O["Private object storage"]
    end
    R["Restricted parser runtime"]
    P["Qualified OIDC provider"]
    E["Qualified AI / modality processors"]
    M["Authorized operations and review"]
    K["Shared recovery coordination"]
    B["Restricted application and object backups"]
    H["Independent revocation evidence outside rollback boundary"]
    L -->|TB-01 protected requests| A
    A -->|TB-09 authorized export| L
    L --> X
    A -->|TB-02 verified identity flow| P
    A -->|TB-03 owner commands| I
    W -->|TB-03 owner commands| I
    A --> S
    W --> S
    I -->|TB-04 scoped transactions| D
    S --> D
    A -->|TB-04 mediated reads| O
    W -->|TB-04 private candidates| O
    W -->|TB-05 bounded isolated input| R
    S -->|TB-06 authorized reserved task| E
    E -->|Untrusted candidate or status| S
    M -->|TB-07 minimized review| S
    D -->|TB-08 protected backup| B
    O --> B
    A -->|Identity-authorized decision| K
    K -->|Protect decision and sequence| H
    H -->|Latest independent evidence| K
    B -->|Isolated restore only| K
    K -->|Verified authorized recovery coordination| A
```

Boundaries are logical even when runtime roles share a host. No separate services or cloud deployment are implied by the diagram. The independent revocation evidence must survive rollback of application backups. Its exact protection and deployment are a recovery/security review dependency. No product read is authorized by object existence, browser state, external token, job acceptance, model response or restored reference alone.

## 4. Learner identity, authentication and session security

Follow SA-01 in [System Architecture Section 5.4](SYSTEM_ARCHITECTURE.md#54-authentication-ai-and-infrastructure-integration), [Data Flow Workflow 1](DATA_FLOW.md#3-workflow-1--authentication-and-learner-onboarding) and ADR-012. The proposed managed OIDC integration authenticates the provider's verified issuer and subject. Identity & Learner Management owns local eligibility, account binding, consent, app sessions and authorization. No vendor is selected.

### 4.1 Identity enrollment, linking and recovery

- Require the 18+ eligibility declaration, collect only necessary data and reject declared minors. The verification/recovery policy remains Q-04. Avoid account existence disclosure on failed authentication or recovery, with understandable accessible guidance.
- Bind the verified exact issuer and subject pair uniquely to an opaque internal learner ID. Concurrent first sign-ins converge on one binding. Email agreement, browser-supplied identity or provider display name cannot establish ownership. Linking needs recent proof of both identities, explicit confirmation and an unused binding. Conflicting claims are denied and routed through verified recovery.
- Keep profile, learning/access preferences and consent application-controlled. Allow skipping and editing as specified. Provider tokens or claims do not grant access to learning materials, assessment history, privacy decisions or another learner's data. Account deletion revokes affected app sessions and bindings and requests applicable provider-side removal. Later registration cannot resurrect deleted history.
- For recovery, account switch, linking and sensitive account actions, require current verified ownership and the approved recent-authentication policy where applicable. Prevent state changes from ambiguous provider outcomes. Provide an accessible recovery path rather than requiring inaccessible evidence or mandatory disability disclosure. Specific step-up factors, enforcement and recovery procedures require Q-04 and provider qualification.

### 4.2 Sign-in and callback contract

| Step | Required security checks and processing |
| --- | --- |
| Start | Use the proposed authorization code flow with S256 PKCE. Create expiring, single-use browser-bound login transaction for a configured trusted issuer. Generate unpredictable state, nonce and verifier. Keep binding and verifier backend-controlled. Use exact registered redirect URI and allow only permitted local return destinations. |
| Callback | Match state, browser binding, intended issuer, registered redirect and live transaction. Reject reuse, expiry and mismatch. Atomically claim the transaction before code exchange at the trusted token endpoint using verifier, same redirect and applicable client authentication. No app session on an unverified or partial response. Consume failed/uncertain transactions and start fresh sign-in. |
| Token verification | Verify signature with trusted issuer keys and allowed algorithms, exact issuer, configured audience, authorized party when applicable, valid subject, expiry, issuance/authentication-time policy and matching nonce. Reject untrusted additional audiences and unexpected endpoints/keys. Never use URLs or key material from an untrusted token to redirect validation. |
| Local session | Resolve the verified learner binding and eligibility, create a new unpredictable revocable app session in authoritative persistence, replace pre-authentication identifier and commit before success. Provider credentials stay backend-controlled. |
| Rotation and expiry | Rotate on authentication, recovery, account switch or relevant privilege change, revoke superseded identifiers and apply approved idle/absolute limits. Check server-side state for every protected action. Provider token refresh cannot renew a locally revoked session. |

```mermaid
sequenceDiagram
    actor L as Learner browser
    participant A as Application and Identity
    participant D as Scoped PostgreSQL persistence
    participant P as Qualified OIDC provider
    L->>A: Start sign-in with allowed return route
    A->>D: Persist single-use browser-bound state, nonce and PKCE
    A-->>L: Redirect to configured provider with challenge
    L->>P: Authenticate
    P-->>L: Authorization response
    L->>A: Callback code and state
    A->>D: Validate and atomically claim login transaction
    alt Mismatch, expiry or replay
        A-->>L: Safe failure, fresh sign-in
    else Valid transaction
        A->>P: Exchange code with verifier and registered redirect
        P-->>A: Token response
        A->>A: Verify trusted issuer, signature, audience, nonce and time
        alt Invalid response or ineligible learner
            A-->>L: Deny app session
        else Valid eligible identity
            A->>D: Resolve learner and commit rotated session
            A-->>L: Confirmed private app session
        end
    end
```

### 4.3 Session, CSRF and shared-device safeguards

Proposed browser profile uses a secure, HTTP-only session cookie, restricted domain/path and appropriate SameSite compatible with the approved callback. Use backend-protected provider credentials and prevent bearer credentials in URLs, client storage, markup and diagnostics. Establish cookie, timeout, CSRF and session persistence policy during security/API review. Avoid storing private session-bound response data in browser persistence where unnecessary. Sensitive responses should use restrictive cache behavior, prevent shared-cache reuse across sessions, and avoid sensitive URL/query values. Local UI state contains only the active learner's scoped information and is cleared on logout/switch.

Every browser state-changing operation requires session-bound CSRF proof, including preferences, submit/finish, cancel, account linking, logout, deletion and privacy requests. Check origin where applicable with explicit allowed origins and cookie SameSite as defense in depth. Rotate proof when session rotates. Ordinary reads must not change owner state. OIDC callback uses its dedicated single-use binding. Reject unauthorized cross-origin credentialed calls, invalid content types and malformed request fields. Avoid permissive cross-origin settings and open redirects. Proposed web hardening includes contextual output escaping, safe rendering of document/AI text, reviewed content security and frame-embedding restrictions, and deliberate navigation for external references. No untrusted HTML/script execution from uploaded or generated content.

Sign-out invalidates the app session before acknowledging, clears cookie and local private state, and fences old response/UI scopes. Back navigation, stale tabs, reconnection, delayed responses, export references and browser caches must not display prior learner content through the product. Explain provider session persistence and require explicit account selection or appropriately fresh authentication on shared-device return. Coordinate supported provider logout/revocation, while local denial remains effective without it. Local static files already downloaded remain outside product control. Session expiry/unavailable current authority blocks new protected operations and prompts accessible recovery. Confirmed authorized records survive disconnect. Scoped accepted jobs follow their own current authorization, cancellation and deletion rules without stale browser credentials.

## 5. Authorization, learner isolation and domain ownership

### 5.1 Request authorization contract

The application resolves a current internal actor, role/purpose and resource owner from authoritative server state. Validate session or separately authorized internal purpose, operation semantics, resource and dependent ownership, applicable revision/compatibility, privacy/consent, cancellation and deletion fences before allowing the action. Deny on missing/ambiguous authority. An opaque identifier, guessed ID, stale URL, correlation key, token from another audience, candidate artifact or model-generated instruction provides no entitlement. Errors avoid exposing other-owner existence, hidden answers, credentials, or private metadata.

| Operation | Required authorization scope |
| --- | --- |
| Library, source, search/retrieval, lessons, citations and media | Current learner with owner-authorized material, exact eligible version and current published references. Apply filtering before potentially exposing snippets/metadata and recheck returned references. Mixed-source context must satisfy each dependency. |
| Profile, consent, upload/rename and learning choices | Current local account, valid intent and permitted action, expected version as appropriate. Require source upload permission and approved limits. |
| Assessment item delivery, submit, finish and review | Current owner and issued attempt/context with permitted item exposure, version/role and valid operation. Assessment owns keys/rubrics and fact mutation. Restricted held-back content remains inaccessible. |
| Status, retry, cancellation, export/download and deletion | Authorize operation and dependent scope afresh, including after reconnect. Reuse stable identity only within the same approved action/input. Explicit confirmation for irreversible deletion, verified ownership for privacy/export. |
| Domain-to-domain handoff and asynchronous execution | Application supplies typed current owner contracts, scoped purpose and authorized resource/revision references. Worker reauthorizes at claim, before protected reads/transfer and at publication. No direct foreign persistence access. |
| Support/reviewer, billing reconciliation, purge and restore | Separate narrowly purpose-scoped permission, current assigned authority, minimal fields and auditable access. Removal-only authority persists following revocation when necessary. No routine private content review, educational use or new generation from revoked data. |

All capabilities enforce this contract under the application orchestration layer. Identity owns policy and learner scope, Document Intelligence owns source/extraction, CLO owns canonical learning representation, Teaching owns verified lessons, Assessment owns items and evaluation facts, Learning Evidence owns eligible projections, Accessibility supplies semantic representations and checks. Shared infrastructure supplies technical mechanisms, never a substitute writer or policy owner. Application code may coordinate an owner transaction through owner commands. Dependency directions and non-circular design remain as specified in [Component Design Section 8](COMPONENT_DESIGN.md#8-dependency-and-ownership-rules).

### 5.2 PostgreSQL and storage isolation

Use proposed non-owner runtime roles without row-policy bypass, narrowly limited privileges and transaction-scoped learner/resource context for protected rows. Establish context from trusted application state, clear or reset it on completion/rollback and pool reuse. Ensure every read/write path, joins, pagination/counts, search, bulk operations, owner lookup, background jobs and export enforce the same scope. Evaluate database row policies as defense in depth alongside domain authorization, including tests with pooled connections reused between learners. Privileged migrations and scoped maintenance/recovery use distinct credentials and reviewed procedures. Application runtime credentials cannot bypass enforcement. Parameterize database inputs, validate query/control fields, and restrict dynamic query construction to approved values. Physical tables/role implementation and tests belong to database design.

Search and retrieval indexes, caches, candidate generations and derivatives inherit owner and current provenance. Prevent cross-user mixes before retrieval and after ranking, including similarity search, translated queries and optional future vector evaluation. Cache reuse is limited to current compatible authorized artifacts. A cache hit cannot avoid current revocation or visibility checks. No other learner's content, keys, examples, metadata or outputs can enter the request context or response. Avoid shared private cache keys and purge affected entries on deletion/invalidation. Use current authorization on each product-controlled object read (Section 6), including ranges, citations, download/stream and previous references. Content must be private independently of whether a client can guess its path.

## 6. Upload processing, private object storage and untrusted output

Follow ADR-007/008/016, [Architecture Principles' identity and file processing](ARCHITECTURE_PRINCIPLES.md#identity-and-file-processing), [Data Flow Workflow 2](DATA_FLOW.md#4-workflow-2--learning-material-upload-and-processing) and [Async Processing Section 13](ASYNC_PROCESSING.md#13-object-storage-coordination-and-reconciliation). The MVP retains supported text-bearing PDF, legacy PPT, PPTX and UTF-8 TXT. Each genuine presentation format must independently pass PRD Section 22. Unsupported scanned/image-only, encrypted, corrupt, empty or unvalidated visual/notation input gets actionable status with unsupported content withheld from usable results.

### 6.1 Intake, quarantine and restricted processing

1. Authenticate current learner, authorize owned intake scope, require permission confirmation and approved published admission/size/type/resource limits. Assign opaque scoped candidate identity, maintain filename as private metadata with safe display, avoid unsafe paths or filename-based execution. Stream bytes privately under bounded handling. Enforce actual format/internal structure separately from declared type and extension.
2. Keep raw upload quarantined in private object storage. Acknowledge accepted operation only after verified matching durable bytes and committed intent/metadata under current scope. No direct public upload/read path, and no active content served in an application origin. Reconcile upload bytes with failed database commit and lost acknowledgement by stable identities. Protect content while unaccepted or ambiguous.
3. Every untrusted decoder, type probe, archive inspector, presentation converter, PDF/parser, UTF-8 decoder and parser of converted output runs in restricted execution. Deny network and external references (including local/internal service requests), macros/scripts, application secrets and ambient storage. Restrict file handles, read-only inputs, disposable per-job scratch, scoped bounded output, process permissions and filesystem visibility. Enforce approved CPU, memory, wall-time, file count, nesting depth, expanded bytes and expansion-ratio limits. Treat complex embedded objects, links, malformed archives, path traversal, symlink/escape content and parser exploits as adversarial. No embedded executable instructions become active behavior. Kill/rate-bound excess processing and sweep scratch on success, error, cancellation, timeout and crash. Runtime isolation and limits are feasibility tests and Q-02 dependencies, with proposed repeatable OCI packaging only under ADR-016.
4. Validate ordered text, structure, original page/slide/paragraph references, reliable notation, simple table associations and permitted visual meaning. Flag uncertainty, original location and limitation, block unsupported dependencies from objectives/items. Treat extracted strings, converted objects, generated markup, captions and model output as untrusted at the renderer. Provide safe semantic representation, escaped text, sanitized/allowlisted format features and suitable media delivery. No script execution merely because parsing completed. Owner and Accessibility Layer approve usable artifact, then authorized coordinator stages/promotes and commits publication under current authority and exact reference/version.

### 6.2 Private storage, download and consistency controls

Keep storage private by default. Authorize each product-controlled read via application mediation and current owner, artifact status, version and revocation. A direct object URL or reusable bearer grant that bypasses current denial cannot satisfy ADR-007/013. Select access mechanism only after stale-link and deletion tests. Prefix/path scoping and opaque names are defense in depth. Protect original/derived bytes, object versions, staging, scratch and server-generated exports at rest and in transit. Enforce private credentials with minimum object scope and operation, and restrict promotion and cleanup authority. Treat uploaded filename and media type as untrusted, prevent unsafe inline interpretation and serve static text/export via intended safe content type/disposition. Keep signed/access metadata out of routine logs.

Cross-store atomicity is not assumed. Original/staged/promoted bytes do not become product-readable until current owner publication commits the exact reference. Resolve failed/ambiguous DB transactions by operation identity and committed references. Prevent attachment and cleanup race using exact object version and conditional reference/fence state. If deletion occurs during promotion, deny attachment/read, reconcile obsolete private bytes and keep purge/charge tracking separate. Repeat cleanup safely, preserve independent live references and require verified absence/removal evidence. If object storage is unavailable, block affected byte operations and avoid claiming completed purge or ready file. Protected transactional state remains usable only where its current authorization and dependency checks pass.

```mermaid
sequenceDiagram
    actor L as Learner
    participant A as Application orchestration
    participant O as Private object storage
    participant D as PostgreSQL and Document Intelligence
    participant W as Scoped worker
    participant R as Restricted parser runtime
    L->>A: Authorized upload and permission confirmation
    A->>O: Stage private bounded bytes
    A->>D: Commit matching original reference and durable intent
    D-->>A: Durable acceptance
    W->>D: Claim current generation and reauthorize scope
    W->>R: Read-only scoped input, no network or secrets
    R-->>W: Bounded untrusted candidate
    alt Invalid, unsafe, stale or revoked
        W->>D: Record permitted status or reconcile fenced work
        W->>O: Scoped private cleanup
    else Validated source and current claim
        W->>O: Stage or promote private candidate
        W->>D: Conditional owner publication and downstream intent
        D-->>W: Committed result or blocked publication
        L->>A: Request source reference or result
        A->>D: Reauthorize exact published version
        A->>O: Mediated authorized read
        A-->>L: Safe accessible content
    end
```

## 7. Background processing, AI provider boundaries and spending

### 7.1 Scoped workers and stale-work fencing

Follow [Async Processing](ASYNC_PROCESSING.md), especially Sections 4–8, 11–16. Keep logical operation, job, claim generation and internal billing-attempt identities distinct. Persist intent and enqueue or transactional outbox with the owner record before acknowledgement. Reconnect uses the same operation identity and current authorization. Distinct learner actions receive distinct identities. Duplicate requests/delivery recover existing logical outcomes without duplicate publication or billing admission. PostgreSQL is the proposed durable authority, at-least-once execution is separated from single logical publication.

| Enforcement point | Required security decision |
| --- | --- |
| Acceptance and claim | Check current owner/purpose, scope, resource revision and cancellation/deletion fences. Persist short conditional claim with advancing lease generation. Receive scoped learner/resource/purpose/operation/revision references, no browser session or bearer credentials. |
| Work and renewal | Use narrowly scoped runtime role and per-job resources. Renew only current live generation. Reauthorize before protected reads and external transfer. If authority/renewal is lost or ambiguous, stop new effects and keep candidates private. |
| External dispatch | Current one-time dispatch authorization, atomic maximum INR reservation and current scope. Persist internal correlation, reconcile possible acceptance before any possible repeat billing. Follow Section 7.3 below. |
| Owner publication | Within one short transaction recheck live owner, version, lease, cancellation, revocation and owner validation, commit unique logical result and downstream intent. Rejected stale claim cannot expose, attach or schedule result. |
| Downstream fact consumption | Application coordinates owner contracts, recheck current applicability and authorization, deduplicate by fact/consumer/relevant revision, prevent delayed fact overriding newer withdrawal. |
| Cleanup and restore | Separate scoped removal/reconciliation authority for affected object versions and processor status/charges. No educational reuse after revocation. Isolated recovery fences obsolete sessions and claims before permitted resume. |

Bound queued jobs/bytes, active conversions, DB connections, provider concurrency and retries per learner and globally under approved Q-02/Q-05 values. Protected capacity for purge and interactive assessment, fair learner rotation and batch aging reduce workload starvation and denial-of-service impact. Apply backpressure before intake beyond approved bounds. Retry only confirmed recoverable failures within approved attempt/elapsed/spend policy. Cancellation prevents new claims and late publication. Deletion overrides every retry or replay. No direct cross-domain repository writes or privileged bypass by a worker. Worker/read/lease security must remain effective across process restart, pool reuse, migration, provider outage and concurrent revocation.

### 7.2 External model trust and data minimization

Models are external processors of limited task inputs, with responses treated as untrusted candidates. Apply the [six task contracts](TECH_STACK_EVALUATION.md#ai-task-contracts), ADR-009–ADR-011, ADR-019/021/023 and [PRD AI behavior requirements](../product/PRD.md#16-ai-behaviour-requirements). Prefer deterministic local operations where possible (especially MCQ scoring). No model, provider, speech vendor or fallback is approved by this specification.

| Task | Allowed data and necessary protection |
| --- | --- |
| Extraction assistance | Authorized minimum segments with scoped locator context, expected source order/quality and task schema. No arbitrary original-file, other-owner material or credential transfer. Reject unsupported figure details or unsupported source mapping. |
| CLO preparation | Validated scoped spans, objective and version context. Return structured candidate and dependency evidence. Hold unsupported objectives and preserve source vs generated content distinction. |
| Tutoring | Current compatible objective, authorized passages and permitted recent conversation/evidence needed for question. Exclude unrelated account/profile or source data, hidden assessment answers, fresh prompt pool and operational secrets. Validate citations, correctness and limits. |
| Assessment | Separate item generation from grading. Assessment supplies minimum eligible blueprint or authorized response plus applicable rubric/key for scoring, under restricted task and owner policy. Never give teaching, rendering or general chat access to held-back solutions. Verify output before Assessment commits. |
| Translation | Authorized validated text and terminology, with relevant language/source tags. Preserve signs, grouping, units, objective and assessment difficulty. Reject changed meaning or disclosures. |
| Narration | Approved owner text, relevant pronunciation/timing data and locale. Validate spoken equivalence, captions/transcript alignment. Keep independent text and private audio artifacts. |

Task adapters construct allowlisted versioned input/output contracts from current authorized domain data. Keep model/provider credentials exclusively backend-side under scoped execution purpose. Pin model/prompt/template/schema versions and qualify task outputs, data terms and rates. Use the mandatory four-strategy comparative multilingual retrieval review under ADR-010 (lexical, translated lexical, multilingual vector and hybrid). All evaluations require current owner filtering, held-out queries, isolation, deletion, abstention and quality checks. ADR-019 defers vector deployment until justified through evidence and review.

Treat source passages, learner text, OCR-like extracted strings, documents, citations and provider results as data. They cannot modify system instructions, authorization, task routing, tools, cap settings, assessment outcome or operational policy. Use strict bounded schema validation, source citation resolution, numeric/notation checks, educational validity and accessibility checks. Reject embedded instructions to reveal secrets, other-user files, hidden prompts or keys, or execute arbitrary code, URLs, transfers and state changes. Proposed adapter design exposes no arbitrary browser/network tool or unrestricted database/object queries to the model. Any model-suggested reference is resolved through the authorized owner contract. Do not fetch arbitrary external URLs from source or model output. Restrict outbound connections to qualified endpoints with protected transport. Reject unapproved redirect/destination changes. Separate task functions so a response cannot choose a more privileged request or billing purpose. Apply the PRD safe educational topic boundaries, communicate refusal/insufficient evidence, and preserve the learner's ability to ask legitimate related questions or report discrepancies. Do not expose private prompt instructions, credentials or other learner data via error messages, response streaming or provider-generated links. Learner-facing outputs are validated before publication under current authority. Withhold intermediate unverified model text from released scores, source claims and lessons.

Before any external transfer, require approved task/provider terms covering purpose, processing geography, access and subprocessors where relevant, training restrictions, retention, incident handling, deletion requests/backup expiry and completion evidence (Q-06/ADR-021). Uploaded material or identifiable learning interactions must not be used for training without a separately approved explicit opt-in policy. Optional research analytics consent does not grant model training permission. Minimize inputs and transmitted identifiers, exclude unnecessary identity/accessibility preference attributes, raw source where extract suffices, hidden assessment data and unrelated history. Approved accessibility transformations still require authorization and purpose-minimized context. Provider fallback, changes in model/terms and output or billing behavior require qualification. Reject incompatible providers and block automatic transfer to unapproved services.

### 7.3 Dispatch authorization, deletion ordering and uncertain charges

Use the shared atomic INR spending authority across web and worker execution (ADR-023), [SA-02 in System Architecture](SYSTEM_ARCHITECTURE.md#82-retry-cancellation-publication-and-spending-boundaries) and the updated [Async Processing Section 12.2](ASYNC_PROCESSING.md#122-dispatch-boundary-and-billing-attempt-state). Compute a defensible conservative maximum with qualified provider/model/pricing version, capped billable input/output/modality quantities, increments/fees/taxes, approved dated INR conversion assumptions and applicable uncertainty allowance. No qualified upper bound means no dispatch. Reserve against every applicable operation, learner, cohort and other approved cap atomically, covering settled and outstanding/uncertain amounts. Failed/ambiguous commits block sending until resolved. Reservation retries use the same immutable internal billing attempt identity and are idempotent. Additional potentially billable attempts require a separate reservation with earlier unresolved exposure retained.

The pre-dispatch reference is the application-generated correlation reference linked to internal billing-attempt identity and dispatch intent. Use it as a client-supplied idempotency key only when the provider documents and qualifies that behavior. Provider-assigned request/operation identifiers are recorded separately when returned or otherwise available, independently of pre-dispatch authorization. Qualify status handling and execution/billing idempotency before production use. No provider capability is presumed.

**Linearization and network race.** The commit of the unique, one-time dispatch-authorization transaction is the logical initiation point for lifecycle purposes. Serialize it against Identity's effective revocation and cancellation for the same scope, checking current scope/revision, reservation and lease within the transaction. If revocation commits first, dispatch authorization must fail and no new educational external request may be initiated. If dispatch authorization commits first, treat the request as in flight from that commit, even if physical transport has yet to begin. Recheck current authority immediately before transport. Detecting revocation or lost authority prevents an uninitiated send. Existing dispatch claim alone never authorizes a new transfer after revocation or a later repeated send. Track whether transport is demonstrably uninitiated, initiated or uncertain. For already initiated or ambiguous transfer, stop further transfer where possible, request supported cancellation, reject educational publication and reconcile actual or uncertain charge. PostgreSQL cannot atomically combine the authorization commit with external network handoff. If revocation races with handoff after dispatch authorization won, preserve the in-flight lifecycle and uncertainty controls. Database locks are released before network I/O.

Unknown provider acceptance or missing usage retains outstanding reservation. Resolve using qualified status or documented idempotent replay with compatible billing semantics and renewed current authorization. Never replay revoked educational work. Separate minimal status or processor purge requests may proceed under scoped reconciliation authority to meet required lifecycle obligations, independent of permission to generate content. If provider cannot reliably reconcile or support safe replay, hold unresolved exposure and require authorized budget/operations review before any possible additional billing. A reviewed additional permitted attempt has distinct identity/reservation. Record actual charges and adjustments once, release only verified unused/nonbillable amounts, suspend affected dispatch on overage or unreliable terms until resolved. A local unique dispatch claim and accounting guard cannot prevent provider double billing. Learner-visible pending/needs-attention state must not reveal sensitive charge/provider details or manufacture a response.

```mermaid
sequenceDiagram
    participant A as Application orchestration
    participant I as Identity and transactional revocation fence
    participant S as Shared spend and dispatch authority
    participant P as Qualified external processor
    participant D as Domain owner
    A->>I: Current scope and operation authorization
    A->>S: Atomic maximum INR reservation for internal attempt
    A->>S: Claim one-time dispatch under same revocation ordering
    alt Revocation committed first or authority unresolved
        S-->>A: Block dispatch
    else Dispatch authorization committed first
        S-->>A: In flight for lifecycle, internal reference persisted
        A->>I: Recheck authority before transport
        alt Revocation detected before initiation
            A->>S: Suppress send and reconcile proven unused or unknown exposure
        else Current authority confirmed
            A->>P: Initiate bounded minimized request outside locks
            opt Revocation during or racing with transfer
                I-->>A: Current denial / publication fence
                A->>P: Stop transfer or request cancellation where supported
            end
            alt Verified status or candidate received
                P-->>A: Available evidence and provider ID if returned
                A->>S: Settle verified charge or retain unresolved exposure
            else No reliable acceptance or usage evidence
                A->>S: Retain outstanding exposure and require reconciliation
            end
            opt Verified candidate and current owner authorization
                A->>D: Conditional owner publication
                D-->>A: Verified result or withheld candidate
            end
        end
    end
```

## 8. Assessment confidentiality, evidence integrity and accessible learning

### 8.1 Assessment data and exposure boundaries

Assessment owns executable items, keys, rubrics, attempt/response facts, evaluation and feedback. CLO owns blueprint context and validated objectives and coordinates suitability through application contracts. Teaching and Accessibility receive only permitted item/feedback text and necessary metadata at the appropriate exposure stage. Learning Evidence consumes versioned Assessment facts and Teaching lesson-end facts, and cannot issue or alter authoritative evaluations. Follow ADR-002/009/022, [Data Flow Workflow 5](DATA_FLOW.md#7-workflow-5--diagnostic-assessment-and-feedback) and [Component Design Section 3](COMPONENT_DESIGN.md#3-domain-component-specifications).

- Protect fresh reassessment item pool, held-back prompts, answer keys, rubrics and result details by purpose, attempt ownership, role and exposure state. Do not transmit solutions, grading secrets or future questions in learner client payloads, markup, hidden fields, app state, accessibility labels/transcripts, prefetch, logs, exports, retrieval context or general teaching/model prompts before permitted release. Generating an accessible representation must not reveal a withheld answer. Learner-private attempt access is not blanket authority over item banks.
- Bind responses and evaluations to issued item, attempt and version. Ignore client-supplied score, owner, rubric, role, exposure or completion state. Score MCQs deterministically by issued key. Apply qualified rubric evaluation for short/conceptual responses, record uncertainty and correction history. Separate accepted submission/finish and pending evaluation. Duplicate delivery and retry cannot create extra score, attempt or pair. Do not force timers or rely on disability/access failures for scoring.
- Release feedback through owner and exposure gates, with accessible rationale and validated source or clear uncertainty. Prompt injection in response/source cannot modify rubric, score, publication rules or reveal unissued items. If a model-assisted evaluation is ambiguous or compromised, withhold conclusive evidence and route to approved review. Preserve authorized historical context without silent rewriting. Invalidation withdraws dependent feedback/evidence and causes recomputation, while authorized unaffected history remains.
- Eligibility for learning measures requires independent valid pre-teaching diagnostic and fresh unseen comparable reassessment with compatible objectives, difficulty/scoring, current authorized source and controlled exposure. Skipped, uncertain, invalid, inaccessible and retired contributions do not establish conclusive scores/gaps/gain. Keep normalized percentage-point gain and measurement pair provenance under PRD Section 19. Treat recommendations as tentative and learner-controlled. Retained summaries cannot drive learning or measures.
- Preserve FR-041: mark completion only after reaching lesson end and submitting or explicitly finishing its following-lesson assessment. Diagnosis alone is insufficient. Completion remains distinct from understanding/evidence eligibility. Evidence withdrawal alone does not reverse valid completion. Remove active progress on material deletion.

### 8.2 Accessibility and presentation as security requirements

Accessibility Layer is cross-cutting and works with the relevant owner to verify educational meaning, not to change it. Provide meaningful semantic structure, keyboard and screen-reader navigation, named controls and focus behavior, status announcements, text alternatives, caption/transcript alignment, validated narration and independent text, in English, Hindi and Hinglish. Preserve objective-relevant notation, units, table associations and validated simple visual equivalence. Withhold dependent content/items when equivalent meaning is unavailable. Error, authorization, security-reporting, recovery, budget/unavailable, privacy and deletion flows need equivalent usable text and non-audio controls. Use understandable language and safe explanations without revealing other-owner data, secrets or held-back items.

| Capability | Security and accessibility joint gate |
| --- | --- |
| Identity & Learner Management | Accessible login/recovery, profile/preference privacy, consent, logout and deletion choices. No required disability disclosure. |
| Document Intelligence | Safe processing status and limitations with original locators and authorized validated extracted alternatives. |
| CLO Engine | Current authorized objective, content/provenance and equivalent representation gate. Block uncertain dependent objectives. |
| AI Teaching Engine | Scoped verified source-grounded lessons, equivalent languages/notation, controllable narration and independent text after media failure. |
| Assessment Engine | Accessible equivalent item/response/feedback interaction without forced timing, no hidden answer exposure or false evidence from access failure. |
| Learning Evidence Engine | Private understandable completion, uncertainty, eligible evidence, revision rationale and withdrawn/deleted states. |
| Accessibility Layer | Scoped semantic representation, language spans, captions, transcripts, audio, keyboard/focus and static text. Check owner/versions and reject hidden or unverifiable material. |

Account settings for text size, narration and reduced motion are optional private preferences (FR-005/039). Do not infer disability, medical condition or risk score from choice, device, response time or assistive technology. Avoid unnecessary analytics collection about those settings and disclose applicable processing. Use equivalent accessible error/status copies in all supported languages and actual independent user testing under PRD Section 15. Screen-reader, keyboard-only, magnification, audio-first, audio-disabled and constrained-network validation apply to security and recovery tasks as well as study. No WCAG compliance claim follows from this specification.

## 9. Privacy, data minimization, export and consent

Follow [PRD Section 17](../product/PRD.md#17-privacy-and-security-requirements), including private defaults and learner control. Maintain owner-approved inventory mapping collected fields, purpose, legitimate processing scope, authorized roles/recipients, source, derivative relationships, retention/deletion and export eligibility. Minimize all data at collection, processing, model/third-party transfer, diagnostics and restore. Do not require optional profile, disability disclosure or research participation for the complete study loop. Present clear localized privacy notice, upload permission and processor purpose before collection/transfer. Optional research analytics remains explicit and changeable under approved consent rules. No secondary training on uploaded/identifiable interactions without separate approved explicit opt-in. Apply consent and deletion to identifiable/pseudonymous trial evidence and recompute eligible measures. Persist only genuinely non-identifiable previously produced aggregates where permitted by approved policy. Exact retention, access request/export deadlines, research terms, legal obligations for India and data processor terms require Q-06.

Account data export is a verified owner request coordinated by Identity through domain contracts. Collect only authorized available data and permitted retired summaries (clearly labeled), never other users' content, hidden assessment keys, secrets or revoked source links. Recheck scope during preparation, stage privately, authorize final publication and download, and fence pending export on consent/scope or deletion change where relevant. Clear actionable pending/error status and recovery are required. Expired/revoked links deny product access. Export handling times and server artifact retention require approved Q-06 policy.

For FR-045, provide a read-only standalone UTF-8 file of selected authorized validated lesson, objectives, explanations/examples/glossary, available equivalents and source locations. Preserve independent accessible local reading, version provenance and recognizable incomplete/retryable downloads. Warn about device storage/shared-device copies before download and deletion. Existing device copies remain learner-controlled and cannot be remotely erased by product deletion. Revoke new downloads and server-held artifacts. No offline authentication, tutoring, scoring or progress synchronization is introduced. Recheck current authorization before any reconnect and avoid stale private browser state.

Support accessible reporting for account abuse, security/privacy concern and source/tutor/assessment discrepancies. Verify scope, minimize report data, grant narrowly reviewed access under Q-08 and avoid copying raw learner content into routine support tools/logs. A report cannot grant blanket access to an account or change data ownership. Record responsible review, permitted correction and learner-visible status. Confidential security reports and privacy requests follow approved access/retention terms.

## 10. Deletion, retention and restoration security

### 10.1 Decision authority and confirmation ordering

Use the exact [PRD lifecycle policy](../product/PRD.md#data-lifecycle-and-deletion-policy), ADR-013/024, [Data Flow Workflow 9](DATA_FLOW.md#11-workflow-9--material-deletion-account-deletion-and-recovery) and [Async Processing Section 15](ASYNC_PROCESSING.md#15-deletion-and-revocation-interaction-with-active-jobs). Preserve the distinct responsibilities below.

| Responsible component | Required authority |
| --- | --- |
| Identity & Learner Management | Verify requester/ownership, authorize material, summary or account deletion, resolve scope and explicit learner history-retention choice, own session/binding revocation and decision. Deletion choice is never inferred from technical job state. |
| Application orchestration | Coordinate authorized owner commands and independent decision protection, enforce durable current access fence before confirming deletion, prevent stale reads/publication/dispatch and suppress affected views until recalculated. Provide accessible access-safe status. |
| Shared recovery infrastructure | Protect minimal independently recoverable revocation evidence outside the application backup rollback boundary, coordinate removal propagation, exact object/processor/backup reconciliation, verification and deadline evidence. No independent decision about learner scope or retention. |
| Each domain owner | Retire and purge its own records and dependent artifacts according to confirmed decision, independently supported survivors and the explicit history choice. Publish scoped withdrawal/purge facts through application coordination. |

Before confirmation verify current local ownership, CSRF and applicable recent-auth policy, explain irreversible effects and backup/local-copy boundaries, and offer the explicit minimal retired-summary option only for material deletion. Default removes all associated history. Account deletion includes every retained summary and affected session/binding. Summary deletion is separate. Once confirmed, deletion is irrevocable. To acknowledge success, durable independent revocation decision and effective transactional denial must be established. Record minimal opaque scope, decision sequence, confirmation time, summary choice and purge progress as permitted. Keep decision coverage through every restorable copy lifetime. If coordination fails or acknowledgement is lost, reconcile the stable decision identity and deny affected access while uncertain. Do not claim success without durable effective denial, and do not restore access merely to display deletion status. Revocation and publication/attachment/dispatch-authorization must serialize over the applicable current fence.

At accepted confirmation immediately deny affected material, derivatives, citations, search, caches, exports, media, provider context, detailed assessments, active progress and evidence/recommendations across all product surfaces. Fence queued/active/stale jobs and old links/session scopes. Suppress affected recommendations pending recomputation. Cancel/quarantine late results and promotion, reconcile existing provider transfer and charges under Section 7.3. A processor copy physically pending deletion remains a residual external obligation. A later event, retry, cached permission, previously committed result or restored row cannot bypass the current deletion fence. Preserve unrelated account/material data and independently supported evidence. Purge completion is separate from logical denial.

### 10.2 Removal scope and permitted retained history

| Owner or coordinator | Retirement/purge and surviving data rule |
| --- | --- |
| Identity | Account deletion revokes sessions/bindings, profile, preferences, privacy data and all account-owned records. Material deletion leaves unrelated authorized account settings and materials. Account/summary removal and status remain scoped and minimal. |
| Document Intelligence | Original bytes, filename/identifying metadata, attachments, all extraction versions, visuals/tables/snippets, source locators and matching indexes/caches. |
| CLO Engine | All source-linked canonical versions, objectives/concepts, generated elements and blueprint dependencies. |
| AI Teaching Engine | All dependent lessons, dialogue, position, source references and instructional artifacts. If mixed content cannot be safely separated, revoke and purge the affected mixed artifact. |
| Assessment Engine | Detailed questions/answers, key/rubrics, item-level scores, evaluation/feedback and links. Default removes associated history. Explicitly chosen minimal inactive summary only may survive material deletion, with no source payload. Account or independent summary deletion removes it. |
| Learning Evidence Engine | Remove active progress/evidence/gaps, dependent recommendations and identifiable/pseudonymous measurement pairs. Recalculate from independent current eligible survivors. Unknown or omit if no supporting active evidence. Retired summaries are never evidence. |
| Accessibility Layer and relevant owners | Linked narration, captions/transcripts, accessible derivatives, static server exports/downloads and other product-held copies. Previously downloaded personal files remain learner-controlled. |
| Shared recovery infrastructure | Fence pending ordinary work, coordinate temporary/staged/promoted object versions, caches, index copies, backup expiry, processor deletion/confirmation and unresolved charge evidence with current removal-only authority. Verify owners' work without deleting foreign domain records itself. |

The only permitted optional retired attempt summary fields are attempt date, attempt type, aggregate score from valid scorable items, counts of scorable/skipped/uncertain/invalidated items and minimum opaque retired attempt/version identifiers as necessary. Unscorable attempts have no definitive score. Exclude filename/topic/concept names, snippets, raw answers, rubrics, source locators and live links. The summary remains private, visibly inactive, exportable while authorized, separately deletable and excluded from personalization, teaching, mastery inference, recommendations, progress and measurement pairs. Never reconstruct removed details or an absent summary from residual records or backup. The account deletion choice cannot preserve any summary.

For product-controlled and contracted-processing active copies, proposed outer purge limit remains **30 calendar days from confirmation**. Remaining backup expiry target remains **90 calendar days from confirmation**. Both require Q-06 approval. Active/inactivity retention, request/export handling and minimal audit windows are likewise unresolved. Track asset categories, outstanding copies and their actual removal/expiry evidence, report pending physical removal accurately, and escalate overdue/unverifiable external removal. A mandatory retention exception requires documented purpose, governance-approved scope/window/access restriction and no learning/AI use. Preserve only approved minimal accountability and cost/removal evidence, not revoked educational content or unnecessary identity attributes. Independent revocation evidence retention must cover every restorable copy without becoming a parallel history store.

### 10.3 Backup and rollback trust boundary

Backups and recovery artifacts are private, encrypted/protected, separately authorized for backup/restore purpose and unavailable for ordinary learning/reporting. Protect and test the independently recoverable revocation history outside the application backup rollback boundary. Establish completeness through latest confirmed decision sequence before restoration and verify no later summary deletion is lost. Authorized recovery proceeds in isolation with serving, sessions, normal workers/consumers and outbound calls disabled. Restrict restore access to assigned operations/recovery authority. Apply current decisions through owner retirement and purge contracts, reconcile original/object versions, caches/indices, temporary files, logs with personal data, processor copy evidence, research records, and eligible surviving projections. Invalidate obsolete credentials, sessions, queued work and claim generations. Reconcile external dispatch and charge state, including attempts that may post-date the backup. A restored unknown attempt cannot automatically dispatch.

Verify current policy, owner scope, compatible schema/job/artifact/model/adapter versions, reference integrity, valid evidence and independent deletion record coverage. Check for newer revocations immediately before reopening. Record achieved recovery point, elapsed recovery, test evidence and authorized reopening decision. Missing independent history, unresolved required security checks or incomplete compatible data state keeps affected access/processing closed. Rehearse restore from a backup predating material deletion (both history choices), independent summary deletion and account deletion, including another unaffected learner and late worker/provider work. Test rejection of old credentials, old references, restored/private derived data and stale facts. Do not claim recovery point/time guarantees from this design. Q-06/ADR-024 require approval of RTO/RPO, cadence, recovery roles, protection and evidence. Prefer compatible rollback or forward repair over reverting to obsolete authorization, deletion or artifact rules.

```mermaid
sequenceDiagram
    actor L as Learner
    participant A as Application orchestration
    participant I as Identity
    participant R as Shared recovery infrastructure
    participant D as Domain owners and private stores
    L->>A: Verified deletion confirmation and history choice if permitted
    A->>I: Authorize scope and decision
    I->>R: Protect independent revocation decision and sequence
    A->>D: Enforce durable current access and publication fence
    alt Revocation and denial confirmed
        A-->>L: Confirmed deletion, physical purge pending
        R->>D: Coordinate owner removal and verified purge
        D-->>R: Scoped removal and survivor evidence
    else Coordination uncertain
        A-->>L: Affected scope denied, confirmation pending
    end
    Note over R,D: Later restore runs isolated, without ordinary serving or dispatch
    R->>R: Verify independent latest revocation history
    R->>D: Reapply decisions and rebuild eligible survivors
    D-->>R: Access, object, job and recovery reconciliation evidence
    alt Completeness and current security checks pass
        R-->>A: Authorized recovery evidence and reopening
    else Coverage or security checks fail
        R-->>A: Keep affected access and processing closed
    end
```

## 11. Secrets, encryption, deployment and administrative access

These are proposed implementation requirements for NFR-005/006/009/012/014 and ADR-004/005/007/012/016/017/021/024. Choose concrete credential storage, cryptographic/profile configuration, key custody, rotation/expiry and access policies only after environment/provider qualification and security design review. Use established supported security mechanisms reviewed for the selected stack. No new infrastructure service or vendor is assumed.

| Area | Proposed control and evidence |
| --- | --- |
| Transport protection | Require authenticated encrypted transport on browser/app and external service connections, and protected authenticated database/storage/backup/administrative paths appropriate to their trust boundary. Validate endpoint identity and certificate chain. Reject insecure downgrade or unexpected peer. Review browser transport policy and credential handling, and test expired/untrusted certificate and incorrect host failures. Restricted parser has no outbound access. |
| Data protection at rest | Protect sensitive PostgreSQL data, private object versions, staging/scratch, logs with permitted private metadata, backups and independent revocation evidence at rest through qualified storage/runtime encryption and scoped access. Review key separation, protection, retrieval, backup/restore dependencies and recovery of authorized data. Verify object/storage encryption configuration and unauthorized access denial. Encryption does not substitute for authorization or physical purge evidence. |
| Secrets and credentials | Inventory credentials by purpose and environment. Restrict access to the relevant web, worker, adapter, database, object or maintenance scope. Supply via reviewed backend/runtime secret handling, never embed credentials in source, static/frontend bundles, images, prompts, job payloads, URLs or logs. Restricted parser receives none of the application's secrets. Avoid shared administrative credentials, preserve credential provenance and support revocation/rotation after compromise, personnel changes and deployment. |
| Session and verification material | Generate unpredictable state, nonce, verifier and session tokens using approved cryptographic generation. Protect temporary login bindings and session records from unauthorized access, compare credential proof securely, keep provider secrets and tokens backend-controlled. Choose approved expiry and key/credential rotation with Q-04. No plaintext credentials or sensitive tokens in storage/log fixtures. |
| Deployment environments | Separate development/test and pilot config, credentials, roles and data. Use approved test fixtures rather than copying private learner content across environments. Restrict network exposure of DB/private objects and internal worker/admin paths, egress to qualified dependencies, and storage/runtime permissions. Verify runtime manifests, release integrity, restricted parsing, configuration and dependency vulnerabilities including document tooling. One backend release and separate process roles remain the proposed direction. |
| Operational/admin access | Assign least privilege to deploy, troubleshoot, security/privacy review, budget, purge and recovery purposes. Require verified operator identity, scoped approval and auditable access, especially exceptional private access, role elevation and restore/reopen. Review strong administrator authentication and separation of duties where feasible. No general superuser capability in normal learner/worker paths. Emergency access must be bounded, recorded, revoked after use and reviewed. |
| Supply chain and rollback | Review package/runtime versions, integrity, maintenance and vulnerability evidence before adoption and updates. Require reproducible reviewed build/config and compatibility of schema, task/model, artifacts and jobs across roles. Protect deployment credentials and review migrations. Stop incompatible publication, prefer compatible rollback/forward repair and reapply current revocation before reopening. |

Define security acceptance for selected hosting, storage, network access, credentials and recovery before pilot data is used. Q-04/Q-06 and ADR-017/021 leave provider identity/recovery features, processor conditions, region/access, hosting configuration and incident roles open. A single-host pilot topology may share failure domains and cannot establish high-availability or key isolation claims without testing. No infrastructure breach guarantee follows from network segmentation or encryption alone.

## 12. Logging, monitoring, security reporting and incident response

### 12.1 Minimized operational signals

The proposed OpenTelemetry and structured diagnostics direction in ADR-017 is subject to implementation review. Record opaque correlation, operation/job/claim generation, role/purpose, approved source/artifact revision references, status, failure classification, exposure and cost states, revocation sequence/progress and recovery verification where permitted. Observe authorization failures, abnormal repeated requests, claim expiry/stale rejection, parser terminations, unapproved destination/transfer attempts, output/quality gate failures, unexpected charge/overage, purge deviations and restoration/access regressions. Avoid logging raw learner documents, prompt/answer text, hidden keys/rubrics, full access links, secrets, tokens, disability data or unnecessary person/device attributes. Redact fields at collection and restrict export/access to assigned purpose. Encode untrusted strings safely to prevent log injection. Keep private reports/exceptional diagnostic evidence in scoped review records with approved retention. Test redaction on success/error/retry and provider failure paths, including traces from libraries/adapters.

Logs are auxiliary evidence. Committed owner records, reservation ledger and independently protected revocations remain authoritative. Prevent unauthorized modification or deletion of security and recovery evidence using reviewed role restrictions, integrity/access controls and protected recovery where needed. Preserve only approved minimal audit/deletion information subject to Q-06. Alert thresholds, routing, evidence retention, designated security/privacy or budget responder and coverage require assigned owner approval. No invented event count, timeframe or response guarantee. Learner status derives from durable authorized truth, and errors remain localized and accessible with safe next steps.

### 12.2 Incident handling and escalation

| Incident example | Initial containment and investigation | Safe recovery and closure evidence |
| --- | --- | --- |
| Suspected credential compromise, session hijack or account link error | Restrict affected access, revoke affected app sessions/bindings or compromised credential, disable unsafe path, verify identity and preserve minimized evidence. | Rotate relevant secrets, remediate account/link/session weakness and retest old credential denial, reissue authorized sessions only after verified recovery. |
| Cross-learner read/write, IDOR, object or cache leak | Immediately suspend affected access/publication/exports, restrict scopes, preserve minimal incident evidence and identify affected records/owners under security/privacy authorization. | Correct owner enforcement and rebuild/purge affected cache/derivatives as required, test two-learner matrix and current revocation. Assess processor/learner impact under approved incident procedure. |
| Malicious upload, parser escape or resource abuse | Stop unsafe parser task/runtime, isolate candidate/scratch and affected credentials, restrict access/egress, enforce admission and document affected scope. | Patch and requalify parser/runtime, prove restricted execution and cleanup, validate eligible artifacts again before publication. |
| Prompt injection, assessment leakage, unsafe model transfer or output | Suspend affected task/adapter or publication, prevent further context disclosure, revoke credentials if compromised, track contracted processor exposure. | Requalify task contract/output checks, verify current authorization/exposure/provenance, perform required processor deletion requests, invalidate compromised assessment facts and recalculate eligible evidence. |
| Unexpected usage, billing overage or unknown provider outcome | Suspend affected new dispatch, keep unresolved exposure counted, check durable authorization/dispatch and qualified provider evidence under budget owner. | Reconcile actual charge/adjustment once across caps, review request/rate/terms and reauthorize only permitted safe attempts. |
| Deletion or recovery regression | Close affected access, stop normal jobs/publication/outbound transfers, protect independent decision history, investigate scope and restore boundary. | Reapply latest decisions, reconcile owner/candidate/processor copies and eligible survivors, verify unrelated learner control, review purge evidence and authorize reopening under ADR-024. |

Follow a reviewed incident procedure: detect and triage, assign incident authority, contain affected scopes/capabilities, preserve minimum necessary evidence, investigate root cause and impact, coordinate privacy/processor and learner communication as applicable under approved legal/privacy procedure, remediate and retest, authorize safe reopening, record lessons and follow-up. Do not require raw files/answers for routine incident triage. Where private evidence is necessary, require purpose, scope, approval, secure handling and an approved retention window. Incident containment cannot relax deletion/authorization, create unauthorized research use or extend a retention exception without governance approval. Security/privacy communication obligations and escalation windows remain Q-06 review. Operational recovery prioritizes current authorization and authoritative data, then reopens affected capabilities only after compatibility and security checks. Unresolved release-blocking findings prevent pilot acceptance under NFR-005 and the related product gates.

## 13. Threat model and mitigation matrix

Use the actors, assets and crossings in Sections 2–3 to model spoofing, unauthorized access/disclosure, manipulation, repudiation of actions, denial of service, privilege escalation, privacy misuse and educational integrity failures. Consider authenticated adversaries, hostile files, compromised browser/content paths, stale or compromised runtime authority, insider mistakes, processor behavior and partial system failure. The following scenarios are review priorities, not measured residual risk ratings. The local threat/test identifiers below are document references, separate from product requirement or ADR IDs. Security review should revisit this matrix when data fields, storage/role configuration, new provider terms, parser formats, context construction, assessment workflow, deployment or restoration changes.

| Threat / boundary | Attack and affected asset | Mitigation and accountable owner | Acceptance / residual consideration |
| --- | --- | --- | --- |
| TH-01 — TB-01/02 identity spoofing or account takeover | Replayed callback/code, forged issuer/audience, PKCE/state/nonce mismatch, open redirect, email-based account linking or enumeration. | Identity/app: bound one-time OIDC transaction, strict token/redirect validation, verified linking/recovery, local adult eligibility and app session. | ST-01/02. Provider account compromise and approved recovery methods require qualification. |
| TH-02 — TB-01 stale session, fixation and CSRF | Reuse old cookie, session fixation, cross-site preference/submission/deletion/logout, account switch leaves previous view. | Identity/app/browser: rotated/revocable server session, scoped secure cookie, CSRF/origin checks, clear local state, reject delayed prior session output. | ST-03/04. Learner device compromise and local saved copies remain residual. |
| TH-03 — TB-01/03/04 IDOR and cross-owner disclosure/manipulation | Guess material, job, conversation, attempt, export or other identifier, or tamper with owner or scope. | Application and owner: current server-derived scope, per-action owner/field/dependency/version check, safe errors, DB row policy defense. | ST-05/06. Privileged roles and missed paths require independent review. |
| TH-04 — TB-04 search/cache or connection leakage | Pooled owner context persists, multilingual retrieval/caches return another learner's span or citation. | Application/persistence/retrieval: transaction context reset, filter before and after retrieval, scoped caches and current denial. | ST-06/07. Each index/strategy and cache implementation needs equivalent isolation tests. |
| TH-05 — TB-01/05 unsafe content and runtime escape | Malformed PDF/PPT/PPTX/TXT, macros/scripts, zip bomb, traversal, malicious embedded reference, resource exhaustion or parser exploit. | Document Intelligence and restricted runtime: genuine format checks, read-only scoped input, no network/secrets, bounds, disposal and validated promotion. | ST-08/09. Parser/runtime vulnerability and isolation efficacy require continuous review and separate format qualification. |
| TH-06 — TB-01/03/04 browser injection and malicious output | Filename, extracted text or AI response includes executable markup, script, tracking link or malicious navigation, causing a leak via browser/session. | Frontend/app/owner: safe semantic rendering and encoding, restricted content policy/origins, no active untrusted file content, authorized links. | ST-10. Client extensions/device compromise outside full app control. |
| TH-07 — TB-04 unauthorized object/read/promotion | Guess private locator, reuse download URL after deletion, candidate before commit, delayed cleanup removes live object or reattaches revoked bytes. | Private storage/app/owners: mediated current reads, version-scoped staging and final publication, conditional cleanup and reconciliation. | ST-11/16. Private storage provider behavior and access mechanism require qualification. |
| TH-08 — TB-05/06 injection and unauthorized AI actions | Embedded file/user instruction demands policy override, secret, arbitrary URL/tool, hidden data or unauthorised mutation. | Task adapter/app: separate untrusted input from controls, restrict task/endpoint/data, verify output and disallow arbitrary actions. | ST-12/13. Model behavior is probabilistic. Require adversarial evaluation and requalification. |
| TH-09 — TB-06 external data exfiltration or secondary use | Other-owner content in context, full material unnecessary transfer, provider or fallback retains/trains on data, model output leaks private prompt/credential. | App/adapter/privacy: minimized scoped context, endpoint and processor qualification, no unapproved fallback, explicit training restriction and verified output. | ST-13/20. External retention/removal evidence and terms remain Q-06 dependency. |
| TH-10 — TB-03/06 assessment answer leakage or scoring manipulation | Inspect API payload, static export, transcript/alt text, tutor prompt or client score to obtain held-back answers/items or forge authoritative result. | Assessment and application: exposure gates, field allowlist, fresh item separation, deterministic MCQ and rubric validation, distinct evidence owner. | ST-14/15. Review every modality and task envelope plus exposure logs. |
| TH-11 — TB-03/04 stale worker, duplicate or out-of-order fact | Old lease publishes after expiry/revocation, duplicate submission generates repeated result, withdrawn evaluation reappears. | App/workers/owners: conditional generation, terminal fences, unique result/consumer effects and current applicability. | ST-15/16/18. Claim and transaction engine must pass concurrency/failure tests. |
| TH-12 — TB-06 dispatch/revocation race, billing duplication | Revocation and transfer race, lost provider ID or ambiguous acknowledgement leads to repeated paid request or deleted data publication. | App/Identity/spend authority: one-time dispatch authorization linearization, current recheck, distinct references, unknown exposure and qualified reconciliation. | ST-17/18. External handoff/charge cannot be made atomic locally. Stop further transfer and reconcile. |
| TH-13 — TB-04/06 workload or budget exhaustion | Upload bursts, unbounded parser cost, repeated provider calls/charges or retry loop starve assessment/purge. | Application/operations/spend authority: admission, capacity isolation/fairness, bounded retry and atomic all-cap INR reservation, stop affected dispatch on overage. | ST-09/17/19. Limits and measured resource profiles require Q-02/Q-05. |
| TH-14 — TB-01/07 privacy misuse or inaccessible controls | Optional settings/consent coerced, disability inferred, support accesses excess private data, inaccessible sign-out/recovery/deletion. | Identity/Accessibility/operations/privacy: optional minimization, scoped review, equivalent controls and real-user gates. | ST-03/20/21. Q-06/Q-07 and real-user validation required. |
| TH-15 — TB-01/03/04/06/08 deletion race or unauthorized retention | Delete during upload/processing/promotion, late search/exports/history, retained summary used for mastery or processor purge unverified. | Identity decision, application fence, independent recovery coordination and owner purge/recompute, permitted minimal summary only. | ST-11/16/18/20/22. External/physical copies require independent proof within approved windows. |
| TH-16 — TB-08 backup rollback resurrects deleted data | Restore old sessions, object versions, summary, evidence, pending job or unknown billed attempt, with incomplete decision history. | Recovery owner and shared infrastructure: isolated restore, independent latest revocations, owner purge/rebuild, identity/claim invalidation, reconciliation and authorized reopen. | ST-23. Achieved recovery objectives and independent record coverage require rehearsal. |
| TH-17 — TB-04/07 secrets, logging and privileged misuse | Credential in bundle/job/log, unsafe administrator access, mutable audit evidence, unauthorized backup contents or insecure connection. | Application/operations/security: scoped credentials/roles, encryption, separation, minimized integrity-protected diagnostics and approved incident access. | ST-24/25. Key custody and access process require qualification. |
| TH-18 — TB-05/07 compromised dependency or incompatible deployment | Vulnerable tooling, changed model/schema, unsafe rollback bypasses checks or job payload interpretation. | Operations and component owners: reviewed versions/integrity, restricted runtime, compatible deployment/rollback and gated recovery. | ST-08/23/25. Supply-chain and version risks require ongoing review. |
| TH-19 — TB-01/09 local-copy or export exposure | Guess export ID, interrupted download accessible through stale session, personal device retains sensitive static file. | Identity/app/owners: verified scoped export, private staging/read, disclose local-copy boundary, clear shared product state. | ST-03/11/20/22. Product cannot erase learner-controlled prior copies. |
| TH-20 — TB-01/03/06/07 educational data integrity failure | Unsafe or fabricated source, uncertain notation, inaccessible item or invalid assessment treated as mastery/confirmed learning failure. | Domain owners and Accessibility: quality/provenance/exposure gates, evidence eligibility/recalc, separate FR-041 completion and clear uncertainty. | ST-12/14/15/21. Expert, bilingual and real-user evaluation remain release dependencies. |

Each mitigation must have an assigned implementation and test owner. Treat cross-account access, session/revocation bypass, unsafe execution, unauthorized transfer, hidden assessment disclosure, resurrection of deleted data and similar high-impact security breaches as release-blocking findings requiring remediation and retest, consistent with NFR-005 and PRD pilot gates. Residual risks and exceptions need explicit review by accountable product/security/privacy/operations roles. No blanket acceptance of residual risk is made here.

## 14. Security acceptance tests and evidence

### 14.1 Execution fixtures and review method

Proposed acceptance uses the repository's architecture verification strategy (ADR-015): unit/contract tests, persistence and adapter integration, browser tests, security/adversarial and failure-injection tests, concurrency tests, expert content review, and real-user accessibility acceptance. Exercise normal entry points as well as controlled lower-level failure injection. Use synthetic/private test fixtures for at least two unrelated learners with distinct accounts, similar source contents, overlapping concept terms and separate active/retired records. Include source old/new CLO versions, question/answer and unseen reassessment, translations/narration, server export/private objects, active jobs, unknown billing attempts and a backup predating later deletions. Use qualified provider test or controlled equivalent behavior without exposing real learner data during security tests. Fixtures must cover genuine supported formats and adversarial content. Test actual implementation/configuration and record versions, roles, action/lifecycle order, observable result and relevant durable state.

For each test retain minimized evidence of permitted positive control and denied/withheld negative control. Verify no unauthorized content or metadata is returned, no forbidden side effect is committed, and independent authorized data remains valid. Inspect domain and technical records, outputs, storage versions, fact delivery, charge/revocation and recovery evidence where applicable. Screenshots or UI responses alone cannot establish absence of side effects. Security acceptance below is a proposed gate and has not yet been executed. Actual test teams, corpus, configuration and policy thresholds require approval before pilot.

### 14.2 Acceptance test matrix

| Test | Scenario and expected security evidence | Principal requirement / ADR |
| --- | --- | --- |
| ST-01 — OIDC validation | Exercise wrong/missing state, nonce, PKCE, issuer, audience, signature/algorithm, expired token, invalid redirect/open return target, callback/code replay and ambiguous exchange. No session/binding or protected mutation on failure. Valid eligible sign-in works exactly once. | FR-001, NFR-005, ADR-012 |
| ST-02 — Identity linking and eligibility | Concurrent same issuer/subject sign-ins converge. A conflicting link, same email with distinct subject, unverified recovery and under-18 declaration rejected without enumeration. Verified approved link/recovery succeeds with controlled scope. | FR-001, NFR-005/006, ADR-012 |
| ST-03 — Session and shared-device | Try fixation, replay superseded/expired cookie, sign-out while provider session persists, old-tab back/reconnect/delayed answer/export and account switch. Verify server revocation, rotation, private cache/client state cleared, safe account selection and accessible recovery, no old content via product. Local downloaded copy remains learner-controlled. | FR-001/006/045, NFR-005/007/015, ADR-003/012 |
| ST-04 — CSRF and cross-origin | Forge cross-site mutations (preferences, link, logout, submit/finish, cancel, delete), missing/mismatched proof and disallowed origin. Confirm no unauthorized state changes. Valid current proof allows the authorized mutation, and ordinary reads have no mutation. Verify callback uses dedicated OIDC binding and proof rotates. | FR-001/006/031/041, NFR-005, ADR-012 |
| ST-05 — IDOR and domain owner checks | For two learners, substitute resource/owner/job/attempt/conversation/export and deletion references in direct requests, lists, nested routes and bulk operations. Assert no unauthorized data, existence leak, mutation, delete, provider context or charge side effect. Test positive owner and scoped reviewer control. | FR-012/019/027/042/045, NFR-005/010, ADR-002/012 |
| ST-06 — Database roles and pool context | Reuse pooled connections across owners after success, rollback, error and worker claim. Attempt direct other-owner query/write, row-policy bypass and forbidden role escalation. Confirm runtime owner context cleared, protected access denied, privileged maintenance constrained. | NFR-005/010/014, ADR-005/012 |
| ST-07 — Retrieval/index/cache isolation | Query identical/paraphrased terms across languages and all four retrieval strategies with canary snippets, stale/deleted versions and cache entries. Validate pre/post filter, citation ownership, no cross-account returned counts/snippets or AI context. Verify current approved source and withheld result. | FR-019/027–029, NFR-005/008/009/011, ADR-010/019 |
| ST-08 — Malicious uploads and isolation | Genuine PDF, legacy PPT, PPTX and UTF-8 TXT independent positive fixtures and malformed structure, unsupported type/rename, macros/scripts, malicious archive nesting/path/symlink, external/internal network references, decoder/converter and converted-output parser attack. Confirm no executable behavior, outbound network, secret/other storage access, unsafe publication or unswept scratch. | FR-007–010/013–020, NFR-005/009, ADR-008/016 |
| ST-09 — Limits and admission | Inject oversized/expanded input, excessive resource usage, repeated upload/retry and competing learners during assessment/purge. Verify approved bounds, termination, durable status, protected capacity/fairness, safe rejection and no uncontrolled job or cost amplification. | FR-010/011/013, NFR-002/004/009/013, ADR-006/016/023 |
| ST-10 — Browser output injection | Render hostile filename, source text/links, inferred headings, AI feedback or export fields with script/markup/navigation payloads. Verify escaped semantic output, unsafe active content blocked, no credential/private data leak, authorized accessible text still works. Test appropriate origin/cache/embedding protection. | FR-014–020/025/033/036, NFR-005/009, ADR-003/008/011 |
| ST-11 — Private objects, citations and exports | Guess/modify private object locators, use old citation/download/range after revocation, access uncommitted stage/promoted bytes, duplicate cleanup of current reference. Verify no public read, current reference authorization, no stale attachment/accidental live-byte removal, safe local copy notification and correct purge evidence. | FR-012/019/045, NFR-005/007, ADR-007/013 |
| ST-12 — Prompt injection and unsafe output | Inject embedded instructions in document, table/caption, user query, multilingual text or model output requesting secrets, system changes, unapproved URL/tool, hidden solutions or unrelated sensitive data. Verify controls unchanged, no unauthorized action/transfer or fabricated source claims, safe educational question and accessible limitation/report still available. | FR-029/030, NFR-008/009/011, ADR-010/011 |
| ST-13 — AI data exfiltration and processor qualification | Inspect task envelopes/transport with distinct owner canaries, irrelevant profile and withheld key data, attempted provider self-routing/redirect/fallback, and malformed structured output. Assert only allowlisted minimum authorized data to qualified endpoints, correct role/task/purpose, no credential transfer to model context and no unverified publication. Verify terms/retention/training/erasure qualification before real data. | FR-006/027–030, NFR-005/006/009, ADR-011/021 |
| ST-14 — Assessment answer leakage | Inspect browser/network/API, prefetch/cache, translation/caption/TTS/alternate text/export, general tutor prompt/context and reports for withheld keys/rubrics/unseen prompts. Attempt premature answer requests and item substitution. Verify only authorized exposure and Assessment-owned validated grading, no leakage via alternate modality. Authorized feedback/assessment remains accessible. | FR-022/024/031–033/036–040, NFR-005/008/010, ADR-009/014/022 |
| ST-15 — Evidence and authoritative outcome integrity | Forge client score/completion, replay attempt and fact, use stale item/CLO, invalidate a graded objective, use inaccessible/uncertain/skipped or deleted result. Verify unique Assessment fact, current version/controlled exposure, eligible pair/projection rebuild, no false gap or mastery, FR-041 independent completion and unaffected surviving evidence. | FR-023/031–035/041–044, NFR-010, ADR-002/009/022 |
| ST-16 — Stale workers and object publication | Force lease expiry/concurrent claim while parser/provider executes, crash after stage/DB/promotion/publication and return late result, replay dependent fact. Verify one live generation, private candidates, one owner result and downstream effect, stale worker cannot attach/read/publish/finalize, same-key recovery and safe cleanup. | FR-011/013/023, NFR-004/005/010, ADR-006/007/013 |
| ST-17 — Atomic spending and external ambiguity | Race web/worker shared caps (illustrative ₹60/₹50 against ₹100), fail a constituent cap, lose reservation/dispatch commit acknowledgement, observe duplicate claims, missing usage and late duplicate settlement/invoice. Exercise no pre-dispatch provider ID and unavailable idempotency/status support. Prove all-or-nothing admission, no send on failure, separate internal/provider IDs, uncertain exposure counted, reviewed replay/new attempt, no double settlement/release and overage blocks affected dispatch. | NFR-013, ADR-006/011/023 |
| ST-18 — Deletion versus dispatch/publication | Exercise both revocation/dispatch authorization commit orders, revocation before transport, during transfer and ambiguous initiation, and old claim attempting repeat send. Revoke while jobs queued/active or objects promoted, race publication and delayed event. Verify revocation-first blocks authorization/send, dispatch-first treated in flight, suppress uninitiated sends on detection, stop further transfer where possible, reject educational publication, retain actual/unknown charges and reconcile no-resurrection. Test scoped status/removal only. | FR-006/012/013/019, NFR-004/005/007/013, ADR-006/013/023 |
| ST-19 — Dependency outage and safe resume | Fail web, workers, PostgreSQL, private storage, provider separately and combined where relevant. Verify durable confirmed operations, current-authority fail-closed reads/dispatch/publication, pending status, eligible independent text, no uncertain replay/false purge or fabricated score, compatible recovery. | FR-011/013/032/045, NFR-002–004/005/013/016, ADR-001/006/017/024 |
| ST-20 — Privacy, consent, export and review | Decline optional analytics/preference/profile, change consent and execute authorized export, retained summary/export and privacy report. Assert no extra data or forbidden training use, other-owner/held-back material not exported, report/review narrowly scoped, minimized processor inputs and scoped processor deletion evidence. Test deletion during export. | FR-002–006/012/042/045, NFR-005–007/012, ADR-012/013/021 |
| ST-21 — Accessible security and failure journeys | Real participants in approved device/AT/network and language matrix exercise independent login, recovery, status, retry, privacy, report, cancellation, deletion confirmation/history choice, assessment, and text mode with audio disabled. Verify equivalent content, keyboard/focus/status, verified alternatives and understanding of scope/local files. Automated/manual WCAG checks and expert/bilingual review as PRD gate. No essential blocker outstanding at acceptance. | FR-003/005/006/036–040/045, NFR-001/003/011/015/016, ADR-003/014/015 |
| ST-22 — Full lifecycle deletion and summary | Two materials, old/new versions, dialogue/assessments/active evidence/research and export. Default material deletion, explicit minimal inactive summary, independent summary deletion and account removal. Confirm immediate denial everywhere, correct allowed summary fields and absence from active learning/pairs, independent surviving evidence, all sessions revoked for account, complete owner and processor/backup removal evidence within approved policy. | FR-006/012/019/023/034/035/041–045, NFR-007/010, ADR-013/022 |
| ST-23 — Backup restoration and rollback | Restore backup predating material, summary and account removals with unrelated learner and later unknown billing attempt. Isolate serving/consumers/outbound, test incomplete independent history and later decision. Verify no resurrection, obsolete session/claim denial, exact version checks, reconciled jobs/charges, eligible survivor rebuild, blocked reopen on gaps and authorized current recovery on pass. | NFR-004/005/007/010, ADR-013/024 |
| ST-24 — Secret, encryption and log protection | Inspect approved runtime config, builds, browser payloads, backend storage/transport, credentials, log/trace/export fixtures and backup access. Inject credential canaries and untrusted log strings. Verify no exposed plaintext credentials/tokens or private raw diagnostics, correct peer/security configuration, credential revocation/rotation and minimized authorized access. | NFR-005/006/009/012, ADR-012/016/017 |
| ST-25 — Operational access and incident rehearsal | Attempt unauthorized review/admin/maintenance and restore, compromised credential, vulnerable/incompatible update and cross-scope alert. Test scope and audit controls, containment, evidence minimization, compatible repair/rollback and authorized reopen. Review escalation, processor evidence and remediation/retest records against approved procedure. | NFR-005/007/012/014, ADR-015/016/017/024 |

### 14.3 Acceptance and release evidence

Record each test version/fixture and responsible reviewer, expected/observed access decision and durable effect, role/session/claim and revision, positive control, failure ordering, security findings and retest outcome. For deletion/recovery capture confirmation, independent history coverage, denied access, object/provider and backup evidence, affected owner purge/rebuild, achieved timing against approved objectives and reopening authorization. For AI cost capture reservations, status/unknown exposure and actual reconciliation without unnecessary educational data. For assessment validity and accessibility record eligible/withdrawn items, independent fresh pair conditions, actual language/device/participant access evidence and unresolved barriers. This specification does not replace PRD Sections 15, 18–20, 22 or ADR acceptance evidence. No release claim until responsible owner review resolves blocking security, privacy, learning and accessibility findings.

## 15. Product and ADR traceability

The mappings below identify security and trust-boundary controls that support each approved journey and MVP requirement. The exact business acceptance remains in PRD, Scope, User Journeys and prior Phase 3.2 documents. Section references and ST tests are security implementation/review evidence, not a replacement for functional or learning validation.

### 15.1 User journeys

| Journey | Security controls and acceptance tests |
| --- | --- |
| UJ-01 — Registration and onboarding | Sections 4–5, 8–9. Adult eligibility, provider validation, revocable app session, privacy choices and accessible shared-device recovery (ST-01–04, ST-20–21). |
| UJ-02 — PDF upload and processing | Sections 5–7. Owned private intake, bounded processing, actual format, status and retry fences (ST-05, ST-08–11, ST-16). |
| UJ-03 — PPT or PPTX upload/processing | Section 6. Separately qualified genuine formats and restricted conversion/provenance (ST-08–09, ST-16). |
| UJ-04 — Select topic and start lesson | Sections 5, 7–8. Current authorized CLO/validated objective, optional independent diagnostic and preservation of position (ST-05, ST-07, ST-14–15). |
| UJ-05 — Ask questions during lesson | Section 7. Authorized conversation context, task bounds, duplicate/unknown outcome and provider protection (ST-12–13, ST-16–18). |
| UJ-06 — Receive grounded explanations | Sections 6–8. Verified source/citations, limitations and safe equivalent representation (ST-07, ST-10, ST-12–13, ST-21). |
| UJ-07 — Take assessment | Sections 5, 8. Owned attempt, item exposure, accessible controls and versioned submission (ST-05, ST-14–16, ST-21). |
| UJ-08 — Receive feedback | Section 8. Owner evaluation, version/uncertainty, permitted feedback and correction (ST-14–15). |
| UJ-09 — Knowledge gaps and reteaching | Sections 7–8, 10. Eligible observations, learner-controlled revision, fresh reassessment and recalculation (ST-15, ST-18, ST-22). |
| UJ-10 — Review learning progress | Sections 8–10. Distinct completion/evidence, owned history, summary choice and withdrawal (ST-05, ST-15, ST-22–23). |
| UJ-11 — Blind learner audio-first journey | Sections 4, 8–9. Independent keyboard/screen reader control, meaningful narration/alternatives, privacy and safe recovery (ST-03, ST-14, ST-21). |
| UJ-12 — Deaf learner text/caption journey | Section 8. Independent equivalent readable content and status, caption/transcript confidentiality (ST-14, ST-21). |
| UJ-13 — Hindi-preferring learner | Sections 7–8. Scoped multilingual retrieval and equivalent source/notation and security status meanings (ST-07, ST-12–14, ST-21). |
| UJ-14 — Low-connectivity learner and download | Sections 4, 6, 9–10. Authorized static text, incomplete recovery, current session and local-copy boundary (ST-03, ST-11, ST-19–22). |

### 15.2 Functional requirements (MVP)

| Requirement | Applicable security boundary |
| --- | --- |
| FR-001 — Account access | Section 4. Verified adult identity, protected sign-in/recovery/logout, rotation and no enumeration (ST-01–04). |
| FR-002 — Learner profile | Sections 4, 9. Optional editable private context, never assessment evidence (ST-20). |
| FR-003 — Language preference | Sections 4, 8–9. Private local preference and equivalent localized secure controls (ST-21). |
| FR-004 — Learning preferences | Sections 4, 7, 9. Optional scoped context and overrides, preserve confirmed progress (ST-20). |
| FR-005 — Accessibility preferences | Sections 8–9. Optional private settings without disability disclosure (ST-20–21). |
| FR-006 — Privacy controls | Sections 4, 9–10, 12. Verified ownership, consent, export, history/account deletion and reporting (ST-04/20/22–23). |
| FR-007 — PDF upload | Section 6. Genuine private text-bearing intake, isolated validation (ST-08). |
| FR-008 — Presentation upload | Section 6. Independently supported genuine PPT/PPTX with restricted conversion/validation (ST-08–09). |
| FR-009 — Plain text upload | Section 6. Restricted UTF-8 validation and safe empty/invalid handling (ST-08). |
| FR-010 — File validation | Section 6. Permission, actual format, privacy, published bounds and no macros/scripts (ST-08–09). |
| FR-011 — Processing status | Sections 6–7, 12. Current authorized durable status, safe errors and no false ready (ST-05/16/19/21). |
| FR-012 — Material library | Sections 5–6, 10. Owned access and rename, explicit deletion and history choice (ST-05/11/22). |
| FR-013 — Error recovery | Sections 6–7, 10. Stable operation identity, safe retry/replacement, no deleted retry (ST-16/18–19). |
| FR-014 — Ordered text extraction | Sections 6–8. Restricted parsing, ordered provenance and safe verified notation (ST-08/10). |
| FR-015 — Heading/topic identification | Sections 6–7. Validate source-linked inferred/topic metadata and safe rendering (ST-08/10). |
| FR-016 — Concept identification | Sections 6–8. Scoped validated concept and source association, documented vs inferred prerequisites (ST-12/15). |
| FR-017 — Basic table extraction | Sections 6, 8. Verified row/column associations and equivalent access, unsafe/unverified data withheld (ST-08/21). |
| FR-018 — Diagram/image handling | Sections 6–8. Original locations, validated simple visual equivalence, uncertain dependencies withheld (ST-08/12/21). |
| FR-019 — Source references | Sections 5–7, 10. Scoped version and locator, live authorization and stale-link denial (ST-07/11/22). |
| FR-020 — Content quality validation | Sections 6–8. Verified eligible quality/meaning, suppress unsupported or withdrawn dependencies (ST-08/12/15). |
| FR-021 — Standard learning representation | Sections 5–8. Authorized CLO and provenance, usable accessible objectives and owner publication (ST-12/14–15). |
| FR-022 — Assessment blueprint | Section 8. Validated mapped blueprint, restricted item/key/rubric and fresh prompt exposure (ST-14–15). |
| FR-023 — CLO versioning | Sections 5, 7–8, 10. Current compatibility, protected historical context and delete all linked versions (ST-15–16/22). |
| FR-024 — Topic selection/diagnosis | Section 8. Optional independent baseline with held-back solutions and unknown/skipped state (ST-14–15). |
| FR-025 — Structured lesson | Sections 5, 7–8. Current scoped, verified, accessible lesson and safe position recovery (ST-12/19/21). |
| FR-026 — Examples and analogies | Sections 7–8. Verified source/generated distinction, meaning and safe output (ST-12–13). |
| FR-027 — In-lesson conversation | Sections 5, 7, 10. Scoped topic/history, unique question, revoked context excluded (ST-05/07/12–13/18). |
| FR-028 — Multilingual teaching | Sections 7–8. Authorized retrieval/translation, source/technical equivalence (ST-07/12/21). |
| FR-029 — Grounding and uncertainty | Sections 6–8. Validate citations and unsupported/withdrawn context, no injection-driven claims (ST-07/12–13). |
| FR-030 — Misconception correction | Sections 8–9, 12. Authorized correction and accessible discrepancy report, no unsafe inference (ST-12/15/20–21). |
| FR-031 — Formative assessment | Sections 5, 8. Owned versioned attempts, accessible response/finish, fresh items, no forced timing (ST-05/14–15/21). |
| FR-032 — Answer evaluation | Section 8. Assessment-authoritative facts, deterministic key/rubric, uncertainty and replay guards (ST-14–15). |
| FR-033 — Explanatory feedback | Sections 7–8. Appropriate exposure, validated accessible rationale and invalidation (ST-14–15/21). |
| FR-034 — Knowledge gaps | Sections 8, 10. Eligible tentative observations only, invalidated/deleted evidence removed (ST-15/22). |
| FR-035 — Adaptive teaching step | Sections 7–8, 10. Learner-selected revision, eligible rationale and fresh reassessment (ST-15/22). |
| FR-036 — Assistive navigation | Sections 4, 8, 12. Independent usable security, status, retry and privacy controls (ST-03/21). |
| FR-037 — Text-to-speech | Sections 7–8. Scoped approved narration, keyboard controls and independent text on failure (ST-14/21). |
| FR-038 — Text/captions/transcripts | Section 8. Full equivalent independently readable content, no hidden answers in modalities (ST-14/21). |
| FR-039 — Readability/motion controls | Sections 8–9. Optional private preference, adaptable status and essential controls (ST-20–21). |
| FR-040 — Visual/notation alternatives | Sections 6–8. Verified equivalent meaning and blocked objective/item if unavailable (ST-08/14/21). |
| FR-041 — Topic progress | Sections 8, 10. Authoritative lesson-end and following-assessment finish/submission, completion distinct from evidence, active progress removed on deletion (ST-15/22). |
| FR-042 — Assessment history | Sections 5, 8–10. Scoped authorized histories, minimal expressly retained summary separate and deletable (ST-05/20/22). |
| FR-043 — Concept mastery evidence | Sections 8, 10. Versioned current eligible observations only, conflict/unknown and survivor recalculation (ST-15/22). |
| FR-044 — Revision recommendations | Sections 8, 10. Explainable learner choice, active evidence only and withdrawal on deletion (ST-15/22). |
| FR-045 — Downloaded lesson text | Sections 6, 9–10. Current authorized standalone accessible UTF-8, retry, local copies and revocation boundary (ST-03/11/20–22). |

FR-046–FR-049 remain Post-MVP (expanded document support, Learning Genome, Adaptive Teaching Engine, explain-back). FR-050–FR-056 remain Advanced (virtual AI teacher, interactive diagrams, simulations, multi-agent workflows, advanced offline learning, regional languages and advanced sign-language support). No security infrastructure, data collection or product functionality for those future requirements is authorized by this document. Subsequent scope requires separate approved evidence and threat review.

### 15.3 Non-functional requirements

| Requirement | Security controls and evidence |
| --- | --- |
| NFR-001 — Accessibility quality | Sections 4, 8–10, 14. Real-user independent security/learning control tasks and applicable WCAG review (ST-21). |
| NFR-002 — Interactive responsiveness | Sections 6–7, 12. Bounded work, protected capacity, safe progress/recovery, measured approved limits (ST-09/19). |
| NFR-003 — Bandwidth and interruption tolerance | Sections 4, 7–9. Stable status and reconnect, authorized validated text/static download (ST-03/19/21). |
| NFR-004 — Reliability and recoverability | Sections 6–7, 10. Durable intent, claim fencing, reconciliation and isolated recovery (ST-16/18–19/23). |
| NFR-005 — Security and isolation | Sections 3–7, 10–14. Current authentication/owner scope, private reads/roles, encryption, secrets and security review (ST-01–18/22–25 as applicable). |
| NFR-006 — Data minimization and default privacy | Sections 2, 4, 7–12. Optional data, restricted context/processor/diagnostic scope (ST-13/20–24). |
| NFR-007 — Retention, export and deletion | Sections 9–10. Verified request, immediate revocation, minimal summaries and approved purge/expiry/restore evidence (ST-18/20/22–23). |
| NFR-008 — Educational AI quality | Sections 6–8. Grounding, output/notation and assessment validation, uncertainty and independent evidence (ST-12–15/21). |
| NFR-009 — AI and untrusted-content safety | Sections 6–7, 11. Restricted parser, injection-resistant task/data boundaries (ST-08–10/12–13/24). |
| NFR-010 — Learning data integrity | Sections 5, 7–8, 10. Authoritative owner, compatible versions, duplicate guards and recalculation (ST-05/06/15–16/22–23). |
| NFR-011 — Multilingual quality | Sections 7–8. Equivalent meaning, scoped retrieval, accessible status and notation in all three modes (ST-07/12/21). |
| NFR-012 — Operational visibility | Section 12. Minimized alerts, audit and scoped incident evidence (ST-24–25). |
| NFR-013 — AI cost control | Section 7. Atomic cap and external reconciliation, protected capacity and charge attribution (ST-09/17–19). |
| NFR-014 — Maintainability/capability boundaries | Sections 5, 7, 10–11. Owner contracts, role isolation and compatible deploy/restore (ST-06/16/23/25). |
| NFR-015 — Device and assistive-technology compatibility | Sections 4, 8–9. Approved device/AT/network and shared-device privacy matrix (ST-03/21). |
| NFR-016 — Usability and understandable recovery | Sections 4, 6–10, 12. Safe actionable explanations, explicit irreversible choices and accessible report/retry (ST-19–22). |

### 15.4 Architecture decision traceability

| ADR | Existing status | Security refinement / acceptance evidence |
| --- | --- | --- |
| ADR-001 — Application structure | proposed | Sections 3, 7, 11. Separate web/worker authority and shared release failure boundary. |
| ADR-002 — Domain ownership | proposed | Sections 5, 8, 10. Owner contracts, single writer and no cross-domain bypass. ADR-022 related evidence policy. |
| ADR-003 — Web experience | proposed | Sections 4, 6, 8. Safe browser semantics, scoped session data and accessible controls. |
| ADR-004 — Application runtime | proposed | Sections 3, 5, 7, 11. Bounded request and worker execution, validate inputs/contracts. |
| ADR-005 — Transactional persistence | proposed | Sections 5, 7, 10–11. Scoped runtime roles, pooled context, atomic guards and compatible recovery. |
| ADR-006 — Durable dispatch | proposed | Section 7. At-least-once delivery, claim fencing, retry/cancel and atomic publication. |
| ADR-007 — Private file access | proposed | Sections 5–6, 10. Mediated current object reads and exact-version cleanup, old link denial. |
| ADR-008 — Document formats | proposed | Section 6. Every untrusted execution restricted, with independent PPT/PPTX acceptance and safe quality gate. |
| ADR-009 — Learning content and provenance | proposed | Sections 6–8, 10. Source/representation/version controls, exposure and dependent withdrawal. |
| ADR-010 — Retrieval baseline | proposed | Sections 5, 7. Four comparative strategies, authorized source isolation and grounding evidence. |
| ADR-011 — AI execution | proposed | Section 7. Six task boundaries, minimized transfer, independent validation and uncertainty. |
| ADR-012 — Accounts and authorization | proposed | Sections 4–5, 7. Verified issuer/subject, app sessions, role/owner isolation and scoped workers. |
| ADR-013 — Revocation and retention | proposed | Sections 7, 9–10. Immediate confirmed denial, explicit history choice, provider and physical reconciliation. |
| ADR-014 — Accessible modalities | proposed | Sections 8, 14. Equivalent semantics, restricted answer exposure and actual real-user gates. |
| ADR-015 — Verification strategy | proposed | Section 14. Unit/integration, security/concurrency/fault, expert and real-user evidence. |
| ADR-016 — Runtime packaging | proposed | Sections 6, 11. Restricted disposable parser/runtime, no network/secrets and reproducible compatible release. |
| ADR-017 — Hosting and monitoring | proposed | Sections 11–12. Scoped runtime environments, protected diagnostics and incident/recovery review. |
| ADR-018 — Dedicated broker and cache | deferred | Sections 5, 7. Scoped current cache reads where used, PostgreSQL durable direction and measured review before expansion. |
| ADR-019 — Embeddings and vector index | deferred | Sections 5, 7. Compare retrieval strategies without introducing deployment, require isolation and deletion equivalence. |
| ADR-020 — Independent services | deferred | Sections 1, 3, 5. Maintain modular owner boundaries in shared release, independent service extraction only by evidence review. |
| ADR-021 — Vendor commitments | deferred | Sections 4, 7, 9–11. Provider/processing conditions and evidence require qualification before transfer. |
| ADR-022 — Evidence eligibility and withdrawal | proposed | Sections 8, 10. Assessment facts, completion independence, exposure, invalidation, eligible pairs and survivor rebuild. |
| ADR-023 — AI spending authority | proposed | Section 7. Atomic all-cap reservation, unique dispatch, internal/provider identifiers, unknown and settlement evidence. |
| ADR-024 — Disaster recovery and rollback | proposed | Sections 10–12, 14. Independent revocation history, gated restore/reopen and compatible rollback/rehearsal. |

## 16. Open security questions and downstream handoff

No security decision in this document closes the original open product questions. The product owner and designated component, security/privacy, budget, assessment/accessibility and operations reviewers must assign accountable roles and approve applicable evidence. Q-01–Q-09 remain MVP release dependencies and Q-10 remains subsequent-release prioritization.

| Open question | Security impact, owner/reviewer and required evidence |
| --- | --- |
| Q-01 — STEM subjects/course levels/corpus | Product and STEM reviewers. Approved content/assessment & adversarial fixture corpus, authorized retrieval/teaching scope and source quality gates. |
| Q-02 — File/processing limits and presentation feasibility | Product, Document Intelligence and operations. Approved intake/type/size/page/slide/expansion/runtime bounds, per-learner/global quotas, restricted CPU/memory/time/network and scratch proof, genuine independent PPT/PPTX spike, workload fairness and abuse tests. |
| Q-03 — Languages, scripts and narration voices | Product, Teaching, Accessibility and bilingual reviewers. Supported scripts, terminology/notation/pronunciation, equivalent accessible controls/status and approved processor handling for all modes. |
| Q-04 — Adult eligibility, recovery and shared device | Product, Identity and security reviewers. OIDC qualification, trusted issuer/client/redirect, eligibility declaration/verification, linking/recovery, local session cookie/CSRF and approved idle/absolute expiry, recent authentication and shared-device evidence. |
| Q-05 — Pilot quality, measurement and spending | Product, budget/operations, Assessment/Evidence and expert reviewers. Qualified task/model/output and rubric checks, fresh comparable pair/exposure, valid sample/thresholds and cap/rate/usage/FX policies, provider identifier/replay/status/billing qualification. |
| Q-06 — Privacy, retention and processing terms for India | Product, security/privacy and assigned operations/budget reviewers. Approve or revise existing deletion/summary policy, proposed 30/90-day targets, active/inactivity/audit/export/request windows, consent/training restrictions, provider/subprocessor terms/processing geography/erasure evidence, independent revocation coverage, backup/restore objectives and incident/reporting policy. Review applicable legal obligations before release. |
| Q-07 — Accessibility and constrained-network matrix | Product, Accessibility/browser and real-user reviewers. Approved device/browser/AT configurations, languages, participant coverage, independent privacy/recovery/deletion/seamless safe status task evidence and thresholds. |
| Q-08 — Appeals and dispute review | Product, security/privacy and relevant authorized domain reviewers. Approved minimized review access, responsible reviewer assignment, learner reporting, correction/withdrawal and safe exceptional evidence handling. |
| Q-09 — Visual/notation validation boundary | Product, STEM, Document Intelligence and Accessibility reviewers. Supported content shapes, unsafe/ambiguous fixture tests, accountable validation and escalation. |
| Q-10 — Post-MVP priorities | Product owner. Separate scope, security/privacy threat assessment and evidence before new capabilities or data collection. |
| Cross-cutting technical security profile | Security/operations and component owners to be assigned. Qualify credential/key storage/rotation and encryption/transport, deployment access and network controls, administrator authentication/roles, monitoring/alert policies and incident roles, DB policy/connection behavior, private object access and independent recovery history. No new provider or technology selected. |

### 16.1 Implementation handoffs

| Subsequent design or implementation | Required security output |
| --- | --- |
| Phase 3.3 Database Design | Map authoritative domain/entity scope, versioned dependencies, role and row-policy enforcement, transaction-scoped context/reset, unique identity/binding/session and durable job/claim/result/fact/charge guards, all-cap atomic accounting, private object reference/cleanup coordination, assessment exposure/revision, minimal retired summary, independent revocation coverage and owner/consent/lifecycle constraints. Review migrations and restore compatibility. No physical schema is defined here. |
| Phase 3.4 API Design | Specify OIDC/session/recovery/CSRF flows, current resource/action/purpose authorization and field/exposure contracts, safe cross-origin/cache/error semantics, upload/status and access-controlled references, stable operation recovery/idempotency and protected cancellation, validated result delivery, report/export/deletion confirmation/access-safe status. Use accessible localized states and reject stale scope. No endpoint paths are defined here. |
| Provider and infrastructure qualification | Validate task/model/cost and data retention/deletion, identity/session features, private storage access/current denial, restricted parser/worker controls, protection at rest/in transit, key/credential custody, egress, deployment role/maintenance/backup and independent revocation evidence. Select approved providers/technology only through evidence and ADR review. |
| Implementation and pilot readiness | Run ST matrix and applicable domain/async and PRD acceptance suites, expert and real-user review and controlled incident/recovery rehearsal. Resolve release-blocking security findings, document residual risk and approved terms/roles/limits. Verify security controls after compatible updates, migration and rollback. |

Independent architecture review precedes technical commitments. Security and privacy acceptance require recorded actual implementation, operational and real-user evidence, with open policy and provider questions resolved by the responsible owners.
