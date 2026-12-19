# Technology stack evaluation

Phase 3.1 · Recommendations for review · No stack approved

The [product scope](../product/SCOPE.md) requires an accessible learning cycle, genuine PPT and PPTX handling, safe deletion and traceable assessment. The comparison assumes a small team, constrained pilot funding and unknown demand. Relative costs and productivity are engineering judgments. No measured throughput, provider quote or team skill inventory is available.

## Application architecture

| Criterion | A · Modular monolith, web process only | B · Microservices | C · Modular monolith with asynchronous workers |
| --- | --- | --- | --- |
| Development complexity | Lowest initial coordination, awkward long operations | Distributed contracts, consistency and testing | Shared domain code plus job lifecycle |
| Infrastructure cost | Fewest processes, web capacity tied up by file work | Multiple runtimes and network observability | Web and worker capacity, shared persistence |
| Deployment complexity | Single runtime | Multiple releases and compatibility windows | One backend release with two process roles and compatible queued work |
| Independent scaling | Replicate the whole application | Per service | Scale interactive and batch workloads separately, database shared |
| Reliability | Long parses compete with requests and restart recovery is difficult | Fault isolation possible, more partial network failures | Recoverable jobs and isolated conversion, shared database remains a failure domain |
| Team productivity | Fast iteration until processing complicates request handling | Ownership benefits require enough separate teams | Local module tests, one contract set, additional retry tests |
| Hackathon delivery | Fastest thin demo, risks incomplete recovery | Slowest path to end-to-end validation | Additional worker setup buys a credible upload-to-revision demonstration |
| Future migration | Modules portable if boundaries hold | Services independent, changes spanning services expensive | Extract measured bottlenecks behind existing contracts |

**Recommend C.** A presentation conversion can outlive a connection. Learners need durable status and safe retries while others read lessons. Separate job execution addresses that workload difference. One backend codebase keeps assessment, authorization and deletion coordination close. Reserve microservices for measured contention, isolation demands or independent team ownership. Revisit the broker first if job traffic interferes with learning records. Extract a service only when independent deployment has a demonstrated benefit and ownership, replay and deletion tests exist.

```mermaid
flowchart LR
    B["Accessible browser"] --> A["Web process"]
    subgraph R["One backend release"]
        A
        W["Worker process"]
    end
    A --> I["OIDC and application session checks"]
    A --> D["PostgreSQL and durable job intent"]
    W -->|Claim and publish| D
    A --> O["Private quarantine and authorized objects"]
    W --> O
    W --> X["Isolated probes, parsers and conversion"]
    X -->|Untrusted output| W
    A --> V["Scope, provenance and publication checks"]
    W --> V
    V --> G["Budgeted AI adapters"]
    G --> P["Approved external processors"]
    A --> M["Minimized metrics and logs"]
    W --> M
```

Keep navigation, permissions and confirmed writes short. Bound interactive tutor calls by time and spend, with explicit pending status for longer operations. Route extraction, preparation, slow evaluation and cleanup through durable work. Prioritize revocation and purge over speculative processing. See [failure controls](ARCHITECTURE_PRINCIPLES.md#operational-controls-and-failure-cases).

## Stack choices

Each row proposes an approach to an MVP obligation. Alternatives remain available until review. Timing refers to technical adoption. Deferring an optional tool preserves the product requirement.

| Area | Recommendation and timing | Alternatives and rationale | Operating cost and principal risk |
| --- | --- | --- | --- |
| 1. Frontend framework | React with Vite, static web build for MVP | Vue or server-rendered templates. React suits stateful lessons, audio controls and accessible reusable interactions. Avoid a second web server solely for rendering. | Static hosting and build time. JavaScript download and focus loss during navigation require low-bandwidth and keyboard tests. |
| 2. Frontend language | Strict TypeScript for MVP | JavaScript has lower setup effort. Typed states help separate pending, uncertain, invalid and deleted records. | Build and training effort. Validate runtime responses independently of types. |
| 3. UI and styling | Semantic HTML and CSS Modules with a small shared control set for MVP | Tailwind or a component suite may accelerate layouts. Native controls simplify keyboard and reading order review. | Manual testing and custom complex controls cost time. Validate Devanagari, zoom, focus, reduced motion and equivalent notation. |
| 4. Backend | Python with FastAPI for MVP | Django offers integrated account and admin features. Node with NestJS shares a language with the client. Python keeps parsing and teaching evaluation in one runtime family. | Web and worker compute, extra integration for identity and jobs. CPU-heavy parsing can starve request handling. [FastAPI guidance](https://fastapi.tiangolo.com/tutorial/background-tasks/) |
| 5. Database | PostgreSQL for MVP | SQLite suits local experiments, MySQL is viable. Transactions across attempts, work intent and revocation plus row policies favor PostgreSQL. | Managed instance, storage, backup and connections. Isolate job load and test non-owner roles because owners can bypass policies. [PostgreSQL policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) |
| 6. ORM and migrations | SQLAlchemy and Alembic for MVP | Explicit SQL or Django ORM. Use transaction boundaries shared by web and worker and review migration changes independently. | Maintenance and rehearsal time. Generated migrations require human review for version compatibility and history loss. |
| 7. Background jobs | PostgreSQL-backed durable jobs with a Python worker for MVP. Evaluate a maintained queue library before adoption. | In-process callbacks risk interruption. Celery with a broker adds another service. Short claims with SKIP LOCKED fit queue consumption. | Polling, stale leases and table growth consume database resources. Require atomic enqueue, deduplication, retry and crash recovery tests. [PostgreSQL locking](https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE) |
| 8. Cache and broker | Use database-backed limits, jobs and authorized artifact reuse in MVP. Defer Redis and a dedicated broker. | Redis for shared transient counters or RabbitMQ with Celery if measured contention warrants them. | Avoid another resident service initially. Watch database lock waits, queue age and purge lag. Cache keys alone cannot establish authority. |
| 9. Documents and objects | Private S3-compatible storage with application-authorized reads for MVP | Local disk complicates multi-process recovery. Database blobs grow backups. Objects suit original files, media and exports. | Storage, requests, reads through the application, egress and old versions. A bearer link can outlive revocation. Check access per request and restrict direct reads. [S3 signed URL guidance](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html) |
| 10. Parsing | UTF-8 validation, pypdf plus pdfplumber for table/layout evaluation, python-pptx for PPTX and isolated LibreOffice conversion for legacy PPT. MVP conditional on fidelity. | Apache POI for direct legacy parsing or a reviewed managed parser. Python-first tools reduce runtime diversity, conversion may distort content. | CPU, memory, isolation, patching and fixture review. Managed extraction adds per-file fees and data processing review. See spike below. |
| 11. Retrieval and embeddings | Require four-way multilingual evaluation now. Use scoped spans and objective links throughout. Select the simplest passing retrieval approach for MVP. | PostgreSQL with pgvector before a separate vector service if vector deployment is justified. | Lexical search needs indexing and bilingual evaluation. Embeddings add inference, storage, reindexing and purge work. Test filtered recall, authorization and citation fidelity. [pgvector](https://github.com/pgvector/pgvector) |
| 12. LLM abstraction | Small internal task interfaces with one approved hosted model adapter in MVP. Vendor open. | Provider SDK throughout the product couples rules to one service. A gateway or local model adds operation and evaluation burden. | Token, retry, translation and speech costs. Validate task output, provider retention, quality and timeout handling. Require separate approval before fallback or content transfer. |
| 13. Identity and authorization | Managed OpenID Connect login with application-controlled sessions and owner checks for MVP | Django authentication or self-hosted identity service. Delegate recovery and authentication, retain eligibility, resource decisions and session revocation locally. | Account, verification message and support charges. Test accessible recovery, account deletion, shared-device logout and cross-owner denial. |
| 14. Testing | pytest with real PostgreSQL integration fixtures, Vitest with Testing Library, Playwright and axe plus moderated real-user and educator review for MVP | Browser-only tests miss worker failures. Manual-only checks impede repeatability. | Test infrastructure, participant support and expert time. Automated checks cover a subset of accessibility issues. [Playwright guidance](https://playwright.dev/docs/accessibility-testing) |
| 15. Containerization | Docker-compatible OCI images for pilot reproducibility, separate converter isolation. Defer orchestration clusters. | Native development environments are lighter but invite parser drift. Kubernetes introduces control-plane work. | Builds, registry, scanning and patching. A container alone is insufficient isolation for untrusted input. |
| 16. Deployment and observability | MVP single India region, managed PostgreSQL and private objects, small VM for web and supervised worker with resource limits. OpenTelemetry instrumentation, structured logs and alerts. Host open. | Managed container web and worker hosting reduces patch work. Compare separate billing for continuous consumers. | Baseline VM and database spend, recovery burden and single-host downtime. Monitor queue age, failures, latency, costs and deletion deadlines. Measure demand before adding replicas. |

### Feasibility and acceptance dependencies

**Documents.** Test genuine binary PPT separately from PPTX. LibreOffice lists a legacy filter and python-pptx targets the modern format. Conversion must retain the original slide mapping. For PDFs verify page order, symbols and tables, and reject scanned-only material. OCR remains future scope. [LibreOffice filters](https://help.libreoffice.org/latest/en-US/text/shared/guide/convertfilters.html) · [python-pptx](https://python-pptx.readthedocs.io/en/latest/) · [pypdf extraction limits](https://pypdf.readthedocs.io/en/stable/user/extract-text.html)

Use at least three genuine positive and two adverse files per presentation format. Require every reference topic, at least one usable topic per positive file, correct order and locators, all essential content for agreed objectives, zero critical meaning errors or unsupported dependencies, safe adverse outcomes and approved processing limits. Retry transient failures or request a supported export. Failure of either format blocks FR-008 until corrected or formally rescoped. [Spike criteria](../product/PRD.md#legacy-ppt-and-pptx-feasibility-spike)

**Accessible teaching.** Evaluate a narration adapter returning audio with segment timing derived from the validated lesson text. Use that text for independent transcripts and synchronized captions. Compare timed synthesis against browser speech on each approved configuration. Check English, Hindi and Hinglish pronunciation, units, controllable playback, screen-reader coexistence and muted operation. Provider selection depends on cost, retention and timing evidence. Keep static UTF-8 downloads independent of audio.

### Mandatory retrieval comparison

Before selecting the MVP path, compare all four methods on the same permitted, held-out source revisions and reviewed query-to-span judgments. Freeze the candidate scope, cutoff K and quality, latency and INR ceilings before evaluation under Q-01, Q-03 and Q-05. Use approved test data and processing terms. No infrastructure choice follows from the existence of a benchmark plan.

| Candidate | Benefit to test | Failure or incremental cost |
| --- | --- | --- |
| Lexical with glossary | Exact terminology, symbols and formula matches | Missed paraphrases and spelling variants |
| Translated lexical | Normalize transliteration and translate toward source language while retaining original terms | Translation latency, altered units and lost negation |
| Multilingual vector | Semantic alignment across scripts and paraphrases | Embedding cost, filtered recall, version changes and erasure |
| Hybrid | Fuse lexical and vector ranks with deduplication by original span | Additional ranking work and conflicting evidence |

Include English, Hindi in Devanagari, Romanized Hinglish, code-switching, spelling variants, paraphrases, ambiguous terms, equations and negative questions with no answer. Cover English-source teaching across all modes plus supported Hindi and mixed sources. Include near-identical other-owner content and revoked revisions. Filter by learner, material, objective and authorization before ranking and recheck at use. Preserve original locators through translation.

Report recall@K as relevant spans retrieved divided by judged relevant spans, mean reciprocal rank of the first supporting result with zero on misses, supported citations divided by reviewed citations, and correct abstentions divided by negative queries. Report answerable-query coverage to detect excessive refusals. Break out per-language and per-script counts, p95 latency, INR per query including indexing amortization and retry cost. Require zero unauthorized or revoked results and no unsupported source assertions on acceptance fixtures. Reject any method failing a required slice. If none pass, revisit extraction and retrieval before release. Compare exact scoped vector search with approximate indexing only if justified by measured scale. [pgvector](https://github.com/pgvector/pgvector)

### AI task contracts

Use a shared envelope with authorized purpose and revision, task and output schema versions, provider and model identifier, prompt or template version where applicable, locale, operation ID, deadline, budget, usage and outcome. For external calls, include the billing attempt identity and committed reservation reference from the [shared spending authority](#atomic-ai-budget-reservation). Track versions on artifacts without logging private payloads. Keep deterministic operations local where possible.

| Task | Permitted input and required output | Reject or qualify when |
| --- | --- | --- |
| Extraction | Authorized segments to ordered spans, original locators, quality and uncertainty | Source mapping or technical fidelity fails. AI cannot fill missing figures as fact. |
| CLO generation | Validated spans to versioned objectives, concepts, explanations, glossary and blueprint dependencies | Missing evidence, invalid schema or inaccessible objective |
| Tutoring | Current objective, eligible context and authorized passages to explanation, citations, labelled additions and uncertainty | Unsupported claims, incorrect units or disclosure of held-back items |
| Assessment | Separate item creation from scoring. Use validated blueprint and controlled exposure for items, response plus key or rubric for evaluation. Return outcome, rationale and uncertainty. | Invalid mapping, leaked solution or ambiguous grading. Score MCQs deterministically. |
| Translation | Validated text and terminology to language-tagged equivalent spans retaining locators | Changed meaning, notation, units or assessment difficulty |
| Narration | Approved text and pronunciation cues to audio, segment timing and transcript mapping | Missing or mistimed captions or meaning-changing speech. Preserve independent text. |

Validate structure, ownership, cited passage support, numerical consistency, educational correctness and the accessible content contract before publication. Escalate ambiguous cases under Q-08. Compare model candidates per task on held-out multilingual examples for factual accuracy, rubric agreement, coverage, refusals, structured failures, latency and total spend. Apply NFR-008 separately to factual correctness and scoring agreement. Requalify model or prompt changes before promotion. A single primary provider is preferred only where each assigned task passes.

A refusal yields a clear limitation. Suppress malformed output and retry only within policy. During outages preserve validated content and defer unavailable operations visibly. Distinguish confirmed pre-dispatch timeouts from possible external acceptance. Follow [durable work rules](ARCHITECTURE_PRINCIPLES.md#durable-work-and-publication) for unknown outcomes. No automatic transfer to an unapproved fallback.

### Queue candidates and failure tests

The following Python projects have published 2026 releases. Confirm current maintenance, security response, compatible versions and upgrade path at selection. Neither library has been exercised here.

| Candidate | Evaluation position | Required proof |
| --- | --- | --- |
| [Procrastinate](https://pypi.org/project/procrastinate/) | PostgreSQL task framework candidate. Its maintainer recruitment notice warrants continuity review. | Confirm transaction integration with the chosen SQLAlchemy driver, retry controls, crash recovery and maintenance coverage. |
| [PGQueuer](https://pypi.org/project/pgqueuer/) | Compare its asynchronous PostgreSQL driver approach and executor retry options. | Verify shared transaction or outbox, pool usage, lease expiry, shutdown and replay after worker loss. |
| Custom SQL claims | Gives direct control but adds ownership of scheduling, recovery and upgrades. | Consider only if the libraries fail mandatory semantics and maintenance effort is justified. |
| Managed lightweight queue | Reduces broker administration. Adds transfer terms, delivery coordination and per-operation charges. | Verify transactional outbox, duplicate handling, visibility renewal and regional availability. |
| Celery with Redis or RabbitMQ | Evaluate when routing or contention justifies separate operations. Redis visibility settings affect redelivery. | Demonstrate recovery for long jobs, message durability, cancellation and broker outage. [Celery guidance](https://docs.celeryq.dev/en/stable/getting-started/backends-and-brokers/redis.html) |

For each shortlisted option test concurrent claims, lost acknowledgements, lease expiry, worker termination before and after provider acceptance, rollback of enqueue, stale publication, purge during retry and a burst from one learner alongside another learner’s assessment. Record queue age by class, throughput, lock waits, connection use, cleanup growth, duplicates, unresolved charges and time to recovery. Require one logical result, no stale resurrection and bounded progress for competing learners. Prefer the lowest operational burden satisfying these guarantees.

### Recovery and rollback

Propose zero loss of acknowledged assessments, deletion decisions and consent changes during process restart. For host or regional disaster, agree recovery point (maximum data loss) and recovery time (maximum outage) by class before hosting approval. Require no revival of deleted records in every scenario. Prioritize policy enforcement and authoritative records, then authorized reading and assessment, then rebuildable indexes and media. Set backup and log capture intervals from approved recovery points and test elapsed restore time against approved objectives. A single host cannot promise continuous availability.

Assign an operations owner for alerts, restoration and rollback. On critical isolation, scoring or migration regression stop affected publication and drain incompatible jobs. Revert to the last compatible application, model and prompt versions only after checking schema, artifact and queued-payload compatibility. Prefer forward repair for irreversible changes. Reconcile revocations and outstanding calls before resuming. Rehearse host loss and a pre-deletion backup restore, recording achieved recovery points, elapsed time, surviving attempts and zero revived access.

```mermaid
flowchart TD
    A["Isolated restore with workers stopped"] --> B{"Independent deletion history complete?"}
    B -->|No| C["Keep closed and escalate"]
    B -->|Yes| D["Apply revocations and rebuild eligible state"]
    D --> E{"Latest decisions applied and checks pass?"}
    E -->|No| C
    E -->|Yes| F["Resume authorized reads and safe jobs"]
```


## India pilot cost review

Attribute spend to opaque operation, task, provider, model, attempt and billing window. Convert charges using recorded currency and dated FX rates, separating taxes, shared fixed costs and credits. Alert the named budget owner on variance or approaching ceilings. At a hard limit pause new discretionary generation and retries, retain authorized text and confirmed work, and protect access controls and purge capacity. An inaccessible fallback cannot satisfy a release gate.

### Atomic AI budget reservation

ADR-023 proposes one spending authority shared by web and worker execution. Before an external AI request is dispatched, atomically reserve its maximum permitted INR cost against every applicable cap, including operation, learner and pilot cohort caps and any other approved limits. Bound the request by the reserved cost using permitted usage ceilings and recorded rates. At admission, settled charges plus outstanding reservations (including uncertain charges) plus the new maximum must fit within each applicable cap. The same reservation counts against each applicable cap without being counted as multiple expenditures in cohort reporting.

- Use one short transaction to check all applicable cap balances, create or recover the unique reservation for the billing attempt, and commit all balance changes together. Compare transactional row locking with consistent cap ordering against atomic conditional updates that test the remaining balance of each cap inside the same transaction. Either approach must serialize competing admissions and accounting changes on shared caps. A conditional update failure, deadlock, transaction error or insufficient balance rolls back the whole reservation. No external request may be dispatched until a successful committed reservation is confirmed. Select the mechanism after contention and failure evaluation with the proposed transactional persistence.
- Reservation retries use the same billing attempt identity. A replay returns the existing reservation and cannot consume capacity again. Reject reuse of that identity for different request terms or cap scopes. Resolve an ambiguous transaction acknowledgement by retrieving that reservation before dispatch. Only an active reservation covering the intended request can authorize its first dispatch. A settled or released reservation cannot authorize another dispatch. A different attempt that can incur additional charges requires its own reservation against all applicable caps. Retain any unresolved reservation for the earlier attempt.
- After reservation commit, atomically claim dispatch authority for the billing attempt and record the external dispatch intent and operation reference before sending under the execution and lease rules. Concurrent callers observing an already claimed dispatch must consult its outcome instead of sending independently. Release transaction locks before the external call. A confirmed failure before dispatch may release the reservation once or retain it for a safe retry. Possible provider acceptance enters outcome unknown and keeps the outstanding amount reserved while the charge is unresolved. Follow the [durable work rules](ARCHITECTURE_PRINCIPLES.md#durable-work-and-publication) for provider status, documented idempotent replay and review before possible repeat billing. An authorized additional billable attempt requires its own reservation while the original exposure remains counted.
- Reconcile charges through the same authority using atomic, idempotent state transitions for each reservation and uniquely identified charge or adjustment. Moving to uncertain status keeps the reserved amount counted once. Settlement converts the outstanding amount to recorded actual cost and releases unused capacity in the same transaction across the applicable caps. Duplicate or late responses, release attempts and repeated invoice entries cannot apply that transition twice. Apply later verified billing adjustments only once, recording the difference from the accounted amount. If actual charges exceed the reserved maximum, record the actual expenditure, alert the budget owner and block further dispatch against breached caps until resolved. Local reservation guarantees do not guarantee against external provider double billing.

Before adoption, test simultaneous web and worker reservations sharing a learner or cohort cap, rejection at any cap with no partial reservation, lost commit acknowledgement and retry of the same identity, concurrent dispatch claims for that identity, interruption before dispatch, unknown provider acceptance, concurrent settlement and release, duplicate invoice reconciliation and a separately billed retry. Require no admission race beyond an applicable cap, zero external dispatch after failed reservation, zero duplicate local dispatch claims, accounting entries or releases, and reconciliation of outstanding and actual spend. Record contention, rollback, recovery and ledger results. The transaction mechanism and feasibility remain subject to evaluation.

### Hosting and cost comparison

Compare a continuously available VM against managed containers for equivalent web and worker duty cycles. Use Mumbai and Delhi as candidate regions where services are available. Verify each service, backup location, AI processing location and support access independently under Q-06. Measure representative campus and constrained mobile connections. Region choice alone cannot settle provider processing terms. [Regional compute pricing](https://cloud.google.com/run/pricing) · [Storage cost categories](https://aws.amazon.com/s3/pricing/)

- Collect dated quotes for the same workload and region. Report INR with exchange-rate date, applicable taxes, billing minimums, credit expiry and steady-state spending after credits. Compare quiet periods, simultaneous lecture uploads and repeated revision using observed pilot inputs.
- Count web and worker uptime, conversion compute, database and backups, storage versions, object operations, internet and cross-region transfer, authentication, monitoring ingestion, support and recovery effort. Include media egress and shared-device re-downloads.
- Add actual AI input/output tokens, embedding work if introduced, speech units, translations, unsuccessful retries and processing charges. Avoid double-counting bundled services. Divide total cohort AI cost by completed cycles and separately by valid pairs, reporting undefined for zero denominators. Track total operating cost separately.
- Before spending, agree Q-02 quotas and Q-05 limits. Compare queue and interaction latency under load, restore time, purge feasibility, correctness and accessible completion alongside cost. Reject a cheaper configuration that fails a release gate. No quotes, benchmarks, savings or service availability commitments are assumed.
