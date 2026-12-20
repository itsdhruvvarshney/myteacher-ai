# MyTeacher AI — API Conventions

**Phase 3.4.2 — Proposed shared API specification for independent review**

**Source baseline:** merged main commit `15df7e7d27e0171cab57ca496bf393a91052aca1`.

## 1. Purpose and scope

Define common wire-level and behavioral conventions for the MyTeacher AI application interface. These rules apply to later endpoint, asynchronous-workflow and security specifications across the 34 logical resources (AR-01–AR-34) in [API Requirements](API_REQUIREMENTS.md). They cover learner-facing operations and explicitly authorized operational interfaces. They also constrain internal orchestration wherever protecting the same business invariants is necessary. They do not require that internal domain calls use HTTP.

The MVP remains private, individual adult STEM learning with PDF, genuine PPT/PPTX and UTF-8 TXT intake, optional diagnostic, source-grounded instruction, formative assessment, eligible evidence, learner-controlled revision and accessible English/Hindi/Hinglish presentation. Offline support is limited to static text. All 45 MVP FRs, 16 NFRs and 14 journeys remain in scope. FR-046–FR-049 are Post-MVP; FR-050–FR-056 are Advanced. No new endpoint inventory or domain payload schemas are defined here.

### 1.1 Governing sources

| Source | Application to this convention |
| --- | --- |
| [API Requirements](API_REQUIREMENTS.md) | Logical resource inventory, actor and ownership boundaries, operation classification, lifecycle, traceability and API acceptance. |
| [PRD](../product/PRD.md) and [Scope](../product/SCOPE.md) | Product behavior, precise MVP scope and release gates; the existing Q-01–Q-10 remain open. |
| [Architecture Principles](../architecture/ARCHITECTURE_PRINCIPLES.md), [Technology Stack Evaluation](../architecture/TECH_STACK_EVALUATION.md) and [ADR register](../architecture/ARCHITECTURE_DECISIONS.md) | Proposed architectural direction and required evaluation. |
| [System Architecture](../architecture/SYSTEM_ARCHITECTURE.md), [Component Design](../architecture/COMPONENT_DESIGN.md), [Data Flow](../architecture/DATA_FLOW.md), [Async Processing](../architecture/ASYNC_PROCESSING.md), [Security and Trust Boundaries](../architecture/SECURITY_TRUST_BOUNDARIES.md) | Owner contracts, trust boundaries, asynchronous lifecycle, transfer/revocation and security. |
| [Database Requirements](../database/DATABASE_REQUIREMENTS.md), [Logical Data Model](../database/LOGICAL_DATA_MODEL.md), [Physical Schema Design](../database/PHYSICAL_SCHEMA_DESIGN.md), [Index and Query Design](../database/INDEX_AND_QUERY_DESIGN.md), [Transaction and Integrity Design](../database/TRANSACTION_AND_INTEGRITY_DESIGN.md) | Exact relationships and revisions, transaction constraints, authorization, idempotent spending, recovery and candidate query paths. |

These sources retain precedence. The new HTTP conventions below are recommendations for approval. Their selection does not accept any architecture ADR or establish implementation feasibility, compliance or runtime performance.

## 2. Normative language and terminology

Capitalized MUST and MUST NOT identify required behavior in the proposed API profile, including preservation of source requirements; SHOULD identifies the default that requires documented justification to deviate; MAY identifies an allowed choice. A proposed contract can contain mandatory semantics while its implementation/approval is pending. The profile distinguishes source-required invariants from proposed transport choices and unresolved values.

| Term | Meaning in this profile |
| --- | --- |
| Resource | Logical authorized object or view owned by its authoritative domain; not a physical table. |
| Command / query | Owner-scoped change request or bounded authorized read, respectively. Application orchestration coordinates owner contracts. |
| Revision / validator | Exact domain/version context for provenance and compatibility; an HTTP validator separately identifies a selected representation for conditional requests. |
| Request | One transport attempt, with its own request ID. |
| Logical operation | One intended action, stable across safe retries and worker continuation. |
| Job / claim | Internal execution stage and current worker authority with generation/lease; neither is the business operation or learner permission. |
| Billing attempt | Separate immutable potentially billable external attempt and reservation identity; provider request reference is assigned externally when available. |
| Accepted / confirmed / published | Durable work intent, committed business effect, and verified owner-approved available result are distinct outcomes. |
| Revocation / deletion | Immediate local denial and fencing versus coordinated physical removal/backup obligations; confirmation requires protected evidence and effective denial. |
| Evidence | Derived, independently eligible Learning Evidence observation. Assessment fact, topic completion, diagnostic starting recommendation and learning effectiveness have separate meanings. |

## 3. API design principles

- Use the proposed modular monolith with separate web and worker execution, one authoritative writer per fact, typed domain interfaces and cross-cutting Accessibility and infrastructure. No direct cross-owner persistence writes, circular dependency or new service/broker assumption.
- Select logical, purpose-specific resources from AR-01–AR-34. Use current server-derived actor, owner and purpose, scope and dependency versions on every protected access. A path, cursor, operation reference or opaque ID is never an entitlement.
- Preserve durable acknowledgement, idempotent logical publication and explicit uncertainty at process, storage and AI boundaries. Return status for accepted unfinished work, rather than a speculative result. Revalidate ownership, claim, compatibility, revocation and quality before publication.
- Keep stable machine semantics and accessible localized human text separately. Expose minimum verified content; suppress hidden keys, raw provider candidates, restricted diagnostics and stale derived states.
- Encode domain concepts separately from HTTP transport: transport success does not imply a correct educational answer, completed topic, settled charge, physical purge or proved learning effect. Use exact source, CLO, item/rubric, exposure and evaluation revisions.
- Defaults are text-first, bounded work and recovery through current authoritative state. Preserve optional modalities and constrained connectivity; no client retry or cache bypasses authorization.

## 4. API base-path and versioning strategy

**Proposed convention:** same application origin where feasible, path-major prefix `/api/v1`. Reserve a new major (for example `/api/v2`) for breaking public contract semantics after review. The deployment hostname, environment origin, reverse proxy, identity callback location and development topology remain unresolved. The path prefix is a contract convention independent of FastAPI or any gateway. Authentication redirects/callbacks and private transfer handling may need specifically documented boundary flows; they must not create a parallel unversioned application API.

- Minor additive compatible changes remain in the major version; no client-specified arbitrary schema version or query switch that bypasses normal validation. Domain schema/content/item/representation revisions remain independently versioned; API v1 does not make all CLO versions compatible.
- Do not silently redirect a state-changing request to another major. Preserve logical identity through an explicitly qualified compatible migration/replay; incompatible requests require new appropriate intent or safe remediation, not duplicate work.
- Use environment-specific configuration and trusted same-origin references. Never infer absolute response links or redirects from untrusted host/forwarded-header input.

Endpoint selection, full major lifecycle and coexistence windows remain for subsequent review. See Section 26.

## 5. Resource naming and URL conventions

Convention: lower-case plural kebab-case collection segments, opaque singular resource identifier segment and nested relationship only where the parent is meaningful for ownership/context. Use straightforward nouns for resources and explicit named commands only where a lifecycle operation cannot be represented accurately as a resource mutation. The following are schematic route patterns, not the endpoint inventory.

| Pattern | Meaning |
| --- | --- |
| `{base}/{collection}` | Collection of permitted logical resources. |
| `{base}/{collection}/{id}` | Single authorized resource. |
| `{base}/{collection}/{id}/{relationship}` | Authorized related collection or view. |
| `{base}/{collection}/{id}/{command}` | Explicit state transition where independently planned and reviewed, such as a finish or cancellation command. |

Use one canonical URI form, no trailing slash except root, percent-encode reserved path/query characters, and validate segments safely. Do not expose schema names, filenames, sensitive text or credentials in paths/query strings. Keep nesting shallow and avoid arbitrary cross-owner relationship traversal. A parent segment does not prove ownership of a child; validate both and all dependencies.

Query parameters represent collection controls, not mutations. Avoid GET-triggered side effects (lesson generation, dispatch, delete, finish). Auth redirects have separate reviewed security semantics. Opaque server-generated links are authorized references; never follow an arbitrary caller-supplied URL as a source or redirect.

## 6. Resource identifier conventions

### 6.1 Public identifiers

Proposed wire identifier for app-owned addressable resources and logical operations: opaque UUID string in canonical lowercase hexadecimal-and-hyphen form (for example `a1b2c3d4-1111-4a22-8b33-123456789abc`). Choose generation/version and internal/public mapping during implementation qualification. Validate the contract format, disallow nil as a real resource identity and treat identifiers as opaque strings. No database identifier exposure requirement follows. See [RFC 9562](https://www.rfc-editor.org/rfc/rfc9562.html).

| Identifier family | Contract distinction |
| --- | --- |
| Resource ID | Stable logical root identity (material, lesson, attempt, etc.); exact owner and resource membership checked. |
| Revision ID or opaque revision reference | Immutable source/extraction/CLO/lesson/item/rubric/evaluation/presentation context as required by the owner. A root pointer is insufficient for historical correctness. |
| Representation ETag | Opaque quoted validator of a selected HTTP representation; see Section 17. Independent of logical identity and content schema major. |
| Operation ID | Stable durable action, returned only after confirmed acceptance (or recovered by idempotency context). Distinct from a per-request ID. |
| Job, claim and effect IDs | Internal or narrowly restricted technical references; current claim generation required. Learner status ordinarily references operation, never claims. |
| Billing attempt, cap, reservation, provider operation | Shared Spend internal identities and qualified external reference when available. Not public dispatch permissions or interchangeable with operation IDs. |

The approved U219 typed cap/window identity, exact owner-scope FKs and protected independent revocation evidence remain internal. Opaque cursor, authentication transaction state and idempotency key are different purpose-bound values; they must not be treated as resource ownership.

## 7. HTTP method semantics

Use standard method behavior under [HTTP Semantics, RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html). Wire choices below are application-specific defaults.

| Method | Proposed API usage |
| --- | --- |
| GET | Safe authorized resource/query/status read; no material creation, quota-consuming generation, dispatch or teaching mutation. Read telemetry is minimized incidental activity. |
| HEAD | Same authorization and selected metadata as corresponding GET where supported, no body. Do not bypass current private object/read restrictions. |
| POST | Create resource, submit owner command, or accept durable work with server-issued logical identity. Retry-sensitive actions require Section 16 identity. |
| PUT | Complete replacement of specifically writable resource representation only where owner contract defines it. Current version required for competing writes; cannot recreate deleted resources or rewrite immutable facts. |
| PATCH | Explicit partial update to allowed writable fields; use documented JSON Merge Patch when its null/removal semantics fit, or a typed command when a state transition, collection edit or nullable business value needs distinct semantics. See [RFC 7396](https://www.rfc-editor.org/rfc/rfc7396.html). Do not permit arbitrary persistence paths. |
| DELETE | Remove/withdraw within explicit owner contract; same logically confirmed removal cannot apply twice. Complex history choice or account confirmation uses a dedicated verified command (POST with explicit intent), and effect is effective revocation before confirmation, purge asynchronous. |
| OPTIONS | Approved method/CORS discovery where applicable; no confidential resource details. |

Method idempotence describes intended repeated effect; authorization, deadlines, version guards, business operation identity and external outcomes still apply. Omit unsupported methods; return 405 with the appropriate Allow set where visibility permits. Disable method override and arbitrary remote webhook/action invocation unless separately reviewed.

## 8. Request headers and content negotiation

| Header | Proposed convention |
| --- | --- |
| Content-Type | `application/json` for ordinary structured commands, `application/merge-patch+json` only at declared merge-patch contracts, `multipart/form-data` for approved file/message transfer. Actual accepted media type explicit per contract; unsupported media type returns 415. No content type required for empty safe request. |
| Accept | `application/json` for normal structured representation, `application/problem+json` for API errors, declared file/media types for download. Missing Accept permits the contract default; if the requested successful representation cannot be supplied, 406. Errors use the problem profile where negotiable, without returning unsafe data. |
| Accept-Language | Ordered preferred UI/diagnostic language tags. Support explicit English/Hindi locales and controlled Hinglish presentation via an explicit `learning_language` selector (Section 9), separate from transport language. Use approved fallback if requested UI language unavailable and declare actual language. |
| Content-Language | Actual natural language of localized representation or message. Mixed instructional content carries explicit span language where relevant. |
| Authorization / Cookie | Only qualified app session transport. Preferred same-origin secure HttpOnly session cookie and applicable CSRF header; final session profile/challenge and any token alternative remain ADR-012/Q-04 qualification dependencies (Section 23). |
| Idempotency-Key | Application idempotency profile on declared retry-sensitive commands; Section 16. |
| If-Match | Required strong validator for mutable resource commands where current representation update precondition applies; Section 17. |
| If-None-Match | Optional conditional authorized reads where caching policy allows; never evaluate before current access/visibility. |
| X-Request-ID | Server-assigned opaque ID returned in response; untrusted inbound value is not authority (Section 22). |
| traceparent | Candidate standards-based trace propagation, sanitize trust-boundary input; no private data. |
| X-CSRF-Token | Provisional explicit browser mutation proof for cookie-backed session, bound to session and verified in addition to approved origin policy. Concrete issuance/rotation remains session-profile work. |

Use HTTPS for normal application delivery and approved external transport. JSON interchange is UTF-8; no BOM or unsafe content-type guessing. Separate language negotiation of human-facing message text from the learning language preference. Suggested modes `english`, `hindi`, `hinglish` are stable application values, mapped to accurate language tags for actual text (e.g. `en`, `hi-Deva`, `hi-Latn` as appropriate, using BCP 47). Hinglish/code switching requires reviewed span-level language/terminology; no invented standard Hinglish tag. If locale varies and caching is permitted, select the appropriate Vary and representation validator. Default private cache policy remains Section 27. See [JSON RFC 8259](https://www.rfc-editor.org/rfc/rfc8259.html) and [language tags RFC 5646](https://www.rfc-editor.org/rfc/rfc5646.html).

## 9. Request body conventions

Use JSON object bodies by default, UTF-8 and consistent lower snake_case field names. Stable business enumerations use lower snake_case strings (examples `needs_attention`, `unknown`). Boolean values are JSON booleans, not strings; bounded counts are integer values, exact money uses decimal strings with explicit unit/currency (Section 19). No implicit coercion of ambiguous field types. Reject duplicate JSON property names, nonfinite numbers, invalid encoding, ambiguous duplicate controls and unsupported body types; enforce declared maximum body/field cardinality and length (values Q-02 and workload-qualified). Reject unknown or protected writable fields, avoid mass assignment.

Allow only fields explicitly authorized by that command; server derives owner/account, role, current authorization, official score/outcome, completion, costs and provider policy. Never accept a client-provided learner ID as identity proof, arbitrary provider payload, object path or output as authoritative. Each mutating contract identifies required fields, nullable/omittable fields, expected revision and allowed transitions. Use stable logical field keys and validate content, not merely its JSON schema. Preserve source text including script, notation, punctuation, units and learner responses. Normalization for fingerprinting/search/IDs must not alter educational content.

Omitted/default/null/empty semantics follow Section 20. For file intake, distinguish metadata permission and declared file type from verified private bytes, quotas and actual type validation. No raw file payload in routine JSON or logs. Language and presentation changes do not overwrite content, history or evidence. Client timestamps and scores cannot establish assessment validity, expiry or spend.

## 10. Response envelope conventions

### 10.1 Success profile

Ordinary JSON successes use a top-level `data` member, `meta` object and optional `links` object. For a single or compound authorized view, `data` is an object of the documented resource/view type. Collections use an array, including `[]` for no permitted results. `meta.request_id` matches the response header. `meta.pagination` is present for paginated collections only. Other metadata must have documented semantics and be minimal (for example a supported limit or derived view status). `links` contains only authorized relative application references from server-controlled routes, with defined relation keys.

| Representation | Contract behavior |
| --- | --- |
| 200 current or confirmed result | `data` describes the allowed owner view or committed effect; transport success never independently grants readiness or learning evidence. |
| 201 created resource | `data` describes a confirmed created resource, with Location where addressable. A durable operation may be created without its business result; accepted unfinished command uses the 202 profile. |
| 202 accepted command | `data` contains current safe operation reference/state, with status Location and optional safe poll guidance. Business artifact/evaluation not declared published. |
| 200 operation status | `data` describes authorized operation/owner state, even when that operation ultimately failed, is limited or awaits reconciliation. Preserve visible permitted next action. |
| No content or binary/stream | No JSON envelope for 204/304/HEAD, redirects or successful authorized file/media body. Appropriate status, metadata and headers still apply. |

Errors use the separate problem representation (Section 12); no nested transport error envelope, redundant boolean success flag or HTTP 200 for rejected commands. Exclude confidential fields instead of leaking their existence through hidden metadata, placeholder records or raw counts. A partially usable material may return its authorized confirmed usable subset and accessible limitations. No speculative candidate or provider response is exposed as a business result.

### 10.2 Educational representation boundaries

Resource-specific schemas MUST distinguish functional states from derived evidence and technical execution:

- Optional diagnostic starting recommendation may be based on a skipped/uncertain or independent valid response; show the basis and unknown state. It is not automatically a confirmed gap, mastery state or verified learning gain.
- Assessment owns issue/exposure, response, finish, scored/uncertain/invalidated outcome and feedback. Submission success can precede scoring; unknown or skipped is not incorrect or zero. Protected keys/rubrics and held-back item wording remain unavailable until authorized exposure, including in accessible equivalents.
- Learning Evidence owns current eligible observations, tentative gap and concept state, completion and recommendation projections. FR-041 topic completion requires reaching lesson end and submitting or explicitly finishing the following-lesson assessment. Evidence eligibility or score is distinct; withdraw affected support, recalc, and do not reverse otherwise valid completion solely on evidence withdrawal.
- Matched gain requires eligible independent pre-teaching and fresh comparable post-assessment; use exact reviewed objective/item/rubric/exposure context. Invalid pair is excluded, not zero. Keep measured change in percentage points, topic completion, completed learning cycles and cost denominators distinct. Learner-visible explanations and eligible links retain source/version context. Retired summaries are inactive and cannot influence outcomes.

A user may receive current status or an uncertainty/limitation as a successful safe view without implying a valid educational claim. See [API Requirements Sections 6–7, 12](API_REQUIREMENTS.md#6-logical-api-resource-inventory) and ADR-022.

## 11. HTTP status-code conventions

Select the status based on transport and command outcome, in conjunction with the domain state and authorized visibility. Do not relabel failures as successes. Status mappings below are proposed defaults from standard HTTP semantics and [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585.html).

| Status | Use and required boundary |
| --- | --- |
| 200 OK | Authorized current representation or committed result; operation status may itself describe pending, failed or unknown business work. |
| 201 Created | Confirmed new addressable resource; Location where applicable. No claim of readiness for an accepted source/artifact still processing. |
| 202 Accepted | Confirmed durable operation accepted, unfinished. Location/status reference and safe state; no 202 for unknown or failed acceptance. |
| 204 No Content | Confirmed action intentionally without body (e.g. sign-out after local revocation); no ambiguous deletion/purge claim. |
| 206 Partial Content | Only qualified authorized byte-range media/download; validate every request/range and private cache/retention policy. |
| 304 Not Modified | Conditional supported GET/HEAD only after current authorization/visibility and matching selected representation; body absent. |
| 400 Bad Request | Malformed body/JSON/headers, invalid request syntax or missing/invalid idempotency header where required. Safe problem details. |
| 401 Unauthorized | Missing/expired/invalid authentication or proof requiring sign-in/recovery, with applicable WWW-Authenticate challenge under qualified authentication profile. No account existence hint. |
| 403 Forbidden | Current authenticated actor lacks action/purpose/CSRF authority where resource visibility is already authorized or denial does not disclose existence. |
| 404 Not Found | Absent or not visible to current actor, including cross-owner or revoked ordinary content. Same safe observable problem for nonexistent and unauthorized hidden target. |
| 405 Method Not Allowed | Unsupported method on visible route, conditional Allow set, no protected existence leak. |
| 406 Not Acceptable | Incompatible requested successful representation/media type. |
| 409 Conflict | Known current authorized business conflict, e.g. same key with different semantic payload, already-finished state, unsupported compatible state transition or cap/terms prevent work. A permission failure uses the appropriate 401/403/404. |
| 410 Gone | Only where independent authorized lifecycle visibility and deliberate permanent removal of the disclosed resource are safe. Ordinary deleted private resource normally uses concealed 404. Never rely on 410 to expose prior existence. |
| 412 Precondition Failed | Stale/unsatisfied supplied write validator, after authorization. Safe current-state recovery direction; no foreign revision. |
| 413 Content Too Large | Approved file/body limit exceeded; show applicable public remediation without leaking internal capacity. |
| 415 Unsupported Media Type | Undeclared/unsupported request or confirmed unsupported transferred media at applicable intake gate. Asynchronous discovered format/quality failure becomes safe operation limitation. |
| 416 Range Not Satisfiable | Supported private range request outside current authorized representation, reveal only safe size metadata after access. |
| 422 Unprocessable Content | Well-formed supported body fails field/semantic validation (e.g. missing required declaration or invalid allowed field value). Not an educational evaluation score or an attempt containing a wrong answer. |
| 428 Precondition Required | Required conditional mutation validator missing. Do not cache. |
| 429 Too Many Requests | Approved temporary request/workload admission or throttling constraint, safe Retry-After when established. See Section 24; a durable already accepted operation stays recoverable. |
| 500 Internal Server Error | Generic unexpected server fault; request correlation, no internal detail. If commit uncertain direct to authority recovery before retry. |
| 503 Service Unavailable | Required dependency/current authorization or bounded capacity unavailable. Retry guidance only when safe; no success assumption. |
| 504 Gateway Timeout | Gateway deadline for upstream work where applicable, does not prove application rejection or provider nonacceptance. Resolve logical outcome. |

Use an application-visible operation resource for later terminal failure/needs attention rather than inventing a new HTTP status for the original accepted call. No redirect to sign-in for unauthorized JSON command that could be replayed with changed semantics; dedicated auth redirect and callback flows remain separately specified.

## 12. Error response structure

**Proposed profile:** RFC 9457 Problem Details JSON media type `application/problem+json`, with documented application extensions. See [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html). The common form:

| Field | Contract meaning |
| --- | --- |
| type | Stable non-sensitive URI reference identifying the problem class; use a stable version-neutral URN such as `urn:myteacher:error:validation_failed` until a controlled documentation URI policy is approved. |
| title | Concise human-readable safe problem category, localized as supported. |
| status | HTTP status corresponding to the actual response. |
| detail | Safe localized explanation and usable next step when available. Omit sensitive cause/value details. |
| instance | Optional opaque non-sensitive incident URI reference; never a private resource URL or debug endpoint. |
| code | Stable language-independent lower snake_case application problem code. |
| request_id | Opaque server request correlation, matches X-Request-ID. |
| retryable | Boolean indicating whether retry action is allowed under described policy. It does not assert that a previous effect was absent. |
| recovery_action | Documented stable machine value, e.g. `sign_in`, `correct_input`, `refresh`, `check_operation`, `wait`, `replace_material`, `report`, or `none`. Client presents an accessible localized action. |
| operation_id | Optional existing authorized confirmed operation identity when safe to expose. Omit if unknown or not visible. |
| field_errors | Optional array for field validation (Section 13). |

The proposed core codes below remain stable across languages and must have documented status, safe message, recovery action and retry prerequisites. Domain-specific subcodes can extend this catalog in reviewed endpoint design. Do not use provider/system exception names as codes.

| Code | Typical status | Recovery |
| --- | --- | --- |
| invalid_request, idempotency_key_required | 400 | Correct request. |
| authentication_required | 401 | Sign in/recover. |
| action_forbidden, csrf_invalid | 403 | Correct authorized context or re-establish safe session proof. |
| resource_not_found | 404 | Safe unavailable indication; no hidden existence. |
| idempotency_conflict, state_conflict, incompatible_revision | 409 | Recover existing operation/current compatible state, distinct authorized intent only when appropriate. |
| budget_unavailable | 409 | Preserve available content and approved limitation; no dispatch/retry until authority resolves. |
| precondition_failed | 412 | Refresh permitted resource and reconcile edit. |
| payload_too_large | 413 | Use permitted size. |
| unsupported_media_type | 415 | Choose supported material/representation. |
| validation_failed | 422 | Correct fields or confirm valid allowed action. |
| precondition_required | 428 | Obtain current permitted validator. |
| rate_limited | 429 | Wait according to safe approved retry guidance. |
| internal_error | 500 | Report or recover previously attempted logical operation. |
| service_unavailable, outcome_unconfirmed | 503 | Reconnect or check authoritative operation before retry. |
| upstream_timeout | 504 | Resolve logical outcome; no blind external repeat. |

A failed accepted operation returns authorized operation status containing a safe failure summary with the same stable code/localized message and recovery semantics, not a new transport problem pretending its original acceptance failed. Use a separate domain outcome/limitation for unsupported source, uncertainty and assessment validity. If a response cannot safely identify the specific reason, use generic permitted code/detail. Do not include raw document passages, responses, SQL, stack traces, private file paths, credentials, prompt/model data, account existence, budget internals or reviewer notes. Do not echo user-controlled text in generic errors.

## 13. Validation and field-error conventions

Validation sequence: parse bounded syntax and media type, authenticate or verify pre-auth context, authorize intended action and scope before protected detail, validate allowed field semantics, then evaluate owner invariants/current versions and transaction guards. Framework validation detail must be transformed to the approved safe profile. A malformed payload cannot force a confidential foreign lookup or disclosure.

For a 422 `validation_failed` result, `field_errors` contains permitted entries with `field` (JSON Pointer-style path in the submitted contract, e.g. `/display_name`), stable `code` (e.g. `required`, `invalid_format`, `outside_allowed_range`, `unsupported_value`, `conflicting_fields`), and safe localized `message`. Use the empty pointer for a whole-document error when needed; cross-field errors can identify allowed fields in a reviewed extension. Never echo secret, raw uploaded material, private answer, token or arbitrary untrusted field names. Unknown protected fields are rejected without enumerating hidden schema. Return multiple independently safe errors if feasible. Use consistent ordering for accessible summary/field association; client handles focus and linked labels.

File format/safety, source quality, owner eligibility, evaluation and asynchronous processing have distinct validation gates. A submitted wrong educational answer is valid learner input if the attempt permits it. It must proceed to Assessment outcome rather than receiving schema validation error. Skipped/unsure, invalidated and unscorable evaluation remain separate. Technical size, count, format and moderation rules must come from approved contract, Q-02/Q-09 scope and source authority.

## 14. Pagination conventions

Proposed cursor/keyset pagination for scoped lists (materials, topics, turns, history, reports and authorized operation status lists if defined). No unbounded default or arbitrary deep offset requirement.

- Inputs: optional `limit` (positive integer within documented default and cap) and `cursor` (opaque continuation value). Exact per-list defaults, limits, expiry and retention depend on approved Q-02/Q-07 capacity and query-plan evidence.
- Output: `data` array, `meta.pagination` with `has_more` and `next_cursor` (opaque nonempty string or null at end). A list with no visible entries returns `data: []`, has_more false and next_cursor null. Optional relative next link where useful. No total count by default; explicit approved bounded count is scoped to authorized visible set.
- Sort deterministically by allowed keys plus a stable unique ID tie-breaker. Cursor encodes or references continuation boundary, selected sort/filter semantics, contract version, authorized actor/scope/purpose and compatible resource context. Authenticate integrity or use private server state; prevent tampering, replay across owners or changes to filter/order. Cursor never grants access; reauthorize each page before returning entries/counts.
- Query bounded scope before selection, enforce current revocation/withdrawal per row and dependent resource. When scope/compatibility changes invalidate cursor or restart allowed list. Invalid cursor safely rejects as 400; expired or incompatible authorized cursor can return 409 with refresh action. Do not reveal scope in error.
- MVP default lists are live current-authorized views. Concurrent changes may alter page membership; do not promise immutable snapshot, total ordering across live mutations or unauthorized consistency with old cursors. Approved snapshot reporting requires separate purpose/consent, current recheck and qualification. Server/order keys and private metadata may change, so refresh on invalidation.

This aligns with [Index and Query Design Sections 3 and 8](../database/INDEX_AND_QUERY_DESIGN.md#3-query-catalog-by-domain). Endpoint schemas define exactly supported filters, order, tie-breaker and limits.

## 15. Filtering, sorting and search conventions

Use allowlisted snake_case query parameters, with explicit types and bounds per collection. Proposed `sort` comma-separated fields with optional leading minus for descending (e.g. `-created_at,id`). No arbitrary relation names, SQL expressions or generic client-specified projections. Document default order and null ordering for allowed nullable sort fields; stable tie-breaker mandatory. Validate duplicate/conflicting or unknown controls, scope-dependent filter values and maximum search/filter length. Do not echo untrusted query strings in logs or links. Read-only filters use explicitly declared values and semantics; empty list or missing filter behavior defined per contract.

Where a product list requires authorized name/metadata/text search, expose only a declared bounded `q` query against this scoped collection. Never offer general cross-learner or arbitrary web search, hidden assessment item/key search, private corpus discovery or arbitrary provider operation search. For source-grounded teaching, owner-scoped retrieval adapter accepts validated context and filters actor/material/objective/version before ranking, rechecks all returned references at use, and abstains for insufficient source. Do not expose raw index, embedding or provider identifiers. ADR-010 mandatory lexical, translated lexical, multilingual vector and hybrid comparison and ADR-019 deferred vector deployment remain unchanged. Per-language query semantics, approved corpus, limits and query-path benchmarks remain unresolved.

## 16. Idempotency conventions

### 16.1 Header, scope and semantic fingerprint

Proposed application profile: retry-sensitive POST commands and any explicitly identified PUT/PATCH/DELETE action with side effects beyond ordinary replacement require a client-generated `Idempotency-Key` containing a single UUID in canonical lowercase form, transmitted as an HTTP quoted string (e.g. `Idempotency-Key: "71b3c6d9-9762-42f5-8f65-f4937cc189eb"`). Use a fresh random key per distinct intended action; reuse that key only to recover the same action. Reject missing/malformed/multiple key values where required. The IETF [Idempotency-Key proposal](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/) is an Internet-Draft consultation input; this local profile and its conflict/status semantics require review independently.

The scope is stable verified internal learner (or approved scoped internal purpose/actor), logical command kind and key, across legitimate session rotation. Bind target resource/scope, action, normalized semantic input, expected input version/revision and applicable immutable authorized request terms in a protected fingerprint. A key has no authority without current authorization. Same key at a different target within the command scope conflicts; distinctions across command kinds do not permit reuse of an external billing or business effect. A version migration must preserve the recognized same operation or explicitly reject incompatible replay.

Validate an agreed canonical semantic representation before hashing: stable object member order, explicit field presence/defaults according to contract, normalized identifiers/typed values, exact content where meaningful, preserved array order unless expressly unordered, uploaded file identity verified from actual bytes and permission/metadata binding. Include relevant immutable action, revision, locale and effective presentation/task choices where they define the intent. Exclude changing request IDs, trace headers, transient session proofs, transport framing and ordering that has no semantic meaning. Do not recompute different task/pricing terms on replay of an accepted billing attempt. Reject ambiguous JSON rather than silently canonicalizing duplicate fields. Protected fingerprints may use an approved keyed digest and schema/version identifier; raw private payload/fingerprint material must not leak into routine logs or response. Concrete canonicalization algorithm and protected key custody require implementation qualification and cross-client fixtures.

### 16.2 Replay and competing requests

| Condition | Required outcome |
| --- | --- |
| First valid authorized request | Resolve/allocate logical operation identity, persist scope/key/fingerprint and owner intent/effect together with required durable continuation. A failed acceptance rolls back all dependent intent/effects. |
| Same key/scope and equivalent immutable semantics, accepted pending | Reauthorize current access and return existing operation reference and current safe status (202 for replay of the accepted unfinished command). Do not enqueue or dispatch twice. |
| Same equivalent completed request | Recover current permitted existing effect or result, normally 200 for completed replay (or the contract's equivalent 204), with same logical/resource identity. No strict byte-for-byte response replay: current authorization and validity win, stale or withdrawn output withheld. |
| Same key, changed semantic payload/target/version | 409 `idempotency_conflict` for currently authorized action scope. Do not mutate existing operation, and guide caller to recover it or intentionally create a separate valid action. |
| Concurrent duplicate while first transaction unresolved | Database unique logical identity plus guarded transaction prevents two accepted effects. Await bounded committed state or return retryable safe conflict/unconfirmed response without acceptance claim or duplicate execution. Recheck fingerprint and current scope after waits. |
| Lost acknowledgement, timeout or ambiguous commit | Recover by same key/operation using current authorized lookup. If acceptance unknown return safe unconfirmed problem (no fabricated operation/result); reconcile durable state before deciding safe retry. |
| Cancelled, revoked, superseded or otherwise incompatible existing operation | Recover only authorized current status/limitation. No recreation or ordinary educational replay. After effective deletion use concealed ordinary denial or independently authorized minimal deletion receipt context. |

Duplicate read/commands must never reset a completed assessment, reissue a hidden item, add charge twice or revive revoked content. The operation result and external billing result remain distinct. App-level uniqueness, owner transaction and deduplicated effects provide a candidate local invariant, subject to actual concurrency, rollback and failure-injection proof.

### 16.3 Retention and protected recovery

Approve retention horizon per command under Q-02/Q-05/Q-06, expected reconnect/retry period, recoverability, privacy and accounting obligations, before release. Keep enough protected scope, immutable fingerprint/operation and result/effect reference to prevent duplicate recovery for the approved period, and preserve unresolved external charge/dispatch identities and necessary revocation history until reconciled and permitted lifecycle completes. Do not retain raw educational inputs merely to implement replay.

No expiry rule can release uncertain exposure, turn a recognized old operation into a new action or allow deleted access. Within declared recovery lifetime, resolve recorded identity/effect. After expiry, when a key is recognized but its safe replay state cannot be verified, reject with recovery/refresh guidance, do not treat as new. For high-impact commands define and qualify a durable owner-effect identity or protected freshness/intent boundary that detects delayed retries even when generic replay data is minimized; if that proof is unavailable keep the affected retry blocked rather than promising indefinite deduplication. An ordinary new user action is explicitly distinguished by new intent and current valid scope. Revocation, owner constraints, protected reconciliation and independently surviving decision evidence apply regardless of key retention. Numerical expiry, approved minimizing/tombstone policy and exact server recovery interface are unresolved; contract-specific evidence required.

### 16.4 High-impact action application

| Action family | Independent effects required |
| --- | --- |
| AI/CLO/lesson/turn, translation or narration generation | One accepted logical operation for same action/terms, unique verified owner publication. Distinct internal billing attempt for any separately potentially billable execution. |
| AI reservation, dispatch and economic settlement | Internal attempt ID is reservation idempotency authority; complete allocations and cap counters in one transaction. Dispatch claim unique; economic settlement/release/adjustment separately idempotent by verified economic effect, original allocation set. Client header cannot authorize spending or provider replay. |
| Assessment submission/explicit finish | Same logical action and exact issued-response membership, one committed finish for attempt, durable evaluation intent together. No duplicate scoring, repeated independent measurement or hidden item disclosure. |
| Durable operation creation / file acceptance | Exact owned input and actual verified file/source identity, accepted metadata+intent only after durable capture. Orphan staging reconciles; retry same input or new replacement identity for changed source. |
| Deletion, consent changes, export, correction and revision choice | Current scope, expected state and explicit action/choice; idempotent decision and effects, independent protected revocation, new valid intended change requires distinct command. |

Preserve [Database Transaction Design Section 5](../database/TRANSACTION_AND_INTEGRITY_DESIGN.md#5-atomic-ai-budget-reservation-and-accounting-scenarios), [Section 6](../database/TRANSACTION_AND_INTEGRITY_DESIGN.md#6-external-dispatch-unknown-outcome-and-stale-claims) and Async Processing Section 12. Provider-specific idempotency is optional and qualified. Unknown external initiation/acceptance or usage retains exposure; local uniqueness never prevents independent provider double billing. No exactly-once external execution assertion.

## 17. Concurrency and optimistic-locking conventions

Use an opaque strong ETag for the current authorized mutable representation where a conditional update is meaningful. ETag represents the selected representation and its required edit revision/context, not a raw database lock generation or arbitrary client counter. Distinct representations/locale/encoding must not share a strong validator if their bytes differ. A contract designates the canonical editable representation and any supported variants. The client obtains a valid current edit representation and sends its exact strong ETag as a single If-Match value for subsequent declared mutation. Weak validators or wildcard must not bypass required exact-state checks; reject unsupported form per contract. Reads may use If-None-Match only where qualified private cache policy permits.

| Case | Contract semantics |
| --- | --- |
| Missing If-Match on a required versioned change | 428 `precondition_required`, obtain current authorized editable resource. |
| Provided valid validator stale or mismatched | 412 `precondition_failed`, after verified visibility, refresh and reconcile changes. |
| Precondition matches but business transition invalid | 409 `state_conflict` with permitted remedy (e.g. attempt already finalized). |
| Current compatible update | Verify all applicable scopes/dependencies and expected state in authoritative owner transaction, commit durable change, return new validator where applicable. |
| Duplicate accepted command with stale original precondition | Same logical identity and immutable request/version recover existing committed result first under current authority; never execute stale write again. Changed fingerprint conflicts. |
| Asynchronous publication | Owner validates exact pinned source/CLO/assessment/representation versions, current operation and claim generation/lease, cancellation and revocation. Client ETag is insufficient publication authority. |

Use If-Match for applicable competing editable metadata/preferences, response saves and appropriately scoped transitions. Create-without-existing-resource, fresh immutable commands and protected independent deletion may require different explicit state/authority checks; contract identifies which. Strong validator covers edit representation; independent expected educational revision and owner-link semantics may be required in addition. Preserve exact prior revisions and distinguish schema compatibility from instructional equivalence. Do not use client timestamp as conflict winner.

Validate current authorization before precondition/duplicate visibility; commit comparison and write atomically through owner. Follow database design's conceptual order: account/material/summary gates, stable policy guards, operation/claim and owner roots, applicable resource/cap/object and effect guards; spending cap rows in stable ascending cap-ID order. Exact row modes or conditional predicates, FK/unique waits, stable policy membership guard and deadlock/serialization handling require selected PostgreSQL/driver implementation evidence. Roll back whole known-failed local transactions and recover ambiguous commits by logical identity before repeat. PostgreSQL locks released before external I/O. Concurrency safety not established by ETag alone. See [Transaction and Integrity Design Section 2](../database/TRANSACTION_AND_INTEGRITY_DESIGN.md#2-transaction-isolation-choices-and-lock-ordering).

## 18. Asynchronous operation and job-reference conventions

### 18.1 Durable acceptance

When a command cannot complete within the approved bounded interactive policy, the application MUST first durably capture authorized logical intent, immutable input/scope/version and associated owner intent/job as required by the use case. Return 202 only after confirmed commit; 202 Location points to the authorized logical operation status reference. A confirmed source/intake may have been created while extraction remains pending; never claim material ready. The response body documents operation ID, safe status and related result reference only when permitted and verified.

The primary client reference is the logical operation (AR-32), independent of a job, generation, worker, provider request or billing attempt. Individual internal jobs and their technical status are restricted; no learner endpoint to claim or dispatch a job. If the web path starts bounded work before it continues asynchronously, use the same accepted operation and known external-dispatch evidence; no new independent send because the browser timed out.

### 18.2 Common operation view and state

Proposed minimal common operation view fields: `operation_id`, `operation_state`, `created_at`, `updated_at` (safe current operation status timestamp, not lease renewal), optional safe `result_ref`, optional `limitation` or `failure` summary, and `links.status` plus related permitted actions if declared. Domain-specific fields/types remain for subsequent contracts. A committed owner result must be read through its authorized resource reference with current eligibility; operation state alone does not guarantee continuing result access.

| operation_state | Client meaning and permitted next step |
| --- | --- |
| queued | Durably accepted and waiting for safe work/dependency; status read/reconnect. |
| processing | Authorized work under execution; preserve existing authorized content or submission. |
| needs_attention | Requires review, safe recovery choice or uncertain external outcome. Provide permitted reason/next action. |
| succeeded | Owner-approved logical result/effect confirmed; reference only if current authorized/eligible. Not a score, readiness, purge or charge guarantee by itself. |
| failed | Permanent problem or policy retries exhausted; safe reason and allowed remediation, no blind re-execution. |
| cancelled | Cancellation confirmed and fences ordinary continuation; cleanup/reconciliation may remain. |
| superseded | Operation obsolete by owner revision/change; separate current authorized action may be offered. |
| revoked | Ordinary work denied. Restricted or authorized access-safe status only; ordinary hidden resources use concealed 404. |

Lease expiry, retry waiting and external outcome-unknown are internal execution conditions mapped to safe queued, processing or needs_attention with an appropriate allowed limitation. `unavailable`/disconnected describes view or dependency availability and may be indicated via transport problem/reconnect state; never falsely change a confirmed operation to failed due to absence of current view. No fabricated percentage or ETA; accessible status announces meaningful transitions and respects language and muted/no-audio paths, not every poll.

FR-011 material projection separately retains queued, processing, ready, needs attention and failed (wire machine values `queued`, `processing`, `ready`, `needs_attention`, `failed`). A material can be independently usable in part with explicit limitation. Assessment separately exposes issued/response/submission/evaluation/evidence-validity state; same operation view must not become a generic educational score. Deletion status separately distinguishes pending coordination, effective confirmed revocation, purge progress and verified completion/approved exception.

### 18.3 Status, cancellation and recovery

Use authorized bounded GET polling as provisional baseline, with server-provided safe retry/poll guidance when known; exact interval/rate/transport and future streaming decision require workload/accessibility qualification. Client preserves operation ID on reconnect, halts automatic polling after confirmed terminal/hidden status where appropriate, supports user-controlled refresh/retry/report. 200 status is valid even when business work failed; status body uses common problem code/message and documented recovery action rather than transport 500 for ordinary visible failure.

Cancellation is a current authorized, idempotent state-transition command, not arbitrary deletion of a queue row. Return cancelled only after committed fence and confirmed disposition. If already completed, recover the existing result or relevant allowed withdrawal flow according to owner rules. Cancelling may suppress new claims and educational publication but cannot promise external cancellation, reversal of actual charges or physical purge. Supersession/revocation takes precedence over old jobs; current claim rechecks at protected reads, external authorization and publication. Status-after-account-deletion requires a separately approved narrow proof and cannot revive session/content access; if unavailable, deny ordinary access and keep internal protected reconciliation.

See [Async Processing Sections 4–16](../architecture/ASYNC_PROCESSING.md#4-durable-operation-acceptance-and-acknowledgement), [Data Flow](../architecture/DATA_FLOW.md) and [API Requirements Sections 9 and 13](API_REQUIREMENTS.md#9-synchronous-and-asynchronous-operation-classification).

## 19. Date, time, timezone and duration formats

Use [RFC 3339](https://www.rfc-editor.org/rfc/rfc3339.html) timestamps in UTC for event instants. Proposed canonical response uses `YYYY-MM-DDTHH:MM:SS.sssZ` (e.g. `2026-12-20T12:34:56.000Z`); this millisecond wire display precision is a contract proposal, not the internal ordering or lease clock precision. Accept valid explicit UTC offset on supported input instant fields and normalize to UTC; reject naive local timestamp, unknown offset or unrepresentable/leap-second input under documented profile. No silent guessed local offset. Date-only fields (e.g. approved calendar date) use `YYYY-MM-DD`, without implying midnight instant. Where a business calendar/zone is required by approved future contract, carry explicit IANA timezone identifier (e.g. `Asia/Kolkata`) separate from timestamp/date and define local-date conversion/ambiguity rule. Do not assume all learners share one timezone.

| Quantity | Proposed wire semantics |
| --- | --- |
| Timestamp | Named `*_at` when an actual event instant, server-authoritative for acceptance, finish, exposure, decision and expiry; nullable only where not occurred/applicable is defined. |
| Date | Named `*_date`, ISO-style date only, explicit semantics and authority. |
| Duration | Nonnegative integer and unit in field name, e.g. `duration_ms` for elapsed duration, `retry_after_seconds` when relative interval. No ambiguous unit or human-language duration. |
| Ordering/concurrency | Server authoritative versions, claim/lease generation, logical event sequence and ID tie-breaker where needed; timestamps are not sole optimistic lock or proof of pre-teaching exposure. |
| Money | Exact decimal string in named currency unit, e.g. `amount_inr: "12.34"`, not binary floating point. Actual source currency/basis/rate/version retained privately as required; qualified precision, rounding and conversion Q-05. |
| HTTP date | Standard HTTP-date on protocol fields that require it; Retry-After may be nonnegative delay-seconds or HTTP date (Section 24); normalize correctly, do not parse body timestamps as header dates. |

Do not invent elapsed time, lease/retry values, duration estimates or deadlines. Database time governs claim/expiry and effective version/decision ordering, not a learner device clock. Real UI locale/time rendering may use local zone and locale while retaining original authoritative instant and explicit date semantics. Non-currency educational numeric responses preserve exact units and notation; precision and valid scoring representation specified by appropriate owner contract.

## 20. Nullability, optional fields and empty-value semantics

Contract schemas explicitly distinguish required, optional, nullable and absent fields. For ordinary request objects and commands:

| Representation | Meaning |
| --- | --- |
| Omitted member | No supplied value; preserve current state on partial edit, or missing required field on creation. Default only if the owner contract explicitly defines one. |
| JSON null | Explicit clear/empty value only for a documented nullable field and allowed operation. Does not mean skip, zero, unknown, hidden or automatic reset. |
| Empty string | Valid only if the domain specifies meaningful empty text; validate required meaningful text, whitespace and supported Unicode without silently changing instructional meaning. |
| Empty array | Known collection with zero entries, or explicit replacement of an allowed array where contract defines that effect. Distinct from absent/null/not authorized. |
| Explicit domain enum | Use separate values for skipped, unsure, unanswered, pending, unknown, unscorable, invalidated, superseded and revoked as applicable. Never substitute numeric zero or false for missing/uncertain evidence or charge. |

JSON Merge Patch null removes the member; use a different typed command where null is a meaningful retained value distinct from deletion, or exact collection edit semantics are needed. Do not overload one update field for both. Response schemas declare required fields (including data/meta on JSON successes), omit fields withheld for exposure or not relevant, and use a documented null only when semantically meaningful. Never reveal hidden resource relationships by including otherwise confidential member names with null or placeholder. A legitimately empty authorized collection is empty array, not null. Required structural members must remain present or the contract must expose a documented alternate shape. Retention choices and assessment finish states must be explicit and under their owning contracts, not inferred from nulls.

## 21. File upload and download conventions

### 21.1 Upload

Default proposed initial transfer is authorized application-mediated `multipart/form-data`, with explicit metadata/permission (typed intent) and file bytes under declared bounds. Exact transfer/session/range or resumable protocol remains Q-02/private storage qualification; do not require direct browser-to-object-storage grants or choose service. Support separate intent/transfer coordination only if actual metadata and committed verified source remain coherent. The application verifies actual format and permitted limits, permission to upload, current owner, file identity/completeness, and restricted quarantine/staging. No macro/script/embedded external reference execution. Preserve PDF page, slide (independent actual PPT and PPTX support required), UTF-8 TXT paragraph/section and quality/notation context.

| Required behavior | Contract implication |
| --- | --- |
| Private staging before acceptance | Partial upload/file metadata not proof of durable accepted material. If bytes uploaded but DB commit fails, orphan stays private and reconcile. Enqueue/accept only after verified durable scope + input/intent. |
| Transfer retry/replacement | Same authorized intent and verified same actual bytes/semantics recover existing intake; changed bytes create distinct authorized source action/revision. If initiation or commit unknown recover intent by same identity before reupload/processing. |
| Validation and unsupported format | Declared MIME/extension untrusted; actual format, size/expanded bounds, encrypted/corrupt/scanned/unsafe/encoding/quality limitations gate. Request-level failures use 413/415/422 as appropriate; after durable acceptance a discovered processing limitation is operation/material status. |
| Publication | Only validated current authorized source/extraction and independently usable topics published; object promotion not proof of owner publication, reconcile incomplete promotion and stale claim. |

File names for display are sanitized, bounded untrusted labels; no client-selected private path, traversal or active content interpretation. Exact file sizes, expanded resource limits, checksum/transfer integrity mechanisms and upload concurrency remain approved Q-02/security qualification inputs.

### 21.2 Download and private artifact access

Server-controlled authorized file or media response with actual approved Content-Type and Content-Disposition for intended attachment (including safe filename encoding), appropriate completeness/length metadata and private cache controls. Static lesson download is standalone UTF-8 text including validated objectives, explanations, examples, glossary, available visual/notation alternatives, source locations and content revision. It MUST be readable independently of network/audio and cannot imply offline teaching/assessment/synchronization. Account export is separate authorized minimized privacy artifact. No raw storage path, arbitrary public object URL, shared credential or reusable presigned bearer grant that could bypass immediate revocation.

Current authorization is verified on every product-controlled metadata/read/retry/range/download/stream entry, including old references. Stop further transfer where possible after detecting revocation. Content already transferred or downloaded to learner device is outside product deletion control; warn before download/deletion. Proposed default is application-mediated access until storage/transfer qualification demonstrates equivalent current denial. Support range/resume only when verified exact object/version and each range request preserves current access/expiry, with governed 206/416 and safe integrity checks; otherwise retry authorized complete download. Do not claim atomicity between database and object storage, or total recall of external network data. Incomplete delivery detected and retry actionable, no false success after incomplete byte transfer.

See [Security Section 6](../architecture/SECURITY_TRUST_BOUNDARIES.md#6-upload-processing-private-object-storage-and-untrusted-output), [Async Processing Section 13](../architecture/ASYNC_PROCESSING.md#13-object-storage-coordination-and-reconciliation), FR-007–FR-013 and FR-045.

## 22. Correlation IDs, request IDs and tracing

Proposed server-generated opaque UUID per HTTP request, emitted as `X-Request-ID` and in success meta or problem request_id. Each transport retry gets new request ID while stable logical operation and approved billing-attempt/effect identities are preserved. Never allow client-supplied ID to select a different actor/record; caller values are untrusted and either ignored or separately bounded/sanitized for approved correlation, never reflected unsafely. Server correlation header also available on bodyless/file responses where appropriate.

Candidate distributed tracing interoperability using [W3C Trace Context](https://www.w3.org/TR/trace-context/) (traceparent/tracestate only under qualified propagation and redaction, not proof of identity). Validate incoming trace syntax, start new/boundary trace where untrusted or rejected, avoid user identity/credentials/source text in trace, baggage or event tags. Propagate only necessary qualified opaque references for owner job/result/reconciliation across application/worker. Send minimal separate correlation reference to external processor only if task/provider qualified; external assigned ID optional when returned. Request ID, trace ID, operation ID, idempotency key, claim generation, reservation and billing attempt and economic effect all separate; logs do not store raw idempotency keys, tokens or confidential payload/fingerprint material.

## 23. Authentication and authorization response conventions

Preserve proposed managed OIDC and app-controlled session strategy, with provider-neutral identity binding and adult eligibility. Authentication transaction includes state, nonce, applicable PKCE, single-use replay protection, trusted redirect and verified issuer/audience/claims. External provider auth alone grants no internal data access. Session establishment/rotation/revocation, recovery, account linking and sign-out remain application authority. For same-origin browser use, provisional preference is secure HttpOnly app session cookie with qualified SameSite, path/domain and expiry policy, explicit session-bound CSRF header on applicable mutations and allowed-origin checks. Qualify current browser and provider interoperability. Do not select a vendor, concrete challenge, session store, lifetime or broad cross-origin access. Final auth profile must define standards-compliant challenge for reported 401 (including declared scheme and WWW-Authenticate), not invent unsupported Bearer credentials for a cookie-only request.

- 401 authentication missing/invalid/expired: generic sign-in/recovery, clear invalid local proof where appropriate. Auth failures reveal no account existence; login transaction callback may use approved redirect flow with safe error, not arbitrary location. Never automatically replay state-changing command simply on reauthentication; recover current logical operation under verified same actor and scope.
- 403 authenticated but action/CSRF/purpose denied: only where target existence already authorized or no resource visibility revealed. Use generic action failure and safe correction; failed CSRF does not initiate a command.
- 404 absence or hidden resource: same observable code/message and safe response behavior for wrong owner, revoked, nonexistent or disallowed visibility. Avoid hidden existence leaks via response length, timing, count, cache, conditional headers or old link errors; test both allowed control and foreign target.
- Resource queries/commands still enforce current domain/resource/role/purpose, version/exposure and effective owner fences across account, material, summaries, derived records, search, status and transfer. Operation ID or reviewer role alone does not authorize ordinary access. On authority dependency outage, deny new protected work and provide safe unavailable response rather than treating as anonymous content.
- Sign-out commits effective local denial before confirmation; invalidate superseded session, clear browser private state/cache, use approved provider logout/revocation where available. Shared-device recovery and explicit account selection per Q-04. Stale app tab/URL/request cannot reauthorize. Current scoped accepted worker work checks its own claim and authority rather than stale session token.
- CORS default same origin; allow explicitly reviewed origins/headers/methods if required, no arbitrary wildcard for credentialed browser access. CSRF, redirect and cache checks independent of CORS. Secure transport, restrictive cache/no credential leak; exact profile threat review and tests before handling pilot data.

See [Security Sections 4–5](../architecture/SECURITY_TRUST_BOUNDARIES.md#4-learner-identity-authentication-and-session-security) and proposed ADR-012. Do not expose administrative impersonation, arbitrary role addition or developer/debug bypass.

## 24. Rate limiting and throttling responses

Apply policy to approved scopes such as learner, purpose, operation, file/work units, resource class, provider concurrency and overall system capacity through shared runtime admission. Authentication abuse controls, file/request limits, per-learner/operation and global workload quotas, fair queue rotation and aging, and protected purge/interactive assessment capacity follow existing architecture. Avoid blocking current authorized reading, minimal status or protected deletion/removal due solely to discretionary generation budget. Numerical quotas, policy algorithms/window, weights and dynamic headroom require Q-02/Q-04/Q-05 and workload/security qualification. Rate limiting never replaces authorization, atomic multi-cap spend or capacity guard.

| Situation | Behavior |
| --- | --- |
| Temporary approved request frequency or admission limit | 429 `rate_limited`, safe `Retry-After` if reliably established. No duplicate accepted work and no private other-owner counter/plan state. |
| Hard published upload/body size cap | 413 with permitted size/remediation only. |
| Failed or unresolved applicable INR reservation, unsupported pricing or policy terms | No external dispatch; 409 `budget_unavailable` for known current budget/policy constraint where safe, or 503 unconfirmed/unavailable when authority cannot establish outcome; recover same attempt/reservation/settled state. No new send by 429/automatic retry. |
| Shared dependency/capacity outage | 503 and safe retry/recovery guidance if known. Accepted work still visible when authority available. |
| Provider throttling after accepted work | Update existing operation to safe wait/recoverable/unknown state under owner policy; unknown outcome holds exposure, no automatic repeated billing. |

For 429/503/202 polling guidance where documented, `Retry-After` can be delta-seconds or HTTP-date when timing evidence/approved policy supports it; the client respects it but also checks operation state, authorized bounded retry policy and overall deadline. If reliable timing missing, do not fabricate it; recovery/status/manual retry is explicit. Optional quota/status fields or standardized RateLimit header adoption subject to approved policy and compatibility. Do not publish internal cap allocation, provider budget/rates or other learner usage. See [Async Processing Sections 9–10](../architecture/ASYNC_PROCESSING.md#9-queue-priorities-fairness-and-workload-admission).

## 25. Retry and timeout guidance

Use bounded synchronous waits and durable continuation where work is long-running. Default retry strategy for verified transient and authorized safe work is bounded exponential backoff with jitter and provider guidance under approved attempt, elapsed-time, spend and workload ceilings. Exact timeouts, retry counts, lease renewal, queue limits and circuit behavior are qualification decisions. PRD responsiveness indications remain provisional (p95 essential navigation within 2 s, progress indication within 2 s, reviewed normal-length tutor response provisional 30 s p95 on agreed profile); not a transport timeout or provider SLA.

| Condition | Client and server behavior |
| --- | --- |
| Safe authorized GET/status or confirmed no business mutation | Retry transient connection/429/503 within approved policy and Retry-After; reauthorize and respect concealed denial. |
| Client disconnect, 500, 503, 504 or ambiguous command acknowledgement | Retry/recover same logical key and immutable intent, or use known authorized status reference. Do not generate new intent solely because no response. Server resolves durable owner/effect/dispatch before selecting safe recovery. |
| 400/401/403/404/405/406/409/412/413/415/422/428 | Correct input, restore authorized session, refresh current state or obtain required precondition as appropriate; no blind automatic repeat. 409 pending duplicate may be recovered using original key when contract permits. Revocation or supersession blocks ordinary replay. |
| Worker claim expired / dependency interruption | Reclaim only current eligible work, new claim generation, reconcile prior committed owner effect and external intent. No stale publication or repeat solely on lease expiry. |
| Unknown external acceptance/usage | Keep financial exposure, request qualified status or documented safe idempotent replay only with compatible billing semantics and renewed current authorization. Without proof hold for approved review. Separate potentially billable attempt requires new complete reservation while earlier exposure counted. |

Cancel and deletion fence ordinary execution/publication throughout. Preexisting dispatch authorization is not new authority to send after revocation. If a request was authorized first and physical initiation remains ambiguous, stop further transfer where feasible and reconcile actual/uncertain charges. No external exactly-once guarantee. A local deadlock/serialization rollback may permit safe whole-local transaction retry with same identity; unresolved local commit must be resolved first, and never replay external I/O simply because local transaction retries.

## 26. Backward compatibility and deprecation

Within a major version, preserve field semantics, authorization/visibility requirements, identity meaning and outcome/error categories for compatible clients. Add optional documented fields and resources conservatively; avoid required new request fields or removed/renamed/retyped response fields, changed existing enum semantics, stricter assumed defaults, or changing acceptance from confirmed to pending without a compatible contract. Client response decoding should ignore unknown additive fields safely but never assume unknown states or version contexts are ready, authorized, scorable or retryable. Requests continue to reject unsupported writable fields, so newly added fields require compatible client/server capability review.

New mandatory behavior, breaking payload or resource semantics and incompatible lifecycle/exposure changes require major/version review, migration compatibility plan and tests. A security fix, effective revocation, privacy change or invalidation MUST block unsafe exposure immediately even through an old client/API; backward compatibility does not preserve obsolete authorization. Versioned owner facts and private export/assessment contexts remain exact; compatible rollback/forward repair must account for current revocation and unknown charges, not revive old state.

Deprecation policy: document affected contracts, replacement, compatibility behavior, migration support and approved sunset dates after independent review. Publish accessible change guidance and contract tests across supported clients. Evaluate standard deprecation/sunset headers when concrete lifecycle approved; no invented schedule or promise of perpetual version support. Old links/operations require same current authorization, semantic identity and compatible recovery. Versioned schemas, clients and worker payload migration must be reviewed with database design and ADR-024.

## 27. Security and privacy considerations

These shared conventions supplement [Security and Trust Boundaries](../architecture/SECURITY_TRUST_BOUNDARIES.md) and owner rules, not replace them.

- Current actor, role/purpose, owner and all dependency scopes, version, consent, exposure and revocation are mandatory for protected reads, writes, status, retries, counts, cached content and old references. Verify current owner before conditional matching and error disclosure; use app-controlled role/row policy defense and pool context reset subject to database qualification.
- Private API JSON, error, export, media and auth responses default to `Cache-Control: no-store` for browser/shared paths under provisional policy. No public cache or reusable capability URL for learner data. Remembered client display/progress only while authorized; revalidate after reconnect or return to account and remove local private managed state on logout/deletion. If a narrowly allowed cache is later qualified, it must have current access gating, proper Vary/validator and never preserve stale revoked content. See [HTTP caching RFC 9111](https://www.rfc-editor.org/rfc/rfc9111.html).
- Safely validate request body, query, identifiers, declared field types/limits, file metadata/bytes, redirects and cross-origin inputs. Treat source content, citations, conversation/model output and markdown/visual text as untrusted; safe rendering, no direct execution, no arbitrary callback/webhook or external retrieval URL. Protect credentials and storage under reviewed encryption/secret controls.
- No private information in client error details, unauthorized counts, response links, raw diagnostics, hidden markup, storage paths or model outputs. No other-user existence, database internals, stack traces, credentials, protected keys or sensitive learner information. Learner preferences are presentation choices; no disability or health diagnosis. Minimize external provider input, provider statuses and usage exposure.
- Consent purpose and approved optional research/analytics independence; no model training without a separately approved explicit opt-in policy. Individual learner data/private materials; no institutional analytics or administrative access by default.
- Identity owns deletion decision, scope and explicit history choice; application enforces current revocation before confirmation, Recovery independently protects revocation evidence and coordinates propagation, each domain purges its records. Pending independent evidence leaves scope denied and unconfirmed; approved minimal status doesn't reopen access. Default removal of associated history, optional minimal inactive summary only on explicit material-deletion choice, no source links or learning use, separately deletable and removed on account deletion. Proposed active-copy maximum 30 days/backup expiry maximum 90 days remain Q-06 pending; no provider erasure promise. Backup restore isolated until latest protected independent decision coverage, object/owner/job/economic outcome reconciliation and compatible authority verified.
- Spend admission reserves all applicable caps atomically against conservatively qualified maximum before external dispatch. TX-20 unique authorization commit serializes with revocation (TX-22); revocation-first denies, dispatch-first is in flight for lifecycle. Recheck before actual transport and suppress demonstrably uninitiated transfer where possible on observing revocation. Ambiguous transfer or provider usage retains exposure; stop further transfer where possible, reject late educational publication and reconcile actual charge. Network handoff cannot be committed atomically with PostgreSQL revocation. No repeated send from old claim or unsafe unknown retry.

Review threat acceptance for IDOR, forged session/callback/CSRF, malicious file, prompt injection, answer leakage, unsupported visuals, two-user isolation, private storage/read caches, stale claim, cancellation/deletion race, recovery, unknown provider charge and protected logging before pilot. Security/accessibility guarantees require implementation/real-user evidence, not specification alone.

## 28. Observability and audit requirements

Collect purpose-limited structured event information sufficient to correlate transport attempt, logical operation, authorized owner, status transition, technical failure class, revision or claim generation where required and protected economic effects. Use approved opaque references, not raw private data. Instrument web/worker duration, material readiness, queue age, admission/fairness, retries, failure and unknown outcome, quality limitations/evaluation uncertainty, budget reserve/settle/reconcile, deletion obligations and overdue recovery. Separate educational metric, access metric, operating cost and engagement. Keep restricted reporting distinct from learner status.

Audit authoritative decisions through owning contracts: account/session revocation, consent purpose, scoped reviewer corrections/invalidation, protected deletion decision and independent receipt, owner purge/restore proof, verified economic event. Capture necessary actor/purpose, expected revision, outcome and effective time under approved protected retention. Do not rely on ephemeral request logs as durable acceptance, revocation proof or financial ledger.

Routine telemetry MUST exclude raw uploads, snippets, prompts, answers, auth/CSRF proofs, tokens, secrets, raw idempotency keys, raw sensitive identifiers/metadata, private provider payloads or disability information. Minimize and protect restricted operational evidence under Q-06; sanitize logs/headers, allow narrowly scoped access to diagnostics and audited recovery/review. Qualified alerting on stalled work, budget discrepancies, overdue deletion/processor removal and recovery failures without exposing private data. Auditable break-glass/reviewer roles and named operator permissions remain unresolved Q-06/Q-08. NFR-012 tests simulated fault visibility with no confidential payload.

## 29. API documentation and schema conventions

Proposed subsequent contract specification uses machine-readable OpenAPI with a compatible JSON Schema profile for HTTP interfaces. Evaluate supported OpenAPI 3.1 tooling (or another qualified compatible version) before selection; no generator/dependency/version commitment. Internal typed domain contracts and persistence do not become generated public APIs. See [OpenAPI Specification](https://spec.openapis.org/oas/v3.1.0.html).

Every endpoint specification must document: logical resource/owner/command ID; auth/purpose and exposure; current scope/version requirements; HTTP method/path and media negotiation; required/optional/nullable/writeable fields and validation; request success/accepted/failure/problem examples; idempotency scope, fingerprint and expiry/recovery; conditional update validator; pagination/filter/sort and bounds; status and retry; all relevant ownership/transaction/async/external effect/revocation boundaries; FR/NFR/journey/ADR/DB linkage. Domain state enumerations distinct from transport. Reuse agreed envelopes/problems/ID/time/operation patterns, and document code-specific actions and localization.

Prefer explicit object schemas, documented enum handling and date/time/decimal-string/identifier formats, optional versus nullable fields and rejected unknown writable fields. Specify additional response member compatibility, mutually exclusive alternatives and state-dependent required fields (e.g. authorized result reference only when published). Validate generated/handwritten examples and actual behavior including response media/bodyless statuses. Include negative authorization, invalid/stale state, duplicate key, lost acknowledgement, unknown provider, hidden assessment content, deletion and accessibility contract tests. Never generate examples containing private or realistic secret content. Full endpoint catalog, OpenAPI artifact, auth/security/async and integration implementation are later approved work.

## 30. Examples of standard request and response patterns

All identifiers/data below are synthetic. Braced URI components stand for later endpoint specifications; no concrete domain route, complete resource schema, session credential or new field requirement is established by these illustrations. The examples use the proposed common envelope/problem/operation fields. HTTPS, approved authorization and current scope checks are implicit in each successful protected operation. Header blocks omit unrelated headers.

### 30.1 Authorized collection

Illustrative request:

```http
GET /api/v1/{collection}?sort=-created_at,id
Accept: application/json
Accept-Language: en
```

```http
HTTP/1.1 200 OK
Content-Type: application/json
Content-Language: en
Cache-Control: no-store
X-Request-ID: 729d5335-e70f-4dc1-a73e-410ef8afdc5a
```

```json
{
  "data": [
    {
      "id": "36ad4c01-8840-4efb-9720-196574e9a6fc",
      "created_at": "2026-12-20T12:34:56.000Z"
    }
  ],
  "meta": {
    "request_id": "729d5335-e70f-4dc1-a73e-410ef8afdc5a",
    "pagination": {
      "has_more": false,
      "next_cursor": null
    }
  }
}
```

An actual list declares permitted fields, sort semantics and bounds; its empty result uses data array `[]`. Counts and continuation never disclose other owners.

### 30.2 Conditional current-state update

Illustrative request following an authorized editable representation with ETag `"edit-r7-v1"`. Idempotency key included if this command has declared retry-sensitive effects.

```http
PATCH /api/v1/{collection}/{id}
Content-Type: application/merge-patch+json
If-Match: "edit-r7-v1"
Idempotency-Key: "71b3c6d9-9762-42f5-8f65-f4937cc189eb"
X-CSRF-Token: {session-bound-proof}

{"display_label":"Example"}
```

The owner validates the editable field and current revision/authorization and commits one update. A confirmed 200 returns the documented current resource/envelope and a new appropriate ETag. Example stale validator for a currently visible resource:

```json
{
  "type": "urn:myteacher:error:precondition_failed",
  "title": "The resource has changed",
  "status": 412,
  "detail": "Refresh the current information before applying your changes.",
  "code": "precondition_failed",
  "request_id": "67a70e91-8d46-4a57-a78d-2a3bdf7b46cd",
  "retryable": false,
  "recovery_action": "refresh"
}
```

This body is delivered as application/problem+json with matching X-Request-ID and 412. A duplicate of an already committed action with the same immutable idempotency context recovers that effect rather than re-executing the stale patch. Hidden ownership instead produces the safe 404 profile.

### 30.3 Accepted AI preparation or other durable command

The synthetic command uses a stable idempotency key and transport-specific approved session proof. Its resource-specific input body is for later design.

```http
POST /api/v1/{collection}/{id}/{command}
Content-Type: application/json
Idempotency-Key: "a4c92614-0d50-4919-aa64-cb009656c259"
X-CSRF-Token: {session-bound-proof}
```

After confirmed atomic acceptance and current scope validation:

```http
HTTP/1.1 202 Accepted
Content-Type: application/json
Cache-Control: no-store
Location: /api/v1/{operation-collection}/a1b2c3d4-1111-4a22-8b33-123456789abc
X-Request-ID: 202cec2a-57ad-43a3-8bcb-23b2813af2dd
```

```json
{
  "data": {
    "operation_id": "a1b2c3d4-1111-4a22-8b33-123456789abc",
    "operation_state": "queued",
    "created_at": "2026-12-20T12:35:00.000Z",
    "updated_at": "2026-12-20T12:35:00.000Z"
  },
  "meta": {
    "request_id": "202cec2a-57ad-43a3-8bcb-23b2813af2dd"
  },
  "links": {
    "status": "/api/v1/{operation-collection}/a1b2c3d4-1111-4a22-8b33-123456789abc"
  }
}
```

Location and status URI are schematic only; the final route is resolved by later endpoint design. On a lost acknowledgment, resend same logical action/key, or recover status if operation ID known. A new X-Request-ID does not allocate a new operation. For an AI-backed command, accepted generation is not yet a dispatch authorization or reserved capacity proof; actual dispatch requires confirmed all-cap reservation and current authorization.

### 30.4 Current status after uncertain external outcome

An authorized GET of the operation status returns 200:

```json
{
  "data": {
    "operation_id": "a1b2c3d4-1111-4a22-8b33-123456789abc",
    "operation_state": "needs_attention",
    "created_at": "2026-12-20T12:35:00.000Z",
    "updated_at": "2026-12-20T12:36:00.000Z",
    "limitation": {
      "code": "outcome_unconfirmed",
      "message": "We are checking the result. Do not submit the same action again.",
      "retryable": false,
      "recovery_action": "check_operation"
    }
  },
  "meta": {
    "request_id": "60e33561-3a2e-4d1c-932b-5459cb8e6ad2"
  }
}
```

This is a status representation, not an HTTP problem or evidence that the external charge is zero. The Spend authority retains uncertainty. Check operation meaning applies only to authorized status; none of provider payload, reservation identity or internal cost counter appears.

### 30.5 Conflicting idempotent request

Example response to a currently authorized command that reuses its scoped key for changed immutable input (HTTP 409, problem media type):

```json
{
  "type": "urn:myteacher:error:idempotency_conflict",
  "title": "This request key is already in use",
  "status": 409,
  "detail": "Check the earlier action before submitting a different one.",
  "code": "idempotency_conflict",
  "request_id": "ee264077-3dc4-4407-b379-5ca1a8b6064b",
  "retryable": false,
  "recovery_action": "check_operation"
}
```

Do not include an original operation reference unless currently authorized and safe. The command does not replace the original reservation or assessment finish.

### 30.6 Localized field-validation problem

Example 422 with `Content-Type: application/problem+json`, `Content-Language: hi` and matching request ID. This hypothetical allowed field is used for profile illustration, not a selected endpoint or compulsory profile attribute:

```json
{
  "type": "urn:myteacher:error:validation_failed",
  "title": "जानकारी की जाँच करें",
  "status": 422,
  "detail": "दिए गए विकल्पों में से एक चुनें।",
  "code": "validation_failed",
  "request_id": "a338ec62-5132-4f90-a430-6500287132f6",
  "retryable": false,
  "recovery_action": "correct_input",
  "field_errors": [
    {
      "field": "/language",
      "code": "unsupported_value",
      "message": "यह भाषा विकल्प उपलब्ध नहीं है।"
    }
  ]
}
```

Machine keys remain English stable identifiers while human-readable text localizes; actual approved translations and field names require later review. The UI links the error to its accessible field/summary and permits correction without relying on color/audio. A wrong but allowed assessment answer uses normal Assessment response evaluation, not this validation problem.

### 30.7 Concealed visibility and no-content response

For an authenticated learner requesting another owner's or hidden/revoked material, use the same safe 404 problem as a nonexistent target, without exposing title, owner, state or last modified date:

```json
{
  "type": "urn:myteacher:error:resource_not_found",
  "title": "Resource unavailable",
  "status": 404,
  "detail": "This resource is not available.",
  "code": "resource_not_found",
  "request_id": "82ee11bb-358d-404b-b9cc-8c8b2e228b42",
  "retryable": false,
  "recovery_action": "none"
}
```

For a confirmed local sign-out action intentionally returning no content:

```http
HTTP/1.1 204 No Content
Cache-Control: no-store
X-Request-ID: 261269ea-3297-4485-b0b7-29db4531b99e
```

No body is sent. Session clearing follows the qualified profile. Deletion coordination that is durably accepted but still pending independent protection may return only an explicit pending operation when safe, not a confirmed deletion or 204 implying purge. Effective denial stays in force and confirmation still requires the durable protected decision evidence.

### 30.8 Educational result and pending evaluation distinction

After Assessment durably accepts an explicit finish for a following-lesson assessment, its contract returns a confirmed finish or accepted evaluation work reference as appropriate. The item/response snapshot is authoritative. The related evaluation may be pending or later valid, uncertain, invalidated or corrected. Teaching's lesson-end fact and Assessment's finish fact allow Evidence to derive FR-041 completion independently of scoring.

An initial diagnostic may be skipped or yield a recommendation with unknown support. A safe view can expose a starting recommendation and its limitations, but may not publish it under a confirmed-gap/mastery field or represent it as improvement. Evidence may later derive a tentative supported gap from valid active Assessment facts, with provenance and eligibility; a matched valid pre/post measure is a different outcome. Specific schema, field names and permitted exposures of these domain views belong to API Contracts. This example is intentionally semantic rather than a generic shared score/status JSON payload.

## 31. Traceability to existing requirements and decisions

### 31.1 MVP requirements coverage

This traceability groups each MVP identifier range according to its primary convention obligations and preserves the detailed one-to-one functional requirement and resource mapping in [API Requirements Section 18](API_REQUIREMENTS.md#18-prd-functional-requirement-traceability). Inclusive ranges below cover exactly FR-001 through FR-045; cross-cutting conventions apply throughout. All 14 journey mappings remain in [API Requirements Section 20](API_REQUIREMENTS.md#20-user-journey-traceability).

| FRs | Convention obligations (sections) and primary resources |
| --- | --- |
| FR-001–FR-006 | Sections 6, 8, 9, 12, 16, 17, 20, 23, 27 — account, eligible access, optional settings and language, consent/export/deletion/report. AR-01–AR-07. |
| FR-007–FR-013 | Sections 7, 11–18, 21, 24–25, 27 — true-format private intake, permission/limits, durable processing and accessible status, same-intent retry and safe deletion. AR-08–AR-10, AR-32. |
| FR-014–FR-020 | Sections 9, 10, 12–15, 17, 21, 27 — extraction/structure/visual/table limitations, versioned authenticated source, quality/withdrawal and scoped retrieval. AR-11–AR-14, AR-29. |
| FR-021–FR-024 | Sections 6, 9–10, 16–18, 27 — exact CLO and blueprint readiness, authorized objective selection and independent optional diagnostic/unknown distinction. AR-12, AR-15–AR-17. |
| FR-025–FR-030 | Sections 8–12, 15–18, 22–25, 27 — lesson/position, examples, multilingual turn, verified source/uncertainty, correction and report. AR-17–AR-19, AR-07, AR-33. |
| FR-031–FR-033 | Sections 6, 9–13, 16–18, 20, 27 — issued item/exposure, exact response/finish, authoritative valid/uncertain evaluation and permitted feedback. AR-20–AR-24. |
| FR-034–FR-035 | Sections 10, 15–18, 20, 27 — tentative eligible gaps, learner-controlled next step and fresh comparable reassessment; no diagnostic starting suggestion promoted to measured evidence. AR-25, AR-27. |
| FR-036–FR-040 | Sections 8–10, 12–13, 18–21, 29 — semantic/accessible errors/status, independent text/transcript/caption timing, optional narration and validated visual/notation meaning. AR-03, AR-29–AR-30. |
| FR-041–FR-044 | Sections 6, 10, 14, 16–20, 27 — committed lesson end/following assessment finish, separately eligible evidence/history/retired summary and revision, withdrawal and safe read. AR-24–AR-28. |
| FR-045 | Sections 10, 18, 21, 23, 27 — complete authorized standalone UTF-8 static text with version/locators, safe retry, local copies warning and deletion denial. AR-31. |

FR-046–FR-049 remain Post-MVP (expanded formats, longitudinal Learning Genome/adaptation, explain-back); FR-050–FR-056 remain Advanced (virtual AI teacher, interactive diagrams, simulations, multi-agent workflows, interactive offline, additional languages and sign language). The conventions do not create contracts for these or for institutional administration, clinical diagnosis or voice cloning.

### 31.2 NFR coverage

| Requirement | Convention relationship |
| --- | --- |
| NFR-001 Accessibility quality | Sections 8–13, 18, 20–21, 29; accessible message/status/equivalent fields and actual-user release gate. |
| NFR-002 Interactive responsiveness | Sections 11, 18, 24–25; bounded interaction, durable wait and provisional approved pilot evidence. |
| NFR-003 Bandwidth and interruption tolerance | Sections 10, 14, 16, 18, 21, 25; text-first delivery, bounded lists, reconnect/idempotency and static text. |
| NFR-004 Reliability and recoverability | Sections 11, 16–18, 21, 25–27; confirmed acceptance, retry/revoke and restore. |
| NFR-005 Security and isolation | Sections 5–6, 8, 12–17, 21–23, 27; independent access/field exposure, concealed visibility and current fences. |
| NFR-006 Data minimization and default privacy | Sections 9–13, 15, 22–23, 27–28; minimal purpose-specific views, consent and provider/diagnostic minimization. |
| NFR-007 Retention, export and deletion | Sections 16, 18, 21, 23, 27–28; current denial, protected independent decision and physical obligations. |
| NFR-008 Educational AI quality | Sections 9–10, 13, 15, 18, 27; verified source/outputs, uncertainty, reviewed evidence. |
| NFR-009 AI and untrusted-content safety | Sections 8–9, 12–13, 15, 21, 27; bounded validation, parser isolation, limited provider context. |
| NFR-010 Learning data integrity | Sections 6, 10, 16–20, 26–27; exact revisions, owner facts, eligibility and corrections. |
| NFR-011 Multilingual quality | Sections 8–10, 12–13, 15, 20–21; accurate tags/terminology, stable codes, text/equivalence. |
| NFR-012 Operational visibility | Sections 12, 18, 22, 24–25, 28; safe correlation, monitoring and evidence. |
| NFR-013 AI cost control | Sections 16, 18–19, 24–25, 27–28; all-cap atomic reserve, unknown hold and settled actual once. |
| NFR-014 Maintainability and capability boundaries | Sections 2–7, 16–18, 26, 29; versioned contracts and one authoritative writer. |
| NFR-015 Device and assistive-technology compatibility | Sections 8, 10, 12–14, 18, 21, 23, 29; approved configuration and independent task evaluation. |
| NFR-016 Usability and understandable recovery | Sections 10–13, 16–18, 21, 24–25; localized safe limitation and actionable recovery, controlled learner decisions. |

### 31.3 ADR traceability and maturity

The source [Architecture Decisions](../architecture/ARCHITECTURE_DECISIONS.md) remains 20 proposed, 4 deferred and 0 accepted. This document recommends shared convention choices without changing those statuses.

| ADR | Status | Convention dependency |
| --- | --- | --- |
| ADR-001 | proposed | Shared modular HTTP/application interface; async separate execution; Sections 3, 18. |
| ADR-002 | proposed | Owner command boundaries and separate evidence/assessment; Sections 3, 10, 17. |
| ADR-003 | proposed | Browser consumers, accessible and low-bandwidth response behavior; Sections 8, 10, 23. |
| ADR-004 | proposed | Candidate application runtime/validation, no implementation commitment; Sections 9, 13, 29. |
| ADR-005 | proposed | Local transactional persistence and constrained references; Sections 16, 17. |
| ADR-006 | proposed | Durable acceptance, leases, retries and deduplicated publication; Sections 16–18, 25. |
| ADR-007 | proposed | Private storage and current access; Section 21. |
| ADR-008 | proposed | Restricted processing, supported actual formats and intake qualification; Sections 13, 21. |
| ADR-009 | proposed | Exact CLO/assessment/provenance/version compatibility; Sections 6, 10, 17, 26. |
| ADR-010 | proposed | Four-strategy multilingual retrieval comparison; Section 15. |
| ADR-011 | proposed | Qualified task and provider-independent output; Sections 10, 16, 25, 27. |
| ADR-012 | proposed | OIDC/local authority, owner and evaluated database defense; Sections 8, 23, 27. |
| ADR-013 | proposed | Immediate revocation, retention/history choice, removal/restore; Sections 18, 21, 27. |
| ADR-014 | proposed | Equivalent accessible content/assessment, localization and optional speech; Sections 8–10, 13, 21. |
| ADR-015 | proposed | Contract, security, failure and actual user/expert tests; Section 29. |
| ADR-016 | proposed | Restricted runtime/processing packaging; Sections 21, 27. |
| ADR-017 | proposed | Hosting/monitoring/cost evidence; Sections 22, 24, 28. |
| ADR-018 | deferred | Dedicated broker/cache reconsideration subject to evidence; Sections 18, 27. |
| ADR-019 | deferred | Conditional vector deployment after comparison; Section 15. |
| ADR-020 | deferred | Independent services only after measured justification; Section 3. |
| ADR-021 | deferred | No vendor-specific public interface or provider guarantee; Sections 8, 21, 23, 25. |
| ADR-022 | proposed | Topic completion independent of eligible evidence and diagnostic state; Sections 10, 18, 20. |
| ADR-023 | proposed | Atomic all-cap reservation, economic effects and uncertain external execution; Sections 16–19, 24–27. |
| ADR-024 | proposed | Independent revocation recovery, isolated restore and version compatibility; Sections 17, 25–28. |

Database constraints from all six Phase 3.3 deliverables remain applicable through [API Requirements Section 12](API_REQUIREMENTS.md#12-database-and-transaction-integrity-requirements): 83 logical groups, 234 relationship roles, 109 proposed tables, 109 primary keys, 363 FKs, 225 ordinary unique-constraint candidates, 21 partial unique index rules and 255 row-local checks (973 proposed enforcement rules), 571 index candidates and 26 transaction cases. These counts match the current [Physical Schema Design catalog](../database/PHYSICAL_SCHEMA_DESIGN.md#3-proposed-table-catalog), including C254 (typed cap namespace consistency) and C255 (operation/learner cap subject-reference equality) under [P097 spend.caps](../database/PHYSICAL_SCHEMA_DESIGN.md#p097--spendcaps). Resource, conditional write, cursor and operation contracts must respect scoped exact references, owner authority, deterministic lock ordering, current fences and stable result/economic effects. The conventions do not select physical schema or index deployment.

## 32. Open decisions and unresolved questions

### 32.1 Product and architecture dependencies

All ten questions in [PRD Section 23](../product/PRD.md#23-open-product-questions) remain open.

| Question | Impact on shared conventions and next evidence |
| --- | --- |
| Q-01 | Permitted STEM corpus/levels and reference fixtures shape source, quality, content and assessment validation. |
| Q-02 | Exact file/body/page/slide/queue/list/search/admission bounds, retry/work budget and independent legacy format feasibility; evidence before numeric limits. |
| Q-03 | Hindi/Hinglish script, terminology, language tag mapping, narration voice and approved localized messages/representations. |
| Q-04 | Adult eligibility, identity linking/recovery, safe shared-device return, session scheme, CSRF, token/cookie/lifetime and authentication challenge qualification. |
| Q-05 | Assessment pair/difficulty and validity, thresholds, cost budgets, qualified providers/tasks/pricing/FX/max billable bounds, retry eligibility and overage accounting. |
| Q-06 | Privacy/deletion/history choices and active/inactivity, proposed 30/90-day and export/audit windows, idempotency/recovery evidence minimization, cursor/receipt lifetime, processor terms and protected revocation/restore. |
| Q-07 | Approved browser/device/accessibility/language/network matrix, content/media and response tests, provisional timing and measurable gate. |
| Q-08 | Review/dispute/correction workflow, scoped authority and minimized status/audit exposure. |
| Q-09 | Supported visual/notation limits, validation owner, localization and source/assessment withdrawal/quality categories. |
| Q-10 | Future FR prioritization without new MVP API or compatibility commitment. |

### 32.2 Proposed profile choices and future work

These decisions are made only at the convention proposal level: path-major versioning, opaque UUID textual resources, REST-like methods, snake_case JSON success envelope, RFC 9457 problem extension, stable codes and actual-language declarations, cursor pagination, explicit idempotency header and replay scope, strong conditional write validators, operation references and polling, UTC timestamp/integer duration and exact monetary string format, application-mediated private transfer and server request correlation.

Remaining qualification includes:

- Reviewer approval of convention profile and endpoint-specific semantic/version/exposure contracts, compatibility strategy and actual OpenAPI/JSON Schema tooling selection.
- Identity/session transport including challenge, trusted origin/callback, CSRF proof and shared-device tests, download/resume and protected deletion-status channel. No guessed status proof or vendor selection.
- Exact idempotency/fingerprint canonicalization, secure record retention/freshness boundary, operation and cursor lifetime, current-authorization check in replay, and verified durable outcome recovery.
- PostgreSQL version/driver/roles and actual lock-mode or conditional-update matrix, implicit FK/index interactions, deadlock/serialization classification, policy guard/cap races and queue/consumer deduplication. Query plan, bounded pagination, contention, timeouts, rate/admission policy, workload and recovery qualification evidence.
- Provider task/model, billable maximum and INR basis, status/idempotent replay support, charge/reconciliation evidence and approved processor removal/retention terms; compare retrieval strategies before selecting deployment.
- Actual accessibility/user and educational quality validation, release thresholds, security regression/failure and recovery rehearsals, and compatible migration/rollback. No runtime success or compliance claim.

### 32.3 Review handoff

Subsequent API Contracts should map selected logical resources to concrete paths/methods and exact per-operation schemas using this common profile, while defining every action's current authority, field exposure, lifecycle, validation, idempotency and concurrency rule. Async Workflow specification expands operation/status and cancellation examples across actual workflows, including uncertain billable effects and protected cleanup. API Security specifies final profile details, review and negative cases. Contract Validation links every FR/NFR/journey/ADR/database invariant to actual tests and evidence. No additional file, implementation, dependency, migration or provider selection follows from this specification.
