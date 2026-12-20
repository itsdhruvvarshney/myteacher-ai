# MyTeacher AI — Data Flow Specification

Phase 3.2 · Deliverable 3 · Proposed for review

## 1. Purpose and scope

This specification follows information from learner actions through authorized application operations, durable background work, validated publication, assessment and evidence derivation, and eventual deletion or restoration. It defines the origin, receiving boundary, authoritative record, transformation, storage, authorization, transactional handoff, learner-visible outcome and recovery behavior for the MVP flows. The sequences describe logical interactions among components within the existing modular-monolith design, with separate web and worker execution. They do not prescribe HTTP endpoints, physical database schemas, queue implementations, exact wire formats or final retry and timeout values. Detailed asynchronous state machines and operating policies belong in `ASYNC_PROCESSING.md`.

The authoritative inputs are the product [PRD](../product/PRD.md), [Scope](../product/SCOPE.md), [Personas](../product/PERSONAS.md) and [User Journeys](../product/USER_JOURNEYS.md), the Phase 3.1 [Architecture Principles](ARCHITECTURE_PRINCIPLES.md), [Technology Stack Evaluation](TECH_STACK_EVALUATION.md) and [Architecture Decisions](ARCHITECTURE_DECISIONS.md), and the preceding detailed [System Architecture](SYSTEM_ARCHITECTURE.md) and [Component Design](COMPONENT_DESIGN.md). This document extends those definitions with data-flow handoffs and preserves the existing ownership and scope boundaries. The implementation baseline is branch `docs/detailed-system-architecture` at merge commit `8b1b939aa36f9a57cf2e8cb67f429a4f47662250`, with the two earlier Phase 3.2 deliverables present in the working tree.

The design covers the adult India-based STEM pilot with private individual accounts, supported text-bearing PDF, genuine legacy PPT, PPTX and UTF-8 TXT materials, and English, Hindi and Hinglish learning. FR-001–FR-045 and NFR-001–NFR-016 remain required MVP acceptance targets. FR-046–FR-049 remain Post-MVP and FR-050–FR-056 remain Advanced. All 24 technical ADRs retain their original status (20 proposed, four deferred, zero accepted). The selected architecture direction is used for design elaboration, subject to the existing feasibility and acceptance process. No provider, model, identity service, cloud, rate, token maximum or measured guarantee is established by the flows here. No new distributed services or event bus are implied.

## 2. End-to-end overview and shared flow conventions

### 2.1 Overview

The browser and worker entry points invoke the same application use cases. The application supplies current authorization, resolves owner contracts, coordinates transactions and hands committed versioned facts or work intents to the next operation. An arrow in a diagram represents a logical data handoff, authorized command or result, including asynchronous delivery via the proposed PostgreSQL-backed durable jobs/outbox where needed. It does not imply a direct code import, separate service or access to another domain's persistence. Shared accessibility validation operates at every content and learner-facing boundary. The independent revocation record is a recovery boundary, not a general pedagogical data store.

```mermaid
flowchart LR
    L["Learner and browser"] --> A["Application orchestration"]
    A --> I["Identity and Learner Management"]
    I -->|Verified learner and scope| A
    A --> D["Document Intelligence"]
    D -->|Private source and accepted work| B["Private object storage and PostgreSQL durable intent"]
    B -->|Scoped job claim| W["Worker entry point"]
    W -->|Same application use cases| A
    W -->|Bounded untrusted input| P["Restricted document-processing runtime"]
    P -->|Candidate extraction| D
    D -->|Validated source evidence| C["Canonical Learning Object Engine"]
    C -->|Compatible objective and blueprint| T["AI Teaching Engine"]
    C -->|Blueprint| S["Assessment Engine"]
    T -->|Authorized task| G["AI task adapters and INR spending authority"]
    G -->|Candidate output and charge facts| T
    T -->|Lesson facts| E["Learning Evidence Engine"]
    S -->|Finish and evaluation facts| E
    E -->|Learner-selected revision context| T
    T --> X["Accessibility Layer"]
    S --> X
    X -->|Authorized presentation and export| L
    E -->|Authorized progress and rationale| A
    A -->|Privacy coordination| R["Protected revocation and recovery coordination"]
    R -->|Scoped retirement and purge intents| A
```

### 2.2 Flow notation and shared guarantees

| Concept | Meaning in the workflows |
| --- | --- |
| Authoritative write | A command accepted and committed by the owning domain, using the proposed PostgreSQL persistence. A response, URL, provider completion or queue acknowledgement is insufficient proof of this write. Private object contents are usable only via committed, currently authorized references. |
| Candidate versus published result | Extracted content, generated text, media and evaluation outputs remain private candidates until owner validation and an authorized publication transaction commit. The learner only obtains eligible published results or explicit pending/limitation status. |
| Durable acceptance versus completion | For accepted slow work, the required inputs and operation/job intent are durably committed, with the upload bytes durable where applicable. The learner can recover the same operation after losing the acknowledgement. A later domain publication or evaluation confirms the result. |
| Logical operation identity | Stable for retry of the same action and semantic input. Distinct uploads, independent questions, independent assessment attempts and changed requests retain distinct identities. Resolve an ambiguous commit by looking up the same operation. |
| Worker claim and provider attempt identity | A current lease generation fences stale workers. A billing attempt has its own reservation and dispatch claim. These identities do not replace the originating operation or domain result identity. A provider execution can occur more than once externally despite one logical publication. |
| Fact or durable handoff | Committed owner outcome with logical identity, scope, relevant revision, time and purpose-limited data or references. A consumer handles it idempotently through application coordination and writes only its own projection/records. Durable intent is committed with the originating outcome when needed. Delivery is at least once. |
| Authorization | Resolve current local actor and resource scope at every protected read or write. Workers receive scoped operation references without learner tokens and reauthorize at claim, before external transfer and at publication. Check revoked scope, current compatible revisions and cancellation, and deny access when the authorization decision is unavailable. |
| Revision | Independent source, extraction, CLO schema/content, blueprint, item/rubric, lesson, evaluation and representation versions are retained as authorized. Never silently reinterpret historical outcomes against new content. A change affecting educational meaning or access equivalence requires revalidation. |
| Learner-visible outcome | Presentation uses accessible status and explicit next action. A confirmed result survives request loss subject to current authorization. Pending, unknown, unavailable, needs attention and failure states do not masquerade as confirmed results or scores. |

### 2.3 Transaction and execution boundaries

The following milestones apply wherever cited below. They are logical transaction boundaries aligned with [Component Design Section 6](COMPONENT_DESIGN.md#6-application-orchestration-layer) and [System Architecture Section 8](SYSTEM_ARCHITECTURE.md#8-reliability-and-scalability-architecture), not a proposed physical schema or a promise of a distributed transaction across providers.

1. **Acceptance.** The application validates input, resolves authority, validates expected owner revision and admission limits, and invokes the owning command. Commit the accepted intent and required downstream job/outbox together. Acknowledge acceptance only after commit and, for upload, the required private bytes are durable. Short ordinary reads or preference changes can complete synchronously if bounded.
2. **Claim and preparation.** A worker claims durable work in a short transaction, receives a lease generation and reauthorizes the current scope. Bounded interactive AI can also use the same durable operation contract. Neither parser I/O, object I/O nor long provider calls hold database locks.
3. **External dispatch.** Recheck scope and use the shared atomic spending reservation and single dispatch claim (Workflow 4). Record the external operation reference before sending. No external call can follow an unconfirmed or insufficient reservation.
4. **Publication.** Stage bytes privately and validate the candidate. In the owner's transaction verify current authorization, revision/compatibility, source and quality dependencies, accessibility, cancellation/revocation fence, current lease where applicable and logical-result uniqueness. Commit the result/reference and necessary downstream intent together. Readers verify current authority against published state. The transaction cannot atomically control remote provider execution or physical object writes.
5. **Handoff and reconciliation.** The application invokes the consumer's owning contract using committed facts. Repeated delivery is deduplicated and a superseded revision or withdrawal cannot be undone by stale arrival. Incomplete derived views are withheld until current. Reconciliation obtains the latest authoritative owner/operation state before retry, promotion cleanup, purge, settlement or recovery.

## 3. Workflow 1 — Authentication and learner onboarding

**Entry and outcome.** A learner initiates sign-in or account recovery from the browser. Identity & Learner Management owns internal identity, eligibility, app sessions and optional learner preferences. Managed OIDC and the browser authorization code flow with S256 PKCE are proposed under ADR-012 and the reviewed [SA-01 profile](SYSTEM_ARCHITECTURE.md#54-authentication-ai-and-infrastructure-integration). Provider selection and session implementation remain pending. The provider establishes verified identity; product authorization stays local.

| Step | Information flow, validation and authoritative state | Learner-visible result |
| --- | --- | --- |
| 1. Initiate sign-in | Browser requests sign-in or approved recovery using an allowed local destination. Application invokes Identity and authentication integration to create an expiring, single-use login transaction bound to the initiating browser and chosen trusted issuer. Generate unpredictable state, nonce and PKCE verifier. Keep them and the binding under backend control, send state/nonce and S256 challenge over the OIDC authorization request and use the exact configured/registered redirect URI. Validate return route against allowed local destinations. No credentials or codes appear in diagnostic logs. | Accessible sign-in or recovery entry, understandable eligibility/privacy context and a redirect through the approved provider. No app session is yet established from this transaction. |
| 2. Callback | Provider returns the authorization response through the browser to the configured callback. Application matches state to the active browser-bound transaction, intended issuer and redirect, rejects mismatched/expired/reused responses and atomically claims the login transaction once. Authentication integration exchanges the code using the recorded redirect, verifier and applicable client auth at the trusted token endpoint over protected transport. | Waiting state or safe sign-in failure with actionable restart/recovery. No partial response authorizes learning. |
| 3. Verify identity | Verify signature using trusted issuer keys and permitted algorithms, exact issuer, configured client audience and authorized party where applicable, valid subject, expiry, issued/authentication-time checks as required and matching nonce. Reject untrusted additional audiences. Invalidate the login transaction on completion/failure and start a fresh sign-in after unresolved code exchange. Provider tokens remain controlled by the backend and cannot authorize product resource access. | Verified identity leads to local eligibility/account handling. Failure returns a safe explanation without disclosing another account or protected data. |
| 4. Resolve internal account and session | Identity resolves or creates the unique opaque learner identity for the verified issuer/subject, enforces adult 18+ eligibility declaration and requires approved verified ownership/linking evidence if linking or recovering. Concurrent creation converges on one binding. Email equality cannot establish linking. Create an unpredictable revocable app session in authoritative persistence after identity and eligibility checks. Replace any prior pre-authentication ID. Apply idle/absolute expiry and rotation at authentication/recovery/account switch or relevant privilege change. Revoke superseded identifiers across instances. The proposed secure HTTP-only cookie profile with scoped domain/path and suitable SameSite is subject to security review. | Declared minors are blocked with an accessible explanation. An eligible learner enters their private account only after confirmed session establishment. |
| 5. Initialize settings and privacy choices | Learner may set or skip optional education/profile, language (English, Hindi or Hinglish), learning pace/depth/examples and access preferences such as narration, text size and reduced motion. Provide privacy notice and optional analytics/research choice. Identity commits each confirmed preference/consent revision under the current owner and expected version. No disability declaration or optional research participation is required. Use default permitted presentation when skipped. | Private library and accessible controls. Preference changes apply without resetting confirmed progress. |
| 6. Subsequent requests and sign-out | Every protected request validates the current local session and resource scope/purpose separately. Mutating browser requests use session-bound CSRF proof, origin checks where applicable and SameSite defense in depth. Rotate CSRF proof with the session. Sign-out invalidates the server-side session before acknowledgement and clears browser private state, credential and late-response scope. Coordinate provider logout/revocation if supported, explain any provider session still active and require explicit account selection or appropriate fresh authentication on shared-device return. Existing downloaded files remain local. Account removal revokes all affected sessions/bindings (Workflow 9). | Unauthorized or expired session shows safe sign-in/recovery guidance. Reconnection loads confirmed data for the currently authorized learner only. No silent return to a prior learner from provider session state. |

```mermaid
sequenceDiagram
    actor L as Learner browser
    participant A as Application orchestration
    participant I as Identity & Learner Management
    participant P as OIDC provider (unselected)
    participant D as PostgreSQL (scoped persistence)
    L->>A: Initiate sign-in and permitted return route
    A->>I: Create browser-bound single-use login transaction
    I->>D: Persist state, nonce and PKCE binding
    A-->>L: Redirect with state, nonce and S256 challenge
    L->>P: Authenticate and consent if required
    P-->>L: Authorization response
    L->>A: Configured callback with code and state
    A->>I: Check callback binding and claim transaction
    alt Invalid or reused callback
        I-->>A: Reject without session
        A-->>L: Safe failure and fresh sign-in
    else Valid callback binding
        I->>P: Code exchange with verifier and registered redirect
        P-->>I: Token response
        I->>I: Verify signature, issuer, audience, nonce and time
        alt Invalid token or ineligible learner
            I-->>A: Deny or recovery limitation
            A-->>L: Accessible rejection
        else Verified eligible account
            I->>D: Bind internal learner and commit rotated app session
            D-->>I: Durable confirmation
            A-->>L: Authorized session and onboarding
            L->>A: Optional settings or skip with CSRF proof
            A->>I: Verify session and persist permitted choices
            I-->>A: Committed preferences and consent
            A-->>L: Private material library
        end
    end
    opt Sign-out or account switch
        L->>A: Authorized sign-out with CSRF proof
        A->>I: Revoke applicable app session
        I->>D: Commit revocation
        A-->>L: Clear private state and explain provider session
    end
```

The Identity participant represents its application-owned lifecycle using the authentication adapter for external calls and its own persistence for authoritative writes. The diagram does not mandate a provider endpoint. A failed/unbound callback, code replay, bad redirect, PKCE mismatch or issuer/audience/nonce failure returns no session. If the token exchange is uncertain, consume the one-time login transaction and require fresh sign-in. A failed preference commit or lost acknowledgement is resolved against the confirmed owner revision before retry. Session expiry and revocation deny further protected reads, writes, export and provider context retrieval. Previously confirmed learning records remain durable while authorized, even on disconnect. Workers do not inherit browser session tokens or the learner's stale client authority.

**Facts and tests.** Identity emits committed binding and session status/revocation, preference/consent facts and privacy request status through authorized contracts. Verify duplicate registration, verified linking, wrong state/nonce/issuer/audience/redirect, replay, PKCE failure, session fixation and old-cookie rejection, CSRF, interrupted preference writes, account switching and two-owner isolation, including account deletion while another session/job is active. UJ-01 and FR-001–FR-006 supply the product acceptance; accessibility, privacy and security remain cross-cutting release gates.

## 4. Workflow 2 — Learning material upload and processing

The Document Intelligence owner accepts permitted text-bearing PDF, genuine binary legacy PPT, PPTX and UTF-8 TXT. The baseline rejects scanned-only, unreadable, protected or unsupported sources as usable inputs and requires file type, applicable quotas, content/safety and configured limits. Exact limits and format support complexity remain subject to Q-02 and Q-09. Independent PPT and PPTX spikes are mandatory under FR-008 and [PRD Section 22](../product/PRD.md#legacy-ppt-and-pptx-feasibility-spike). Processing uses the proposed PostgreSQL-backed transactional durable-job approach with a shared web/worker release. Library/queue integration remains to be qualified under ADR-006. No Redis, Celery or separate broker is introduced.

### 4.1 Upload, claim, extraction and publication flow

| Step | Data, receiver and validation | Storage/owner, fact and visible outcome |
| --- | --- | --- |
| 1. Authorize and initiate | Learner submits file and permitted metadata (name, declared type, byte size and permission confirmation) with a stable upload operation identity. Application verifies session, CSRF, owner, lifecycle, configured upload/admission limits and permission. Client declarations do not prove format or safe content. | A new logical intake candidate is private. Explain unsupported limit/type or permission refusal without ready entry. Upload interruption remains unconfirmed until durable acceptance. |
| 2. Store candidate bytes | Document Intelligence via private object adapter writes bounded bytes in quarantine and records candidate identity, owner, operation and integrity evidence needed to verify the exact uploaded bytes. No parser, AI provider or viewer receives unvalidated bytes directly from browser access. | Private object store holds bytes; staging is not publication. Learner sees uploading, waiting or failure, not an accepted material solely due to object success. |
| 3. Commit accepted material and work | Verify private bytes and matching logical identity; within the owner transaction commit private material metadata (opaque owner, source revision, name/type/date and processing status), current authorization and durable extraction intent together in PostgreSQL. Use transactional job or compatible outbox and return status after commit. | Document Intelligence owns accepted material and source revision. Job infrastructure owns queue/lease. Committed accepted status maps to queued, with retry/recovery of the existing entry. |
| 4. Claim durable job | Supervised worker receives scoped operation, learner, material/source revision and permitted purpose. Atomic short claim advances lease generation. Application resolves current scope and verifies no revocation, stale revision or cancellation. | Durable job is processing. Worker has no user token. Wait/retry states remain accessible. No locks held while opening files or running parser. |
| 5. Restrict and inspect | Authorized coordinator supplies only bounded per-job candidate input to restricted runtime. All untrusted format probes, decoders, archive inspectors, PDF parsing, legacy PPT conversion, PPTX parsing, TXT decoding and converted output checks run without ambient secrets, object/DB credentials, network, macros, scripts or external references. Enforce qualified CPU, memory, wall-time, file count, expansion ratio/bytes, nesting and output limits. Actual format and usable content are validated rather than trusting extension. | Scratch private and disposable. Terminate unsafe jobs, do not publish untrusted bytes. Honest reason for corrupt, protected, scanned-only, malicious, empty, over-limit or unsupported file. |
| 6. Extract candidate source evidence | Restricted runtime returns ordered text/structural candidate, original PDF page/PPT or PPTX slide/TXT paragraph or section locator and relationship metadata. Preserve original location through legacy conversion. Document Intelligence identifies headings, topics, concepts/prerequisite candidates, simple tables with headers/units, corroborated visuals and readable notation; source mapping and quality classification are validated. If approved external extraction assistance is needed, trusted coordinator makes a separate authorized budgeted task outside the sandbox (Workflow 4 rules). | Document Intelligence owns extraction revision, validated spans, locators, quality and candidate topic/concept structure. Original source bytes stay independent. Candidate outputs and temporary files remain private. |
| 7. Validate and publish extraction | Verify format, extraction integrity, correct locators and order, source fidelity, quality flags (supported/validated, uncertain, unsupported) and accessible alternatives. Flag uncertain essential details with reason and locator, no invented expressions or visual meaning. At current lease/scope/cancellation fence, publish one authorized extraction outcome and next CLO-generation intent in the same transaction. | Document Intelligence publishes extraction-revision and quality facts. A material with no usable objective cannot appear ready. CLO workflow determines independently usable topics; partial material uses needs attention and clear limitations. |
| 8. Serve current status or recover | Browser queries only currently authorized material and operation records. Confirmed statuses follow FR-011 queued, processing, ready, needs attention and failed. Ready follows validated downstream CLO publication, not mere extraction. Unavailable objectives show explicit reason and safe retry/replacement when appropriate. | Existing authorized result recovered after reconnect; no duplicate material on request retry. Active content, source access and status remain subject to deletion and revision checks. |

```mermaid
sequenceDiagram
    actor L as Learner browser
    participant A as Application orchestration
    participant D as Document Intelligence
    participant O as Private object storage
    participant Q as PostgreSQL persistence and durable jobs
    participant W as Worker entry point
    participant P as Restricted document runtime
    L->>A: Upload candidate and permission with operation identity
    A->>D: Check owner, admission and scope
    D->>O: Write private quarantine candidate
    O-->>D: Exact object identity and integrity evidence
    D->>Q: Commit material revision and extraction intent
    alt Acceptance transaction fails or outcome uncertain
        A-->>L: Unconfirmed upload or recoverable status
        D->>Q: Resolve operation identity before reusing or cleaning bytes
    else Accepted bytes and intent durable
        A-->>L: Queued and durable operation status
        W->>Q: Claim and advance lease generation
        W->>A: Invoke scoped processing use case
        A->>D: Reauthorize current material revision
        D->>P: Bounded private job input
        P-->>D: Untrusted extraction candidate or failure
        alt Unsafe or permanently unsupported input
            D->>Q: Record failed or needs attention outcome
            D->>O: Reconcile temporary candidates
        else Candidate usable in whole or part
            D->>D: Validate original locators, meaning and access
            D->>O: Stage verified private artifact
            D->>Q: Fenced publication with downstream CLO intent
        end
        L->>A: Query authorized material and operation status
        A-->>L: Current status and allowed next actions
    end
```

The worker entry point invokes application/domain use cases using its scoped claim, rather than invoking the restricted runtime or writing a domain record directly. The diagram assumes the coordinator can reach the required stores. An extraction result is not a final CLO readiness claim. Under ADR-008, genuine PPT and PPTX each require independent reference-corpus review (at least three positive and two adverse files per format), original slide fidelity, verified essential content and safe resource limits. Failing either format blocks FR-008 release acceptance pending remediation or formal scope review. Source and accessibility quality limits in [PRD Section 18](../product/PRD.md#visual-and-notation-quality-boundary) remain in force.

### 4.2 Object/database reconciliation (SA-03)

Physical object promotion or existence never grants read authority. PostgreSQL owns accepted intent, claim, logical publication and current revocation state in coordination with the independent deletion history. Object storage holds private bytes. Stable operation/owner/revision and exact object identity prevent an obsolete cleanup or retry from crossing into a live revision. The current owner and coordinated application operation determine cleanup and publication. Resolve ambiguous persistence outcomes before acting. The following cases refine the [System Architecture object/database rules](SYSTEM_ARCHITECTURE.md#53-transactional-persistence-and-object-storage) for both uploads and derived artifacts in later workflows.

| Case | Reconciliation and publication boundary | Learner state |
| --- | --- | --- |
| Upload succeeds, database persistence fails | Verify logical operation against committed intent. If accepted, return it. Otherwise after reauthorization reuse verified matching candidate bytes or repeat same logical upload safely, then commit once. If abandoned, claim cleanup for unreferenced exact candidate version before deleting, serialized with acceptance. | No accepted upload until bytes and intent are durable. Recover status before offering duplicate creation. |
| Durable intent exists, worker crashes | Preserve accepted material/operation. Reclaim after lease expiry with new generation and current scope. Reuse compatible verified private candidate when safe. Resolve possible external bill before another billable dispatch. If publication committed, return it and deliver outstanding effects idempotently. | Accepted work remains queued/processing or recoverable; confirmed data not lost on process restart. |
| Object promotion succeeds, publication transaction fails | Candidate remains private. Look up authoritative result. If no committed publication, validate exact bytes and versions, acquire current claim and retry with fresh authorization, cancellation/revocation and uniqueness checks. Withdraw obsolete or abandoned candidate into tracked cleanup. | No ready state or accessible derived link until owner publication. |
| Deletion begins during object promotion | Serialize publication with current scope revocation in transactional persistence. If revocation wins, fence publication. If a publication won first, confirmed deletion immediately denies its access. A late physical copy remains private and is tracked by exact identity for purge. | Upon accepted deletion show revoked access and pending purge. No late result recreates material or derived content. |
| Duplicate/delayed cleanup or reconciliation | Inspect current owner intent, reference, claim generation, cleanup authority and revocation record. Make a conditional durable cleanup claim (including minimal never-accepted orphan record if needed) that fences concurrent future acceptance/publication and excludes still-authorized referenced bytes. Remove exact unreferenced/revoked version, reconcile ambiguous delete and confirm idempotently. | No incorrect deletion of unrelated/authorized material and no stale state replacing a newer result. Pending cleanup is not represented as complete. |

Confirmed transient failures use the existing capped exponential backoff, jitter, attempt/time and spend bounds. Exact limits remain Q-02/Q-05 and `ASYNC_PROCESSING.md` decisions. Permanent parser or validation failures produce actionable reasons and permitted replacement/export advice, not automatic indefinite retries. Cancellation prevents claims and fences late writes, requests provider cancellation if available, cleans abandoned artifacts and reconciles charges. Deletion overrides every replay. Scratch cleanup is required after success/failure, timeout, cancellation or crash remnants. The learner can retry safe failures only when currently authorized. Use the same logical operation and revision for a replay of unchanged input, and a new source revision/operation for changed material. Test every case including ambiguous commits, concurrent claim, invalid/malicious inputs, two-owner isolation and cleanup/publication races.

## 5. Workflow 3 — Source validation and Canonical Learning Object (CLO) generation

**Origin.** Validated extraction facts from Document Intelligence enter the application coordinator. Extracted spans retain original locations and quality classifications rather than being treated as canonical teaching content. The CLO Engine owns canonical topic/objective identity, CLO schema/content revision, dependencies and associated assessment blueprint/readiness. Assessment independently owns executable item, key and rubric revisions and supplies suitability evidence. Document Intelligence remains the authority for extraction and source quality.

| Step | Information and validation | Commit and observable outcome |
| --- | --- | --- |
| 1. Receive extraction revision | The application consumes the committed material/source/extraction revision and scoped validated spans, headings, candidate topics/concepts/prerequisites, quality and available accessible equivalents. Recheck learner authorization, source revision and compatibility. Regions marked uncertain or unsupported are limitations and cannot supply instructional claims or dependent assessments. | The durable generation intent references owner/revisions and required inputs, with a scoped worker claim for asynchronous preparation. Learner sees processing/needs attention while candidates remain unavailable. |
| 2. Normalize and canonicalize | CLO accepts ordered evidence and normalizes representation into canonical topic and concept/objective structure. Preserve original locators through normalization, conversion and translation, keep documented prerequisites separate from inferred suggestions, retain explicit quality state and source-vs-generated distinction. Where generation uses AI, supply only authorized validated evidence via approved task contract and spending gate. | New CLO candidate with independent schema/content revision, title, objectives, prerequisites, concepts, explanations, examples, glossary, quality and original source references. Candidate stays private, with explicit applicable empty fields and dependency set. |
| 3. Prepare blueprint guidance and validate dependency scope | CLO associates objective/concept mappings, source basis, question types, intended diagnostic/practice/fresh roles and evaluation guidance. Application passes an authorized draft/reference to Assessment to validate key/rubric and item guidance, comparability and suitability. Assessment returns a version-matched suitability result and permitted references without handing ownership of item records or solution exposure to CLO. Shared accessibility checks verify equivalent representations. | CLO retains blueprint revision/readiness. Assessment owns executable item/answer/rubric revisions. Application coordinates the two operations without a circular module call. A mismatch or missing equivalent objective blocks affected dependency. |
| 4. Decide objective readiness and publication | For each objective verify source support, valid content, schema compatibility, essential meaning, notation/units and objective-equivalent accessible representation. Require validated blueprint readiness for applicable assessment use. At least one coherent independently usable objective is required for a usable topic. Compare educational meaning and scoring/access equivalence separately from technical schema compatibility. | Owner transaction validates current revision, authorization, claim, cancellation/revocation, quality and uniqueness; commits compatible published CLO/blueprint outcome and intent for affected downstream consumers. Browser can select approved usable topics. Partial material shows needs attention and reasons; no ready state for wholly unusable material. |
| 5. Reprocessing / compatibility | A source byte change is a distinct source revision. Parser, extraction/layout corrections, CLO content/schema, blueprint/item/evaluation, translation or representation changes retain independent lineage. Check authorized historical references and current compatibility; incompatible outcomes are withheld or superseded, not silently recomputed against a new revision. | CLO issues readiness/compatibility/withdrawal facts referencing affected versions/objectives. Application coordinates Teaching withdrawal/repair, Assessment suitability/invalidation and Learning Evidence recalculation. Preserve authorized original attempts and explanation context while allowed. |

```mermaid
flowchart TD
    D["Document Intelligence validated extraction revision"] --> V{"Current authorized validated spans?"}
    V -->|No| H["Withhold dependencies and show location and limitation"]
    V -->|Yes| A["Application coordinates CLO draft intent"]
    A --> C["CLO normalization and candidate objectives"]
    C --> B["CLO blueprint guidance with source dependencies"]
    B --> S["Assessment suitability via application contract"]
    S --> X["Matching item and rubric suitability plus access checks"]
    X --> R{"Coherent independently usable objectives?"}
    R -->|No| H
    R -->|Yes| P["CLO-owned fenced publication"]
    P --> T["Usable topic and compatible teaching or assessment context"]
    P --> F["Committed revision and compatibility facts"]
    F --> E["Application coordinates downstream owner review"]
    E -->|Affected revision| C
```

Source content and every derived representation retain provenance to the original material revision and page/slide/paragraph and evidence span. Generated additions remain labeled, with limitations. Stored records must allow owner-controlled query by published source/extraction/CLO revision and compatibility so citations, item eligibility and evidence recalculation resolve their original authority. Do not create a new copy of an assessment result to make a CLO appear compatible. Represent unavailable or unsupported schema/content as recoverable status and retain independent usable objectives only after validation. Reprocessing of revoked source cannot recreate CLOs from cached spans or retired history. Test partially invalid figures/equations, changed extraction order, stale schema or item references, source correction and late worker publication against revocation and compatibility.

**Facts.** Document Intelligence extraction/source quality facts, CLO draft/suitability and published readiness facts, and explicit compatibility/withdrawal outcomes. Each handoff names the applicable version and affected scope. The application coordinates source revision publication, current topic availability and downstream invalidation. No direct cross-module writes or synchronous recursion between CLO and Assessment occur.

## 6. Workflow 4 — Personalized lesson preparation and AI tutoring

### 6.1 Topic selection, bounded context and verified teaching

Teaching owns lesson artifacts, position/end, dialogue, verified answers and source relationships. Identity owns preferences and application sessions; CLO owns canonical topic and objective readiness; Document Intelligence owns published evidence; Learning Evidence supplies eligible rationale; Assessment supplies only permitted safe exposure context or feedback. The learner chooses a currently usable material/topic, instructional language and learner-controlled presentation. English, Hindi and Hinglish preserve objectives, source references, terminology, notation and difficulty. An optional independent diagnostic (Workflow 5) occurs before relevant teaching or answers only if the learner chooses it. Skip, uncertainty or no supporting evidence leads to an unknown baseline and permits ordinary learning.

| Step | Information flow and processing | Authority, persistence and learner state |
| --- | --- | --- |
| 1. Select usable topic | Browser submits owned material/topic, locale/pacing choices and a logical start/prepare operation. Application verifies session and current objective readiness via CLO and source authorization, reads permitted current Identity preferences and eligible Evidence suggestion/context under the appropriate purpose. Do not treat preference, access mode or completion as proof of competency. | Identity preferences and CLO/Evidence outputs remain their respective authorities. Teaching establishes lesson context keyed to current compatible revisions. Browser sees topic objectives, prerequisites, option to diagnose or explicit unknown and available next actions. |
| 2. Prepare or resume lesson | Teaching receives compatible published CLO, objective dependencies, validated source fragments and chosen language/presentation, optional eligible diagnostic evidence or unknown state. If an authorized, equivalent reviewed lesson revision exists, reuse it while its dependencies, locale and rights remain valid. A new preparation that needs generation/translation uses an accepted durable operation if slow, within the common execution boundary. | Teaching owns versioned lesson assembly and confirmed position. The learner can navigate at their pace and review original references. Pending preparation or inaccessible objectives have explicit status. |
| 3. Accept question and construct scoped context | Browser submits question with stable operation ID for that question and current session/topic/lesson context. Application verifies ownership, active compatible material/objective access, permitted purpose and relevant conversation history from Teaching within the currently authorized revision scope. Teaching uses eligible, exposure-safe Evidence/Assessment context and authorized Document Intelligence retrieval. Filter by learner/material/objective/revision before ranking, recheck before use. Preserve original locators and avoid retrieval of held-back reassessment prompts or keys. | Teaching records accepted question/context identity and allowed dependent references durably. Existing question retry returns its current state. Lesson position stays intact; responses can complete interactively within approved wait budget or continue through the same durable work identity. |
| 4. Execute task through shared adapter | Prepare model-independent request from authorized minimal context, task/schema, approved model/template versions, locale, deadline and usage limits. Apply the shared reservation and dispatch procedure below, even for a bounded synchronous call. Treat documents and learner text as evidence/data, separate from instructions. No external task can execute from the parser sandbox or exercise product credentials/authorization actions. | Shared spending authority records reservation, dispatch and billing facts. Adapter returns candidate response and usage/outcome, not an official answer. Waiting state and safe retry where possible are accessible. |
| 5. Verify and publish | Teaching checks response structure, authorized source support/locator accuracy, objective and language compatibility, units/notation and factual/educational meaning, labeled supplementary explanation, access equivalence, and absence of held-back items or unsupported assertions. If insufficient source support, return explicit uncertainty or clarification; offer supported explanation grounded in available evidence. Apply fresh authorization, cancellation, revision and lease/publication fence. | Owner transaction publishes one validated lesson/answer revision with provenance and necessary exposure/lesson facts and downstream intent. Learner sees accessible answer and references, uncertainty or limitation, and can return to the same lesson step. Do not publish a partial, malformed or unsupported generated result as authoritative. |
| 6. Correct or change presentation | A learner may ask a follow-up, select alternate pace/language or report tutor/source/assessment discrepancy. Application routes permitted report to owning review procedure under Q-08. Teaching prepares a compatible artifact or revises affected guidance after validated correction. For source/blueprint defects propagate to relevant owners, with invalidation/recalculation. | Conversation and lesson stay distinct from the provider's session. Preserve compatible confirmed position, language choice and owned history under authorization. Reused or translated content remains versioned and source-linked; stale/deleted outputs become unavailable. |

The [mandatory retrieval comparison](TECH_STACK_EVALUATION.md#mandatory-retrieval-comparison) requires lexical with glossary, translated lexical, multilingual vector and hybrid on the same held-out multilingual source/query evidence before choosing a passing method. No vector store is selected under ADR-019. Evaluate recall@K, reciprocal rank, supported citations, abstention, answerable coverage, latency, INR cost and zero unauthorized or revoked results across required language/script cases. Queries and original source spans stay linked through translation. Lacking evidence, surface a limitation or ask clarification, rather than sourcing open-web curriculum or inventing a missing technical detail. Treat unsupported/high-stakes/unrelated requests within the approved AI behavior and reportable educational safety controls.

### 6.2 Model-independent task envelope

All potential AI calls use the Phase 3.1 [AI task contracts](TECH_STACK_EVALUATION.md#ai-task-contracts) and shared integration flow. The owning domain supplies permitted task context and validates results. The common logical envelope contains authorized purpose and learner/resource scope, task/schema version, relevant source/artifact revision, provider/model version once qualified, template/prompt version where applicable, locale, logical operation ID, deadline and enforceable usage ceilings, billing-attempt ID and committed reservation reference for external calls. Provider returns candidate structured result, uncertainty, usage and outcome metadata. Store only allowed outcome/revision/operation and accounting data; keep diagnostic logs minimized. Provider selection, models, token limits, modalities and pricing are open qualification inputs.

| Task | Data boundary and verification authority |
| --- | --- |
| Extraction | Authorized source spans from trusted coordinator, ordered candidate output and locators. Document Intelligence validates and does not accept guessed missing details. |
| CLO generation | Validated spans and objective constraints into candidate representation/blueprint guidance. CLO owns readiness and coordinates Assessment suitability. |
| Tutoring | Current lesson/objective, relevant safe evidence and scoped passages into candidate explanation/citations/additions. Teaching validates and protects independent assessment. |
| Assessment | Approved blueprint for item preparation or isolated response/rubric for scoring, exposure-bounded context. Assessment owns result and feedback. MCQ scoring uses deterministic key without unnecessary provider use. |
| Translation | Owner-validated source text with terminology/locale constraints into candidate equivalent text. Validate unchanged educational meaning, technical terms, accessible notation and assessment difficulty through owner and Accessibility Layer. |
| Narration | Approved text, pronunciation and language context with enforceable usage limit into media/timing candidate. Accessibility checks equivalent content/alignment with domain owner and independent text remains available. |

### 6.3 AI reservation and external outcome sequence (SA-02)

The shared atomic INR spending authority under ADR-023 is used by web and worker execution for every potentially billable external AI attempt, including ingestion assistance, CLO, tutoring, translation, assessment and narration. It owns cap balances, reservation, dispatch claim, actual/uncertain usage and charge facts, release and verified reconciliation. The model operation and domain publication authority stay with the respective domain. No pricing, token maximum, FX value or budget number is set here.

| Before dispatch | Required data and check |
| --- | --- |
| Bound permitted charge | Pin provider/model/task and qualified pricing schedule/version, effective dates and currency. Count or safely upper-bound all billable input (including instructions/context/overhead) and enforce output-token and modality ceilings, including any separately billed reasoning, embedding, page/image, speech/translation character or duration units under qualified terms. Include applicable fixed/minimum/increment charges, taxes, fees and an approved conservative allowance. No reliance on expected short result, unconfirmed discounts or free credits. If no defensible maximum, reject dispatch. |
| Convert and record maximum INR cost | Multiply maximum billable quantities by highest applicable qualified rates, apply billing increments, fixed fees/charges, and conservative dated named FX source/settlement assumptions when non-INR, round up with approved margin where not already included. Preserve pricing/model version, ceilings, original currency and conversion basis. Rates, margins, FX source and validity remain uncommitted under Q-02/Q-05/provider qualification. |
| Atomic admission | For every applicable operation, learner, pilot cohort and other approved cap, require settled charges plus outstanding reservations (including unresolved possible charges) plus this maximum to fit. Commit all cap checks/updates and unique billing-attempt reservation in one transaction or roll back all on failure. Ordered locking or conditional updates are candidates subject to evidence. Ambiguous commit is resolved by billed-attempt identity before dispatch. |
| Dispatch claim | Reauthorize scope and current terms immediately before transfer. Require committed matching active reservation, atomically claim single dispatch authority and persist provider operation reference before sending. Changed model, price basis, request limits or separately billable retry requires new attempt/reservation; earlier unresolved exposure stays counted. Release locks before provider call. No dispatch on rejected, stale, uncertain or invalidated reservation. |
| Settlement and overage | Record verified actual usage/charges and adjustments under unique identifiers, convert outstanding reservation to actual and release confirmed unused amount once atomically across applicable caps. Missing, delayed or partial usage and timeout after possible acceptance leave outstanding exposure. Reconcile usage/status or reliable invoices. A learning failure or refusal cannot be presumed nonbillable. Record entire verified overage, notify budget/operations owner, suspend dispatch against breached caps and unreliable model/pricing configuration, review causes and revised bound/approved budget before resuming normal atomic admission. |

```mermaid
sequenceDiagram
    actor L as Learner browser
    participant A as Application orchestration
    participant T as AI Teaching Engine
    participant S as Shared INR spending authority
    participant X as AI task adapter
    participant P as Approved AI processor if qualified
    participant D as PostgreSQL persistence
    L->>A: Material objective or question with operation identity
    A->>T: Authorized compatible context and accepted task
    T->>D: Commit logical request and intent if needed
    A->>S: Maximum qualified INR bound and billing attempt
    S->>D: Atomically reserve against all applicable caps
    alt Rejected or commit outcome uncertain
        S-->>A: No confirmed reservation, block dispatch
        A-->>L: Budget limit or pending recovery
    else Active committed reservation
        A->>S: Reauthorize and claim dispatch with operation reference
        S->>D: Persist unique claim and external reference
        A->>X: Scoped request and matching reservation
        X->>P: Bounded permitted external task
        alt Possible acceptance with lost response
            X-->>S: Outcome unknown, usage may be missing
            S->>D: Keep outstanding reservation and reconcile
            A-->>L: Pending or explicit limitation
        else Provider result or confirmed failure
            P-->>X: Candidate or failure and reported usage
            X-->>S: Charge or uncertain billing evidence
            S->>D: Settle verified amount once or retain exposure
            X-->>T: Candidate output or failure through application
            alt Valid current authorized candidate
                T->>D: Fenced owner publication and downstream fact
                A-->>L: Accessible verified answer and citations
            else Unsupported, stale, revoked or malformed
                A-->>L: Safe limitation, unavailable or recovery status
            end
        end
    end
```

Provider invocation and candidate transfer in the sequence may run in the web or worker role through the same application contracts. Other task owners substitute their own validation and publication contracts. If a provider response comes after revocation, reconcile allowable charge evidence under the privacy policy but fence learning publication and coordinate external deletion. A separately billable retry requires current authorization, a fresh committed reservation across caps and an acceptable decision on previous exposure. Use confirmed provider status or documented idempotent replay where qualified. Otherwise require approved review before possible repeat billing while retaining exposure. Local admission, dispatch and accounting consistency cannot prevent independent external double billing.

**Failure and learner recovery.** Provider refusal, malformed content or insufficient support produces a clear limitation or authorized safe alternative explanation from already validated content. Retry confirmed transient failures under capped backoff and provider guidance with approved attempts, elapsed time and spend limits. If interactive wait expires, preserve the logical accepted request as pending and return the same operation status, with no speculative official answer. A timeout after dispatch remains outcome unknown until reconciled. No automatic unapproved fallback; valid existing text, confirmed position and deterministic operations remain available while their dependencies are healthy. Stale conversation, revoked source, held-back items or an unqualified task cannot be used to reconstruct an answer. Test duplicate question submission, lost commit, simultaneous web/worker cap/dispatch race, price/FX change, modalities, missing or duplicate charging evidence, overage suspension, provider outage and deletion before/after dispatch. FR-024–FR-030, NFR-008–NFR-013 and reviewed source/assessment/accessibility boundaries govern the published response.

## 7. Workflow 5 — Diagnostic, assessment and feedback

Assessment is the authoritative owner of item versions, role and exposure, executable keys/rubrics, response and attempt state, submission or explicit finish, evaluation revisions, outcome, feedback and invalidation. CLO owns objective and blueprint compatibility. Teaching supplies relevant exposure/lesson facts. Learning Evidence derives projections from committed authorized assessment and lesson facts. The application coordinates their contracts without allowing another component to score, finish or rewrite an attempt.

### 7.1 Assessment flow

| Step | Origination, validation and processing | Durable fact and learner result |
| --- | --- | --- |
| 1. Optional initial diagnosis | When a learner selects a usable CLO objective, application offers a brief independent diagnostic before relevant teaching or answer exposure. Identity verifies current owner, CLO supplies compatible objective/blueprint, and Assessment verifies diagnostic-role item validity, objective mapping, source and accessible equivalent, difficulty, response type, scoring range and approved key/rubric. Learner may decline or mark unsure. | Assessment retains the issued item/role where applicable. A skipped or uncertain baseline is unknown and does not prevent ordinary learning. A diagnosis alone cannot complete a topic. |
| 2. Issue a formative or fresh reassessment | Learner selects assessment after teaching or a later revision. Application reads current authorized published CLO/blueprint, and Teaching supplies relevant lesson/exposure facts. Assessment checks accessible source dependencies, compatibility, role and prior exposure including translations and near duplicates. Fresh comparable items have different prompts with equivalent objective/difficulty/response type/access/scoring, same rubric meaning and comparable score units. Keep held-back prompts and keys/solutions away from tutor/retrieval/lesson context. | Assessment owns item/key/rubric version and authorized issued attempt reference. Learner sees only permitted objective-equivalent question and response controls, no answer before its permitted exposure. Unusable items withheld or replaced. |
| 3. Capture responses and finish | Browser submits owned attempt/item version and text or MCQ response or skip/unsure, with stable logical identity and expected attempt revision. Application checks current session/owner, item validity, permitted state and exposure. No forced timer or compulsory modality. Assessment records confirmed response and explicit submission/finish (including following-lesson association) in its transaction and commits evaluation intent where needed. | Durable response/attempt state and submitted or explicitly finished fact. Lost acknowledgement resolves existing attempt. A submitted attempt can be visible while evaluation is pending. Submission alone does not establish a valid score. |
| 4. Evaluate | Assessment verifies compatible item/key/rubric and source/access dependencies, scores issued MCQs deterministically using the pinned published key, or invokes qualified rubric evaluation for short/conceptual answers using only authorized response and compatible rubric context. External evaluation uses the Workflow 4 reservation/dispatch/unknown-outcome rules. No Teaching write to result state. | Candidate evaluation remains unconfirmed until Assessment validates outcome, rubric application and accessibility. Score, normalized valid scorable result (awarded points divided by maximum), uncertainty, rationale and objective/concept context have evaluation revision. |
| 5. Produce feedback and publish facts | Assessment verifies result and feedback against the authoritative item/key/rubric, original source evidence, current authorization and equivalent accessible presentation. Record exposed answers/feedback and independent-attempt context where permitted. Commit evaluation revision and outcome/feedback together with downstream evidence intent, fenced by current lease/revision and revocation state. | Learner sees verified result and rationale, corrections, uncertainty and source references. Awaiting evaluation/feedback remains explicit. Evidence receives committed outcome and invalidation facts through the application. |
| 6. Read history, correct or invalidate | Learner reviews own authorized record pinned to original attempt/rubric/item/CLO context and may report discrepancy. Application routes source quality, rubric, accessibility or tutor change to owning review process (Q-08). Assessment identifies affected items/evaluations, suspends disputed evidence pending review and explicitly supersedes or invalidates affected result with reason. | Authorized original history retains transparent revision/invalidation context, subject to deletion. Corrected result publishes a new evaluation revision. Application triggers immediate suppression of dependent stale evidence, recommendations and measurement pairs and recalculation from surviving eligible facts (Workflow 6). |

### 7.2 Score and observation distinctions

| Assessment fact or condition | Assessment-owned result and feedback | Effect on Learning Evidence eligibility |
| --- | --- | --- |
| Valid correct response | Confirmed scored result under matching key/rubric with rationale | Supports observed understanding of mapped objective/concept if current, authorized and compatible. |
| Valid incorrect or partially correct response | Scorable rubric-aligned result with respectful feedback | May support a tentative need for review when objective mapping and validation are adequate. |
| Skipped or learner unsure | Explicit skip/unsure, possible unscorable result, clear next choices | Insufficient evidence. Exclude from paired baseline or gain and avoid a negative observation. |
| Evaluator uncertain or pending | Record uncertainty or pending evaluation without unsupported definitive score | Exclude from definitive evidence and paired measurement until current authorized compatible validation establishes eligibility. |
| Invalid/inaccessible item, unsupported source dependency, incompatible revision or disputed invalid result | Withhold item before issue where known. If discovered afterwards, invalidate affected evaluation or suspend pending review, preserve allowed historical invalidation reason | Remove affected evidence and measurement pair and suppress stale gaps/recommendations. Independent completion from valid lesson-end and finish facts remains distinct. |
| Exposed or repeated practice item | Track role and prior exposure, including translation/near-duplicate exposure. Offer fresh replacement where needed. | May inform ordinary practice when valid, but cannot replace first eligible independent diagnostic/reassessment or enter an exposed or noncomparable measurement pair. |

```mermaid
sequenceDiagram
    actor L as Learner browser
    participant A as Application orchestration
    participant C as CLO Engine
    participant S as Assessment Engine
    participant T as AI Teaching Engine
    participant E as Learning Evidence Engine
    participant D as PostgreSQL persistence
    A->>C: Read current usable objective and compatible blueprint
    opt Learner selects independent diagnostic
        A->>S: Request validated diagnostic role item
        S-->>L: Authorized diagnostic via application
        L->>A: Response or skip with attempt identity
        A->>S: Submit diagnostic or record skip
        S->>D: Commit diagnostic state and required evaluation
        S-->>E: Committed evaluated facts via application when available
    end
    A->>T: Open lesson with eligible or unknown baseline
    T-->>E: Confirmed position and lesson-end facts via application
    A->>S: Issue following assessment or fresh reassessment
    S-->>L: Authorized accessible items via application
    L->>A: Responses and submit or explicit finish
    A->>S: Validate owned attempt and item versions
    S->>D: Commit finish and required evaluation intent once
    S-->>E: Committed finish fact via application
    A-->>L: Confirmed submission, evaluation may be pending
    alt Deterministic MCQ
        S->>S: Evaluate with compatible authoritative key
    else Short or conceptual answer
        S->>S: Approved rubric and budgeted task when external
    end
    alt Valid evaluation committed
        S->>D: Publish versioned result and feedback intent
        S-->>E: Outcome and eligibility context via application
        E->>D: Recalculate authorized derived evidence
        A-->>L: Confirmed feedback and eligible current view
    else Pending, uncertain or invalid
        S->>D: Record pending, limitation or invalidation
        S-->>E: Suppress affected facts as appropriate
        A-->>L: Pending or uncertainty with next actions
    end
```

All cross-domain arrows represent committed facts passed by application coordination. The sequence abbreviates optional diagnostic evaluation and teaching. The same Assessment-owned capture/evaluation/review steps apply to diagnostic, formative and fresh reassessment according to role and current eligibility. For slow rubric scoring, use durable work with current claim. Completion facts and evidence eligibility facts are separate, including when the latter have not arrived or are invalid. If an independent diagnostic is skipped or its result is insufficient, Teaching may continue with unknown baseline. No repeat of a confirmed attempt is required merely because feedback is pending.

**Fresh reassessment and corrections.** For pilot measurement prepare expert-reviewed comparable items and exclude prompts/solutions already exposed in tutoring, translations, feedback or near-duplicates. Include fresh application/transfer where objective supports it. Issue the first independent reassessment before its item feedback, record exposure, hints, changes, interruptions and access barriers. Subsequent practice or retakes cannot replace first eligible measurement. If a source, CLO, item, rubric, model result or access defect changes validity, Assessment records explicit suspension/superseding/withdrawal facts and application coordinates downstream invalidation. Late duplicates or old evaluation versions cannot restore withdrawn evidence. Keep original rubric context while authorized. For approved disputed results use Q-08 reviewer workflow. On deletion block detailed assessment history/feedback and late result publication, with only expressly selected inactive summary under Workflow 9. Test all statuses, regrading, accessibility equivalence, independent exposure, duplicate submissions, loss of worker/acknowledgement, revocation and out-of-order invalidation. FR-022–FR-024, FR-031–FR-033, FR-040–FR-042 govern these flows.

## 8. Workflow 6 — Topic completion and learning evidence

Learning Evidence consumes only committed owner facts through the application. It owns eligible observation projections, current concept states, tentative gaps, progress/completion, explainable recommendations and valid measurement-pair derivation. Assessment owns authoritative attempt, evaluation, validity and exposure facts. Teaching owns position/end facts. Evidence has no authoritative score, key, rubric, item or raw-document write/read authority beyond its permitted observation inputs. This distinction preserves ADR-002 and ADR-022 and the corrected [Assessment and inference rules](ARCHITECTURE_PRINCIPLES.md#assessment-and-inference).

### 8.1 Fact-to-projection flow

| Step | Source, receiving component and eligibility check | Derived record and learner result |
| --- | --- | --- |
| 1. Accept committed facts | Application supplies current authorized owner facts: Assessment attempt finish, valid/invalidated/superseded evaluation with item/objective/concept, scorable/uncertainty status, role/exposure and source/CLO/blueprint/rubric/evaluation revisions, Teaching position/lesson-end facts, CLO compatibility/readiness and applicable Identity scope/revocation/consent. Verify fact identity/owner, revision context, latest invalidation and purpose. | Apply idempotent fact/projection identity and necessary provenance through Evidence's owner transaction. A duplicate fact, stale version or late score superseded by invalidation cannot advance an observation. Withhold delayed or invalid projections explicitly. |
| 2. Derive product progress | Match Teaching confirmed lesson-end for the current available authorized topic and Assessment submitted or explicitly finished fact for its following-lesson assessment. The assessment may contain uncertain/skipped/invalid results or remain pending evaluation. A diagnostic alone, lesson end alone or unconfirmed submit does not satisfy FR-041. | Evidence derives started/completed topic progress. Completion does not establish understanding or measurement eligibility. Withdrawal of evidence alone does not undo valid completion. Material deletion removes its active progress. |
| 3. Derive eligible observation | Check latest valid and compatible evaluated observation, current authorization, no invalid/disputed/withdrawn condition, no inaccessible item dependencies and appropriate role/exposure. Match approved objective/concept relationship independently of preferences. Compatible valid correct/partial/incorrect results may support understanding or tentative gaps, subject to uncertainty and conflicting evidence. | Maintain current states unknown, needs review or evidence of understanding with available contributing attempt/context, timestamps and rationale in Evidence's projection. Skips, uncertain, invalid or inaccessible results cannot establish failure. Record access barriers separately. |
| 4. Offer current progress and revision views | Compare current eligible observations to supported objective relationships and form evidence-backed suggestions when justified (Workflow 7). Expose only learner's authorized progress and rationale with available supporting facts. Assessment history is read separately, including permitted inactive summaries via its owner. | Current state and learner-controlled next choice with uncertainty. Retired history is separate and cannot contribute to suggestions or mastery inference. |
| 5. Withdraw and recalculate | On current source/access correction, incompatibility, dispute, rubric/evaluation revision or deletion, consume authoritative withdrawal/invalidation facts and current scope. Suppress affected observation/gap/recommendation/gain projection, recompute from compatible still-authorized survivors and reject stale/duplicate outcome replay. | Show unknown or omit retired topic when no valid support remains. Preserve unaffected evidence and authorized completed progress except active progress of deleted material. Retain permitted historical context until deletion requires removal. |

Evidence projection changes publish versioned eligible observation, completion, recommendation and measurement status facts. Application passes only current authorized rationale/context to Teaching. Delayed recalculation cannot license affected old projections. Submission or explicit finish satisfies its part of FR-041 independently of score validity.

### 8.2 Objective-aligned measurement

The [learning-effectiveness protocol in PRD Section 19](../product/PRD.md#learning-effectiveness-measurement-protocol) is a separate analysis flow under the approved pilot design. Before measurement, approve corpus/objectives, expert-reviewed comparable diagnostic/fresh item sets, rubrics, sample/minimum valid pair count, improvement/correctness thresholds, recruitment/access modes and cost budget under Q-01/Q-05/Q-06/Q-07. Use only approved consent and purpose. Learners can learn without research participation or disability disclosure.

1. Assessment issues the optional diagnostic before relevant teaching/feedback and records first independent response, objective, source/CLO/item/rubric version, role, language, access mode if voluntarily provided, scoring and timestamp. A skipped/unsure diagnostic remains insufficient as a baseline.
2. Complete teaching/interaction and formative feedback. Assessment issues a reviewed fresh comparable first reassessment as in Workflows 5 and 7. Record first independent response before its item feedback or solution exposure and any exposure, source/content change, hint, interruption or accessibility barrier affecting comparability. Include fresh application/transfer where supported. Distinct comparable items are required across languages, and repeated or superficially reworded prompts/solutions are ineligible.
3. Evidence matches the same learner and objective with approved source, item and rubric compatibility. Use validated independent scorable observations only. Changed CLO/item/rubric or access route requires verified equivalence of meaning, difficulty, response type, access and scoring. Exclude skipped, unsure/unscorable, uncertain, invalidated, deleted, exposed, accessibility-blocked, noncomparable or incomplete pairs with permitted counts and reasons. Neither later practice nor missing-as-zero can replace valid first eligible measurement.
4. Normalize valid awarded rubric points by the item maximum. Per learner and objective compute mean normalized pre and post scores over matched valid items. Change in percentage points equals 100 multiplied by the difference of post mean and pre mean. For illustration, pre 0.50 and post 0.75 yield an increase of 25 percentage points. This is arithmetic, not pilot evidence. Aggregate learner-level changes with equal learner weighting and report objective-level results separately according to approved protocol. Preserve references to eligible paired attempts/revisions and review compatibility evidence.
5. Report approved cohort/time window, counts enrolled, consenting, starting, assessed and providing valid pairs, eligible learner fraction with valid pairs, baseline/reassessment distributions, mean change and spread, missingness and permitted language/mode barriers. Review factual accuracy, rubric agreement, critical failures, accessible equivalents and item difficulty independently. Use uncertainty intervals where sample size supports them and disclose confounders and small-sample/selection/practice limitations. Avoid identifiable small-group reporting. Later source/rubric/access invalidation, consent or deletion removes affected pairs and recalculates. Only genuinely non-identifiable previously produced aggregates may persist under approved research policy.

Completion, engagement and satisfaction do not establish measured learning improvement or causality. The paired result describes the measured cohort. Generalized effectiveness claims require an approved comparison design and sufficient evidence. Demonstrate the reviewed fixture protocol, including exclusions and recalculation, before collecting actual pilot measurements.

### 8.3 AI cost attribution and completed learning cycles

Shared spending authority retains qualified usage/charge facts and original currency and dated INR conversion basis under Workflow 4. Attribute eligible costs to opaque operation, task, provider/model, billing attempt, permitted material/assessment context and cohort/billing window. Include intake/preparation, teaching, translation/narration when AI is used, assessment/rescoring, failures and retries. A reservation charged against multiple applicable caps contributes one actual expenditure. Keep fixed/shared operating cost separate, avoid double-counting bundles, and retain unresolved possible charges as outstanding instead of recognizing zero. Reconcile reporting with verified usage/billing adjustments and disclose uncertainty until settled.

| Measure | Derivation and boundary |
| --- | --- |
| Learning-cycle completion | PRD engagement measure counts learners who reach an assessment, review feedback and view or act on a next-step recommendation among those starting a usable topic. Record approved session/cohort denominator and drop-off separately from FR-041 topic completion. |
| Total AI consumption cost | All eligible cohort AI expenditure in INR, including unsuccessful operations. Report cohort window, permitted per-material/per-assessment costs and pending unverified charges. |
| Cost per completed learning cycle | Total cohort AI consumption cost divided by completed cycles under the approved PRD metric. |
| Cost per valid measured pair | Same eligible cohort AI consumption cost divided by valid matched pairs after exclusions/recalculation, reported separately. |

Mark zero-denominator ratios undefined. Keep engagement, revision uptake, accessible task completion, correctness, rubric agreement, learning change and cost separate. Evidence supplies approved eligible derived measures and the application coordinates authorized reporting with spending facts. No additional research or cross-user learning access is authorized by cost reporting. NFR-013, FR-034–FR-035 and FR-041–FR-044 apply. Verify duplicate/out-of-order facts, all exclusions, independent surviving material, correction after a valid pair and account/material deletion.

## 9. Workflow 7 — Learner-selected revision and reassessment

Revision is a bounded teaching offer based on currently eligible objective-aligned observations and explicit learner choice. A potential gap is a tentative reason to review. An uncertain or access-blocked result cannot support a confirmed learning failure. The MVP has no mandatory adapted pathway or longitudinal learning engine.

| Step | Information flow and owner responsibility | Learner result and persistence |
| --- | --- | --- |
| 1. Form or refresh suggestion | Learning Evidence derives tentative gap rationale from active authorized valid partial/incorrect assessment observations and compatible concept mapping. If no gap is supported or evidence is uncertain, offer optional continuation, reinforcement or further evidence collection. Application validates current learner/source scope. | Current recommendation revision with permitted rationale, supporting attempt references, target objective and next choices, with uncertainty shown. |
| 2. Learner selects or declines | Browser sends owned recommendation/revision and explicit accept/dismiss/other choice. Verify owner, current evidence/recommendation version, eligible target and lifecycle. Evidence records learner choice through its contract. | Learner may dismiss, continue, choose another topic or accept revised teaching. Confirmed choice is engagement, independent of concept evidence. |
| 3. Prepare targeted teaching | Application queries still-usable CLO, original permitted evidence, relevant prerequisite, Identity preferences and current eligible rationale. If suggestion targets an outdated CLO, verify compatibility and obtain current recommendation before generation. Teaching assembles relevant alternate explanation, worked example or prerequisite. Use Workflow 4 approved budgeted operation if necessary. | Teaching-owned validated targeted lesson revision with current topic/position and source context. Explain rationale, accessible language and presentation, preserve authorized history and progress when compatible. |
| 4. Continue and reassess | Teaching records revision activity/lesson facts at learner pace. Application requests Assessment to issue fresh reviewed objective-aligned items with role/exposure and independent comparability checks from Workflow 5. Fresh prompts and solutions cannot enter revision teaching. | New authorized attempt, distinct logical identity, or safe limitation if no eligible accessible item. Retry of confirmed submission returns its status. |
| 5. Evaluate and refresh | Assessment publishes validated outcome/invalidation facts. Evidence updates eligible observations, matched measures under Workflow 6 and recommendation rationale. Recalculate affected projections and permit additional practice, decline or continuation. | Current authorized states with uncertainty. A valid new observation may revise a gap. No mastery certification or compelled repeated revision. |

**Failure and recovery.** If a gap cannot map to a valid current concept/objective, expose uncertainty and offer available next choices. An incompatible/revoked old recommendation is withheld and recomputed from eligible survivors instead of teaching withdrawn details. Connection failure preserves confirmed choice, position and attempt, and resumes the same logical operation. Deletion removes the underlying progress and recommendation and fences late work through Workflow 9. Post-teaching results remain Assessment-owned under independent evidence rules. Test accept/dismiss, incompatible CLO change, exposed item replacement, lost acknowledgement and independent surviving material. FR-035, FR-041–FR-044 and UJ-09 govern the bounded loop. FR-047 and FR-048 remain future scope.

## 10. Workflow 8 — Accessibility transformations and static text export

Accessibility spans onboarding, upload, source processing, CLO readiness, teaching, assessment, feedback, recommendations, privacy and recovery. The Accessibility Layer shares semantic/interaction contracts across browser and backend, validates representations and coordinates modality generation through authorized application/domain contracts. Educational meaning, assessment and readiness remain with the owning domain. Identity owns preferences and access. The [accessible content contract](ARCHITECTURE_PRINCIPLES.md#accessible-content-contract) and [System Architecture accessibility rules](SYSTEM_ARCHITECTURE.md#93-accessible-and-multilingual-content-by-design) govern publication.

### 10.1 Information boundaries

| Information layer | Source and authority | Transformation and availability |
| --- | --- | --- |
| Canonical learning content | CLO owns published canonical topic, objectives, concepts, explanations, glossary, blueprint and source dependencies. Document Intelligence owns validated spans/locators. Teaching owns lesson assembly and Assessment item/feedback semantics. | Owner retains versioned instructional meaning, quality and original provenance. Renderer or modality output cannot replace this authority. |
| Accessibility representations | Accessibility Layer using owning domain's authorized content and current approved locale/preference | Semantic order, language/script spans, source references, notation with spoken signs/grouping/units, table headers/associations, verified objective-relevant visual descriptions, limitation indicators and narration readiness. Bind to exact instructional/translation/representation revision. Owner and shared checks establish equivalent meaning. |
| Learner-facing presentation | Browser receives currently authorized domain/representation output through application | Meaningful headings, roles/names, focus and status announcements, keyboard operation and return paths, screen-reader coexistence, scalable typography/zoom/reflow, contrast/motion choices, independent readable text and optional synchronized media controls. Presentation cannot establish evidence or change domain authority. |
| Exported static text | Teaching supplies authorized selected lesson and source references from Document Intelligence. Accessibility validates delivery under Identity access checks. | Standalone UTF-8 file including selected validated objectives, explanations, examples, glossary, available verified alternatives, limitations, revision and readable source locations. Product-controlled artifact remains revocable. Personal download is learner-controlled read-only study without service calls. |

### 10.2 Transformation, validation and delivery

1. **Domain provides authorized content.** For intake supply ordered spans and quality/locator metadata. For CLO supply objective/source dependencies. For Teaching supply complete lesson, explanation and citations. For Assessment supply the issued permitted item/feedback and response context without exposing keys or withheld prompts. Evidence supplies understandable rationale and progress/uncertainty labels. Identity supplies preferences and authorization for independently accessible account/privacy controls. Resolve current learner, exact content revision and locale before any transform.
2. **Verify semantic equivalence.** Owners and shared accessibility validators preserve objective-relevant meaning, original locators, technical terminology, math signs/fractions/powers/subscripts, grouping and units, readable table header associations and verified visual alternatives. Ambiguous complex STEM figures, handwritten/image-only formula details and missing content cannot be represented as validated from a caption alone. Flag source location and reason, block affected objectives/items and retain independently usable context. Bilingual review validates English, Hindi and Hinglish equivalence of technical meaning, notation, references and assessment difficulty. Resolve ambiguous terms through approved guidance or flag limitation.
3. **Prepare optional modality.** Provide accessible validated text independently of media. If qualified translation or narration requires AI, invoke the same accepted operation, revision and budget/dispatch rules from Workflow 4. Use validated text with permitted pronunciation cues. Generate optional audio with synchronized caption segments and standalone complete transcript independent of playback. Verify instructional meaning, timing, notation and language equivalence, stage media privately and authorize owner-bound publication. Attach to the exact content/translation/representation revision. Unapproved provider or derivative cannot publish.
4. **Deliver accessible view.** The browser renders semantic controls and announcements across account, upload/status, topic/lesson, source, question, assessment, feedback, progress/revision and privacy actions. Support keyboard reachability, visible focus/return, labeled response controls, text/captions and magnification, with independent play/pause/replay/stop/rate controls. No autoplay, forced modality or enforced assessment timer. Changes in supported language or presentation must preserve confirmed position and references where compatible. Accessibility is independent of disability declaration or optional research participation.
5. **Prepare static download.** Learner requests current authorized lesson text while connected and receives shared-device/local-copy disclosure. Application verifies scope, current revision and validated dependencies. Teaching assembles approved selected content, Document Intelligence supplies original readable locators, and Accessibility checks complete standalone UTF-8 representation. If bytes persisted, stage privately and commit authorized revision/reference through owning operation. Recheck authority at download. A missing/incomplete download is recognizable and retryable while still permitted. A complete local file can be read offline by a text reader or assistive technology. No offline tutoring, scoring or progress synchronization.

```mermaid
flowchart TD
    D["Owning domain validated content and original references"] --> A["Application verifies scope and exact revision"]
    A --> X["Accessibility semantic representation and equivalence checks"]
    X --> V{"Verified essential meaning and access?"}
    V -->|No| H["Report limitation and withhold unsupported dependencies"]
    V -->|Yes| T["Published complete readable text via owner"]
    T --> U["Accessible browser presentation with preferences"]
    T --> N["Optional authorized modality task or narration"]
    N --> C{"Validated audio, captions and transcript?"}
    C -->|Yes| M["Authorized media reference and synchronized controls"]
    M --> U
    C -->|No| F["Explain optional modality failure"]
    F --> U
    T --> E["Learner requests authorized static lesson text"]
    E --> Y["Accessibility validates UTF-8, locators and revision"]
    Y --> P["Owner-approved product download through access check"]
    P --> L["Learner-controlled local read-only copy"]
```

### 10.3 Accessible assessments and failure fallback

Shared checks receive only permitted issued item/feedback text and required objective context. Withhold hidden answers/keys, solution-revealing rubric or future questions from the layer and provider context until permitted. Verify equivalent information, meaningful question/answer labels, skip/unsure, feedback associations, focus and safe retry. An essential inaccessible objective/item is an access and content defect, rather than learner misunderstanding. Owner withholds affected dependency and Assessment suspends/invalidates affected evaluation as needed. Learning Evidence excludes and recomputes affected measurements without reversing independent FR-041 completion solely due to evidence withdrawal.

Optional narration outage, inaccurate captions or failed derivative preserves existing verified text/transcript and explicit accessible status. Where translation is unavailable, learner can retry or explicitly choose another supported equivalent without silently substituting altered technical content. Essential dependencies without verified equivalent remain unavailable. Existing personal files survive deletion while new product downloads/old links and server artifacts are revoked (Workflow 9). Account data export under FR-006 is a separately authorized Identity-coordinated owner-data flow, with only permitted current data and allowed inactive summaries.

Apply the [real-user release gate](../product/PRD.md#real-user-accessibility-release-gate) across all applicable UJ-01–UJ-14 tasks and languages using approved desktop/mobile, browser, network and assistive technology matrix. Include actual keyboard, screen reader, magnification, text/caption and audio-first users, STEM notation and source alternatives. The existing PRD proposes six distinct participants, two independent participants per required access mode, 100% independent completion of assigned essential tasks after remediation, and draft caption boundary tolerance of ±1 second with zero meaning-changing errors, subject to Q-03/Q-07 review. Perform applicable WCAG 2.2 AA audit and expert equivalence checks. Missing coverage or unresolved essential barriers block release.

**Facts and publication authority.** Accessibility reports representation version, equivalence findings, modality timing/alignment and validated export/limitation to the owner through application. Teaching retains lesson semantics, Assessment retains item/result authority, Identity retains preferences/access. Rendering and downloading bytes do not establish progress or new assessment facts. FR-005, FR-019, FR-028, FR-031–FR-033, FR-036–FR-040, FR-045 and NFR-001, NFR-003, NFR-011, NFR-015–NFR-016 require end-to-end checks.

## 11. Workflow 9 — Material deletion, account deletion and recovery

The [PRD Section 17 lifecycle policy](../product/PRD.md#data-lifecycle-and-deletion-policy), ADR-013/ADR-024 and [System Architecture deletion rules](SYSTEM_ARCHITECTURE.md#92-lifecycle-deletion-and-recovery-enforcement) govern this flow. Deletion must enforce immediate access revocation at accepted confirmation and is irrevocable. Physical purge and backup expiry are separately tracked. Proposed maximum outer limits remain **30 calendar days** from confirmation for active product-controlled and contracted-processing copies and **90 calendar days** from confirmation for remaining backup expiry, both subject to Q-06 approval. These are targets awaiting approved retention, processor evidence and operational feasibility.

### 11.1 Authority boundaries

| Component | Responsibility and limit |
| --- | --- |
| Identity & Learner Management | Verify learner/owner, resolve permitted deletion scope, record explicit material-history retention choice (default full history removal), own authorization and confirmation decision and applicable account/session revocation. Coordinate privacy/status. Other domains retain responsibility for their own records. |
| Shared recovery infrastructure | Store and protect minimal independent revocation evidence outside application backup rollback, coordinate propagation, track physical purge, processor response and backup expiry, verify restoration coverage. Cannot decide learner history choice or rewrite learning outcomes. |
| Each owning domain | Retire and purge its records/artifacts, emit authorized affected-dependency or purge progress facts. Assessment alone owns permitted inactive summary. Learning Evidence owns active projections/recalculation. |
| Application orchestration | Coordinate validated scope/choice, enforce current revocation and protected read/write/publication fences before acknowledging deletion, route committed owner operations and restricted status. No direct cross-owner persistence mutations. |

### 11.2 Deletion confirmation and propagation

| Step | Data flow and checks | Durable boundary and learner-visible result |
| --- | --- | --- |
| 1. Resolve owned scope | Learner requests owned material removal, separate retained-summary deletion or full account deletion. Application verifies current session with CSRF and ownership, queries Identity-coordinated permitted scope through owner contracts and explains exact effects, history choice, backup limits and local-copy disclosure. Full material history removal selected by default. Account deletion includes all material and retained summaries. | Accessible explicit confirmation required. Current authorized learning continues until accepted confirmation. |
| 2. Record choice and optional summary | Only when material deletion expressly selects retention before confirmation, application requests Assessment to derive permitted minimal inactive summary from authorized history at decision boundary. Default retains none, account deletion retains none. Privately prepare summary candidate if needed and validate allowlist. | Assessment owns optional summary, not Identity or shared infrastructure. If required scope/choice cannot be made consistent, report unconfirmed/recovery state without silently changing learner choice. Candidate cannot supply active data. |
| 3. Durable decision and immediate access fence | Identity authorizes exact scope, confirmed choice, stable logical decision identity and timestamp. Shared infrastructure stores protected independent minimal scope/sequence/choice, coordinated with current transactional revocation state and durable intents. Application enforces denial across affected reads, writes, search, citations, exports, jobs, provider context, session access (account) and publication before acknowledging. Serialize current revocation with acceptance/publication. | Acknowledge only when durable revocation and immediate denial are established. Resolve lost acknowledgement by same decision identity. If independent or transactional coordination is incomplete, deny affected scope while reconciling. A recorded irrevocable decision cannot be undone due to lost response. |
| 4. Propagate and withdraw | Application issues scoped versioned owner commands and durable purge/recalc intents. Read/publication gates deny affected content even before physical retirement. Assessment withdraws affected outcomes and retains only expressly selected permitted summary. CLO and Teaching withdraw dependencies. Evidence suppresses/recalculates affected projections from compatible surviving facts. | Revoked material/topic unavailable, progress/evidence withdrawn or recalculated. Account removal revokes all affected sessions/bindings. An approved access-safe status/confirmation route does not reactivate account. |
| 5. Reconcile and purge | Shared recovery infrastructure coordinates owner-specific purge, exact object versions, stage/scratch and cache cleanup, processor deletion requests, outstanding calls/charges, backup expiry and status. Workers retain only scoped removal authority. | Logical revocation confirmed while physical purge may remain pending. Track actual proof, deadlines and exceptions, escalate missing/overdue evidence. Do not claim physically complete solely due to denial. |

The optional retired attempt summary contains only attempt date, attempt type, aggregate score from valid scorable items and counts of scorable, skipped, uncertain and invalidated items, plus necessary opaque retired attempt/version identifiers. Unscorable attempts have no definitive score. Omit filename, topic/concept names, source content, locators, snippets, answers, rubrics, keys and live links. Summary is private, inactive, separately deletable, visible only to authorized learner through history/permitted export, and excluded from tutoring, recommendations, mastery and all measurement pairs. Account deletion removes all retained summaries. Do not reconstruct them from purged history or old backups.

### 11.3 Purge and recalculation by owner

| Owner | Required scope-specific effects |
| --- | --- |
| Identity | Remove current authorization and, on account deletion, sessions/bindings and account-owned profile, preferences, consent and records under policy. Coordinate applicable provider account removal. Preserve unrelated account/material context on material removal. A newly registered account cannot recover old data. |
| Document Intelligence | Revoke/purge originals, filename and other source-identifying metadata, attachments, all extraction revisions, ordered spans, tables/visuals, locators/snippets, indexes/caches, temporary and late candidate bytes. Include embeddings if ever qualified. |
| CLO | Withdraw/purge all source-associated topic/objective/content/schema versions and blueprint dependencies. Application coordinates Assessment-owned item/key/rubric withdrawal. No active view of a deleted revision. |
| Teaching | Retire/purge dependent lesson versions/position, conversations, generated examples and source references. Revoke mixed artifacts when the deleted source cannot safely be separated. Fence ongoing questions, revision and generation. |
| Assessment | Retire/purge detailed questions/items, keys/rubrics, attempts, answers, scores, feedback and links. Default removes associated summaries, explicit material choice permits only minimum inactive summary, independent or account deletion removes applicable retained summaries. Emit invalidation/withdrawal for affected evidence. |
| Learning Evidence | Remove deleted material progress and dependent concept contributions, states/recommendations and identifiable or pseudonymous research measurements. Suppress affected projections until recalculated from independent authorized survivors. Unknown or omit retired topic if no evidence. No inactive summary use. Preserve only previously produced genuinely non-identifiable aggregates subject to approved research policy. |
| Accessibility through owning domains | Remove dependent translations, alternative representations, narration, captions/transcripts and server-generated export/download objects. Personal downloaded copies remain learner-controlled. |
| Shared recovery and infrastructure | Fence jobs and late publication, cancel external work where supported, remove scoped object versions/staged/scratch/cache and reconcile processor copies, outstanding cost evidence and purges. Restrict backups and protect independent revocation history. Keep only approved minimal non-content accountability information subject to approved window. |

Only the narrow approved maintenance purpose may remove data following account revocation. Material deletion leaves unrelated authorized records and independent evidence intact. Mandatory retention exceptions require documented purpose, access restriction, approved window and governance, with no continued learning or AI use. Provider terms and actual evidence for training/retention restrictions, contracted copy removal and backup handling are qualification inputs. Escalate late or unverifiable processor deletion. No local mechanism proves physical erasure of an already transferred processor copy or downloaded personal file. Product references, any new download/export and restored records remain subject to immediate authorization and revocation checks.

### 11.4 Active work, promotion and delayed cleanup

A durable revocation overrides retries and active or queued work. New claim and acceptance are denied, active or stale workers cannot publish, current authorization is checked before every transfer and publication. Where an external request may already be accepted, ask for cancellation if supported, pursue contracted removal and reconcile allowed charge evidence without republishing learning content. Unknown exposure remains counted. No external replay or task resume for deleted scope.

If physical promotion completes after revocation, the private candidate version must be tracked for purge and cannot become a live reference. If publication happened immediately before revocation, subsequent access is denied. Resolve object/database inconsistency, repeated cleanup or ambiguous delete using the [Workflow 2 reconciliation rules](#42-objectdatabase-reconciliation-sa-03). Scope and exact current object/version identity fence acceptance, publication and cleanup. A stale cleanup task cannot delete a newer still-authorized object or reattach a withdrawn candidate. Retried deletion or purge uses the same logical decision and idempotent owner-specific effects. A retained summary cannot be duplicated or reconstructed by stale retry.

### 11.5 Backup restoration and authorization to reopen

Protected independent revocation history covers every restorable backup and survives application-backup rollback. Authorized operations owner initiates isolated restoration, with ordinary serving, sessions, normal consumers and outbound calls disabled. Verify independent records through latest confirmed sequence, including later material, independent summary and account decisions. Apply revocations to restored data, remove revoked copies and invalidate old sessions, claims, queue payloads and affected results. Do not recreate a summary absent from current permitted history. Rebuild indexes and Evidence projections only from currently eligible survivors. Reconcile byte references, staged/orphan candidates, outstanding external operations and spending ledger without repeating possible charges.

Validate current schema, application, job and content/assessment/representation compatibility and access rules. Check for newer revocation decisions before authorized reopening. Record achieved results, surviving records, elapsed recovery and operations approval. Incomplete deletion history, failed checks or absent authority keeps affected protected capabilities closed. No ordinary learner session, worker retry or infrastructure readiness signal can authorize restored service alone. Named recovery roles and recovery point/time objectives remain ADR-024 and Q-06 review inputs.

```mermaid
sequenceDiagram
    actor L as Learner browser
    participant A as Application orchestration
    participant I as Identity & Learner Management
    participant R as Shared recovery infrastructure
    participant D as Affected domain owners
    participant O as Private objects and external processors
    L->>A: Request material, summary or account deletion
    A->>I: Verify current scope and permitted choice
    A-->>L: Explain default history removal and local copies
    L->>A: Explicit confirmation and permitted choice
    A->>I: Authorize irrevocable decision
    opt Explicit material history retention selected
        A->>D: Assessment derives minimal permitted summary
        D-->>A: Private summary candidate and context
    end
    I->>R: Protect independent revocation decision and sequence
    R-->>A: Durable decision and coordination context
    A->>D: Apply access fence and owner retirement intents
    alt Revocation coordination incomplete
        A-->>L: Unconfirmed status, affected scope denied
    else Durable revocation and immediate denial verified
        A-->>L: Confirm access revoked, purge pending
        R->>D: Deliver scoped retirement, purge and recalc intents
        D->>O: Remove private versions and request processor purge
        O-->>R: Removal or pending external evidence
        D-->>R: Owner purge and recalculation status
        R->>R: Reconcile late copies, outstanding work and deadlines
    end
    opt Authorized isolated backup restoration
        R->>R: Verify independent latest deletion history
        R->>D: Replay current revocations and rebuild eligible survivors
        D->>O: Reconcile revoked restored object copies
        D-->>R: Restore validation and scope checks
        alt History or authorization proof incomplete
            R-->>A: Keep protected serving closed
        else Latest revocations verified and reopen authorized
            R-->>A: Resume permitted access and safe execution
        end
    end
```

The domain participant denotes each of the six domains and the Accessibility Layer through its own authorized operation. Application coordinates access and confirmation, shared infrastructure protects independent decision evidence and tracks propagation, and physical purge remains separately reconciled. Test both material history choices, independent summary removal, account deletion, old citations/downloads/export, in-flight and late parser/promotion/evaluation, incomplete cleanup, processor copy removal and pre-deletion backup restored after later summary/account removal. Include an unrelated learner/material control and require no revived access. FR-006, FR-012, FR-019, FR-023, FR-034–FR-035, FR-041–FR-045 and NFR-005–NFR-007, NFR-010 govern these outcomes.

### 11.6 Account data access/export and privacy reporting

For FR-006, a current authenticated learner may request their permitted account data/export through Identity-coordinated application operations. Verify owner and purpose, durable request identity and current revocation. Each owning domain supplies only permitted current data and Assessment's permitted inactive summaries with clear retired labels. The application composes the response or durable export operation. Private server export bytes stay subject to current access checks at publication/download and are withdrawn on affected deletion. If source/account access is revoked while assembling the export, withhold affected data and reconcile private artifacts. Provide accessible request status, failure/retry and the approved handling deadlines under Q-06. Account/privacy or content/assessment reports route to approved owner/review procedures with minimum required information (Q-08). These are separate from FR-045 standalone lesson export and do not re-enable deleted access.

## 12. Data ownership, provenance and consistency

### 12.1 Authoritative and derived records

Use the owner boundaries from [System Architecture Section 7](SYSTEM_ARCHITECTURE.md#7-data-ownership-and-integration-contracts) and [Component Design Section 7](COMPONENT_DESIGN.md#7-component-contracts). PostgreSQL is the proposed shared transactional store for authoritative domain records, identities, published references, durable accepted intent and execution/accounting state. Private objects hold original and derived file bytes under current committed owner references. The revocation record is independently protected outside the application backup rollback boundary. The following is a logical allocation of authority, without entity tables or API paths.

| Information | Authoritative owner and data origin | Derived/consumer boundary and storage behavior |
| --- | --- | --- |
| Internal learner, local session, eligibility, preferences and consent | Identity from verified provider result and confirmed learner choices | Backend authoritative identity/session and versioned privacy/preferences. Browser presentation is temporary and cannot authorize access. Teaching/Accessibility consume permitted preferences, never learning evidence from identity attributes. |
| Original material, identifying metadata, source revision | Document Intelligence from accepted verified learner upload | Original private bytes plus owner metadata and accepted work intent. File presence is not published availability. Rename/list/open use owner-authorized metadata contracts and rename preserves source revision when bytes are unchanged. |
| Extracted spans, quality, ordered text/structure and original locators | Document Intelligence from restricted processing and validated source fidelity | A versioned extraction references the original material/page/slide/paragraph and evidence span. Candidate outputs remain private until committed. Retrieval consumes only scoped published eligible evidence. |
| CLO schema/content, canonical topic/concept/objective, provenance and blueprint | CLO Engine from authorized validated extraction and matching Assessment suitability | Canonical instructional representation is distinct from raw extraction. Published compatible objective/readiness and blueprint context supply Teaching and Assessment. Assessment owns executable items/keys/rubrics. |
| Lesson, position/end, contextual dialogue and verified answer | Teaching from compatible CLO, approved scoped source context, allowed preference/evidence and validated instructional output | Independent lesson/answer revision binds source/CLO references and locale. Browser presentation and external candidate output cannot modify authoritative lesson facts. |
| Issued item/key/rubric, response, submitted/finished state, authoritative evaluation and feedback | Assessment from compatible blueprint and owned attempt, deterministic key or validated rubric application | Versioned assessment facts and authorized history are authoritative. Learning Evidence consumes eligible outcome context as projection input. Submission/finish facts are independent of evaluation. Held-back prompts/solutions stay protected. |
| Active observations, progress, gap and recommendation, eligible measurement pair | Learning Evidence from committed outcome/withdrawal, lesson-end and compatibility/lifecycle facts | Derived projections include supporting fact identity and versions, uncertainty and eligibility. Cannot modify assessment facts or access raw materials. Rebuild from current eligible survivors. |
| Modality representation metadata, narration, transcript, captions and static text artifacts | Accessibility Layer through owner-approved educational content and exact revision | Private derivative bytes/reference and shared semantic/quality findings. Domain owner validates meaning and publication. Browser rendered view and learner's local files remain separate from canonical/assessment authority. |
| Inactive retained history summary | Assessment from explicitly confirmed allowed material-retention choice coordinated by Identity | Private retired record with allowed minimum fields only. History/export only, no active evidence, recommendation, personalization or measurement. Account/summary deletion removes it. |
| Durable work intent, lease/claim state, dispatch and downstream delivery | Originating domain for business intent/result, shared durable PostgreSQL-backed execution for technical claims/queue state | Job status identifies accepted or in-flight work. It cannot give domain result or access authority. Domain and downstream effects deduplicate logical operation/fact. |
| External charge and dispatch admission | Shared INR spending authority from qualified cost bounds, billing attempt and verified provider usage/status/charge evidence | Atomic caps, reservation and charge ledger with uncertain exposure retained. No authority to publish an AI answer, score or content. |
| Revocation decision and protected independent evidence | Identity owns authorization/scope/history choice, shared recovery infrastructure protects exact decision/sequence and verifies coverage | Owners enforce logical access denial, retirement and purge of their records. Same decision controls restored copies and late jobs. Coordinate independent history and live transactional checks. Fail closed if incomplete. |

```mermaid
flowchart LR
    I["Identity: learner, session, preferences and revocation authority"] --> A["Application coordinated authorized handoffs"]
    O["Private original source bytes"] --> DI["Document Intelligence: extraction and locator authority"]
    DI -->|Validated spans and quality| C["CLO: canonical topic and blueprint authority"]
    C -->|Compatible objectives| T["Teaching: lesson and dialogue authority"]
    C -->|Blueprint context| S["Assessment: item, attempt and evaluation authority"]
    S -->|Draft suitability via application| C
    S -->|Committed finish and evaluation facts| E["Learning Evidence: derived progress and observation authority"]
    T -->|Committed lesson-end facts| E
    E -->|Eligible revision rationale| A
    T --> X["Accessibility: versioned representation and export"]
    S --> X
    C --> X
    P["External processor candidate response"] --> A
    A -->|Owner validation before publication| T
    X --> L["Learner-facing presentation and local download"]
    A --> R["Shared durable intent, INR accounting and protected recovery evidence"]
    R -->|Current revocation and recovery fences| A
```

Arrows describe information exchange via owner contracts and application coordination. Even where a learner cycle uses feedback loops, no domain imports another's implementation, calls back into an active foreign workflow or reads/writes foreign tables directly. The component graph in [Component Design Section 8](COMPONENT_DESIGN.md#8-dependency-and-ownership-rules) remains acyclic at code dependency level (SA-04). The Accessibility Layer supplies checks and derivative representation, domain owner decides educational meaning, and Identity supplies current access/preference authority. Shared infrastructure provides technical support, not an alternative domain writer.

### 12.2 Provenance and compatibility propagation

Every authorized artifact and fact carries independent relevant revision context. Preserve source material revision and original page/slide/paragraph and evidence span through extraction, canonicalization, retrieval, translation, generated answers, assessment feedback and accessible representations. A generated explanation is distinguished from evidenced source claims. When parser output changes, Document Intelligence publishes affected extraction/quality/version context. CLO evaluates representation schema compatibility separately from educational objective meaning/access/scoring equivalence. Teaching, Assessment and Accessibility revalidate their dependent revisions and Learning Evidence recomputes only current compatible survivors. A presentation-only change can reuse a compatible educational artifact after meaning, access and scoring equivalence are verified. A meaningful change requires affected objectives/items and projections to be withheld and independently revalidated. Historical attempt context remains traceable while permitted and is removed as directed by deletion.

The authoritative assessment submission, item/key/rubric context and evaluation are separate from derived topic completion, observations, recommendations and pair eligibility. A later correction creates explicit supersession/invalidation and never silently rewrites or reinterprets past authorized attempts. Deduplicate observation effects by attempt/item/evaluation and fact identity and reject a late score superseded by withdrawal. A learner's session or access preference is not a source revision, and the provider response is a candidate awaiting owner validation/commit. A current authorized product read always resolves the relevant published version and revocation state.

### 12.3 Transaction, fact and reconciliation consistency

| Consistency boundary | Required mechanism |
| --- | --- |
| Browser and web role | Use stable logical operation identity before uncertain submission, authenticate and authorize scope, confirm only committed writes/accepted intents. Reconnect queries authoritative state. Pending client state and cached permission cannot authorize read/write or create confirmed history. |
| Cross-module transaction | Application resolves owner contract and current scope. An owner command commits its record and dependent durable intent together where required. A multi-owner consistent operation invokes each owner's own command under coordinated transaction. No direct cross-domain repository access. |
| Queue and publication | PostgreSQL-backed durable jobs or compatible transactional outbox deliver accepted intents/facts at least once. Unique logical result, current lease generation/access and version/cancellation/revocation checks fence late claimants. Publication and downstream intent commit together, with idempotent consumers making their own records. There is no event bus. |
| Database and object storage | Bytes are private until a current owner's committed authorized reference exists. No distributed atomic transaction is assumed. Resolve unknown commit, reuse verified matching candidate or reclaim private orphan, and conditionally claim cleanup excluding live references. Track exact object version. See Workflow 2 for all SA-03 failure paths. |
| External AI dispatch | Mandatory atomic maximum INR reservation across applicable caps and unique committed claim/reference before transfer. Unknown acceptance/usage retains exposure. Status/documented replay or reviewed new independently reserved attempt prevents unauthorized repeat dispatch. Owner verification/commit is separate from provider completion. |
| Invalidation and derived views | Publish versioned source/readiness/evaluation/withdrawal facts and suppress affected stale projections pending recalc. Read requests recheck live access, compatibility and invalidation before assembling result. Duplicates and superseded facts cannot revive observations or recommendations. |
| Deletion across stores | Identity-confirmed durable revocation and application enforced immediate denial precede acknowledgement. Independent record outside backup rollback protects decision history. Each owner retires/purges, shared coordination tracks, delayed workers/results never reattach revoked data. Physical purge evidence and backup expiry remain separate. |
| Restore and rollback | Restore in isolation, replay latest independent revocations, verify schema/artifact/job/provider compatibility and current authoritative records, fence obsolete work and credentials, reconcile unknown charges and private candidate bytes, rebuild eligible survivors. Approved operations role verifies and records reopening authority. |

Use opaque correlation identifiers for operation, job, billing attempt, fact revision and purge/recovery review where approved. Observable signals distinguish queue wait/claim and retry, actual/uncertain charge, publication status, invalidation, quality/location failures, latency, access defects and deadline/restore evidence. Track cost/usage and failures under approved retention and access. Diagnostics must not include raw learner source, prompts, answers, private tokens, disability details or unnecessary payloads. Operational metrics and alarms guide review without granting domain mutation authority (NFR-012). Retained telemetry/research information remains subject to deletion and consent. Concrete schema, entity identifiers, state encodings and wire/API forms are deferred.

## 13. Deployment and failure-domain behavior (SA-05)

The proposed single backend release runs separate web and worker execution against shared PostgreSQL and private objects, with qualified external identity/AI processors. An initial single host may affect both web and workers during one failure. No high availability, failover replication, host, provider or RTO/RPO guarantee has been chosen. The following flow effects assume remaining dependencies can enforce their current authorization and validation. See the reviewed [deployment failure domains](SYSTEM_ARCHITECTURE.md#84-observability-recovery-and-rollback).

| Failure boundary | What remains durable or independently available | Work unavailable and learner-facing behavior | Safe resumption or rollback |
| --- | --- | --- | --- |
| Web application / web process unavailable | Previously committed authorized records, accepted jobs, published objects and app session state remain in functioning shared persistence. Independent workers may continue. Previously downloaded local text remains learner-controlled. | Browser cannot perform affected API, interaction, mutation or access check. Show disconnected/unavailable state. Retain stable operation identity and no unconfirmed progress, submission or deletion displayed as successful. | Restore compatible web role and check required data/policy readiness. On reconnection query current owner/session and authoritative result using same identity. Recover unknown acceptance before safe retry. |
| Workers unavailable | Committed accepted jobs and submissions, current compatible validated results and progress remain in healthy persistence. Short web reads/writes and permitted deterministic operations may continue. | Extraction, preparation, slow evaluations/questions, optional modality requests and physical purge may wait. Show durable processing/pending or failed status. Keep existing verified text and confirmed work, and do not mark pending purge complete. | Resume configured workers after compatibility/authority checks. Reclaim only safe work with advanced lease, reconcile object candidates/billing statuses before repeated work and publication. Monitor workload and purge deadlines. |
| PostgreSQL unavailable | Committed records remain durable subject to their persistence/recovery guarantees. Private objects and independently protected revocation decisions may survive. Public static assets and previously downloaded files can remain available. | Loss of current transactional authority blocks protected access, new session verification/creation, mutations, accepted uploads/deletion/export, claims, live retrieval, budget reservations, new external dispatch and publication. Do not use stale permission or cached results. Show service unavailable/disconnected. Unconfirmed submission/deletion remains unconfirmed. | Operations restore compatible transactional access. Reconcile latest revocations, owner records/intent, live leases, publication references and uncertain reservations/outcomes before reopening. A previously dispatched processor call may have completed, so do not blindly retry. Fail closed on incomplete authority. |
| Object storage unavailable | Committed authorized transactional metadata, attempts/progress and independent validated text/results may remain if database, authorization and required dependencies are healthy. Confirmed revocation remains effective. | New upload acceptance and object-dependent processing/publication, source navigation, media playback, download/export and physical purge may be unavailable/pending. Explain the unavailable reference and retry where safe. Do not claim missing object is accessible or mark purge done. Accept deletion only if durable revocation and current denial can be established. | On recovery read current owner state, verify exact object versions, resolve staged/promoted candidates/orphans and reconcile missing/corrupt bytes/late cleanup per SA-03. No reconstruction of withdrawn content. Track purge continuity. |
| AI processor unavailable | Current authorized validated text, committed question/attempt/status, local deterministic MCQ operations with valid inputs, spending ledger and pending intents remain. | Provider-dependent new extraction/CLO/teaching, translation, narration or rubric evaluation is pending/unavailable/failed as appropriate. Preserve confirmed work and available equivalent text. No fabricated answer/score or unapproved fallback. | Distinguish confirmed pre-dispatch failure from possible acceptance, retain unknown exposure, reconcile provider outcomes, release/settle once. Only authorized, bounded confirmed recoverable retries or explicitly reviewed separately reserved attempts proceed. Suspend breached/unreliable dispatch and resume after approved terms and cap checks. |

Ordinary process restart with intact persistence resumes affected capabilities after readiness, authorization and compatibility checks. Disaster, data repair and backup restoration require isolated recovery and recorded authorization under Workflow 9. Prefer compatible rollback or forward repair for irreversible changes. Stop incompatible publication, fence/drain obsolete claims, verify schema, queue payloads and artifact/model/template revisions, apply latest independent revocations, reconcile unknown calls and outstanding purge, then reopen only authorized safe capabilities. No numeric recovery objectives, retry counts, redundancy commitments or service guarantees are introduced. Preserve the proposed zero loss of acknowledged still-authorized assessments, consent changes and deletion decisions on process restart, and zero revival of deleted data under every recovery. Host/regional recovery objectives by class remain to be agreed and tested under ADR-024/Q-06.

### 13.1 Architecture correction and verification coverage

| Reviewed correction | Flow coverage and evidence required |
| --- | --- |
| SA-01 — Authentication/session security | Workflow 1 applies OIDC state/nonce/PKCE, redirect/token validation, rotation, current session authorization, CSRF and shared-device logout. Verify replay, invalid bindings, session isolation and account switching. |
| SA-02 — Maximum INR reservation | Workflow 4 and all external task flows require qualified cost bound, atomic hierarchical cap reservation and one dispatch claim before transfer. Exercise price/FX/modality change, missing usage, overage suspension, duplicate settlement and unknown acceptance. |
| SA-03 — Object/database reconciliation | Workflow 2 covers all five failure scenarios and Workflow 9 deletion fencing/restore. Exercise object success without DB commit, worker loss after intent, promotion without publication, deletion during copy and delayed cleanup races. |
| SA-04 — Module dependency clarity | Sections 2 and 12 and every workflow use contract-based coordination and single ownership. Verify dependency graph/allowed fields and no direct foreign persistence writes or synchronous recursive module calls. |
| SA-05 — Deployment/recovery failure domains | This section and Workflow 9 specify durable vs unavailable capabilities and safe review/reopen after failures or restore. Inject individual and combined outages and observe authority, durable state, deletion/purge and rollback compatibility. |

No tests or technical feasibility results are claimed. Record revision, fixture, reviewer/role, observed outcome, failed cases and retests as required by ADR-015 and each product gate. Applicable MVP acceptance requires approved pilot inputs, supported formats/languages, access/educational equivalence, privacy, security, reliability and cost evidence.

## 14. Traceability

The following mappings use the authoritative [PRD](../product/PRD.md), [Scope](../product/SCOPE.md), [User Journeys](../product/USER_JOURNEYS.md) and [ADR register](ARCHITECTURE_DECISIONS.md). W1–W9 denote the numbered workflows in Sections 3–11, respectively. Cross-cutting Sections 2, 12 and 13 cover consistency, security/access rechecks, operational and recovery behavior. These are flow design relationships and required acceptance evidence, with no assertion of implementation or technical decision acceptance.

### 14.1 User journeys

| User journey | Relevant workflows | Required flow outcome |
| --- | --- | --- |
| UJ-01 — Registration and onboarding | W1, W8, W9 | Eligible identity, optional settings/consent, private library, recovery/sign-out and accessible privacy controls with revocation. |
| UJ-02 — PDF upload and processing | W2, W3, W8, W9 | One accepted private PDF and validated ordered page-linked content, explicit limitations, safe retry and deletion. |
| UJ-03 — PPT/PPTX processing | W2, W3, W8 | Separate genuine format feasibility, original slide references, supported usable topics, safe failures and recovery. |
| UJ-04 — Topic selection and lesson start | W3, W4, W5, W6, W8 | Usable objectives, optional independent diagnosis or unknown, structured accessible lesson, resumable position. |
| UJ-05 — In-lesson questions | W4, W8 | Current scoped context, grounded response/uncertainty, same position and safe pending/retry state. |
| UJ-06 — Source-grounded explanation | W2, W3, W4, W8, W9 | Original validated references and generated additions distinguished, unsupported details and revoked sources withheld. |
| UJ-07 — Assessment | W3, W5, W6, W8 | Objective-aligned usable items, independent attempt, confirmed single submission, skip/unsure, pending evaluation and accessible feedback. |
| UJ-08 — Assessment feedback | W5, W6, W8, W9 | Versioned rationale, uncertainty and source context, explicit invalidation, no deleted detailed feedback. |
| UJ-09 — Gap identification and reteaching | W4, W5, W6, W7, W8 | Tentative eligible gaps and learner-selected revision with fresh compatible assessment, recalculation and choice to decline. |
| UJ-10 — Learning progress | W5, W6, W7, W8, W9 | Completion independent of evidence, authorized history, both deletion choices, retired-summary isolation and unrelated evidence preserved. |
| UJ-11 — Blind learner/audio-first | W1–W9, especially W8 | Independent essential keyboard/screen-reader/audio/access mode tasks including notation, source limitations, assessment and privacy/recovery. |
| UJ-12 — Deaf learner/text and captions | W4–W8 | Complete text, independent transcript and verified synchronized caption route with sound off, equivalent question/feedback and progression. |
| UJ-13 — Hindi-preferring learner with English source | W3–W8 | English-source lesson/interaction/assessment/revision in Hindi or Hinglish with equivalent terminology, notation/objectives and references. |
| UJ-14 — Constrained connectivity and downloaded material | W1, W2, W4, W5, W6, W8, W9 | Text-first status/reconnect, confirmed position and attempts without duplication, standalone UTF-8 reading and local-copy/revocation boundary. |

### 14.2 Functional requirements (MVP)

| ID and product requirement | Flow and acceptance responsibility |
| --- | --- |
| FR-001 — Account access | W1 verifies adult identity, local session, recovery, sign-in/sign-out and denied invalid access. |
| FR-002 — Learner profile | W1 stores optional editable education/profile separately from evidence. W4 receives permitted context only. |
| FR-003 — Language preference | W1, W4, W8 preserve selected English/Hindi/Hinglish, lesson position and references across compatible changes. |
| FR-004 — Learning preferences | W1, W4, W7 use optional learner-paced explanation/detail/example choices without changing evidence. |
| FR-005 — Accessibility preferences | W1, W8 apply optional narration, readability and reduced-motion preferences without disability disclosure. |
| FR-006 — Privacy controls | W1, W9 confirm consent/request scope, exports, accessible reporting, independent summary and account removal/status. |
| FR-007 — PDF upload | W2 accepts supported text-bearing PDF, rejects scanned/protected/unusable details and processes original page references. |
| FR-008 — Presentation upload | W2, W3 require genuine binary PPT and PPTX independently validated, ordered slide locators and safe recovery. |
| FR-009 — Plain text upload | W2 verifies UTF-8 TXT, paragraph/section order and actionable encoding/empty-input failures. |
| FR-010 — File validation | W2 enforces permission, real type, safety and approved resource limits. All untrusted decoding/processing restricted. |
| FR-011 — Processing status | W2, W3 deliver durable queued/processing/ready/needs-attention/failed states and accessible recovery. |
| FR-012 — Material library | W2 and Section 12 support private owned list/open/rename, W9 both deletion choices and authorized status. |
| FR-013 — Error recovery | W2 recovers interrupted acceptance/processing with same logical identity and no duplicate ready material, no retry after deletion. |
| FR-014 — Ordered text extraction | W2 preserves ordered source text, readable notation and locations and withholds unvalidated segments. |
| FR-015 — Heading and topic identification | W2, W3 derive candidate headings and teachable topics with actual or labeled inferred provenance. |
| FR-016 — Concept identification | W2, W3 retain concepts, prerequisites and source spans and distinguish documented versus inferred suggestions. |
| FR-017 — Basic table extraction | W2, W8 preserve reliable header/row/column/value/unit associations and equivalent content. |
| FR-018 — Diagram and image handling | W2, W3, W8 describe only corroborated simple visual meaning and flag unsupported figures/limitations. |
| FR-019 — Source references | W2–W5, W8, W9 preserve original locators through transformations and immediately revoke deleted references. |
| FR-020 — Content quality validation | W2, W3 and W8 gate teachable objectives and assessments on validated source and accessible equivalents. |
| FR-021 — Standard learning representation | W3 retains required canonical fields, explicit dependencies and usable objectives. |
| FR-022 — Assessment blueprint | W3, W5, W6, W7 coordinate owner-specific blueprint/item/rubric suitability, roles and comparable fresh pairs. |
| FR-023 — CLO versioning | W3–W7, W9 preserve independent revision/compatibility and authorized historical context, remove all linked versions on deletion. |
| FR-024 — Topic selection and diagnosis | W3–W6 select usable topic, optional independent diagnostic or explicit unknown before relevant teaching. |
| FR-025 — Structured lesson | W4, W7, W8 publish accessible objective/prerequisite/concept steps, examples and learner-controlled resume. |
| FR-026 — Examples and analogies | W4, W7 validate source examples and identify generated analogies/limitations with notation preserved. |
| FR-027 — In-lesson conversation | W4 recovers distinct scoped questions/follow-ups, current authorized topic and preserved position while excluding other-owner/revoked context. |
| FR-028 — Multilingual teaching | W4, W8 preserve objective meaning, terminology, numerical values and locators across English, Hindi and Hinglish. |
| FR-029 — Grounding and uncertainty | W4, W5 publish verified source-based responses and feedback or explicit limitation, label supplementary explanation. |
| FR-030 — Misconception correction | W4, W5, W7 route accessible reports, validate respectful corrections and next steps against current evidence. |
| FR-031 — Formative assessment | W5, W7 issue MCQ, short-answer and conceptual questions, skip/unsure, one confirmed attempt, no forced timing and fresh objective-aligned prompts. |
| FR-032 — Answer evaluation | W5 uses deterministic MCQ key and compatible rubric evaluation, versioned score/uncertainty, corrections without duplicates. |
| FR-033 — Explanatory feedback | W5, W7, W8 preserve rationale, correction, references and accessible uncertainty/withdrawal while authorized. |
| FR-034 — Knowledge gaps | W6, W7 derive tentative active compatible evidence, insufficient-state and recalculation independent of assessment authority. |
| FR-035 — Adaptive teaching step | W6, W7 offer explainable learner-controlled revision, relevant teaching, optional fresh assessment or continue. |
| FR-036 — Assistive navigation | W8 applies across W1–W9 with independent keyboard, screen-reader, focus and status controls. |
| FR-037 — Text-to-speech | W4, W8 optional approved narration, controllable playback and independent text/verified pronunciation. |
| FR-038 — Text, captions and transcripts | W8 validates complete independent text/transcript and synchronized captions, no audio-only essential cue. |
| FR-039 — Readability and motion controls | W1, W4, W8 respect adjustable text/spacing, contrast, zoom/reflow, motion and focus without hiding essential tasks. |
| FR-040 — Visual and notation alternatives | W2, W3, W5, W8 verify usable equivalents and withhold dependent items where meaning/access insufficient. |
| FR-041 — Topic progress | W4–W7 match lesson end with following-assessment submit or finish, preserve independent completion and remove active progress on deletion. |
| FR-042 — Assessment history | W5, W6, W9 keep authorized detailed versioned attempts/uncertainty and permitted separate inactive summary only after explicit choice. |
| FR-043 — Concept mastery evidence | W6, W7 maintain conservative unknown/needs review/evidence of understanding with compatible supporting facts and recalculation. |
| FR-044 — Revision recommendations | W6, W7, W9 derive explainable current eligible recommendation, accept/dismiss and withdraw or recalculate after invalidation/deletion. |
| FR-045 — Downloaded lesson text | W8, W9 produce authorized standalone UTF-8 lesson with revision/locators, recover incomplete downloads, revoke product access and disclose existing local copies. |

FR-046–FR-049 remain **Post-MVP** (expanded document support/OCR, Learning Genome, Adaptive Teaching Engine and explain-back). FR-050–FR-056 remain **Advanced** (virtual teacher, interactive diagrams, simulations, multi-agent workflows, advanced interactive offline, regional language expansion and sign-language support). The [scope exclusions](../product/SCOPE.md#4-explicitly-excluded-functionality) remain unchanged. No OCR, complex unvalidated STEM visual inference, longitudinal profiling, forced learning path, autonomous web curriculum, live or institutional workflows, native apps or interactive offline scoring/sync are introduced.

### 14.3 Non-functional requirements

| ID and product requirement | Flow evidence obligation |
| --- | --- |
| NFR-001 — Accessibility quality | W8 across W1–W9, verify equivalent objective/assessment and real-user essential tasks plus applicable WCAG audit under PRD Section 15. |
| NFR-002 — Interactive responsiveness | W1, W2, W4, W5, W8 and Section 13 preserve bounded web, meaningful pending status and interactive budget. Verify approved device/network/load and existing proposed p95 navigation within 2 s, AI feedback within 2 s and reviewed tutor responses within provisional 30 s p95. |
| NFR-003 — Bandwidth and interruption tolerance | W2, W4, W5, W8 text-first, safe retry/reconnect, no duplicate attempts and previously downloaded text. Test approved network profile (proposal 400 kbps down, 150 ms RTT). |
| NFR-004 — Reliability and recoverability | W1–W7, W9 and Sections 2, 12–13 durable accepted actions, stable identity, worker/persistence/object failure handling, no lost authorized confirmed state or resurrected revoked data. |
| NFR-005 — Security and isolation | W1–W9 current learner/worker scope, private references, row/role isolation, no cross-owner access or exposed secrets. |
| NFR-006 — Data minimization and default privacy | W1, W4, W6, W8–W9 and Section 12 permitted/opt-in research, minimal transfer, private scope and no required disclosure. |
| NFR-007 — Retention, export and deletion | W1, W2, W5–W6, W8–W9 immediate denial, authorized export, history options, provider purge, Q-06 approved windows and restore reconciliation. |
| NFR-008 — Educational AI quality | W2–W8 validated dependency/citation/evaluation, multilingual reviewed content and item equivalence. Proposed at least 90% factual correctness and at least 90% rubric agreement, zero critical educational errors, fabricated references or questions depending on invalid content. |
| NFR-009 — AI and untrusted-content safety | W2, W4–W5, W9 and Section 12 isolated parser, scoped context, injection/leak prevention, protected held-back items and safe outputs. |
| NFR-010 — Learning data integrity | W3–W7, W9 and Section 12 immutable version context, independent completion, valid evidence, invalidation/recalculation, dedupe and lifecycle protection. |
| NFR-011 — Multilingual quality | W3–W8 and reviewer fixtures for equivalent instructional objectives/notation/references, accessibility across all three language modes. |
| NFR-012 — Operational visibility | W2, W4, W5, W9 and Sections 12–13 opaque operation metrics, failure/status, cost, uncertainty and deletion/recovery evidence without learner payloads or secrets. |
| NFR-013 — AI cost control | W4 shared reservation for each applicable external task in W2–W8, W6 separate cost metrics including failed/retried operations, late usage and cap suspension. |
| NFR-014 — Maintainability and capability boundaries | W1–W9 and Sections 2, 12 single authority, application-coordinated contracts, versioned facts and no direct foreign writes or cyclic imports. |
| NFR-015 — Device and assistive capability | W8 across applicable journeys, approved desktop/mobile/browser/AT matrix and real-user independent essential tasks. |
| NFR-016 — Usability and recovery | W1–W9 and Section 13 readable durable status, understandable unsupported-source/retry/deletion choices and consistent navigation with actual-user retests. |

Numeric operational and validation thresholds above are existing provisional product targets awaiting approved conditions. Preserve the actual [PRD release gates](../product/PRD.md#20-mvp-acceptance-criteria), including review of all MVP functional and NFR obligations, independent presentation spikes and real-user validation. No new acceptance thresholds are established.

### 14.4 Architecture decisions

| ADR | Relevant flow relationship |
| --- | --- |
| ADR-001 — Application structure | Sections 2, 12–13 and W2/W4/W5 separate bounded web requests from durable workers in one modular release. |
| ADR-002 — Domain ownership | W1–W9 and Section 12 specify single authoritative writers, coordinated contracts and independently derived projections. |
| ADR-003 — Web experience | W1, W4–W8 and W9 deliver accessible text/session/status/controls, independent response and recovery. |
| ADR-004 — Application runtime | Section 2 and W1–W9 use common proposed FastAPI and worker application use-case contracts with bounded long work. |
| ADR-005 — Transactional persistence | Sections 2, 12, W2/W5/W9 protect owner transactions, durable intent, idempotency and current revocation. |
| ADR-006 — Durable dispatch | W2–W5, W8–W9 and Sections 12–13 use proposed PostgreSQL jobs/outbox, current lease, fenced unique publication, bounded/fair dispatch and replay. |
| ADR-007 — Private file access | W2, W8, W9 and Section 12 private staged bytes, committed references only, authorized reads, stale-link denial, orphan reconciliation. |
| ADR-008 — Document formats | W2/W3 preserve supported PDF/PPT/PPTX/TXT, isolated parser, independent presentation fidelity/limits. |
| ADR-009 — Learning content and provenance | W2–W8, W9 and Section 12 track original locators and independent revision compatibility/withdrawal. |
| ADR-010 — Retrieval baseline | W4 requires four-way comparative multilingual retrieval under authorized evidence scope. |
| ADR-011 — AI execution | W4 shared model-independent task adapters, structured validation and outcome/charge controls used across extraction, learning, evaluation and modalities. |
| ADR-012 — Accounts and authorization | W1 and W9 define local verified identity/session/role/scope and lifecycle enforcement across protected flows. |
| ADR-013 — Revocation and retention | W2, W5, W6, W8–W9 and Sections 12–13 enforce immediate denial, optional summaries, purge and independent record. |
| ADR-014 — Accessible modalities | W8 across every workflow validates objective equivalence, independent text, captions/transcript and accessible assessment. |
| ADR-015 — Verification strategy | Section 13.1 and W1–W9 specify owner/contract tests, qualified corpora, real-user access and learning-pair evidence before claims. |
| ADR-016 — Runtime packaging | W2 and Section 13 keep restricted parser/converter execution distinct from privileged web/worker role and validate safe cleanup. Proposed OCI packaging remains subject to isolation proof. |
| ADR-017 — Hosting and monitoring | Sections 12–13 specify minimized signals, failure domains and recovery/cost evidence. Provider or host remains open. |
| ADR-018 — Dedicated broker and cache (deferred) | W2, Section 2 and Section 13 retain PostgreSQL-backed jobs and protected fairness/operational evaluation. Reconsider broker/cache only after measured contention and approved evidence. |
| ADR-019 — Embeddings and vector index (deferred) | W4 requires comparative evaluation without committing optional vector deployment. |
| ADR-020 — Independent services (deferred) | Sections 1–2 and 12 retain single release and app-coordinated ownership. Any extraction requires separate measured justification and review. |
| ADR-021 — Vendor commitments (deferred) | W1, W4, W8–W9 and Section 13 require qualified providers/terms and explicit approval before transfer, including fallback, processor removal and recovery. |
| ADR-022 — Evidence eligibility and withdrawal | W5–W7 and W9 separate assessment facts, FR-041 progress, eligibility, invalidation and recalculation. |
| ADR-023 — AI spending authority | W4 SA-02 and W6 cost measures apply shared atomic INR reservation, bounded dispatch and uncertain-charge settlement across all external tasks. |
| ADR-024 — Disaster recovery and rollback | W9 and Section 13 define independent revocation history, isolated restore, compatibility and authorized reopening. |

All status, review constraints and acceptance evidence in the [ADR register](ARCHITECTURE_DECISIONS.md#architecture-decision-register) remain authoritative. Related and review-input references are as defined there. No new ADR acceptance, approval of vendor, parser, model, queue technology, numeric cap or recovery guarantee is established by a workflow mapping.

## 15. Open decisions and downstream handoffs

The product owner approves pilot inputs, thresholds and scope changes. Domain owners and assigned reviewer/operations roles provide evidence. Responsible individuals still need designation where unspecified. The [original PRD open questions](../product/PRD.md#23-open-product-questions) remain open and affect the following downstream boundaries.

| Question | Decision and evidence pending | Affected later design and handoff |
| --- | --- | --- |
| Q-01 — STEM subjects/course levels/corpus | Product owner and STEM reviewers approve permitted source topics, teaching depth, source/assessment reference corpus and measurement stimuli. | Database design needs objective/source revision/provenance relations. API contracts and async processing need permitted input/quality/status scope. AI qualification/retrieval and accessibility reviews use common corpus. |
| Q-02 — File and processing limits/presentation spike | Product owner with Document Intelligence and operations. Evidence: true format fixtures, file/page/slide ceilings, resource limits, quotas, processing spike/time/cost and safe failure evidence, queue candidates and admitted workload. | Database intent and revision relationships, API upload constraints/status, asynchronous claim/retry/admission and restricted runtime, security input limits and deployment capacity. Actual values remain unapproved. |
| Q-03 — Languages/scripts/voices | Product owner with Teaching, Accessibility and bilingual reviewers. Evidence: terminology treatment, supported English/Hindi/Hinglish script and pronunciation, equivalent translation/notation/caption evidence and cross-language retrieval. | Database representation/version/link relationships, API language and modality results, durable narration/translation tasks and provider usage/terms, accessible UI and assessment equivalence. |
| Q-04 — Adult eligibility, account recovery/shared device | Product owner with Identity and security reviewer. Evidence: approved verification/recovery, OIDC choice, registered issuer/client/redirect, session/CSRF and shared-device safeguards. | Security specification details token/session/revocation and account link threats. Database identity/session authority and API auth/recovery contracts follow after approved design. No vendor commitment. |
| Q-05 — Quality, pilot outcome and cost budgets | Product owner, budget/operations owner, Assessment/Evidence and expert reviewers. Evidence: comparable items, rubric and measurement thresholds/sample, qualified task output/model/rates, bounded usage and FX assumptions, all cap values and workload/quality evidence. | Database provenance/measurement and spending ledger invariants, API pending/uncertain/eligibility and recommendation states, async reservation/replay/settlement, AI model qualification and deployment spend. |
| Q-06 — Retention, privacy and processing terms | Product owner, security/privacy review and assigned operations owner. Evidence: approved retention/history/export/request/research terms, proposed 30/90 days, processor deletion/backup proof, independent revocation coverage, approved region/processing/support access and recovery objectives. | Security/trust and restoration controls, database deletion/independent history/lifecycle dependencies, API access-safe confirmation and privacy status, async purge/charge reconciliation and deployment/recovery authorization. |
| Q-07 — Access/device/network matrix | Product owner, Accessibility and real-user reviewers. Evidence: named configurations/modalities/languages, independent participant tasks, reviewed notation/captions, constrained-network and timing/coverage evidence. | Database representation/revision and allowed evidence metadata, API status/control/content shape, security shared-device behavior, async accessible status and text fallback, browser/accessibility acceptance. |
| Q-08 — Disputes, review and correction | Product owner and authorized domain reviewers to be assigned. Evidence: scope/minimized access, report route, disputed source/rubric/evaluation handling and corrected outcome evidence. | Security review authority, database invalidation/revision history, API correction/status, asynchronous revalidation and stale-result rejection. Domain authority remains unchanged. |
| Q-09 — Supported visual/notation complexity and validation owner | Product owner, STEM/accessibility reviewer and source-validation owner to be assigned. Evidence: verified boundaries, reference fixtures, limitation categories and escalation. | Database ordered spans, locator/dependency/quality model, API quality and ineligible objective status, async extraction/validation, accessibility/AI meaning review and parser isolation. |
| Q-10 — Post-MVP priorities | Product owner after separate MVP evidence review and later release definition. | Future design only, with approved scope changes and ADR review. FR-046–FR-056 remain outside this MVP. |

### 15.1 Downstream deliverables

| Handoff | Data-flow inputs to preserve | Detail to be resolved later |
| --- | --- | --- |
| `ASYNC_PROCESSING.md` | Acceptance/claim/dispatch/publication/fact identities, owner transactions, PostgreSQL-backed durable intent, cancellation/revocation fencing, queue fairness and resource ceilings, maximum INR reservation, unknown external outcome and object reconciliation. | Detailed operation/job states, transitions, ownership, admission and work classes, leases, retry/backoff/replay, terminal and pending status mappings, cancellation and reconciliation/recovery flows. Numerical timeouts, retry counts, capacity and library choices need approved evidence. |
| Security and trust-boundary specification | SA-01 sign-in/session profile, current product scope and least privilege, restricted parser, external AI minimization/reservation, private object/read/publication controls, retained-summary field allowlist, independent revocation and recovery authorization. | Threat/control analysis, concrete authentication/authorization and session choices, key/secret protection, CSRF and shared-device controls, resource/provider access, review and deletion/restore security tests. Provider, retention and recovery approvals remain pending. |
| Phase 3.3 — Database Design | Authoritative versus derived owner records, operation/fact/claim/billing attempt identities, source/artifact/attempt/rubric/evaluation/representation revisions, blueprint references, independent progress and eligibility, logical transaction/fencing, purge/provenance and immutable history. | Physical model, constraints, indexing, transaction/concurrency implementation, policy/row scope and migration compatibility, storage/reference and revocation/restore relationships. No physical schema or table names defined here. |
| Phase 3.4 — API Design | Browser/use case interactions, authorized resource/operation context, version requirements, submitted versus evaluated or ready results, recoverable failure/pending/unknown status, privacy confirmation and accessible alternatives/export ownership. | Concrete endpoints, request/response DTOs, transport/session mechanisms, idempotency/version/error contracts and status exposure. Preserve the application/domain ownership and verified references. No endpoint path or wire schema defined here. |

Future deliverables must preserve all current product and architecture authority, resolve documented open decisions through the approved review process, and record implementation evidence separately. The data-flow specification is a design proposal. It does not establish selected providers, qualified technical feasibility, observed learning effectiveness, accessibility conformance, executed failure tests or demonstrated provider deletion capability.
