# MyTeacher AI architecture principles

Phase 3.1 · Proposal for product-owner review

## Starting point

At e353c5f3255aa44502cf359da7a38a16421a2e4d the seven tracked files comprise README.md, CONTRIBUTING.md, .gitignore and four product documents. There is no application source, test harness, dependency manifest, lockfile, database, container or deployment configuration. Ignore patterns for Python and Node convey no technology selection. During the original reconnaissance the clean branch docs/architecture-foundation matched its local origin tracking reference. Local main was at 55c0d12 with origin/main marked gone in local metadata. That tracking snapshot predates synchronization. Phase 3.1 corrections are on docs/system-architecture at the same baseline, with the architecture drafts still untracked.

The [PRD](../product/PRD.md) defines behaviour and the [scope matrix](../product/SCOPE.md) assigns releases. The [personas](../product/PERSONAS.md) are hypotheses and the [journeys](../product/USER_JOURNEYS.md) supply scenarios. All 45 MVP functional and 16 non-functional requirements remain release obligations. FR-046–FR-056 remain future work. The [technology evaluation](TECH_STACK_EVALUATION.md) and [decision register](ARCHITECTURE_DECISIONS.md) propose means of meeting those obligations. Product approval does not establish technical feasibility.

## Design principles

| Principle | Consequence for the learning experience |
| --- | --- |
| Modularity | Keep extraction, teaching, scoring and evidence independently replaceable so a parser change cannot silently change prior grades. |
| Separation of concerns | Each module owns its rules and writes. A tutor may request an assessment, while only Assessment determines the result. |
| Accessibility by design | Make validated text, meaningful order, language, controls and equivalent notation intrinsic to every lesson and item. A learner can complete the cycle without sound or sight-dependent controls. |
| Security and privacy by design | Scope work to the authenticated learner and permitted purpose throughout processing. Minimize provider context and make deletion override ongoing work. |
| Source traceability | Preserve revision, page, slide or paragraph and evidence spans across translation, explanation and scoring so a learner can verify a claim. |
| Reliable asynchronous processing | Separate slow extraction and generation from interactive navigation. Durable work status lets a learner leave and resume on a constrained connection. |
| Versioned learning content | Pin attempts to the source, CLO schema and revision, objective, item and rubric used. Reprocessing must preserve the meaning of authorized history. |
| AI provider abstraction | Describe the educational task, expected output, language and budget at the module boundary. Evaluate replacements against the same fixtures. |
| Cost observability | Attribute resource use to an operation and learning outcome, including unsuccessful work, so inexpensive completion cannot mask expensive retries. |
| Testability | Use reviewed multilingual fixtures, simulated failures and real-user tasks to distinguish factual, assessment and access failures. |
| Maintainability | Prefer one release train and explicit module contracts. Keep provider and storage details out of instructional rules. |
| Graceful recovery | Keep authorized confirmed work, announce limitations, offer retry or replacement and prevent speculative content from becoming learning evidence. |

## Capability ownership

The proposed backend has six domain modules. Accessibility is a seventh, cross-cutting capability with shared components and acceptance tests. Each domain remains responsible for the meaning of its accessible output.

| Capability | Owns and provides | Boundary and primary requirements |
| --- | --- | --- |
| Identity & Learner Management | Adult eligibility, account mapping, sessions, optional profile, language, learning and access preferences, consent, export and deletion coordination | Supplies actor and permissions. Preferences never establish knowledge. FR-001–FR-006 |
| Document Intelligence | Private library, intake, status, retries, source revisions, ordered segments, visual quality and locators | Publishes validated evidence and limitations. No teaching or scoring decisions. FR-007–FR-020 |
| Canonical Learning Object Engine | Versioned topics, objectives, prerequisites, explanations, examples, glossary, validated dependencies and blueprint | Owns readiness and compatibility. Assessment supplies item and rubric expertise. FR-021–FR-023 |
| AI Teaching Engine | Topic flow, lesson position, contextual questions, examples, citations, correction and targeted reteaching | Requests diagnosis and reads eligible evidence. Cannot award scores or select a new provider independently. FR-024–FR-030, FR-035, FR-041 |
| Assessment Engine | Diagnostic, formative and fresh items, keys, rubric evaluation, uncertainty, feedback and detailed attempt history | Returns versioned results and invalidations. Keeps unseen items away from tutor context. FR-031–FR-033, FR-042 |
| Learning Evidence Engine | Valid observations, tentative gaps, concept states, progress summaries and explainable revision suggestions | Rebuilds dependent states after invalidation or removal. Owns no raw source files. FR-034–FR-035, FR-041–FR-044 |
| Accessibility Layer | Shared semantics, language marking, adjustable presentation, narration, captions, transcripts, equivalent text and static lesson export | Consumes verified content. Teaching assembles the lesson, Identity checks access and Document Intelligence supplies locators. FR-005, FR-036–FR-040, FR-045 |

Shared infrastructure provides policy enforcement, persistence, object access, job dispatch, provider adapters, limits and telemetry. Domain modules invoke these through narrow operations. Keep scoring, consent decisions, eligibility for assessment and interpretation of knowledge gaps in the owning modules. Route cross-module changes through explicit commands and versioned outcomes. Prohibit direct writes to another module’s records.

## Learning flow and execution boundaries

```mermaid
flowchart TD
    L["Learner using accessible web client"] --> A["Application with identity and ownership checks"]
    A --> D["Document Intelligence"]
    D --> W["Durable processing request"]
    W --> P["Worker runs isolated extraction"]
    P --> V{"Validated accessible objectives?"}
    V -->|None| R["Explain limitation and offer replacement"]
    V -->|Usable subset| C["Versioned CLO and blueprint"]
    C --> B["Optional independent diagnostic or unknown baseline"]
    B --> T["Teach and answer grounded questions"]
    T --> S["Present validated formative item"]
    S --> F["Assessment scores response and explains outcome"]
    F --> G{"Eligible observation?"}
    G -->|Yes| E["Evidence updates concept state"]
    G -->|No| H["Explain exclusion and offer accessible practice"]
    E -->|Accept revision| J["Targeted teaching"]
    J --> K["Present unseen comparable item"]
    K --> F
    E -->|Continue or decline| L
    H --> L
    R --> L
```

For UJ-01–UJ-06, authorize upload, acknowledge durable receipt, expose queued and processing states, and publish only independently usable objectives. Partial material displays needs attention, unavailable sections and reasons. If nothing is usable, offer safe retry or replacement. For UJ-07–UJ-10, obtain the optional independent diagnostic before teaching, offer questions, record the confirmed assessment once, then explain tentative gaps. A learner may decline revision. Targeted teaching leads to a fresh assessment through the same eligibility checks.

## Operational controls and failure cases

| Concern | Proposed control and proof before pilot |
| --- | --- |
| Multi-user isolation | Derive owner from the verified session. Recheck owner, revision and current access in every retrieval, job, citation, report, export and download. Deny cross-account and stale requests even with a valid object identifier. Test two learners with similar uploads and pooled connections. |
| Untrusted documents | Check permission, actual type, quota, expanded size and content. Quarantine before parsing. Restrict converter network, permissions, scratch space, CPU, memory and runtime. Disable macros and external references. Test protected, corrupt, misleading and resource-heavy files. |
| Prompt injection | Treat uploaded text and retrieved passages as untrusted evidence. Separate instructions from quotations, restrict context and grant the model no account or storage actions. Validate outputs independently. Test embedded directives and cross-account requests. [OWASP guidance](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html) |
| AI verification and provenance | Validate output structure, objective, language, values, units, source locator and passage support before publication. Resolve citations against authorized original spans. Label generated analogies, qualify insufficient evidence and withhold invalid items. Expert review measures factual and rubric agreement independently of structural validity. |
| Visual quality | Allow only corroborated simple visuals, tables and notation with equivalent text. Flag uncertain or unsupported details with location and reason. Withhold dependencies on complex STEM figures, handwriting and image-only formulas. Later errors invalidate related results and trigger recalculation. Test zero affected items across diagnosis, practice and reassessment. |
| Durable jobs | Record intent and initial status atomically. Claim briefly, lease during work, renew or reclaim expired work and require the current lease, ownership and revision before publishing. Deduplicate by owner, operation, material revision and processing version or confirmed attempt ID. Never merge distinct attempts. |
| Retries and partial failures | Retry transient failures with bounded backoff and jitter. Respect provider throttling. Reconcile unknown provider outcomes before repeat billing. Permanent failures surface an accessible reason. Exhausted retries enter failed or needs attention with explicit recovery. Test a crash before publication, duplicate delivery, orphan cleanup and deletion mid-job. |
| Limits and cost | Apply account, operation, concurrency and global spend limits. Atomically reserve maximum permitted cost against every applicable budget cap before dispatch through the shared spending authority in ADR-023. Cap context, output, file work and retries. Reuse only authorized version-compatible artifacts. At exhaustion preserve reading and confirmed work, explain delayed generation and offer retry when available. |
| Monitoring | Correlate requests and jobs with opaque IDs. Track queue age, failures, latency, throttles, cost, citation errors, uncertainty and purge deadlines. Alert on stalled work, budget breach and overdue deletion. Restrict access and retention. Exclude raw documents, prompts, answers, credentials and disability information from logs. |

### Deletion takes precedence

Follow [PRD Section 17](../product/PRD.md#data-lifecycle-and-deletion-policy). On confirmation revoke access immediately across content, search, exports, caches, provider context and pending work. Recheck before every publication. Remove all original and extracted content, CLO versions, generated artifacts and detailed attempts from active use. Suppress affected states until recalculated from surviving authorized evidence. Default to full history removal. Explicit consent permits only the specified inactive summary, separately deletable and excluded from tutoring, measurement and mastery. Account deletion revokes sessions and removes all summaries. Existing device copies remain learner-controlled.

Track physical purge separately across active copies, processors, temporary storage and old object versions. Q-06 proposes outer limits of 30 days for active copies and 90 days for backup expiry from confirmation. Restrict backups and reapply deletion records before reopening restored data. Test stale jobs and links, account and summary removal, restore and deadline evidence. Remove identifiable research pairs and recompute eligible measures. Limit exceptions to approved purposes and windows.

## Execution and trust rules

### Durable work and publication

Use at-least-once delivery for accepted work until a terminal outcome. Commit business intent and enqueue together or persist a transactional outbox for later dispatch. Acknowledge intake only after the private upload and intent are durable. Reconcile orphan uploads separately. A learner submission needs a stable operation identifier before the first send, including when the acknowledgement is lost. Distinct questions and attempts receive distinct identifiers even on the same material.

- Claim in a short transaction. Each claim advances a lease generation. Renew while active. On expiry reclaim safe work. An expired claimant cannot publish even if it later returns. Never hold the database lock during conversion or provider calls.
- Stage artifacts privately. In one transaction verify live owner, authorization, revision, cancellation state and current lease generation, enforce uniqueness of the logical result, record publication and its downstream intent, then acknowledge. Readers see only published authorized artifacts. A duplicate returns the existing outcome. Clean abandoned artifacts and deduplicate downstream effects.
- Before an external AI request, both web and worker execution must obtain a durable, all-or-nothing reservation from the [shared spending authority](TECH_STACK_EVALUATION.md#atomic-ai-budget-reservation). A failed or unresolved reservation blocks dispatch. Reuse the reservation identity for retries of the same reservation and reconcile possible provider acceptance before authorizing further billable attempts.
- Retry confirmed transient failures with capped exponential backoff, jitter and provider retry guidance within attempt, elapsed-time and spend ceilings. Reject permanent errors with accessible remediation. A timeout after dispatch or crash with a pending external call enters outcome unknown. Persist the operation reference before dispatch. Reconcile via provider status or documented idempotent replay. If neither is available, hold the reservation and require authorized review before any possible duplicate spend. Local publication guarantees cannot prevent external double billing.
- Cancellation prevents new claims and fences late results immediately. Request external cancellation where supported and reconcile residual charges independently. Deletion overrides all replay. Authorized replay of failed work checks permissions, version and budget again, records the reason and reuses the logical key. A changed input creates a new revision. Never replay a cancelled operation as a retry.
- Reserve capacity for purge and interactive assessment, rotate fairly among learners within each class and age waiting batch work to prevent starvation. Bound queued bytes, queued jobs, active conversions, database connections, provider concurrency and retries per learner and globally. Apply backpressure before accepting excess work. Approve limits through Q-02 and Q-05. Map internal waiting states to accessible processing status, unresolved cases to needs attention and exhausted work to failed. Keep request status separate from evidence.

### Identity and file processing

Map a validated OIDC issuer and subject pair uniquely to an opaque internal learner ID. Validate issuer, audience, signature, expiry and sign-in request binding. Concurrent first login resolves to one mapping. Never link by matching email alone. Require recent proof of both accounts and explicit confirmation to link an unused identity. Reject conflicting mappings and route disputes through verified recovery. Keep eligibility and consent local. Revocation ends affected application sessions, clears shared-device private state and requires explicit account selection on return. Explain any remaining provider session. Account deletion revokes all sessions and bindings and requests applicable provider-side removal. A later registration cannot restore old data.

Workers receive scoped learner, resource, purpose, operation and revision references without user tokens. Reauthorize at claim, before external transfer and at publication. Use non-owner runtime roles without row-policy bypass, transaction-scoped ownership cleared on pool reuse, and separate narrowly privileged maintenance access. Test cross-owner reads and writes through search, object access, exports, cached responses and stale jobs. Purge authority survives account revocation solely to remove data.

Quarantine uploads privately. Run **every** untrusted decoder, format probe, archive inspector, PDF parser, presentation converter and converted-output parser under restricted execution. Verify signatures and internal structure against declared format. Deny network and external references, macros, application secrets and ambient storage access. Use disposable per-job scratch space, read-only inputs and bounded output. Enforce CPU, memory, wall time, file count, nesting depth, expanded bytes and expansion ratio during processing. Terminate on excess and withhold output. Remove temporary files after success, failure, cancellation or timeout and sweep crash remnants. Test malformed and oversized fixtures as well as genuine formats. Only the authorized coordinator may promote validated output.

### Restore reconciliation

Keep a protected, independently recoverable record of deletion decisions outside the application backup rollback boundary. Retain minimal opaque scope, sequence, confirmation time, summary choice and purge status under Q-06. Preserve coverage through the lifetime of every restorable copy. Record durable revocation before acknowledging confirmation. If coordination fails, deny affected access until reconciled. Keep purge progress separate from the original decision.

Restore into isolation with sessions, serving, outbound calls and job consumers disabled. Verify deletion history completeness through the latest confirmed sequence, replay removals across restored stores, invalidate old credentials and queued work, rebuild indexes and inferences only from eligible survivors, then check for newer revocations before reopening. Missing history or failed checks block reopening. Test a backup predating material, summary and account deletion with an unrelated learner as control. Include research pairs, embeddings, logs containing personal data, object versions and temporary artifacts. Preserve later summary deletions and never reconstruct absent summaries from purged details.

Require processor terms for retention, training restrictions, deletion requests, backup handling and completion evidence before transfer. Track external requests to confirmation and escalate overdue or unverifiable removal. Reject incompatible providers. Immediate application denial cannot erase an already transferred copy. The proposed 30/90 calendar days both run from confirmation.

## Educational content lifecycle

### Provenance and compatibility

| Version boundary | Change and consequence |
| --- | --- |
| Source material revision | New file contents create a distinct origin. Retain original page, slide or paragraph and span mapping through conversion and translation. |
| Extraction revision | Pin parser, conversion and quality review to the source. Changed order, notation or facts trigger dependency review. |
| CLO schema version | Validate representation compatibility separately from educational equivalence. Block unsupported versions with recoverable status. |
| CLO content revision | Pin concept, objective, prerequisite and source dependencies. Meaning changes require renewed objective and blueprint validation. |
| Teaching artifact revision | Track CLO, locale, generated additions, task and presentation versions. Refresh affected alternatives and narration together. |
| Blueprint and item revisions | Pin objective, difficulty, exposure role, item wording, answer key and rubric revision. Revalidate changed forms before comparison. |
| Evaluation revision | Preserve original attempt, rubric, evaluator and correction lineage while authorized. Supersede disputed outcomes explicitly. |

Publish immutable revisions while authorized. Carry source locators and generated-content labels through each dependency. Permit reuse after a presentation-only change only when meaning, scoring and access equivalence are verified. Otherwise suppress affected outputs, regenerate and revalidate descendants. Preserve authorized historical context. Deletion takes precedence over all version retention.

### Assessment and inference

Teaching records position and lesson end. Assessment alone records submitted or explicitly finished assessments and evaluations. Under FR-041, Learning Evidence derives the product-level topic progress state from reaching the lesson end and submitting or explicitly finishing its following-lesson assessment. Diagnosis alone never completes a topic. Assessment uncertainty, skipped responses or invalid evaluations do not prevent completion when those two conditions are satisfied. Completion itself does not change concept evidence.

Evidence eligibility is an independent analytical state of each observation or result. Only eligible, active, authorized and compatible observations can support gap analysis, recommendations, concept evidence or learning measurement, subject to the additional matched-pair rules in PRD Section 19. Deduplicate observations by attempt, item and evaluation revision and reject stale outcomes superseded by correction or withdrawal.

Valid independent correct responses support understanding. Valid partial or incorrect answers may suggest gaps. Skips, uncertainty and inaccessible items cannot establish failure. Record access barriers separately. Withhold fresh prompts, keys and solutions from tutoring, retrieval, examples and feedback until the independent attempt. Check prior exposure including translations and near duplicates. Replace compromised items and exclude exposed retries from gain calculations. Practice may inform revision with its role visible.

On source correction, rubric dispute or accessibility defect, Assessment flags affected items, suspends disputed evidence pending review and withdraws invalid results. Learning Evidence immediately suppresses dependent gaps, recommendations and measurement pairs, recomputes from compatible surviving observations and shows unknown when support disappears. Invalid or withdrawn observations are excluded from eligible evidence calculations. Withdrawal alone does not reverse a recorded topic completion. Material deletion still removes active topic progress under FR-041 and the deletion policy, and unavailable content remains subject to the existing readiness rules. Keep invalidation explanations in authorized history. Test late duplicate scoring after invalidation and ensure it cannot reverse withdrawal.

Verify completion independently with diagnosis alone, lesson end without assessment submission or explicit finish, a submitted assessment with uncertain or skipped responses, and a result invalidated before or after completion. Only the FR-041 completion conditions determine whether an available authorized topic is completed. Confirm that ineligible results cannot change concept evidence or enter measurement pairs, and that material deletion removes active progress.

### Accessible content contract

Each artifact carries semantic order, language and script spans, heading structure, source references, notation with spoken signs, grouping and units, table headers, visual equivalents and limitations, narration readiness, transcript and caption alignment where audio exists, and objective-level assessment eligibility. Before publication the owning module and shared accessibility checks verify completeness and equivalent meaning. Block unsupported dependencies, flag limitations with locators, and publish only coherent independently usable objectives. A narration outage preserves equivalent text and accessible status. Revalidate changed translations and derivatives before reuse.

| Responsible capability | Required check |
| --- | --- |
| Identity | Independently usable sign-in, recovery, privacy and preference controls |
| Document Intelligence | Reading order, notation, visual quality, accessible progress and recovery messages |
| CLO | Each objective has validated evidence and an equivalent representation |
| Teaching | Language, explanation, example, playback and transcript preserve meaning |
| Assessment | Equivalent item and answer access without revealing solutions |
| Learning Evidence | Understandable uncertainty, feedback associations, history and recommendation rationale |
| Accessibility Layer | Shared validation, focus, magnification, captions, speech controls and readable static export |

Automated checks cover structure. Use expert-reviewed fixtures for educational equivalence and real-user sessions for independent completion under PRD Section 15. Missing evidence blocks the applicable release gate.

### Release evidence

- Exercise UJ-11–UJ-14 with real users, including keyboard-only, screen readers, magnification, muted captions and independent transcripts, narration failure, mathematical notation, multilingual switching and offline UTF-8 reading. Apply the full [accessibility gate](../product/PRD.md#real-user-accessibility-release-gate) across all journeys. Include a separate applicable WCAG audit.
- Evaluate [fresh matched pairs](../product/PRD.md#learning-effectiveness-measurement-protocol) using first independent responses, reviewed compatible rubrics and valid source versions. Report exclusions, including access barriers, uncertainty and deletion. Keep completion, learning change, correctness and AI cost per cycle and valid pair separate.
- Require repeatable failure and recovery tests plus release evidence for NFR-001–NFR-016. No product, provider or performance test has been executed in this proposal.
