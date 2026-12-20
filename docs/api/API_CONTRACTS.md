# MyTeacher AI — API Contracts

**Phase 3.4.3 — Proposed complete MVP contract design for independent review**

**Authoritative baseline:** current main commit `b6a36ba8bd373bd4e93920b4428594afa3e45107`.

## 1. Scope, authority and maturity

Specify canonical learner application HTTP contracts and the restricted logical owner/worker contracts needed to implement the complete AR-01–AR-34 inventory. These are design contracts, not implemented routes or runtime proof. The API Requirements and API Conventions govern every contract; the approved product requirements, architecture and database design remain authoritative. Numeric limits, provider/security/retention decisions and actual technical qualification remain open where named. All 45 MVP FRs, 16 NFRs, 14 journeys and six persona contexts remain acceptance obligations. P1 requirements are included. FR-046–FR-049 stay Post-MVP; FR-050–FR-056 stay Advanced. No independent services, institutional classroom model, clinical/disability inference, longitudinal Genome/adaptation, explain-back, arbitrary search, interactive offline synchronization or unapproved vendor/queue/database is introduced.

| Governing source | Files |
| --- | --- |
| API baseline | [Requirements](API_REQUIREMENTS.md), [Conventions](API_CONVENTIONS.md). |
| Product | [PRD](../product/PRD.md), [Scope](../product/SCOPE.md), [Personas](../product/PERSONAS.md), [Journeys](../product/USER_JOURNEYS.md). |
| Architecture | [Principles](../architecture/ARCHITECTURE_PRINCIPLES.md), [Stack evaluation](../architecture/TECH_STACK_EVALUATION.md), [ADRs](../architecture/ARCHITECTURE_DECISIONS.md), [System](../architecture/SYSTEM_ARCHITECTURE.md), [Components](../architecture/COMPONENT_DESIGN.md), [Data flows](../architecture/DATA_FLOW.md), [Async processing](../architecture/ASYNC_PROCESSING.md), [Security](../architecture/SECURITY_TRUST_BOUNDARIES.md). |
| Database | [Requirements](../database/DATABASE_REQUIREMENTS.md), [ER diagram](../database/ER_DIAGRAM.md), [Logical model](../database/LOGICAL_DATA_MODEL.md), [Physical design](../database/PHYSICAL_SCHEMA_DESIGN.md), [Index/query](../database/INDEX_AND_QUERY_DESIGN.md), [Transactions](../database/TRANSACTION_AND_INTEGRITY_DESIGN.md). |

ADR maturities remain 20 proposed, 4 deferred, 0 accepted. The concrete paths/schema names below are Phase 3.4.3 design proposals, not changes to the ADR register. Database mappings reference logical groups and selected transactions; fields are authorized resource/owner projections, not table dumps or new persistence columns.

## 2. Common contract rules (apply to every endpoint)

### 2.1 Transport, identity and headers

Use `/api/v1` exact canonical lower-kebab-case resource paths; no trailing-slash redirects for writes. Every `{..._id}` path parameter in Section 5 is an opaque canonical lower-case non-nil UUID (ID), required and percent-decoded/validated once. Resource type, parent relationship, owner, all material/summary dependencies, exact revision, role, purpose, current authorization, consent, exposure and deletion fence are derived/verified on the server before read or write. Syntax or existence of an ID, cursor, ETag, operation ID or key does not confer access. No learner/user selector granting arbitrary ownership; `me` is server-derived. An authorized parent cannot grant unscoped child access. Worker/reviewer/internal contracts in Section 6 use trusted current purpose/claim, not browser tokens, and are not public HTTP endpoints.

| Header profile | Required request headers and semantics |
| --- | --- |
| R | Qualified current local session proof (provisional secure HttpOnly same-origin cookie per ADR-012/Q-04), Accept application/json (problem media type accepted); optional Accept-Language, traceparent. GET no body. |
| V | R, return strong ETag on declared current editable representation, optionally authorized If-None-Match only if qualified cache policy allows. Default private no-store; do not provide stale cached private content. |
| C | Session proof + X-CSRF-Token for applicable cookie mutation, Idempotency-Key single quoted canonical UUID, Accept as R, Content-Type application/json for body. |
| M | C + single quoted strong If-Match of selected current edit representation; PATCH uses application/merge-patch+json where specified, PUT/POST application/json. Same accepted key recovered before stale re-execution, then validate new mutation's current validator. 428 absent, 412 stale after authorization. |
| C0 | Session proof + CSRF + Accept, no body or idempotency key; sign-out revokes local session. |
| A | Qualified pre-auth browser/origin binding, Accept application/json, Content-Type application/json for login transaction initiation. No ordinary learner proof required, no caller-controlled issuer/redirect or idempotency dispatch key. |
| B | Bound pre-auth callback browser/transaction proof, trusted configured issuer, state, applicable code/nonce/PKCE; no body. Dedicated approved auth redirect flow. |
| U | C except Content-Type multipart/form-data with boundary; one metadata part application/json and one file part; no raw caller-provided storage URL. |
| D | Current session/owner proof, Accept declared binary media or */*, safe problem media, no body. No range/resume baseline; if unsupported Range ignored and complete authorized 200, never leak unauthorized size. |
| DS | R for currently authorized deletion-decision scope. Separate narrow post-account-revocation status proof profile explicitly pending Q-04/Q-06; ordinary revoked session cannot authorize status, no unsupported header/token assumed. |

All successful/errors receive server-generated X-Request-ID; optional trusted trace context after validation. Use UTF-8 JSON, no BOM, actual user-facing Content-Language when localized. Learning language application enum is separate from BCP 47 representation tags and UI error language. Same-origin profile provisional; exact OIDC issuer/client, callback claim handling, state/nonce/PKCE validation, session/challenge, CSRF issuance/rotation and account binding/recovery remain qualification dependencies. Never choose a provider. Browser login callback may redirect only to approved app UI return; bodyless responses/redirects use standard HTTP headers. No credential, raw payload, source paths or secret in examples/logs.

### 2.2 Response, error and pagination profiles

Follow [API Conventions Sections 8–15](API_CONVENTIONS.md#8-request-headers-and-content-negotiation). JSON success is `{"data": <declared type>, "meta": {"request_id": "<ID>"}, "links"?: {...}}`; collection data is array, meta.pagination has has_more boolean and next_cursor opaque string or null. All response IDs illustrative. No success boolean or HTTP 200 for rejected commands. 201 creation returns authorized Location where addressable; accepted unfinished command uses 202 with Location and links.status pointing to E65. 200 polling can describe a failed business operation; no transport error for a normal authorized status view. 204/303/binary/HEAD/304 no JSON envelope. 200/201/202 JSON Content-Type application/json, private Cache-Control no-store; problem body application/problem+json. For JSON errors, `Problem` below is the common response (not inside data). Status matches actual HTTP status and X-Request-ID matches request_id.

| Status | Common condition / code / recovery (in addition to each endpoint-specific cases) |
| --- | --- |
| 400 | invalid_request or idempotency_key_required, malformed syntax/unsupported controls, correct_input. |
| 401 | authentication_required, missing/expired/invalid local proof or qualified auth flow failure, sign_in. WWW-Authenticate challenge per qualified scheme (not assumed Bearer). |
| 403 | action_forbidden or csrf_invalid where no hidden existence revealed, none/sign_in. Unauthorized hidden resource uses 404. |
| 404 | resource_not_found for absent, foreign, revoked or hidden resource, same generic safe representation, none. |
| 405/406 | method_not_allowed with Allow for visible route; not_acceptable for unsupported successful representation, correct_input. |
| 409 | idempotency_conflict, state_conflict, incompatible_revision, budget_unavailable or cursor_stale; refresh/check_operation or wait only where policy permits. |
| 412/428 | precondition_failed / precondition_required on supplied stale or missing required validator; refresh and reconcile. |
| 413/415 | payload_too_large / unsupported_media_type, correct_input or replace_material. |
| 422 | validation_failed with safe field_errors, correct_input. Wrong but schema-valid learner response is normal Assessment input. |
| 429 | rate_limited for approved temporary admission/rate limits, wait with Retry-After if established. Hard budget refusal is 409 or unavailable/unconfirmed; no retry without checking. |
| 500/503/504 | internal_error / service_unavailable or outcome_unconfirmed / upstream_timeout, check_operation or report as appropriate. Ambiguous acceptance or external handoff never implies no effect. |

These common errors apply to every declared profile as relevant (e.g. write preconditions only M, transfer/media checks U/D, no 401 requirement for U actor except failed auth, generic concealed 404 before protected checks). Endpoint rows identify additional meaningful state/business errors. Stable application codes localized safely; field_errors only safe submitted field pointers, never hidden keys, stack traces, provider detail, private data or foreign existence. New codes method_not_allowed/cursor_stale are compatible explicit extension proposals; no different envelope. For problem and operation failure shapes see Section 3. Unavailable current authorization denies protected ordinary work; dependencies may fail while independently confirmed authorized resources survive.

All collections use keyset cursor following Conventions Section 14: limit positive within later approved cap/default (sample is illustrative), cursor opaque bound to actor/scope/route/filter/sort/version, reject tampered/malformed as 400 and expired/incompatible visible context as 409 cursor_stale; reauthorize each page. Default order given in each endpoint; stable ID tie-breaker; no total count by default. Missing filter = current permitted scope; disallow unknown/duplicated controls. Null not a query wildcard. No arbitrary URL search or client SQL. Source retrieval internal before ranking and at use. All lists and metadata remain bounded, and actual query plans/current role isolation require qualification.

### 2.3 Owner, concurrency, durability and state

- **Commands** use the stable scoped logical action with same idempotency key and semantic fingerprint across retries. Include target, typed input, exact expected revision and immutable qualified terms; no transport/request ID in fingerprint. Changed payload is 409, concurrent duplicate resolves one committed operation/effect or explicit unconfirmed; no blindly repeated action. Return current authorized result/status for same accepted identity. Key retention/freshness/tombstone and privacy approval remain Q-02/05/06; after expiry never claim a known unknown/high-impact action is safe to repeat without recognized intent and reconciliation. Current authorization applies again on replay. Non-retryable malformed/invalid requests do not create accepted intent.
- **Concurrency:** editable resource GET profile V returns representation strong ETag (not raw revision). M checks current authorized validator atomically with owner transition; no stale overwrite, no wildcard or weak bypass. Parent Attempt ETag changes after issued response or finish change. Prior committed duplicate is resolved before freshness check, while stale new command rejects 412. Domain pinned revisions independently validated. Actual lock modes, guards, cap order, FK/unique contention and rollback/recovery require implementation proof under [Transactions Section 2](../database/TRANSACTION_AND_INTEGRITY_DESIGN.md#2-transaction-isolation-choices-and-lock-ordering).
- **Acceptance:** 202 only after durable committed owner/work intent, distinct logical operation, job, claim/generation and billing attempt, no accepted source backed by staged bytes only. 201/200 confirmed owner effect; ready/published resources only if verified and authorized. A confirmed assessment finish returns 200 even if evaluation pending. Owner publication plus downstream intent commits atomically, consumer dedup/reauthorization. Conditional reads, cursor and status never bypass current fences or dependent revision.
- **Deletion:** Identity resolves explicit authorized scope/history choice, immediate effective denial and independent protected receipt before confirmation. Runtime fences ordinary work and Recovery coordinates independently protected propagation; each owner purges own records. Active-copy, backup and processor status separate. Scope pending with effective denial can return only safe pending intent 202, not confirmation. Account deletion removes retained summaries. Proposed 30/90-day targets pending Q-06; local downloads learner-controlled. Restore isolated until latest independent evidence and object/work/charge/projection reconciliation checked.
- **Educational integrity:** Assessment owns attempts/issued choices, response, finish and key/rubric/evaluation/feedback. No grade or evidence write by client or Teaching; no hidden item/answer/keys/rubrics in payload, model context, accessibility or logs. Evidence derives observations and measured pairs separately. FR-041 completion requires compatible lesson end + following-lesson Assessment submission/explicit finish, regardless of score/eligibility; diagnostic alone never completes. A starting diagnostic recommendation is distinct from observed gap or mastery. Withdraw invalidated evidence and recalc surviving eligible support without reversing valid completion solely on evidence withdrawal. Material deletion removes active progress. No retired summary used for personalization, evidence or metrics.
- **Spend/dispatch:** all web and worker billable work uses one shared Spend authority, qualified task/pricing/model/FX/usage maximum, stable typed cap/window U219 (C254/C255), every applicable cap atomically reserved, separate immutable billing attempt and verified original allocation economic effects. Revocation commits first denies new dispatch; dispatch authorization first means lifecycle in-flight, recheck before handoff, suppress demonstrably uninitiated when observed revoked, ambiguous outcome retains exposure, never late publish. External network not atomically committed with PostgreSQL; no exactly-once physical execution claim. Qualified status/idempotent replay only under current authority, separate potentially billed attempt retains old uncertainty and reserves anew.
- **Audit/provenance:** each endpoint notes domain/transaction and facts. Store minimal operation/effect/actor-purpose, owner scope and exact versions as allowed; correlation distinct per request; no raw private input, answer key, secrets or provider ID in routine logs. Protected audit, deletion record and ledger are durable owner evidence, not request logs.

## 3. Reusable wire schemas and enums

All schemas below are shared definitions; fields are exhaustive for this proposed profile (no raw internal fields). Notation: `!` required, `?` optional, `|null` explicitly nullable, `[]` ordered JSON array; exact domain conditional rules override simple type. Required means present in the selected representation, including explicit null where stated. Unknown writable properties/duplicate JSON keys/invalid encoding rejected. Omitted patch field unchanged, null removes/clears documented settings, empty array known empty, no grade or uncertainty inferred from null. Numeric bounds remain source/product qualified except structural validity and semantics. Example values are synthetic illustrative, not limits or chosen providers. Shared response examples apply to every referenced variant.

### 3.1 Scalar and enumeration registry

| Type | Constraints |
| --- | --- |
| ID | Canonical lower-case non-nil UUID string, opaque owner/typed reference. Revisions use authorized opaque UUID references in this profile; not all underlying records public resources. No caller-generated owner. |
| Text | UTF-8 plain safe text; bounded approved max and per-field meaning, no HTML execution or arbitrary URL. Required text nonempty unless documented optional clear; limits Q-02/Q-07. |
| SecretText | Bounded opaque secret/proof string, only specifically authorized auth use, no logs or URL; concrete format qualified Q-04. |
| Bool | JSON true or false. |
| Int / NonNegativeInt / PositiveInt / Count | Exact JSON safe integer; Int may be signed, NonNegativeInt >=0, PositiveInt/Count >0; Count within approved per-list limit, example not default. Larger internal bigint remains opaque or separately qualified. No non-finite values. |
| Instant / DateOnly | RFC 3339 explicit UTC YYYY-MM-DDTHH:MM:SS.sssZ response and explicit offset input where defined; DateOnly YYYY-MM-DD. Server authority for event times. |
| NonnegativeDecimal / PositiveDecimal / NormalizedDecimal | Decimal string, no exponent, no binary floating operation; values >=0, >0, or 0..1 respectively. Approved precision/scale Q-05; scoring exact, normalization only as reviewed. |
| Uri / RelativeUri / TrustedHttpsUri | Uri safe stable URI reference; RelativeUri server-generated relative application path under approved origin; TrustedHttpsUri only server-configured qualified OIDC redirect target, HTTPS, no arbitrary redirect. |
| Code / LanguageTag | Stable lower snake_case machine code / valid BCP 47 tag reflecting actual text; English/Hindi/Hinglish learning mode separate. |
| Cursor | Opaque integrity-protected continuation bound to actor/scope, filter, sort, route/version; cannot grant access. No offset. |
| FilePart / ExportBytes / AudioBytes / TextBytes / NoBody / Redirect | FilePart raw multipart bytes. ExportBytes approved account export format (provisional application/octet-stream pending Q-06); AudioBytes qualified approved audio media type (format/codec Q-03); TextBytes UTF-8 standalone attachment text/plain; NoBody no JSON; Redirect 303 trusted application Location no private body. |

| Enum | Exact proposed wire values |
| --- | --- |
| RecoveryAction | `sign_in`, `correct_input`, `refresh`, `check_operation`, `wait`, `replace_material`, `report`, `none` |
| OperationState | `queued`, `processing`, `needs_attention`, `succeeded`, `failed`, `cancelled`, `superseded`, `revoked` |
| LocatorKind | `page`, `slide`, `paragraph`, `section` |
| BlockKind | `heading`, `paragraph`, `list`, `table`, `visual_alternative`, `notation`, `example`, `glossary`, `limitation` |
| Origin | `source`, `generated`, `inferred` |
| LoginPurpose | `sign_in_or_register`, `recovery` |
| LearningLanguage | `english`, `hindi`, `hinglish` |
| Depth | `concise`, `detailed` |
| ConsentDecision | `opt_in`, `declined`, `withdrawn` |
| ConsentPurpose | `research_analytics` |
| PrivacyKind | `account_access`, `account_export` |
| PrivacyRequestState | `pending`, `ready`, `failed`, `withdrawn` |
| DeleteScope | `account`, `material`, `retired_summary` |
| HistoryChoice | `remove`, `retain_minimal` |
| DeleteState | `pending`, `reconciling`, `confirmed` |
| DenialState | `denied` |
| PurgeState | `pending`, `partial`, `verified`, `overdue`, `approved_exception`, `not_applicable` |
| ReportCategory | `privacy`, `security`, `tutor`, `source`, `evaluation` |
| ReportTarget | `material`, `lesson`, `turn`, `assessment_attempt` |
| ReportState | `received`, `in_review`, `resolved` |
| FileFormat | `PDF`, `PPT`, `PPTX`, `TXT` |
| MaterialState | `queued`, `processing`, `ready`, `needs_attention`, `failed` |
| Quality | `validated`, `uncertain`, `unsupported` |
| TopicState | `ready`, `needs_attention` |
| ObjectiveState | `ready`, `blocked` |
| Basis | `documented`, `inferred` |
| DiagnosticMode | `skip`, `use_attempt` |
| StartingBasis | `unknown`, `eligible_diagnostic` |
| LessonState | `pending`, `ready`, `failed`, `limited` |
| TurnState | `queued`, `processing`, `ready`, `limited`, `failed`, `needs_attention` |
| AssessmentRoleRequest | `formative`, `following_lesson`, `practice`, `fresh_reassessment` |
| AssessmentRole | `diagnostic`, `formative`, `following_lesson`, `practice`, `fresh_reassessment` |
| AttemptState | `issued`, `in_progress`, `finished`, `needs_attention` |
| ItemType | `mcq`, `short_answer`, `conceptual` |
| ResponseState | `answered`, `skipped`, `unsure`, `unanswered` |
| FinishKind | `submitted`, `explicit_finish` |
| EvaluationState | `pending`, `available`, `needs_attention`, `withdrawn` |
| Outcome | `correct`, `partial`, `incorrect`, `uncertain`, `invalid`, `unanswered` |
| EvaluationValidity | `current`, `suspended`, `superseded`, `withdrawn` |
| ConceptState | `unknown`, `needs_review`, `evidence_of_understanding` |
| Eligibility | `eligible`, `unknown`, `withdrawn` |
| TopicProgressState | `not_started`, `started`, `completed` |
| RecommendationKind | `review`, `reinforcement`, `continue`, `collect_evidence` |
| RecommendationState | `current`, `insufficient` |
| RevisionChoiceKind | `accept`, `dismiss`, `alternate`, `reassess` |
| TargetKind | `source_span`, `interpretation`, `clo_revision`, `lesson_revision`, `reply_revision`, `issued_item`, `feedback_revision` |
| RepRequestKind | `semantic`, `translation` |
| RepresentationState | `pending`, `ready`, `needs_attention`, `failed`, `superseded`, `withdrawn` |
| PresentationState | `ready`, `pending`, `limited` |
| MaterialSort | `uploaded_at`, `-uploaded_at`, `display_name`, `-display_name` |

Enums are owner projections: lowercase learning language maps to approved English/Hindi/Hinglish; mcq maps to MCQ physical kind; account deletion maps to learner scope; queued maps to accepted/waiting safe execution. Report states beyond received and disclosure are conditional Q-08; pacing/example/text-size option vocabularies under Q-03/Q-07 remain qualified. Status and presence constraints in schema notes govern every field.

### 3.2 Shared object schemas

| Schema | Fields (type and presence) | Conditional semantics |
| --- | --- | --- |
| Problem | type!: Uri; title!: Text; status!: Int; code!: Code; request_id!: ID; retryable!: Bool; recovery_action!: RecoveryAction; detail?: Text; instance?: Uri; operation_id?: ID; field_errors?: FieldError[] | Status equals HTTP status, stable code/type, no hidden fields. Operation only if verified current authority. |
| FieldError | field!: Text; code!: Code; message!: Text | JSON Pointer to permitted submitted field or empty whole-body pointer; validation error never echoes sensitive value. |
| Limitation | code!: Code; message!: Text; retryable!: Bool; recovery_action!: RecoveryAction | Localized safe owner status/failure; not an HTTP problem nor evidence outcome. |
| Operation | operation_id!: ID; operation_state!: OperationState; created_at!: Instant; updated_at!: Instant; result_ref?: RelativeUri; limitation?: Limitation; failure?: Limitation | Only visible current safe operation; result_ref only verified/authorized published result; optional limitation/failure required for needs_attention/failed as appropriate. No job/claim/provider ID/charge. |
| SourceRef | reference_id!: ID; material_id!: ID; source_revision_id!: ID; locator_kind!: LocatorKind; position!: NonNegativeInt; readable_label!: Text; extraction_revision_id?: ID | Opaque authorized reference to exact original locator/span; position interpreted as owner location. A safe locator for an uncertain portion does not validate that portion for instructional claims; snippets require independently validated evidence. No raw path. |
| ContentBlock | block_ref!: Text; kind!: BlockKind; language_tag!: LanguageTag; text?: Text; heading_level?: Int; items?: Text[]; table?: SimpleTable; source_refs!: SourceRef[]; origin!: Origin | Paragraph/title/notation/visual alternative/example/glossary/limitation uses text; heading level 1–6 only for heading; list requires items; table requires table. Preserve order, plain structured text, source-derived claims cite source; generated additions labeled. |
| SimpleTable | caption?: Text; headers!: Text[]; rows!: TableRow[] | Simple validated table only; every row has one cell per header in order, units readable; no unsupported layout guessed. |
| TableRow | cells!: Text[] | Use common owner, type and authorization rules. |
| LoginRequest | purpose!: LoginPurpose; adult_eligible?: Bool | False denied; required true for new eligibility; existing eligible recovery may omit. No email/account existence hint, redirect, issuer or provider selection from input. |
| LoginStart | authorization_url!: TrustedHttpsUri; expires_at!: Instant | Synthetic host/value only; server constructs qualified OIDC URI and binds single-use state/nonce/PKCE/browser transaction. No raw proof/token in logged response. |
| Session | learner_id!: ID; eligible!: Bool; expires_at!: Instant; csrf_token!: SecretText | Cookie session provisional; csrf is purpose-bound proof in no-store own-session result only. No provider/binding/credential digest. Expiry authoritative server. |
| ProfilePatch | education_level?: Text\|null; field_of_study?: Text\|null | Merge patch null clears optional profile field; omission unchanged. At least one member; edit only these fields. |
| Profile | education_level!: Text\|null; field_of_study!: Text\|null; updated_at!: Instant | Use common owner, type and authorization rules. |
| PreferencesPatch | language?: LearningLanguage\|null; depth?: Depth\|null; pacing?: Text\|null; example_choice?: Text\|null; narration?: Bool\|null; text_size?: Text\|null; reduced_motion?: Bool\|null | Merge patch, null clears to approved default/inherit; at least one property. Depth concise/detailed; pacing/example/text_size are approved UI option codes selected under Q-03/Q-07, no arbitrary CSS or freeform control; clear does not reset progress. |
| Preferences | language!: LearningLanguage\|null; depth!: Depth\|null; pacing!: Text\|null; example_choice!: Text\|null; narration!: Bool\|null; text_size!: Text\|null; reduced_motion!: Bool\|null; revision!: PositiveInt | Null means no saved choice (effective default/inheritance); owner validates option vocabulary; independent preferences revision. |
| ConsentPatch | decision!: ConsentDecision; notice_revision!: Text | Explicit choice for approved optional research/analytics purpose; stale notice rejected. No training consent, no compulsory opt-in. |
| Consent | purpose!: ConsentPurpose; decision!: ConsentDecision\|null; notice_revision!: Text; notice_text!: Text; effective_at!: Instant\|null | Null = no recorded opt-in/decision, optional processing disabled. Effective notice actual approved version and wording from Identity. |
| PrivacyRequestInput | request_kind!: PrivacyKind | Current own-account request; no arbitrary target/record list. |
| PrivacyRequest | request_id!: ID; request_kind!: PrivacyKind; state!: PrivacyRequestState; opened_at!: Instant; operation_id!: ID; limitation?: Limitation; result_ref?: RelativeUri | Ready only verified authorized result; result ref only when ready/current; account export representation policy Q-06. |
| PrivacyAccessView | available_resources!: ResourceLink[]; limitation?: Limitation | Authorized available account-data owner views; no technical secrets, hidden keys or unrestricted bulk response; approved completeness and export contents Q-06. |
| ResourceLink | label!: Text; href!: RelativeUri | Server-generated current authorized application link; no raw storage or external URL. |
| DeletionInput | scope_type!: DeleteScope; target_id?: ID; history_choice!: HistoryChoice; confirmed!: Bool | target required exactly for material/retired_summary, absent for account; only material may choose retain_minimal, default UI remove but explicit choice required; confirmed true plus applicable recent-auth safeguards. Owner derives own scope. |
| DeletionStatus | decision_id!: ID; scope_type!: DeleteScope; decision_state!: DeleteState; access_state!: DenialState; active_copy_state!: PurgeState; backup_expiry_state!: PurgeState; processor_removal_state!: PurgeState; confirmed_at!: Instant\|null; limitation?: Limitation | Acceptance with visible decision follows effective local denial; confirmed requires independently protected evidence. Physical active, backup expiry and processor removal status separate; not_applicable only where verified in scope, no deleted content or target detail. Q-06 proposed 30/90 targets, no false provider guarantee. |
| ReportInput | category!: ReportCategory; subject?: ReportSubject; description!: Text | Allow approved categories only; description limited and safe, no evidence/secret/attachment requirement; optional subject must be owned visible context. Q-08 workflow/role pending. |
| ReportSubject | kind!: ReportTarget; id!: ID | Typed authorized subject, never allows arbitrary reviewer mutation. |
| Report | report_id!: ID; category!: ReportCategory; state!: ReportState; opened_at!: Instant | Safe submission status only; no private reviewer notes or unauthorized target existence. Further review states Q-08. |
| Material | material_id!: ID; display_name!: Text; format!: FileFormat; uploaded_at!: Instant; status!: MaterialState; source_revision_id!: ID\|null | Null only before committed current source where owner permits visible accepted metadata; UI never treats unresolved/staged bytes as accepted ready. Revoked ordinary material concealed. |
| MaterialPatch | display_name!: Text | Nonempty sanitized display label; cannot alter actual bytes, source identity, format or owner. |
| UploadMeta | display_name!: Text; declared_format!: FileFormat; permission_confirmed!: Bool; replacement_material_id?: ID; expected_source_revision_id?: ID | Permission true required; replacement fields occur together and current expected source revision validated; changed bytes distinct intake/source revision, existing material semantics respected; actual format/bytes verified. |
| Processing | material_id!: ID; source_revision_id!: ID; status!: MaterialState; operation_id!: ID; extraction_revision_id?: ID; limitation?: Limitation | Exact source and authorized operation; extraction ID only validated published context. FR-011 exact five states. No percent/ETA or internal claim. |
| ExtractionView | span_id!: ID; extraction_revision_id!: ID; sequence_no!: NonNegativeInt; quality_state!: Quality; content?: ContentBlock; source_refs!: SourceRef[]; limitation?: Limitation | Uncertain/unsupported may expose safe locator/limitation only, no unverified structured candidate. Ordered verified span/interpretation view; no raw extraction object metadata. |
| TopicSummary | topic_id!: ID; material_id!: ID; clo_revision_id!: ID\|null; title!: Text; readiness!: TopicState; limitation?: Limitation | Only authorized title/known quality, ready requires verified revision; blocked/partial context can expose limitation without invalid objective. |
| Objective | objective_revision_id!: ID; objective_key!: ID; meaning!: Text; concept_ids!: ID[]; readiness!: ObjectiveState; source_refs!: SourceRef[] | Owner projects exact objective-to-concept associations; ready objective uses eligible validated content; blocked objective only safe description/reason where permitted, no unsupported claims. |
| Concept | concept_id!: ID; concept_revision_id!: ID; label!: Text; source_refs!: SourceRef[]; prerequisites!: Prerequisite[] | Concept identifier is owner-authorized canonical/versioned reference, inferred versus documented relationship labelled. |
| Prerequisite | concept_id!: ID; label!: Text; basis!: Basis; source_refs!: SourceRef[] | Use common owner, type and authorization rules. |
| GlossaryTerm | term!: Text; meaning!: Text; source_refs!: SourceRef[] | Use common owner, type and authorization rules. |
| TopicDetail | topic!: TopicSummary; schema_version!: Text; objectives!: Objective[]; concepts!: Concept[]; explanations!: ContentBlock[]; examples!: ContentBlock[]; glossary!: GlossaryTerm[]; limitations!: Limitation[] | Only published compatible CLO content, with exact version and validated sources; current eligible objective and matching blueprint suitability. Concepts include prerequisites; empty applicable lists meaningful; blocked topic exposed through summary/limitation, not a fake ready detail. |
| SourceView | reference!: SourceRef; snippet?: ContentBlock; limitation?: Limitation | Current authorized source locator with safe validated snippet when available. Cannot open old revoked reference; no unverified claims. |
| DiagnosticInput | clo_revision_id!: ID | Optional diagnostic initiation for exact ready authorized topic. Learner may bypass via LessonInput, no diagnostic baseline invented. |
| LessonInput | clo_revision_id!: ID; diagnostic_mode!: DiagnosticMode; diagnostic_attempt_id?: ID; revision_choice_id?: ID | diagnostic_mode=skip permits lesson without valid diagnostic, omit diagnostic_attempt_id; use_attempt requires same learner's authorized compatible diagnostic reference, no invented baseline. A supplied skipped/uncertain result remains unknown. Revision choice optional only compatible current accepted/alternate/reassess choice. |
| LessonSummary | lesson_id!: ID; topic_id!: ID; clo_revision_id!: ID; lesson_revision_id!: ID\|null; state!: LessonState; created_at!: Instant | Null revision only before available verified lesson. Pending/failed/limited view no speculative content. |
| LessonStep | step_ref!: Text; objective_revision_ids!: ID[]; blocks!: ContentBlock[] | Opaque step reference within exact lesson revision, validated sequence and sources. |
| StartingRecommendation | basis!: StartingBasis; message!: Text; diagnostic_attempt_id?: ID | Valid diagnostic supports bounded starting suggestion, unknown on absent/skipped/uncertain; not a confirmed gap, mastery or valid measurement result. Never expose hidden assessment data. |
| LessonDetail | lesson!: LessonSummary; language!: LearningLanguage; objectives!: Objective[]; steps!: LessonStep[]; glossary!: GlossaryTerm[]; starting_recommendation!: StartingRecommendation; limitations!: Limitation[] | Only current verified available lesson revision; steps can be incomplete only with explicit safe limitation and no affected unusable objective. Includes explanations, examples and recap in ordered blocks. |
| Position | lesson_id!: ID; lesson_revision_id!: ID; step_ref!: Text\|null; reached_end!: Bool; occurred_at!: Instant\|null | Null before committed position/end event, not completed. Reached_end derived only from committed valid end fact; no learner-supplied completion. |
| PositionInput | lesson_revision_id!: ID; step_ref!: Text | Current valid step reference in pinned compatible lesson; allowed navigation at learner pace. |
| EndInput | lesson_revision_id!: ID; final_step_ref!: Text | Owner verifies actual end boundary in exact compatible lesson and current position context; produces end fact only, not topic completion. |
| TurnInput | lesson_revision_id!: ID; question!: Text | Nonempty bounded text; current lesson defines conversation context and source; no arbitrary provider or context injection. |
| Turn | turn_id!: ID; lesson_id!: ID; lesson_revision_id!: ID; ordinal!: NonNegativeInt; question!: Text; state!: TurnState; reply_revision_id?: ID; answer?: ContentBlock[]; limitation?: Limitation | Only verified reply if ready/limited with validated safe text; if pending/failed no raw candidate. Exact citations and labeled supplement, current exposure/revision. |
| AssessmentInput | lesson_revision_id!: ID; requested_role!: AssessmentRoleRequest; revision_choice_id?: ID | Owner determines valid role, objective, blueprint and allowed item exposure; fresh_reassessment requires appropriate prior context/choice or qualified owner mapping (current lesson objective), never arbitrary prompt reuse. No client rubric or score. |
| Attempt | attempt_id!: ID; topic_id!: ID; lesson_id!: ID\|null; blueprint_revision_id!: ID; role!: AssessmentRole; language!: LearningLanguage; state!: AttemptState; started_at!: Instant; finish_id?: ID; finished_at?: Instant | Diagnostic can have null lesson; owner role not client-controlled. Finish fields together if committed. No hidden bank/rubric or learner score. State is API projection independent of evaluation. |
| Choice | choice_id!: ID; label!: Text | Only issued choice, no correctness flag. |
| IssuedItem | issuance_id!: ID; item_revision_id!: ID; objective_revision_ids!: ID[]; concept_ids!: ID[]; ordinal!: NonNegativeInt; item_type!: ItemType; prompt!: ContentBlock[]; choices?: Choice[]; issued_at!: Instant; representation_refs!: ID[]; response_state!: ResponseState | Current owner/exposure and accessible verified item; MCQ issued choice list, other item types omit choices. Objective/concept associations and item version are permitted instructional context, not grading key. No source passage exposing answer or unseen item. |
| ResponseInput | response_state!: ResponseState; choice_id?: ID; answer_text?: Text | Answered exactly one: issued choice on MCQ or nonempty bounded text for short_answer/conceptual. skipped/unsure/unanswered require both absent. Wrong answer is valid input; no supplied grading, independence or timestamp. |
| ResponseView | issuance_id!: ID; response_state!: ResponseState; response_revision_id!: ID\|null; choice_id?: ID; answer_text?: Text; responded_at!: Instant\|null | Null revision/time before committed response; explicit skip/unsure/unanswered may be committed revision. Same allowed shape as learner input, current owner and exposure. |
| FinishInput | finish_kind!: FinishKind | Owner freezes current permitted response revision membership under attempt ETag/lock. Explicit finish even with no scorable items permitted; no response overwrite or client score. |
| FinishResult | finish_id!: ID; attempt_id!: ID; finish_kind!: FinishKind; finished_at!: Instant; evaluation_state!: EvaluationState; evaluation_operation_id?: ID | Committed submission is distinct from scoring. Evaluation operation ID only durable/authorized preparation; duplicate finish returns same fact. |
| Score | awarded_points!: NonnegativeDecimal; maximum_points!: PositiveDecimal | Decimal strings, exact approved scale; maximum > 0, 0 <= awarded <= maximum. For valid scorable result only; no points for uncertain/invalid/unanswered. |
| EvaluationItem | issuance_id!: ID; response_revision_id!: ID\|null; evaluation_revision_id!: ID\|null; outcome!: Outcome\|null; validity!: EvaluationValidity; score!: Score\|null; feedback?: ContentBlock[]; source_refs!: SourceRef[] | No outcome/revision until verified assessment eval; score only eligible scorable authoritative current or authorized historical context with explicit validity; invalidated/withdrawn/suspended unavailable affected feedback; no raw key/rubric or hidden future solution. Current permitted outcome/exposure only. |
| EvaluationSummary | attempt_id!: ID; finish_id!: ID; state!: EvaluationState; scorable_count!: NonNegativeInt\|null; skipped_count!: NonNegativeInt\|null; uncertain_count!: NonNegativeInt\|null; invalidated_count!: NonNegativeInt\|null; limitation?: Limitation | Null for count that cannot be confirmed safely yet; no inferred zero. Counts only authorized committed facts and valid exposure. No aggregated mastery. |
| RetiredSummary | summary_id!: ID; attempt_date!: DateOnly; attempt_type!: AssessmentRole; aggregate_score!: NormalizedDecimal\|null; scorable_count!: NonNegativeInt; skipped_count!: NonNegativeInt; uncertain_count!: NonNegativeInt; invalidated_count!: NonNegativeInt; inactive!: Bool | Inactive true; score only from valid scorable items, null if zero scorable, 0..1 normalized. No source/topic/lesson/answers/rubric/live links; opaque summary ID only. Not active evidence. |
| ConceptEvidence | concept_id!: ID; state!: ConceptState; conflict!: Bool; updated_at!: Instant | Current clean eligible derived projection; dirty/suppressed no stale state. Unknown no valid evidence. Conflict surfaced, no conclusive mastery. |
| Observation | observation_id!: ID; objective_revision_id!: ID; attempt_id!: ID; evaluation_revision_id!: ID; observed_at!: Instant; eligibility!: Eligibility; explanation!: Text | Derived exact visible supporting fact, no raw score mutation; withdrawn/unknown excluded from active support. Only permitted currently eligible observations or explicitly safe limitation, no retired attempt summary. |
| TopicProgress | topic_id!: ID; clo_revision_id!: ID\|null; state!: TopicProgressState; updated_at!: Instant\|null | Current independently valid progress; no learner write; completed only committed Teaching end and following assessment finish. Null update for authorized not-started view, no source after deletion. |
| Recommendation | recommendation_id!: ID; objective_revision_id?: ID; concept_id?: ID; rationale!: Text; kind!: RecommendationKind; support_observation_ids!: ID[]; disposition!: RecommendationState | At least concept or objective for eligible suggestion; review rationale grounded in active evidence; continuation/reinforcement/collect_evidence when no strong support permissible with empty support and clear unknown, not confirmed gap. Hide dirty/withdrawn. No longitudinal inference or forced choice. |
| RevisionChoiceInput | choice_kind!: RevisionChoiceKind; alternate_topic_id?: ID | Alternate requires currently authorized independently usable topic; other choices omit alternate. Current recommendation ETag where applicable; no automatic score/lesson. If recommendation is withdrawn/superseded, refresh and do not apply a new choice to stale support. Alternate topic ID is an authorized action context for Teaching, preserved by approved operation/choice association rather than a new Evidence persistence owner. |
| RevisionChoice | choice_id!: ID; recommendation_id!: ID; choice_kind!: RevisionChoiceKind; chosen_at!: Instant; alternate_topic_id?: ID | Alternate topic is validated choice context, not arbitrary graph write; association preserved through approved operation and subsequent selected Teaching/Assessment contexts. |
| RepresentationTarget | kind!: TargetKind; target_id!: ID | Exact one semantic target: source_span, interpretation, clo_revision, lesson_revision, reply_revision, issued_item, feedback_revision; owner and current exposure. Issued item binds occurrence, never hidden bank. |
| RepresentationInput | target!: RepresentationTarget; kind!: RepRequestKind; language!: LearningLanguage | Owner verifies content equivalent/eligible; translation requires validated canonical source representation. Generated translation cannot override educational meaning/current exposure. |
| Representation | representation_id!: ID; representation_revision_id!: ID; target!: RepresentationTarget; kind!: RepRequestKind; language!: LearningLanguage; status!: RepresentationState; blocks?: ContentBlock[]; limitation?: Limitation | Only verified ready blocks; unavailable/withdrawn dependent content withheld. No hidden assessment payload. |
| NarrationInput | source_representation_revision_id!: ID | Validated text semantic/translation representation of eligible lesson or feedback; no unapproved voice or arbitrary text/model. Language derives from source. |
| CaptionUnit | ordinal!: NonNegativeInt; text!: Text; start_ms!: NonNegativeInt; end_ms!: NonNegativeInt | End > start; aligned timing in milliseconds derived from validated source, not invented; preserve meaning and complete transcript independent of audio. |
| TranscriptUnit | ordinal!: NonNegativeInt; text!: Text | Use common owner, type and authorization rules. |
| Narration | narration_id!: ID; narration_revision_id!: ID; source_representation_revision_id!: ID; language!: LearningLanguage; status!: RepresentationState; transcript!: TranscriptUnit[]; captions!: CaptionUnit[]; audio_ref?: RelativeUri; limitation?: Limitation | Ready requires approved text, timed captions/transcript equivalent and private artifact. Independently readable text available even on narration failure; failed may supply validated transcript only, never fabricated timing or audio link. |
| StaticExportInput | lesson_revision_id!: ID | Current authorized compatible validated lesson only; complete static text, no interactive state. |
| StaticExport | export_id!: ID; lesson_revision_id!: ID; representation_revision_id!: ID; state!: RepresentationState; created_at!: Instant; local_copy_notice!: Text; download_ref?: RelativeUri; limitation?: Limitation | Ready only complete verified UTF-8, current reference checked on delivery. Export revision stored, no interactive offline state; server-approved localized local-copy/shared-device warning is required before download (no private data or new storage assumption). |
| RetryInput | reason?: Text | Optional safe bounded reason for explicitly allowed current operation retry; internal retry identity same logical action or new claim as appropriate. Unknown outcomes must be resolved before safe retry. |
| CancelInput | reason?: Text | Optional bounded safe reason, cancellation owner validates effective fence and disposition; no requested arbitrary queue state. |
| LessonPreferences | override_revision_id!: ID\|null; overrides!: PreferenceValues; effective!: PreferenceValues; presentation_state!: PresentationState; preparation_operation_id?: ID | Null override identity when no override; GET returns edit validator even without persisted override. Defaults from Identity; Teaching writes scoped lesson override. Effective values are resolved preferences (nullable where default unspecified), not a claim that content in selected language is already ready. When pending, a durably accepted preparation_operation_id may refer to the same lesson presentation/revision work; no new lesson root or progress reset. Actual language stays in verified LessonDetail; old compatible authorized text remains available as appropriate. |
| PreferenceValues | language!: LearningLanguage\|null; depth!: Depth\|null; pacing!: Text\|null; example_choice!: Text\|null; narration!: Bool\|null; text_size!: Text\|null; reduced_motion!: Bool\|null | Null means unsupplied/inherited or no approved explicit preference; effective rendering uses approved defaults. |

Required fields use the conditional rules above; no generic provider candidate, raw physical field dump, hidden assessment data or arbitrary persistence update. Binary/bodyless/redirect variants use common media profile.

## 4. Authoritative 34-resource inventory and coverage matrix

Names, owners, FRs and DB group sets reproduce the API Requirements registry. E IDs identify the 67 unique HTTP contracts; shared routes may appear in multiple rows. I IDs refer to restricted internal typed owner contracts (Section 6). UJ and W denote existing user journeys and the nine Data Flow workflows. No client route for protected internal records merely because a table exists.

| Resource | Owner / actor | PRD | DB groups | Journeys and workflows | HTTP endpoints (associated count) | Internal |
| --- | --- | --- | --- | --- | --- | --- |
| AR-01 Authentication and session | Identity; U/L, W integration | FR-001, FR-006 | ID-01, ID-02, ID-03, ID-04, ID-05 | UJ-01, UJ-10, UJ-11 / W1, W9 | E01, E02, E03, E04 (4) | I01 |
| AR-02 Learner profile | Identity; L | FR-002 | ID-01, ID-05 | UJ-01, UJ-11 / W1 | E05, E06 (2) | I01 |
| AR-03 Learner preferences and lesson override | Identity owns defaults, Teaching owns lesson override, Access consumes; L | FR-003, FR-004, FR-005, FR-028, FR-039 | ID-06, T-04, AC-03 | UJ-01, UJ-04, UJ-11, UJ-12, UJ-13 / W1, W4, W8 | E07, E08, E09, E10 (4) | I01,I05,I09 |
| AR-04 Consent and privacy choice | Identity; L | FR-006 | ID-07, ID-05 | UJ-01, UJ-10 / W1, W9 | E11, E12 (2) | I01 |
| AR-05 Account privacy/access/export request | Identity; L, W | FR-006 | ID-08, INF-01, INF-02, INF-03 | UJ-01, UJ-10 / W9 | E13, E14, E15, E16 (4) | I16 |
| AR-06 Deletion decision, history choice and purge status | Identity decides, Recovery coordinates, owners purge; L, W/R purpose | FR-006, FR-012, FR-019, FR-023, FR-042 | ID-10, A-11, INF-11, INF-12, INF-13, INF-14 | UJ-01, UJ-10, UJ-14 / W9 | E17, E18, E50 (3) | I14 |
| AR-07 Privacy, security and educational discrepancy report | Identity report context, DI/Teaching/Assessment owner resolves as applicable; L, R | FR-006, FR-030, FR-033 | ID-09, DI-09, T-07, A-10, INF-15 | UJ-01, UJ-05, UJ-06, UJ-08, UJ-10 / W5, W9 | E19, E20, E48 (3) | I15 |
| AR-08 Private material library | DI; L | FR-007, FR-008, FR-009, FR-011, FR-012, FR-013 | DI-01, DI-02, DI-03 | UJ-02, UJ-03, UJ-10, UJ-11, UJ-14 / W2, W9 | E17, E21, E22, E23, E24 (5) | I01,I02 |
| AR-09 Authorized upload and intake | DI; L, W | FR-007, FR-008, FR-009, FR-010, FR-013 | DI-02, DI-03, INF-01, INF-02, INF-03, INF-04 | UJ-02, UJ-03, UJ-11 / W2 | E24, E25, E66 (3) | I01,I02,I10 |
| AR-10 Material processing and readiness | DI, Runtime technical execution; L, W | FR-011, FR-013, FR-014, FR-015, FR-020 | DI-03, DI-04, DI-08, DI-09, INF-04, INF-05, INF-06, INF-07 | UJ-02, UJ-03, UJ-04, UJ-11, UJ-14 / W2, W3 | E24, E25, E65, E66, E67 (5) | I02,I03,I10 |
| AR-11 Extracted structures and quality limitations | DI; L (approved views), W/R | FR-014, FR-015, FR-016, FR-017, FR-018, FR-020, FR-040 | DI-04, DI-05, DI-06, DI-07, DI-08, DI-09 | UJ-02, UJ-03, UJ-06, UJ-11, UJ-13 / W2, W3 | E26, E30, E58 (3) | I02,I09 |
| AR-12 Canonical topic, objectives and CLO content | CLO; L read, W owner preparation | FR-015, FR-020, FR-021, FR-022, FR-023, FR-024 | CLO-01, CLO-02, CLO-04, CLO-05, CLO-06, CLO-07 | UJ-02, UJ-03, UJ-04, UJ-06, UJ-07, UJ-13 / W3, W4 | E27, E28, E33 (3) | I03 |
| AR-13 Concept and prerequisite overview | CLO (DI candidates); L, W | FR-016, FR-021, FR-024 | DI-08, CLO-03, CLO-04, CLO-05 | UJ-04, UJ-06, UJ-09 / W3, W4 | E29 (1) | I02,I03 |
| AR-14 Authorized source references and evidence retrieval | DI owns source, Teaching/CLO/Assessment own use; L, W | FR-019, FR-020, FR-023, FR-027, FR-029 | DI-05, DI-06, DI-09, DI-10, CLO-05, T-06 | UJ-02, UJ-03, UJ-05, UJ-06, UJ-08, UJ-13, UJ-14 / W2, W3, W4, W5, W8 | E30, E34, E40, E48, E64 (5) | I04 |
| AR-15 Blueprint guidance and item suitability | CLO owns blueprint; Assessment owns executable suitability; W/R, limited L objective view | FR-022, FR-023, FR-024, FR-031, FR-032 | CLO-06, CLO-07, A-01, A-02, A-03 | UJ-04, UJ-07, UJ-09, UJ-11, UJ-12, UJ-13 / W3, W5, W7 | E28, E31, E41, E43 (4) | I03,I06 |
| AR-16 Optional diagnostic attempt | Assessment; L, W | FR-024, FR-031, FR-032 | A-01, A-02, A-04, A-05, A-06, A-07 | UJ-04, UJ-07, UJ-09 / W5 | E31, E42, E43, E44, E45, E46, E47, E48 (8) | I06 |
| AR-17 Teaching session and lesson | Teaching; L, W | FR-024, FR-025, FR-026, FR-028, FR-029, FR-035 | T-01, T-02, T-04, T-06, CLO-02 | UJ-04, UJ-05, UJ-06, UJ-09, UJ-11, UJ-12, UJ-13, UJ-14 / W4, W7 | E32, E33, E34, E35, E36, E37 (6) | I05 |
| AR-18 Lesson position and end fact | Teaching; L | FR-025, FR-027, FR-041 | T-03, T-01, LE-02 | UJ-04, UJ-05, UJ-10, UJ-14 / W4, W6 | E33, E34, E35, E36, E37 (5) | I05,I07 |
| AR-19 Contextual conversation and correction | Teaching; L, W | FR-026, FR-027, FR-028, FR-029, FR-030 | T-05, T-06, T-07, INF-03, AI-03 | UJ-05, UJ-06, UJ-11, UJ-12, UJ-13 / W4 | E19, E20, E38, E39, E40, E65 (6) | I04,I05,I15 |
| AR-20 Formative practice and fresh reassessment attempt | Assessment; L, W | FR-022, FR-031, FR-035, FR-042 | A-01, A-02, A-03, A-04, A-05 | UJ-07, UJ-09, UJ-11, UJ-12, UJ-13 / W5, W7 | E41, E42, E43, E44, E45, E46, E47, E48 (8) | I03,I06 |
| AR-21 Issued item and learner response | Assessment; L | FR-024, FR-031, FR-032, FR-036, FR-040 | A-02, A-04, A-05, A-06 | UJ-04, UJ-07, UJ-11, UJ-12, UJ-13 / W5 | E43, E44, E45 (3) | I06 |
| AR-22 Assessment submission or explicit finish | Assessment; L | FR-031, FR-032, FR-041 | A-05, A-06, A-07, INF-03, INF-08 | UJ-07, UJ-09, UJ-10 / W5, W6 | E42, E46 (2) | I06,I07 |
| AR-23 Evaluation, feedback and correction | Assessment; L read, W/R evaluate/correct | FR-032, FR-033, FR-034, FR-042 | A-03, A-07, A-08, A-09, A-10 | UJ-07, UJ-08, UJ-09, UJ-10, UJ-13 / W5, W6 | E19, E47, E48 (3) | I06,I15 |
| AR-24 Assessment history and inactive retired summaries | Assessment; L | FR-006, FR-012, FR-023, FR-042 | A-05, A-08, A-09, A-11, ID-10 | UJ-08, UJ-10 / W5, W9 | E17, E18, E47, E48, E49, E50 (6) | I06,I14 |
| AR-25 Concept evidence, tentative gaps and understanding | Evidence; L read, W owner derive | FR-034, FR-043, FR-044 | LE-01, LE-03, LE-07, A-08, CLO-03 | UJ-09, UJ-10, UJ-13 / W6, W7 | E51, E52 (2) | I07 |
| AR-26 Topic progress and completion | Evidence; L read, W derive | FR-041 | LE-02, T-03, A-07 | UJ-04, UJ-09, UJ-10, UJ-14 / W6 | E37, E46, E53 (3) | I07 |
| AR-27 Revision recommendation and learner choice | Evidence recommendation/choice, Teaching reteaching, Assessment reassessment; L | FR-034, FR-035, FR-043, FR-044 | LE-04, LE-05, LE-07, T-07, A-05 | UJ-09, UJ-10, UJ-11, UJ-12, UJ-13 / W7 | E33, E41, E54, E55, E56 (5) | I05,I06,I07 |
| AR-28 Eligible measurement and approved aggregate/cost reporting | Evidence; W/R restricted, L only applicable own evidence via AR-25/26 | FR-022, FR-024, FR-032, FR-041, FR-043; NFR-010, NFR-013 | LE-06, LE-08, LE-09, AI-08 | UJ-07, UJ-09, UJ-10 / W6, W7 | Internal/restricted only | I08,I13 |
| AR-29 Accessible content, language and notation representations | Access with owner authority; L, W | FR-005, FR-028, FR-036, FR-038, FR-039, FR-040 | AC-01, AC-02, AC-03, DI-07, CLO-04, A-04 | UJ-02, UJ-03, UJ-04, UJ-06, UJ-07, UJ-08, UJ-11, UJ-12, UJ-13, UJ-14 / W8 | E26, E34, E43, E48, E57, E58 (6) | I09 |
| AR-30 Narration, captions and independent transcript | Access with owner validation; L, W | FR-037, FR-038, FR-028 | AC-04, AC-05, AC-01, INF-01 | UJ-04, UJ-05, UJ-11, UJ-12, UJ-13 / W8 | E59, E60, E61 (3) | I09,I11,I12,I13 |
| AR-31 Static lesson text export | Access with Teaching/DI and Identity checks; L | FR-045, FR-019, FR-040 | AC-06, AC-01, T-02, INF-01, INF-02 | UJ-10, UJ-14 / W8, W9 | E62, E63, E64 (3) | I09 |
| AR-32 Durable operation and safe job status | Runtime technical authority, owning domain confirms business results; L permitted view, W/R | FR-011, FR-013, FR-027, FR-031, FR-006; NFR-004 | INF-03, INF-04, INF-05, INF-06, INF-07, INF-08, INF-09, INF-10 | UJ-02, UJ-03, UJ-04, UJ-05, UJ-07, UJ-09, UJ-10, UJ-14 / W2, W3, W4, W5, W6, W7, W8, W9 | E13, E24, E31, E33, E38, E41, E46, E57, E59, E62, E65, E66, E67 (13) | I10 |
| AR-33 AI task admission, usage and INR accounting | Spend and task adapters, domain owner controls content; W/R, learner receives safe limitation/status | FR-021, FR-025, FR-027, FR-028, FR-032, FR-037; NFR-013 | AI-01, AI-02, AI-03, AI-04, AI-05, AI-06, AI-07, AI-08 | UJ-02, UJ-03, UJ-04, UJ-05, UJ-07, UJ-08, UJ-09, UJ-11, UJ-13 / W2, W3, W4, W5, W7, W8 | Internal/restricted only | I11,I12,I13 |
| AR-34 Authorized operational review, purge and recovery | Recovery/Runtime, Identity and each owner for own decisions; R/W only | FR-006, FR-012, FR-013, FR-030; NFR-004, NFR-005, NFR-007, NFR-012 | INF-01, INF-02, INF-10, INF-11, INF-12, INF-13, INF-14, INF-15 | UJ-01, UJ-02, UJ-03, UJ-05, UJ-08, UJ-10, UJ-14 / W2, W5, W9 | Internal/restricted only | I14,I15 |

AR-15 exposes only permitted objective/issued context; blueprint/key/suitability internal I03/I06. AR-28, AR-33 and AR-34 deliberately lack public endpoint: aggregate measurement, spending authority and purge/restore use protected typed contracts. Learner-facing status/limitations consume authorized results through mapped E contracts. Assigned reviewer transport remains pending Q-08/Q-06.

## 5. Endpoint inventory and individual contracts

| ID | Method and canonical path | Resource | Operation |
| --- | --- | --- | --- |
| E01 | POST `/api/v1/auth/transactions` | AR-01 | Action |
| E02 | GET `/api/v1/auth/callback` | AR-01 | Auth callback |
| E03 | GET `/api/v1/session` | AR-01 | Read |
| E04 | POST `/api/v1/session/sign-out` | AR-01 | Action |
| E05 | GET `/api/v1/me/profile` | AR-02 | Read |
| E06 | PATCH `/api/v1/me/profile` | AR-02 | Update |
| E07 | GET `/api/v1/me/preferences` | AR-03 | Read |
| E08 | PATCH `/api/v1/me/preferences` | AR-03 | Update |
| E09 | GET `/api/v1/lessons/{lesson_id}/preferences` | AR-03 | Read |
| E10 | PATCH `/api/v1/lessons/{lesson_id}/preferences` | AR-03 | Update |
| E11 | GET `/api/v1/me/consent` | AR-04 | Read |
| E12 | PUT `/api/v1/me/consent` | AR-04 | Update |
| E13 | POST `/api/v1/privacy-requests` | AR-05 | Workflow submission |
| E14 | GET `/api/v1/privacy-requests/{request_id}` | AR-05 | Read |
| E15 | GET `/api/v1/privacy-requests/{request_id}/access-view` | AR-05 | Read |
| E16 | GET `/api/v1/privacy-requests/{request_id}/download` | AR-05 | Read |
| E17 | POST `/api/v1/deletion-requests` | AR-06 | Deletion/workflow |
| E18 | GET `/api/v1/deletion-requests/{decision_id}` | AR-06 | Read |
| E19 | POST `/api/v1/reports` | AR-07 | Create |
| E20 | GET `/api/v1/reports/{report_id}` | AR-07 | Read |
| E21 | GET `/api/v1/materials` | AR-08 | Read |
| E22 | GET `/api/v1/materials/{material_id}` | AR-08 | Read |
| E23 | PATCH `/api/v1/materials/{material_id}` | AR-08 | Update |
| E24 | POST `/api/v1/materials/uploads` | AR-09 | Workflow submission |
| E25 | GET `/api/v1/materials/{material_id}/processing` | AR-10 | Read |
| E26 | GET `/api/v1/materials/{material_id}/extracted-structures` | AR-11 | Read |
| E27 | GET `/api/v1/materials/{material_id}/topics` | AR-12 | Read |
| E28 | GET `/api/v1/topics/{topic_id}` | AR-12 AR-15 | Read |
| E29 | GET `/api/v1/topics/{topic_id}/concepts` | AR-13 | Read |
| E30 | GET `/api/v1/source-references/{reference_id}` | AR-14 | Read |
| E31 | POST `/api/v1/topics/{topic_id}/diagnostics` | AR-16 | Workflow submission |
| E32 | GET `/api/v1/topics/{topic_id}/lessons` | AR-17 | Read |
| E33 | POST `/api/v1/topics/{topic_id}/lessons` | AR-17 | Workflow submission |
| E34 | GET `/api/v1/lessons/{lesson_id}` | AR-17 | Read |
| E35 | GET `/api/v1/lessons/{lesson_id}/position` | AR-18 | Read |
| E36 | PUT `/api/v1/lessons/{lesson_id}/position` | AR-18 | Update |
| E37 | POST `/api/v1/lessons/{lesson_id}/end` | AR-18 | Action |
| E38 | POST `/api/v1/lessons/{lesson_id}/turns` | AR-19 | Workflow submission |
| E39 | GET `/api/v1/lessons/{lesson_id}/turns` | AR-19 | Read |
| E40 | GET `/api/v1/lessons/{lesson_id}/turns/{turn_id}` | AR-19 | Read |
| E41 | POST `/api/v1/lessons/{lesson_id}/assessments` | AR-20 | Workflow submission |
| E42 | GET `/api/v1/assessment-attempts/{attempt_id}` | AR-16 AR-20 | Read |
| E43 | GET `/api/v1/assessment-attempts/{attempt_id}/items` | AR-21 | Read |
| E44 | GET `/api/v1/assessment-attempts/{attempt_id}/items/{issuance_id}/response` | AR-21 | Read |
| E45 | PUT `/api/v1/assessment-attempts/{attempt_id}/items/{issuance_id}/response` | AR-21 | Update |
| E46 | POST `/api/v1/assessment-attempts/{attempt_id}/finish` | AR-22 | Action |
| E47 | GET `/api/v1/assessment-attempts/{attempt_id}/evaluation` | AR-23 | Read |
| E48 | GET `/api/v1/assessment-attempts/{attempt_id}/evaluation/items` | AR-23 | Read |
| E49 | GET `/api/v1/assessment-history` | AR-24 | Read |
| E50 | GET `/api/v1/retired-summaries` | AR-24 | Read |
| E51 | GET `/api/v1/concept-evidence` | AR-25 | Read |
| E52 | GET `/api/v1/concept-evidence/{concept_id}/observations` | AR-25 | Read |
| E53 | GET `/api/v1/topic-progress` | AR-26 | Read |
| E54 | GET `/api/v1/revision-recommendations` | AR-27 | Read |
| E55 | GET `/api/v1/revision-recommendations/{recommendation_id}` | AR-27 | Read |
| E56 | POST `/api/v1/revision-recommendations/{recommendation_id}/choices` | AR-27 | Action |
| E57 | POST `/api/v1/accessibility-representations` | AR-29 | Workflow submission |
| E58 | GET `/api/v1/accessibility-representations/{representation_id}` | AR-29 | Read |
| E59 | POST `/api/v1/narrations` | AR-30 | Workflow submission |
| E60 | GET `/api/v1/narrations/{narration_id}` | AR-30 | Read |
| E61 | GET `/api/v1/narrations/{narration_id}/audio` | AR-30 | Read |
| E62 | POST `/api/v1/lesson-exports` | AR-31 | Workflow submission |
| E63 | GET `/api/v1/lesson-exports/{export_id}` | AR-31 | Read |
| E64 | GET `/api/v1/lesson-exports/{export_id}/download` | AR-31 | Read |
| E65 | GET `/api/v1/operations/{operation_id}` | AR-32 AR-10 | Read |
| E66 | POST `/api/v1/operations/{operation_id}/retry` | AR-32 AR-10 | Action |
| E67 | POST `/api/v1/operations/{operation_id}/cancel` | AR-32 | Action |

### 5.1 Reading individual contracts

Each endpoint inherits Section 2 common authorization, status and problem behavior with exact profile including session/CSRF/idempotency/If-Match where declared. All path params required ID and parent/child relationship validated. Query notation as for fields; none = no query. Request and response schemas are exhaustive proposed field profiles in Section 3. Additional business/state errors listed explicitly, with common errors inherited. Examples contain synthetic request values and full representative successful JSON envelope (binary/bodyless/redirect noted), and placeholder qualified browser session proof. Listed alternate statuses use their complete shared response schema, 202 always durable unfinished work and Location/status. Example pagination limit is illustrative, not approved default or quota. Error examples in 5.2.

#### E01 — POST `/api/v1/auth/transactions`

- **Resource and semantics:** AR-01 — Action. Start one expiring single-use login transaction, bind state/nonce/PKCE/browser and allowed return target; no user existence disclosure, no account/session established. A confirmed start returns server-constructed OIDC URI in body. Recovery is same purpose-specific flow, not direct account mutation.
- **Authentication and authorization:** U; trusted browser/origin and qualified login transaction. Path: none. Query: none.
- **Headers/body:** A profile. LoginRequest (Section 3, exact fields/conditions).
- **Responses:** 200 LoginStart. Common errors plus business failures: 400 invalid_request, 403 action_forbidden, 422 validation_failed, 429 rate_limited, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-01 ID-03/ID-05. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/auth/transactions` — Accept: application/json; Content-Type: application/json; approved browser binding.

```json
{"purpose":"sign_in_or_register","adult_eligible":true}
```

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000001`.

```json
{"data":{"authorization_url":"https://identity.example.invalid/authorize?state=synthetic","expires_at":"2026-12-20T12:10:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000001"}}
```

#### E02 — GET `/api/v1/auth/callback`

- **Resource and semantics:** AR-01 — Auth callback. Exactly code or error branch with state; provider error produces safe sign-in failure, no session. Verify callback claims, issuer/audience/signature/nonce, PKCE, redirect, freshness and browser binding; consume once, resolve unique eligible learner, rotate local session; 303 trusted UI return only with qualified cookie. Never replay callback or expose code/token.
- **Authentication and authorization:** U; one-time bound OIDC transaction and issuer verified; no existing session required. Path: none. Query: state!: Text, code?: Text, error?: Text.
- **Headers/body:** B profile. No body.
- **Responses:** 303 Redirect. Common errors plus business failures: 400 invalid_request, 401 authentication_required, 403 action_forbidden, 429 rate_limited, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-01/02 ID-01–ID-05. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/auth/callback?state=synthetic-state&code=synthetic-code` — Approved pre-auth browser transaction binding.

No body.

**Example response:** `HTTP 303 See Other; Location: {approved UI return}; Set-Cookie: {qualified session establishment}; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000002`.

No body (trusted UI return).

#### E03 — GET `/api/v1/session`

- **Resource and semantics:** AR-01 — Read. Own session view only; server issues/returns bound CSRF proof exclusively in no-store response, actual scheme/lifetime Q-04; no token/binding/raw provider ID. Recheck account fence.
- **Authentication and authorization:** L; current eligible local session. Path: none. Query: none.
- **Headers/body:** R profile. No body.
- **Responses:** 200 Session. Common errors plus business failures: 401 authentication_required, 403 action_forbidden, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-02/03 ID-04. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/session` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000003`.

```json
{"data":{"learner_id":"11111111-1111-4111-8111-111111111111","eligible":true,"expires_at":"2026-12-20T13:00:00.000Z","csrf_token":"synthetic-csrf-placeholder"},"meta":{"request_id":"80000000-0000-4000-8000-000000000003"}}
```

#### E04 — POST `/api/v1/session/sign-out`

- **Resource and semantics:** AR-01 — Action. Revoke local session before acknowledgement, clear app cookie/local private client state; qualified provider logout separate. Repeat after invalid session can safely return 401; never restore authority. No idempotency key required for authority-ending session command.
- **Authentication and authorization:** L; current session and CSRF. Path: none. Query: none.
- **Headers/body:** C0 profile. No body.
- **Responses:** 204 NoBody. Common errors plus business failures: 401 authentication_required, 403 csrf_invalid, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-03 ID-04. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/session/sign-out` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; Accept: application/json.

No body.

**Example response:** `HTTP 204 No Content; Set-Cookie: {qualified session clear}; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000004`.

No body

#### E05 — GET `/api/v1/me/profile`

- **Resource and semantics:** AR-02 — Read. Optional profile values/null; ETag from exact selected edit representation. No evidence inference.
- **Authentication and authorization:** L; own profile only. Path: none. Query: none.
- **Headers/body:** V profile. No body.
- **Responses:** 200 Profile. Common errors plus business failures: 401 authentication_required, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. Return selected current strong ETag. TX-03 ID-05. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/me/profile` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; ETag: "current-edit-v1"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000005`.

```json
{"data":{"education_level":"Undergraduate","field_of_study":null,"updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000005"}}
```

#### E06 — PATCH `/api/v1/me/profile`

- **Resource and semantics:** AR-02 — Update. Only optional education/field; merge null clears, omitted leaves unchanged; committed profile affects next lesson; no learner evidence write. Return new ETag.
- **Authentication and authorization:** L; own profile and current version. Path: none. Query: none.
- **Headers/body:** M profile. ProfilePatch (Section 3, exact fields/conditions).
- **Responses:** 200 Profile. Common errors plus business failures: 400 invalid_request, 409 idempotency_conflict, 412 precondition_failed, 422 validation_failed, 428 precondition_required, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. Strong If-Match required for new action, prior accepted duplicate recovered before stale write. TX-03 ID-05. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `PATCH /api/v1/me/profile` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; If-Match: "current-edit-v1"; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000006"; Content-Type: application/merge-patch+json.

```json
{"education_level":"Undergraduate"}
```

**Example response:** `HTTP 200 OK; ETag: "current-edit-v2"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000006`.

```json
{"data":{"education_level":"Undergraduate","field_of_study":null,"updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000006"}}
```

#### E07 — GET `/api/v1/me/preferences`

- **Resource and semantics:** AR-03 — Read. Current defaults and revision; approved default values only. ETag for edit.
- **Authentication and authorization:** L; own optional defaults. Path: none. Query: none.
- **Headers/body:** V profile. No body.
- **Responses:** 200 Preferences. Common errors plus business failures: 401 authentication_required, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. Return selected current strong ETag. TX-03 ID-06. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/me/preferences` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; ETag: "current-edit-v1"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000007`.

```json
{"data":{"language":"hindi","depth":null,"pacing":null,"example_choice":null,"narration":false,"text_size":null,"reduced_motion":null,"revision":1},"meta":{"request_id":"80000000-0000-4000-8000-000000000007"}}
```

#### E08 — PATCH `/api/v1/me/preferences`

- **Resource and semantics:** AR-03 — Update. Update optional preference revision; preserve lesson/progress semantics, no disability or learning inference. Return new ETag; expensive representation work separately.
- **Authentication and authorization:** L; own current defaults and ETag. Path: none. Query: none.
- **Headers/body:** M profile. PreferencesPatch (Section 3, exact fields/conditions).
- **Responses:** 200 Preferences. Common errors plus business failures: 409 idempotency_conflict, 412 precondition_failed, 422 validation_failed, 428 precondition_required, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. Strong If-Match required for new action, prior accepted duplicate recovered before stale write. TX-03 ID-06. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `PATCH /api/v1/me/preferences` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; If-Match: "current-edit-v1"; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000008"; Content-Type: application/merge-patch+json.

```json
{"language":"hindi","narration":false}
```

**Example response:** `HTTP 200 OK; ETag: "current-edit-v2"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000008`.

```json
{"data":{"language":"hindi","depth":null,"pacing":null,"example_choice":null,"narration":false,"text_size":null,"reduced_motion":null,"revision":1},"meta":{"request_id":"80000000-0000-4000-8000-000000000008"}}
```

#### E09 — GET `/api/v1/lessons/{lesson_id}/preferences`

- **Resource and semantics:** AR-03 — Read. Read edit view with default/override resolution. ETag covers current representation, including applicable defaults; null override does not create progress.
- **Authentication and authorization:** L; owned compatible lesson; Teaching override, Identity defaults. Path: `lesson_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** V profile. No body.
- **Responses:** 200 LessonPreferences. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. Return selected current strong ETag. TX-10 T-04, ID-06. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/lessons/11111111-1111-4111-8111-111111111111/preferences` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; ETag: "current-edit-v1"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000009`.

```json
{"data":{"override_revision_id":null,"overrides":{"language":null,"depth":null,"pacing":null,"example_choice":null,"narration":null,"text_size":null,"reduced_motion":null},"effective":{"language":"english","depth":"concise","pacing":null,"example_choice":null,"narration":false,"text_size":null,"reduced_motion":false},"presentation_state":"ready"},"meta":{"request_id":"80000000-0000-4000-8000-000000000009"}}
```

#### E10 — PATCH `/api/v1/lessons/{lesson_id}/preferences`

- **Resource and semantics:** AR-03 — Update. Commit Teaching-owned scoped override only and return new ETag. If language change requires expensive work, atomically accept same-lesson compatible revision/presentation preparation with override and return pending presentation plus E65 preparation_operation_id; use I05/I09 and E57 as appropriate. A new compatible lesson revision retains original lesson identity, confirmed progress and source references by owner-validated step mapping. Do not create a new lesson root solely to change language, reset position or reinterpret evidence. Preserve existing authorized equivalent text until replacement verified; incompatible meaning must be explicit limitation/recovery.
- **Authentication and authorization:** L; current owned compatible lesson and override ETag. Path: `lesson_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** M profile. PreferencesPatch (Section 3, exact fields/conditions).
- **Responses:** 200 LessonPreferences. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 412 precondition_failed, 422 validation_failed, 428 precondition_required, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. Strong If-Match required for new action, prior accepted duplicate recovered before stale write. TX-10 T-04, AC-03. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `PATCH /api/v1/lessons/11111111-1111-4111-8111-111111111111/preferences` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; If-Match: "current-edit-v1"; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000010"; Content-Type: application/merge-patch+json.

```json
{"language":"hindi","narration":false}
```

**Example response:** `HTTP 200 OK; ETag: "current-edit-v2"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000010`.

```json
{"data":{"override_revision_id":null,"overrides":{"language":null,"depth":null,"pacing":null,"example_choice":null,"narration":null,"text_size":null,"reduced_motion":null},"effective":{"language":"english","depth":"concise","pacing":null,"example_choice":null,"narration":false,"text_size":null,"reduced_motion":false},"presentation_state":"ready"},"meta":{"request_id":"80000000-0000-4000-8000-000000000010"}}
```

#### E11 — GET `/api/v1/me/consent`

- **Resource and semantics:** AR-04 — Read. Return current approved notice and effective choice or no decision; no training opt-in or required research. ETag for choice.
- **Authentication and authorization:** L; own approved optional research/analytics purpose. Path: none. Query: none.
- **Headers/body:** V profile. No body.
- **Responses:** 200 Consent. Common errors plus business failures: 401 authentication_required, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. Return selected current strong ETag. TX-03 ID-07. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/me/consent` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; ETag: "current-edit-v1"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000011`.

```json
{"data":{"purpose":"research_analytics","decision":"declined","notice_revision":"notice-1","notice_text":"Optional participation choice.","effective_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000011"}}
```

#### E12 — PUT `/api/v1/me/consent`

- **Resource and semantics:** AR-04 — Update. Commit effective purpose-specific choice, withdraw/decline no study restriction, downstream permitted research/evidence recalculation if needed; return validator. No client change to notice/purpose policy.
- **Authentication and authorization:** L; current consent ETag and notice revision, CSRF. Path: none. Query: none.
- **Headers/body:** M profile. ConsentPatch (Section 3, exact fields/conditions).
- **Responses:** 200 Consent. Common errors plus business failures: 409 state_conflict, 412 precondition_failed, 422 validation_failed, 428 precondition_required, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. Strong If-Match required for new action, prior accepted duplicate recovered before stale write. TX-03 ID-07, INF-08. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `PUT /api/v1/me/consent` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; If-Match: "current-edit-v1"; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000012"; Content-Type: application/json.

```json
{"decision":"declined","notice_revision":"notice-1"}
```

**Example response:** `HTTP 200 OK; ETag: "current-edit-v2"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000012`.

```json
{"data":{"purpose":"research_analytics","decision":"declined","notice_revision":"notice-1","notice_text":"Optional participation choice.","effective_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000012"}}
```

#### E13 — POST `/api/v1/privacy-requests`

- **Resource and semantics:** AR-05 — Workflow submission. Durable own access/export intent and owner-scoped data assembly; same key recovers request; 202 links status, no ready result. Privacy request is associated result of accepted work and current scope checked. Q-06 exact export contents/deadline pending.
- **Authentication and authorization:** L; verified own-account request; extra qualified sensitive-action safeguard as applicable. Path: none. Query: none.
- **Headers/body:** C profile. PrivacyRequestInput (Section 3, exact fields/conditions).
- **Responses:** 202 Operation; 201 PrivacyRequest if fully recorded and no pending preparation. Common errors plus business failures: 403 action_forbidden, 409 state_conflict, 422 validation_failed, 429 rate_limited, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. TX-04/12/25 ID-08, INF-01–03. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/privacy-requests` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000013"; Content-Type: application/json.

```json
{"request_kind":"account_export"}
```

**Example response:** `HTTP 202 Accepted; Location: /api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000013`.

```json
{"data":{"operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee","operation_state":"queued","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000013"},"links":{"status":"/api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"}}
```

#### E14 — GET `/api/v1/privacy-requests/{request_id}`

- **Resource and semantics:** AR-05 — Read. Return pending/ready/failure/withdrawn safe status; result reference only current verified. No report or cross-purpose resource through this route.
- **Authentication and authorization:** L; own typed access/export request through current scope. Path: `request_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** R profile. No body.
- **Responses:** 200 PrivacyRequest. Common errors plus business failures: 404 resource_not_found, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-04/25 ID-08. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/privacy-requests/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000014`.

```json
{"data":{"request_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","request_kind":"account_export","state":"pending","opened_at":"2026-12-20T12:00:00.000Z","operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"},"meta":{"request_id":"80000000-0000-4000-8000-000000000014"}}
```

#### E15 — GET `/api/v1/privacy-requests/{request_id}/access-view`

- **Resource and semantics:** AR-05 — Read. Return currently authorized available owner resource references; complete approved access data representation Q-06, no secrets/hidden questions. Request readiness and visibility checked each access.
- **Authentication and authorization:** L; current authorized ready account_access request. Path: `request_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** R profile. No body.
- **Responses:** 200 PrivacyAccessView. Common errors plus business failures: 404 resource_not_found, 409 state_conflict, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-25 ID-08. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/privacy-requests/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa/access-view` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000015`.

```json
{"data":{"available_resources":[{"label":"Your materials","href":"/api/v1/materials"}]},"meta":{"request_id":"80000000-0000-4000-8000-000000000015"}}
```

#### E16 — GET `/api/v1/privacy-requests/{request_id}/download`

- **Resource and semantics:** AR-05 — Read. Private approved export artifact mediated by server; no range support initially. Actual account export format/contents, completeness and expiry Q-06. No new access after revocation; safe local-copy warning.
- **Authentication and authorization:** L; current verified ready account_export and dependent scope. Path: `request_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** D profile. No body.
- **Responses:** 200 ExportBytes. Common errors plus business failures: 404 resource_not_found, 409 state_conflict, 406 not_acceptable, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-25 ID-08, INF-01/02. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/privacy-requests/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa/download` — Cookie: {qualified-session}; Accept: */*.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/octet-stream (provisional); Content-Disposition: attachment; filename={safe-name}; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000016`.

Approved private account export bytes, not JSON.

#### E17 — POST `/api/v1/deletion-requests`

- **Resource and semantics:** AR-06 — Deletion/workflow. Identity verifies target/choice; approved policy/history and local-copy consequences must be shown before explicit confirmation. Commit effective denial and independent protected evidence before returning confirmed 200; pending durable coordination leaves denial and not confirmed, 202 operation only if accepted; safe deletion-status link may be returned for a durably recorded decision only where independently permitted, distinct from published result_ref. Owner purge runs asynchronously. Account scope includes retained summaries, no ordinary session after. Duplicate same decision recovers only permitted status.
- **Authentication and authorization:** L; exact own account/material/summary and applicable recent-auth/explicit confirmation, CSRF. Path: none. Query: none.
- **Headers/body:** C profile. DeletionInput (Section 3, exact fields/conditions).
- **Responses:** 200 DeletionStatus; 202 Operation if coordination durably pending. Common errors plus business failures: 403 action_forbidden, 404 resource_not_found, 409 state_conflict, 422 validation_failed, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. TX-22/23/24 ID-10, INF-11–14, A-11. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/deletion-requests` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000017"; Content-Type: application/json.

```json
{"scope_type":"material","target_id":"11111111-1111-4111-8111-111111111111","history_choice":"remove","confirmed":true}
```

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000017`.

```json
{"data":{"decision_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","scope_type":"material","decision_state":"confirmed","access_state":"denied","active_copy_state":"pending","backup_expiry_state":"pending","processor_removal_state":"pending","confirmed_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000017"}}
```

#### E18 — GET `/api/v1/deletion-requests/{decision_id}`

- **Resource and semantics:** AR-06 — Read. Return minimal effective decision/purge/uncertainty only, no material metadata or target existence. Ordinary revoked session cannot recover it. Post-account-confirmation access method remains unresolved, blocked unless independent proof profile approved; lost acknowledgement recovered internally with protected decision history, not a restored session.
- **Authentication and authorization:** L current visible decision scope OR separately qualified narrow post-revocation proof (conditional, Q-06/Q-04). Path: `decision_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** DS profile. No body.
- **Responses:** 200 DeletionStatus. Common errors plus business failures: 401 authentication_required, 404 resource_not_found, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-22/23/24 ID-10, INF-11–14. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/deletion-requests/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa` — Cookie: {qualified-current-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000018`.

```json
{"data":{"decision_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","scope_type":"material","decision_state":"confirmed","access_state":"denied","active_copy_state":"pending","backup_expiry_state":"pending","processor_removal_state":"pending","confirmed_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000018"}}
```

#### E19 — POST `/api/v1/reports`

- **Resource and semantics:** AR-07 — Create. Durably accept bounded report/confirmation; purpose-scoped review follows via owner. No disclosure/mutation of foreign resource. Categories privacy/security/tutor/source/evaluation; appeals details Q-08.
- **Authentication and authorization:** L own reported context, authorized subject/action; R resolution separate. Path: none. Query: none.
- **Headers/body:** C profile. ReportInput (Section 3, exact fields/conditions).
- **Responses:** 201 Report. Common errors plus business failures: 404 resource_not_found, 409 idempotency_conflict, 422 validation_failed, 429 rate_limited, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. TX-04/18 ID-09, DI-09, T-07, A-10, INF-15. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/reports` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000019"; Content-Type: application/json.

```json
{"category":"privacy","description":"Please review my privacy request."}
```

**Example response:** `HTTP 201 Created; Location: /api/v1/reports/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000019`.

```json
{"data":{"report_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","category":"privacy","state":"received","opened_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000019"}}
```

#### E20 — GET `/api/v1/reports/{report_id}`

- **Resource and semantics:** AR-07 — Read. Minimal status, no private reviewer comments, raw incident evidence or changes to assessment; actual reviewed resolution fields deferred Q-08.
- **Authentication and authorization:** L own currently permitted report. Path: `report_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** R profile. No body.
- **Responses:** 200 Report. Common errors plus business failures: 404 resource_not_found, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-04 ID-09. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/reports/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000020`.

```json
{"data":{"report_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","category":"privacy","state":"received","opened_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000020"}}
```

#### E21 — GET `/api/v1/materials`

- **Resource and semantics:** AR-08 — Read. Scope before paging/query counts; default -uploaded_at,id; status filter current material state. Library metadata plus readiness; no revoked rows or raw object refs.
- **Authentication and authorization:** L own currently authorized materials. Path: none. Query: limit?: Count, cursor?: Cursor, sort?: MaterialSort, status?: MaterialState.
- **Headers/body:** R profile. No body.
- **Responses:** 200 Material[]. Common errors plus business failures: 400 invalid_request, 409 state_conflict, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. DI-01/02, P010; Index Section 3. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/materials?limit=2` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000021`.

```json
{"data":[{"material_id":"11111111-1111-4111-8111-111111111111","display_name":"Example notes","format":"PDF","uploaded_at":"2026-12-20T12:00:00.000Z","status":"ready","source_revision_id":"22222222-2222-4222-8222-222222222222"}],"meta":{"request_id":"80000000-0000-4000-8000-000000000021","pagination":{"has_more":false,"next_cursor":null}}}
```

#### E22 — GET `/api/v1/materials/{material_id}`

- **Resource and semantics:** AR-08 — Read. Current material metadata, exact current source pointer and readiness ETag. No raw storage key; source references via E30.
- **Authentication and authorization:** L owned material and current scope. Path: `material_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** V profile. No body.
- **Responses:** 200 Material. Common errors plus business failures: 404 resource_not_found, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. Return selected current strong ETag. DI-01/02 P010. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/materials/11111111-1111-4111-8111-111111111111` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; ETag: "current-edit-v1"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000022`.

```json
{"data":{"material_id":"11111111-1111-4111-8111-111111111111","display_name":"Example notes","format":"PDF","uploaded_at":"2026-12-20T12:00:00.000Z","status":"ready","source_revision_id":"22222222-2222-4222-8222-222222222222"},"meta":{"request_id":"80000000-0000-4000-8000-000000000022"}}
```

#### E23 — PATCH `/api/v1/materials/{material_id}`

- **Resource and semantics:** AR-08 — Update. Rename only display name, current owner, no format/source/owner mutation; return new validator. Deletion E17.
- **Authentication and authorization:** L current material metadata and ETag. Path: `material_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** M profile. MaterialPatch (Section 3, exact fields/conditions).
- **Responses:** 200 Material. Common errors plus business failures: 404 resource_not_found, 409 idempotency_conflict, 412 precondition_failed, 422 validation_failed, 428 precondition_required, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. Strong If-Match required for new action, prior accepted duplicate recovered before stale write. DI-01 P010. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `PATCH /api/v1/materials/11111111-1111-4111-8111-111111111111` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; If-Match: "current-edit-v1"; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000023"; Content-Type: application/merge-patch+json.

```json
{"display_name":"Example revision notes"}
```

**Example response:** `HTTP 200 OK; ETag: "current-edit-v2"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000023`.

```json
{"data":{"material_id":"11111111-1111-4111-8111-111111111111","display_name":"Example notes","format":"PDF","uploaded_at":"2026-12-20T12:00:00.000Z","status":"ready","source_revision_id":"22222222-2222-4222-8222-222222222222"},"meta":{"request_id":"80000000-0000-4000-8000-000000000023"}}
```

#### E24 — POST `/api/v1/materials/uploads`

- **Resource and semantics:** AR-09 — Workflow submission. Multipart metadata and actual private bytes, permission true, verified allowed format and bounds, validate target/current source for replacement. Stage privately, durable source/intake+intent prior 202. Result link to authorized material when committed. Partial/orphan reconcile; no stage as ready. Q-02 sizes/independent PPT/PPTX gates.
- **Authentication and authorization:** L permission to upload and applicable current admission; W restricted parser later. Path: none. Query: none.
- **Headers/body:** U profile. UploadMeta + FilePart (Section 3, exact fields/conditions).
- **Responses:** 202 Operation. Common errors plus business failures: 400 invalid_request, 403 action_forbidden, 404 resource_not_found, 409 state_conflict, 413 content_too_large, 415 unsupported_media_type, 422 validation_failed, 429 rate_limited, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. TX-05/06/11 DI-02/03, INF-01–04. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/materials/uploads` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; Accept: application/json; Content-Type: multipart/form-data; boundary={boundary}; Idempotency-Key: "90000000-0000-4000-8000-000000000024".

Multipart illustration: `metadata (application/json): {"display_name":"Example notes","declared_format":"PDF","permission_confirmed":true}; file: <synthetic PDF bytes>`.

**Example response:** `HTTP 202 Accepted; Location: /api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000024`.

```json
{"data":{"operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee","operation_state":"queued","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000024"},"links":{"status":"/api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"}}
```

#### E25 — GET `/api/v1/materials/{material_id}/processing`

- **Resource and semantics:** AR-10 — Read. Safe material lifecycle, exact current source/extraction and operation status; no lease/job/ETA. Retry E66 and replacement E24 scoped to recoverable source; only independently ready topics.
- **Authentication and authorization:** L current source and material scope; W stage owner. Path: `material_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** R profile. No body.
- **Responses:** 200 Processing. Common errors plus business failures: 404 resource_not_found, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-06–09/12 DI-03/04/08/09. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/materials/11111111-1111-4111-8111-111111111111/processing` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000025`.

```json
{"data":{"material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","status":"processing","operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"},"meta":{"request_id":"80000000-0000-4000-8000-000000000025"}}
```

#### E26 — GET `/api/v1/materials/{material_id}/extracted-structures`

- **Resource and semantics:** AR-11 — Read. Select current or explicit authorized compatible source, order by sequence_no,span_id; published eligible text/table/visual/notation only, uncertainty safe location/limitation, no raw candidate. Withdraw invalidated dependencies before view.
- **Authentication and authorization:** L owned source, permitted validated extraction/quality. Path: `material_id` required ID; verify exact related scope. Query: source_revision_id?: ID, limit?: Count, cursor?: Cursor.
- **Headers/body:** R profile. No body.
- **Responses:** 200 ExtractionView[]. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-08/18 DI-04–09. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/materials/11111111-1111-4111-8111-111111111111/extracted-structures?limit=2` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000026`.

```json
{"data":[{"span_id":"44444444-4444-4444-8444-444444444444","extraction_revision_id":"55555555-5555-4555-8555-555555555555","sequence_no":1,"quality_state":"validated","content":{"block_ref":"b1","kind":"paragraph","language_tag":"en","text":"A verified example.","source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1"}],"origin":"source"},"source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1","extraction_revision_id":"44444444-4444-4444-8444-444444444444"}]}],"meta":{"request_id":"80000000-0000-4000-8000-000000000026","pagination":{"has_more":false,"next_cursor":null}}}
```

#### E27 — GET `/api/v1/materials/{material_id}/topics`

- **Resource and semantics:** AR-12 — Read. Owner ordered published topics by navigation_order,topic_id; blocked known topic only safe limitation. No draft content or unverified objective readiness.
- **Authentication and authorization:** L current material and eligible ready/limitation view. Path: `material_id` required ID; verify exact related scope. Query: limit?: Count, cursor?: Cursor.
- **Headers/body:** R profile. No body.
- **Responses:** 200 TopicSummary[]. Common errors plus business failures: 404 resource_not_found, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-09 CLO-01/02/07. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/materials/11111111-1111-4111-8111-111111111111/topics?limit=2` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000027`.

```json
{"data":[{"topic_id":"55555555-5555-4555-8555-555555555555","material_id":"11111111-1111-4111-8111-111111111111","clo_revision_id":"66666666-6666-4666-8666-666666666666","title":"Example topic","readiness":"ready"}],"meta":{"request_id":"80000000-0000-4000-8000-000000000027","pagination":{"has_more":false,"next_cursor":null}}}
```

#### E28 — GET `/api/v1/topics/{topic_id}`

- **Resource and semantics:** AR-12 AR-15 — Read. Default current published compatible revision; explicit historical permitted only when owner/ready scope remains available, incompatible recoverable. Blueprint learner-safe objective view only, no item bank/key/rubric. Quality/meaning dependencies validated; unavailable topic responds conflict or E27 limitation.
- **Authentication and authorization:** L current owned topic and eligible content/blueprint context. Path: `topic_id` required ID; verify exact related scope. Query: clo_revision_id?: ID.
- **Headers/body:** R profile. No body.
- **Responses:** 200 TopicDetail. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-09 CLO-01–07, A-01. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/topics/55555555-5555-4555-8555-555555555555` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000028`.

```json
{"data":{"topic":{"topic_id":"55555555-5555-4555-8555-555555555555","material_id":"11111111-1111-4111-8111-111111111111","clo_revision_id":"66666666-6666-4666-8666-666666666666","title":"Example topic","readiness":"ready"},"schema_version":"approved-example-1","objectives":[{"objective_revision_id":"77777777-7777-4777-8777-777777777777","objective_key":"88888888-8888-4888-8888-888888888888","meaning":"Explain verified relationship","readiness":"ready","source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1","extraction_revision_id":"44444444-4444-4444-8444-444444444444"}],"concept_ids":["88888888-8888-4888-8888-888888888888"]}],"concepts":[{"concept_id":"88888888-8888-4888-8888-888888888888","concept_revision_id":"99999999-9999-4999-8999-999999999999","label":"Example concept","source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1","extraction_revision_id":"44444444-4444-4444-8444-444444444444"}],"prerequisites":[]}],"explanations":[{"block_ref":"b1","kind":"paragraph","language_tag":"en","text":"A verified example.","source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1"}],"origin":"source"}],"examples":[],"glossary":[{"term":"Example term","meaning":"Approved meaning","source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1","extraction_revision_id":"44444444-4444-4444-8444-444444444444"}]}],"limitations":[]},"meta":{"request_id":"80000000-0000-4000-8000-000000000028"}}
```

#### E29 — GET `/api/v1/topics/{topic_id}/concepts`

- **Resource and semantics:** AR-13 — Read. Order by canonical association ordinal,concept_id. Actual referenced concepts, documented/inferred prereqs distinguished; no candidate/unsupported graph or learner mastery write.
- **Authentication and authorization:** L current compatible topic and validated concept/prerequisite scope. Path: `topic_id` required ID; verify exact related scope. Query: clo_revision_id?: ID, limit?: Count, cursor?: Cursor.
- **Headers/body:** R profile. No body.
- **Responses:** 200 Concept[]. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-09 CLO-03/04/05, DI-08. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/topics/55555555-5555-4555-8555-555555555555/concepts?limit=2` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000029`.

```json
{"data":[{"concept_id":"88888888-8888-4888-8888-888888888888","concept_revision_id":"99999999-9999-4999-8999-999999999999","label":"Example concept","source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1","extraction_revision_id":"44444444-4444-4444-8444-444444444444"}],"prerequisites":[]}],"meta":{"request_id":"80000000-0000-4000-8000-000000000029","pagination":{"has_more":false,"next_cursor":null}}}
```

#### E30 — GET `/api/v1/source-references/{reference_id}`

- **Resource and semantics:** AR-14 — Read. Resolve typed owner reference to exact original revision/location and authorized validated snippet; unavailable quality safe limitation when still visible; revoked or foreign concealed. Internal retrieval before rank and recheck; no generic arbitrary corpus query.
- **Authentication and authorization:** L current owner of originating source and exact authorized locator/use. Path: `reference_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** R profile. No body.
- **Responses:** 200 SourceView. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. DI-05/06/09/10, CLO-05, T-06. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/source-references/33333333-3333-4333-8333-333333333333` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000030`.

```json
{"data":{"reference":{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1","extraction_revision_id":"44444444-4444-4444-8444-444444444444"},"snippet":{"block_ref":"b1","kind":"paragraph","language_tag":"en","text":"A verified example.","source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1"}],"origin":"source"}},"meta":{"request_id":"80000000-0000-4000-8000-000000000030"}}
```

#### E31 — POST `/api/v1/topics/{topic_id}/diagnostics`

- **Resource and semantics:** AR-16 — Workflow submission. Optional diagnostic issue only when compatible accessible independent item and pre-teaching context; if prior exposure invalidates baseline, return safe limitation or block diagnostic, do not claim valid pair. Skip diagnostic by E33 without diagnostic attempt. Finish/response via E42–E46.
- **Authentication and authorization:** L current ready topic, exact CLO revision and independent pre-teaching exposure; W preparation. Path: `topic_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** C profile. DiagnosticInput (Section 3, exact fields/conditions).
- **Responses:** 202 Operation; 201 Attempt if issued synchronously. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 422 validation_failed, 429 rate_limited, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. TX-14/15 A-01/02/04–07. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/topics/55555555-5555-4555-8555-555555555555/diagnostics` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000031"; Content-Type: application/json.

```json
{"clo_revision_id":"66666666-6666-4666-8666-666666666666"}
```

**Example response:** `HTTP 202 Accepted; Location: /api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000031`.

```json
{"data":{"operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee","operation_state":"queued","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000031"},"links":{"status":"/api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"}}
```

#### E32 — GET `/api/v1/topics/{topic_id}/lessons`

- **Resource and semantics:** AR-17 — Read. Ordered -created_at,lesson_id; resume existing authorized lesson rather than regenerate, no incompatible/withdrawn private content. Pending safe status if current scoped operation.
- **Authentication and authorization:** L current authorized topic and its own compatible available lesson instances. Path: `topic_id` required ID; verify exact related scope. Query: limit?: Count, cursor?: Cursor.
- **Headers/body:** R profile. No body.
- **Responses:** 200 LessonSummary[]. Common errors plus business failures: 404 resource_not_found, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. T-01/02. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/topics/55555555-5555-4555-8555-555555555555/lessons?limit=2` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000032`.

```json
{"data":[{"lesson_id":"11111111-1111-4111-8111-111111111111","topic_id":"55555555-5555-4555-8555-555555555555","clo_revision_id":"66666666-6666-4666-8666-666666666666","lesson_revision_id":"22222222-2222-4222-8222-222222222222","state":"ready","created_at":"2026-12-20T12:00:00.000Z"}],"meta":{"request_id":"80000000-0000-4000-8000-000000000032","pagination":{"has_more":false,"next_cursor":null}}}
```

#### E33 — POST `/api/v1/topics/{topic_id}/lessons`

- **Resource and semantics:** AR-17 — Workflow submission. Prepare verified ordered lesson from authorized CLO, preferences and eligible evidence. If no diagnostic selected starting basis unknown; skip/uncertainty not confirm gap. Accept current revision choice when tied to eligible support; separate identity for new lesson; existing verified artifact reuse only authorized compatible scope. Current Spend admission before external AI, publish verified output.
- **Authentication and authorization:** L current ready topic and compatible optional diagnostic/history choice; W preparation. Path: `topic_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** C profile. LessonInput (Section 3, exact fields/conditions).
- **Responses:** 202 Operation; 201 LessonDetail if verified created synchronously. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision/budget_unavailable, 422 validation_failed, 429 rate_limited, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. TX-10/12/19–21 T-01/02/04/06/07, A-05, LE-05. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/topics/55555555-5555-4555-8555-555555555555/lessons` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000033"; Content-Type: application/json.

```json
{"clo_revision_id":"66666666-6666-4666-8666-666666666666","diagnostic_mode":"skip"}
```

**Example response:** `HTTP 202 Accepted; Location: /api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000033`.

```json
{"data":{"operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee","operation_state":"queued","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000033"},"links":{"status":"/api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"}}
```

#### E34 — GET `/api/v1/lessons/{lesson_id}`

- **Resource and semantics:** AR-17 — Read. Only current verified compatible lesson available; use operation/status while pending, blocked or withdrawn use explicit safe conflict/limitation; return ordered text and exact CLO/lesson versions. Retain authorized compatible learning, optional modalities independent.
- **Authentication and authorization:** L current owned compatible published lesson context. Path: `lesson_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** R profile. No body.
- **Responses:** 200 LessonDetail. Common errors plus business failures: 404 resource_not_found, 409 state_conflict/incompatible_revision, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-10 T-01/02/06. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/lessons/11111111-1111-4111-8111-111111111111` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000034`.

```json
{"data":{"lesson":{"lesson_id":"11111111-1111-4111-8111-111111111111","topic_id":"55555555-5555-4555-8555-555555555555","clo_revision_id":"66666666-6666-4666-8666-666666666666","lesson_revision_id":"22222222-2222-4222-8222-222222222222","state":"ready","created_at":"2026-12-20T12:00:00.000Z"},"language":"english","objectives":[{"objective_revision_id":"77777777-7777-4777-8777-777777777777","objective_key":"88888888-8888-4888-8888-888888888888","meaning":"Explain verified relationship","readiness":"ready","source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1","extraction_revision_id":"44444444-4444-4444-8444-444444444444"}],"concept_ids":["88888888-8888-4888-8888-888888888888"]}],"steps":[{"step_ref":"step-1","objective_revision_ids":["77777777-7777-4777-8777-777777777777"],"blocks":[{"block_ref":"b1","kind":"paragraph","language_tag":"en","text":"A verified example.","source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1"}],"origin":"source"}]}],"glossary":[],"starting_recommendation":{"basis":"unknown","message":"Start with the explanation."},"limitations":[]},"meta":{"request_id":"80000000-0000-4000-8000-000000000034"}}
```

#### E35 — GET `/api/v1/lessons/{lesson_id}/position`

- **Resource and semantics:** AR-18 — Read. Read Teaching position/end fact (virtual null if no committed position), validator covers editable position and current lesson revision. Topic completion belongs to E53.
- **Authentication and authorization:** L current owned compatible lesson and confirmed progress. Path: `lesson_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** V profile. No body.
- **Responses:** 200 Position. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. Return selected current strong ETag. TX-10 T-03. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/lessons/11111111-1111-4111-8111-111111111111/position` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; ETag: "current-edit-v1"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000035`.

```json
{"data":{"lesson_id":"11111111-1111-4111-8111-111111111111","lesson_revision_id":"22222222-2222-4222-8222-222222222222","step_ref":"step-1","reached_end":false,"occurred_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000035"}}
```

#### E36 — PUT `/api/v1/lessons/{lesson_id}/position`

- **Resource and semantics:** AR-18 — Update. Commit one confirmed owner position event, preserve existing valid end fact on revisits, new ETag. No client-authorized completion, score or timestamp. Reconcile stale update; not require every intermediate step in order if learner can navigate.
- **Authentication and authorization:** L current editable position and compatible step reference. Path: `lesson_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** M profile. PositionInput (Section 3, exact fields/conditions).
- **Responses:** 200 Position. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 412 precondition_failed, 422 validation_failed, 428 precondition_required, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. Strong If-Match required for new action, prior accepted duplicate recovered before stale write. TX-10 T-03. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `PUT /api/v1/lessons/11111111-1111-4111-8111-111111111111/position` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; If-Match: "current-edit-v1"; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000036"; Content-Type: application/json.

```json
{"lesson_revision_id":"22222222-2222-4222-8222-222222222222","step_ref":"step-1"}
```

**Example response:** `HTTP 200 OK; ETag: "current-edit-v2"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000036`.

```json
{"data":{"lesson_id":"11111111-1111-4111-8111-111111111111","lesson_revision_id":"22222222-2222-4222-8222-222222222222","step_ref":"step-1","reached_end":false,"occurred_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000036"}}
```

#### E37 — POST `/api/v1/lessons/{lesson_id}/end`

- **Resource and semantics:** AR-18 — Action. Owner validates reaching actual end in current sequence, idempotent end fact and downstream evidence intent, position validator updates. Following-lesson finish required independently for completion. Never create/modify Assessment result.
- **Authentication and authorization:** L current compatible lesson position/edit validator. Path: `lesson_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** M profile. EndInput (Section 3, exact fields/conditions).
- **Responses:** 200 Position. Common errors plus business failures: 404 resource_not_found, 409 state_conflict/incompatible_revision, 412 precondition_failed, 422 validation_failed, 428 precondition_required, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. Strong If-Match required for new action, prior accepted duplicate recovered before stale write. TX-10/17 T-03, LE-02. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/lessons/11111111-1111-4111-8111-111111111111/end` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; If-Match: "current-edit-v1"; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000037"; Content-Type: application/json.

```json
{"lesson_revision_id":"22222222-2222-4222-8222-222222222222","final_step_ref":"step-last"}
```

**Example response:** `HTTP 200 OK; ETag: "current-edit-v2"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000037`.

```json
{"data":{"lesson_id":"11111111-1111-4111-8111-111111111111","lesson_revision_id":"22222222-2222-4222-8222-222222222222","step_ref":"step-last","reached_end":true,"occurred_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000037"}}
```

#### E38 — POST `/api/v1/lessons/{lesson_id}/turns`

- **Resource and semantics:** AR-19 — Workflow submission. New distinct logical question with allowed recent authorized history and validated retrieval (AR-14), Spend reserve/dispatch; verified explanation, citations or explicit limitation, no raw provider candidate/held-back key. Lost ack recover same turn; source deleted blocks late output.
- **Authentication and authorization:** L current authorized lesson, contextual question; W current operation. Path: `lesson_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** C profile. TurnInput (Section 3, exact fields/conditions).
- **Responses:** 202 Operation; 201 Turn if verified completed synchronously. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision/budget_unavailable, 422 validation_failed, 429 rate_limited, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. TX-10/12/19–21 T-05/06/07, AI-03. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/lessons/11111111-1111-4111-8111-111111111111/turns` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000038"; Content-Type: application/json.

```json
{"lesson_revision_id":"22222222-2222-4222-8222-222222222222","question":"How does this relationship work?"}
```

**Example response:** `HTTP 202 Accepted; Location: /api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000038`.

```json
{"data":{"operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee","operation_state":"queued","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000038"},"links":{"status":"/api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"}}
```

#### E39 — GET `/api/v1/lessons/{lesson_id}/turns`

- **Resource and semantics:** AR-19 — Read. Order ordinal,turn_id; show authorized current compatible verified replies or safe pending/limitation, filter revoked turn and dependency, no unverified provider payload.
- **Authentication and authorization:** L current owned lesson and each dependent turn/reply scope. Path: `lesson_id` required ID; verify exact related scope. Query: limit?: Count, cursor?: Cursor.
- **Headers/body:** R profile. No body.
- **Responses:** 200 Turn[]. Common errors plus business failures: 404 resource_not_found, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. T-05/06. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/lessons/11111111-1111-4111-8111-111111111111/turns?limit=2` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000039`.

```json
{"data":[{"turn_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","lesson_id":"11111111-1111-4111-8111-111111111111","lesson_revision_id":"22222222-2222-4222-8222-222222222222","ordinal":1,"question":"How does this relationship work?","state":"ready","reply_revision_id":"bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb","answer":[{"block_ref":"b1","kind":"paragraph","language_tag":"en","text":"A verified example.","source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1"}],"origin":"source"}]}],"meta":{"request_id":"80000000-0000-4000-8000-000000000039","pagination":{"has_more":false,"next_cursor":null}}}
```

#### E40 — GET `/api/v1/lessons/{lesson_id}/turns/{turn_id}`

- **Resource and semantics:** AR-19 — Read. Read current verified answer, pending/limited/failed turn state and exact revision links; correction owner supersedes verified reply, discrepancy E19. No client-written authoritative answer.
- **Authentication and authorization:** L both parent lesson and related turn, exact dependency visibility. Path: `lesson_id` required ID, `turn_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** R profile. No body.
- **Responses:** 200 Turn. Common errors plus business failures: 404 resource_not_found, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. T-05/06/07. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/lessons/11111111-1111-4111-8111-111111111111/turns/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000040`.

```json
{"data":{"turn_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","lesson_id":"11111111-1111-4111-8111-111111111111","lesson_revision_id":"22222222-2222-4222-8222-222222222222","ordinal":1,"question":"How does this relationship work?","state":"ready","reply_revision_id":"bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb","answer":[{"block_ref":"b1","kind":"paragraph","language_tag":"en","text":"A verified example.","source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1"}],"origin":"source"}]},"meta":{"request_id":"80000000-0000-4000-8000-000000000040"}}
```

#### E41 — POST `/api/v1/lessons/{lesson_id}/assessments`

- **Resource and semantics:** AR-20 — Workflow submission. Create distinct formative/practice/following/fresh reassessment owner attempt. Request role validated against exact context; following role for relevant subsequent lesson assessment, not diagnostic. Fresh different unseen comparable item when approved eligible, no silent remap. Access validation and held-back confidentiality.
- **Authentication and authorization:** L compatible authorized lesson/objectives and allowed item/attempt role; W suitability and exposure. Path: `lesson_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** C profile. AssessmentInput (Section 3, exact fields/conditions).
- **Responses:** 202 Operation; 201 Attempt if issued synchronously. Common errors plus business failures: 404 resource_not_found, 409 state_conflict/incompatible_revision/budget_unavailable, 422 validation_failed, 429 rate_limited, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. TX-14 A-01–05. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/lessons/11111111-1111-4111-8111-111111111111/assessments` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000041"; Content-Type: application/json.

```json
{"lesson_revision_id":"22222222-2222-4222-8222-222222222222","requested_role":"following_lesson"}
```

**Example response:** `HTTP 202 Accepted; Location: /api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000041`.

```json
{"data":{"operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee","operation_state":"queued","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000041"},"links":{"status":"/api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"}}
```

#### E42 — GET `/api/v1/assessment-attempts/{attempt_id}`

- **Resource and semantics:** AR-16 AR-20 — Read. Current attempt view, ETag over relevant issuance/response/finish state for finish precondition. Does not expose grading context or assert learning/evaluation based on submission.
- **Authentication and authorization:** L owned exact attempt/exposure context and scope. Path: `attempt_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** V profile. No body.
- **Responses:** 200 Attempt. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. Return selected current strong ETag. TX-14/15 A-04–07. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/assessment-attempts/11111111-1111-4111-8111-111111111111` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; ETag: "current-edit-v1"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000042`.

```json
{"data":{"attempt_id":"11111111-1111-4111-8111-111111111111","topic_id":"55555555-5555-4555-8555-555555555555","lesson_id":"88888888-8888-4888-8888-888888888888","blueprint_revision_id":"66666666-6666-4666-8666-666666666666","role":"following_lesson","language":"english","state":"in_progress","started_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000042"}}
```

#### E43 — GET `/api/v1/assessment-attempts/{attempt_id}/items`

- **Resource and semantics:** AR-21 — Read. Order issuance ordinal,issuance_id; only issued exposure permitted, no key/rubric/bank or future items. Exact item revision/role and accessible equivalent; if incompatible block affected items rather than substitute silently.
- **Authentication and authorization:** L owned current attempt and legitimately issued accessible occurrences. Path: `attempt_id` required ID; verify exact related scope. Query: limit?: Count, cursor?: Cursor.
- **Headers/body:** R profile. No body.
- **Responses:** 200 IssuedItem[]. Common errors plus business failures: 404 resource_not_found, 409 state_conflict, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-14 A-02/04/05/06. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/assessment-attempts/11111111-1111-4111-8111-111111111111/items?limit=2` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000043`.

```json
{"data":[{"issuance_id":"33333333-3333-4333-8333-333333333333","item_revision_id":"44444444-4444-4444-8444-444444444444","objective_revision_ids":["77777777-7777-4777-8777-777777777777"],"ordinal":0,"item_type":"mcq","prompt":[{"block_ref":"prompt","kind":"paragraph","language_tag":"en","text":"Choose the matching relationship.","source_refs":[],"origin":"generated"}],"choices":[{"choice_id":"88888888-8888-4888-8888-888888888888","label":"Option A"},{"choice_id":"99999999-9999-4999-8999-999999999999","label":"Option B"}],"issued_at":"2026-12-20T12:00:00.000Z","representation_refs":[],"response_state":"unanswered","concept_ids":["88888888-8888-4888-8888-888888888888"]}],"meta":{"request_id":"80000000-0000-4000-8000-000000000043","pagination":{"has_more":false,"next_cursor":null}}}
```

#### E44 — GET `/api/v1/assessment-attempts/{attempt_id}/items/{issuance_id}/response`

- **Resource and semantics:** AR-21 — Read. Virtual unanswered view before any committed response and ETag covering current attempt/occurrence/response state. No other learner answer or correctness before exposure.
- **Authentication and authorization:** L owned parent/issued occurrence, allowed current response. Path: `attempt_id` required ID, `issuance_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** V profile. No body.
- **Responses:** 200 ResponseView. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. Return selected current strong ETag. TX-15 A-04–06. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/assessment-attempts/11111111-1111-4111-8111-111111111111/items/33333333-3333-4333-8333-333333333333/response` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; ETag: "current-edit-v1"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000044`.

```json
{"data":{"issuance_id":"33333333-3333-4333-8333-333333333333","response_state":"answered","response_revision_id":"55555555-5555-4555-8555-555555555555","choice_id":"88888888-8888-4888-8888-888888888888","responded_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000044"}}
```

#### E45 — PUT `/api/v1/assessment-attempts/{attempt_id}/items/{issuance_id}/response`

- **Resource and semantics:** AR-21 — Update. Owner validates response state and choice membership/text type; exact immutable response revision; first independent/exposure recorded internally, no supplied time/grade. Concurrent save/finish serialize; update response ETag and invalidate stale attempt finish validator.
- **Authentication and authorization:** L owned attempt, exact issuance, open state and current validator. Path: `attempt_id` required ID, `issuance_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** M profile. ResponseInput (Section 3, exact fields/conditions).
- **Responses:** 200 ResponseView. Common errors plus business failures: 404 resource_not_found, 409 state_conflict/incompatible_revision, 412 precondition_failed, 422 validation_failed, 428 precondition_required, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. Strong If-Match required for new action, prior accepted duplicate recovered before stale write. TX-15 A-06. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `PUT /api/v1/assessment-attempts/11111111-1111-4111-8111-111111111111/items/33333333-3333-4333-8333-333333333333/response` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; If-Match: "current-edit-v1"; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000045"; Content-Type: application/json.

```json
{"response_state":"answered","choice_id":"88888888-8888-4888-8888-888888888888"}
```

**Example response:** `HTTP 200 OK; ETag: "current-edit-v2"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000045`.

```json
{"data":{"issuance_id":"33333333-3333-4333-8333-333333333333","response_state":"answered","response_revision_id":"55555555-5555-4555-8555-555555555555","choice_id":"88888888-8888-4888-8888-888888888888","responded_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000045"}}
```

#### E46 — POST `/api/v1/assessment-attempts/{attempt_id}/finish`

- **Resource and semantics:** AR-22 — Action. Commit single freeze/finish with exact current response revisions and evaluation intent, including skipped/unsure or no scorable item. 200 confirms business finish, scoring independently pending. No duplicate finish or evaluation, evaluate only true owner context. Following-lesson finish fact may support completion; diagnostic never completes.
- **Authentication and authorization:** L current owned compatible attempt, exact Attempt ETag. Path: `attempt_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** M profile. FinishInput (Section 3, exact fields/conditions).
- **Responses:** 200 FinishResult. Common errors plus business failures: 404 resource_not_found, 409 state_conflict/incompatible_revision, 412 precondition_failed, 422 validation_failed, 428 precondition_required, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. Strong If-Match required for new action, prior accepted duplicate recovered before stale write. TX-15/16/17 A-07, INF-03/08. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/assessment-attempts/11111111-1111-4111-8111-111111111111/finish` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; If-Match: "current-edit-v1"; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000046"; Content-Type: application/json.

```json
{"finish_kind":"submitted"}
```

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000046`.

```json
{"data":{"finish_id":"bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb","attempt_id":"11111111-1111-4111-8111-111111111111","finish_kind":"submitted","finished_at":"2026-12-20T12:00:00.000Z","evaluation_state":"pending","evaluation_operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"},"meta":{"request_id":"80000000-0000-4000-8000-000000000046"}}
```

#### E47 — GET `/api/v1/assessment-attempts/{attempt_id}/evaluation`

- **Resource and semantics:** AR-23 — Read. Pending/available/withdrawn safe state; owner valid rubric/key grading, uncertain result not definitive; no false failure when evaluation legitimately pending. Before finish not applicable conflict; after invalidation suppress affected counts/results until current eligible view.
- **Authentication and authorization:** L own current permitted finished attempt and exposure. Path: `attempt_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** R profile. No body.
- **Responses:** 200 EvaluationSummary. Common errors plus business failures: 404 resource_not_found, 409 state_conflict, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-16/18 A-08/09/10. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/assessment-attempts/11111111-1111-4111-8111-111111111111/evaluation` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000047`.

```json
{"data":{"attempt_id":"11111111-1111-4111-8111-111111111111","finish_id":"bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb","state":"available","scorable_count":1,"skipped_count":0,"uncertain_count":0,"invalidated_count":0},"meta":{"request_id":"80000000-0000-4000-8000-000000000047"}}
```

#### E48 — GET `/api/v1/assessment-attempts/{attempt_id}/evaluation/items`

- **Resource and semantics:** AR-23 — Read. Order issuance ordinal,issuance_id; return currently allowed factual evaluation/feedback and citation with score only valid scorable; uncertain/invalid/unanswered omit definitive points; pending safe null outcome, no key/rubric/exposure bypass. Corrections E19 assigned owner internal.
- **Authentication and authorization:** L current permitted result scope/issued exposure and exact item/feedback context. Path: `attempt_id` required ID; verify exact related scope. Query: limit?: Count, cursor?: Cursor.
- **Headers/body:** R profile. No body.
- **Responses:** 200 EvaluationItem[]. Common errors plus business failures: 404 resource_not_found, 409 state_conflict, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-16/18 A-03/07–10. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/assessment-attempts/11111111-1111-4111-8111-111111111111/evaluation/items?limit=2` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000048`.

```json
{"data":[{"issuance_id":"33333333-3333-4333-8333-333333333333","response_revision_id":"55555555-5555-4555-8555-555555555555","evaluation_revision_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","outcome":"partial","validity":"current","score":{"awarded_points":"1","maximum_points":"2"},"feedback":[{"block_ref":"b1","kind":"paragraph","language_tag":"en","text":"A verified example.","source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1"}],"origin":"source"}],"source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1","extraction_revision_id":"44444444-4444-4444-8444-444444444444"}]}],"meta":{"request_id":"80000000-0000-4000-8000-000000000048","pagination":{"has_more":false,"next_cursor":null}}}
```

#### E49 — GET `/api/v1/assessment-history`

- **Resource and semantics:** AR-24 — Read. Order -started_at,attempt_id. History preserves exact prior authorized context rather than remap, links to E47/48 safe result, no inactive summary in same active history. Optional topic filter validate owner.
- **Authentication and authorization:** L current visible authorized available attempt history. Path: none. Query: topic_id?: ID, limit?: Count, cursor?: Cursor.
- **Headers/body:** R profile. No body.
- **Responses:** 200 Attempt[]. Common errors plus business failures: 404 resource_not_found, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. A-05/08/09. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/assessment-history?limit=2` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000049`.

```json
{"data":[{"attempt_id":"11111111-1111-4111-8111-111111111111","topic_id":"55555555-5555-4555-8555-555555555555","lesson_id":"88888888-8888-4888-8888-888888888888","blueprint_revision_id":"66666666-6666-4666-8666-666666666666","role":"following_lesson","language":"english","state":"finished","started_at":"2026-12-20T12:00:00.000Z","finish_id":"bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb","finished_at":"2026-12-20T12:00:00.000Z"}],"meta":{"request_id":"80000000-0000-4000-8000-000000000049","pagination":{"has_more":false,"next_cursor":null}}}
```

#### E50 — GET `/api/v1/retired-summaries`

- **Resource and semantics:** AR-24 — Read. Order -attempt_date,summary_id. Only permitted inactive fields and opaque identity. No source/topic/item live link or active evidence; separate summary delete E17; account deletion includes every summary.
- **Authentication and authorization:** L own explicitly retained inactive summaries; separate safe read. Path: none. Query: limit?: Count, cursor?: Cursor.
- **Headers/body:** R profile. No body.
- **Responses:** 200 RetiredSummary[]. Common errors plus business failures: 404 resource_not_found, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. A-11, ID-10. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/retired-summaries?limit=2` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000050`.

```json
{"data":[{"summary_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","attempt_date":"2026-12-20","attempt_type":"formative","aggregate_score":"0.5","scorable_count":1,"skipped_count":0,"uncertain_count":0,"invalidated_count":0,"inactive":true}],"meta":{"request_id":"80000000-0000-4000-8000-000000000050","pagination":{"has_more":false,"next_cursor":null}}}
```

#### E51 — GET `/api/v1/concept-evidence`

- **Resource and semantics:** AR-25 — Read. Order concept_id; clean current concept projection unknown/needs_review/evidence_of_understanding with conflict. Hide affected dirty/withdrawn, can explicitly signal recalculation; no confirmed gaps from uncertain/skips or diagnostic starting suggestion. Topic filter validated.
- **Authentication and authorization:** L current owned concept evidence and allowed referenced scope. Path: none. Query: topic_id?: ID, limit?: Count, cursor?: Cursor.
- **Headers/body:** R profile. No body.
- **Responses:** 200 ConceptEvidence[]. Common errors plus business failures: 404 resource_not_found, 409 state_conflict, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-17/18 LE-01/03/07. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/concept-evidence?limit=2` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000051`.

```json
{"data":[{"concept_id":"88888888-8888-4888-8888-888888888888","state":"needs_review","conflict":false,"updated_at":"2026-12-20T12:00:00.000Z"}],"meta":{"request_id":"80000000-0000-4000-8000-000000000051","pagination":{"has_more":false,"next_cursor":null}}}
```

#### E52 — GET `/api/v1/concept-evidence/{concept_id}/observations`

- **Resource and semantics:** AR-25 — Read. Order -observed_at,observation_id; only current eligible supporting observations, exact owner fact refs; no retired summary, invalidated/unknown definitive support or client evidence update.
- **Authentication and authorization:** L current concept and each permitted active supporting assessment/source scope. Path: `concept_id` required ID; verify exact related scope. Query: limit?: Count, cursor?: Cursor.
- **Headers/body:** R profile. No body.
- **Responses:** 200 Observation[]. Common errors plus business failures: 404 resource_not_found, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-17/18 LE-01/03/07, A-08. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/concept-evidence/88888888-8888-4888-8888-888888888888/observations?limit=2` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000052`.

```json
{"data":[{"observation_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","objective_revision_id":"77777777-7777-4777-8777-777777777777","attempt_id":"11111111-1111-4111-8111-111111111111","evaluation_revision_id":"55555555-5555-4555-8555-555555555555","observed_at":"2026-12-20T12:00:00.000Z","eligibility":"eligible","explanation":"A valid response indicates a possible review need."}],"meta":{"request_id":"80000000-0000-4000-8000-000000000052","pagination":{"has_more":false,"next_cursor":null}}}
```

#### E53 — GET `/api/v1/topic-progress`

- **Resource and semantics:** AR-26 — Read. Order topic_id; optional current topic scope. Not_started/started/completed derived from facts; completion only end plus following-lesson submission or explicit finish, independent of score/eligibility. Dirty projection withheld/recomputed; deletion removes active progress, not evidence withdrawal alone.
- **Authentication and authorization:** L owned active authorized topic progress. Path: none. Query: topic_id?: ID, limit?: Count, cursor?: Cursor.
- **Headers/body:** R profile. No body.
- **Responses:** 200 TopicProgress[]. Common errors plus business failures: 404 resource_not_found, 409 state_conflict, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-17/18 LE-02, T-03, A-07. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/topic-progress?limit=2` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000053`.

```json
{"data":[{"topic_id":"55555555-5555-4555-8555-555555555555","clo_revision_id":"66666666-6666-4666-8666-666666666666","state":"started","updated_at":"2026-12-20T12:00:00.000Z"}],"meta":{"request_id":"80000000-0000-4000-8000-000000000053","pagination":{"has_more":false,"next_cursor":null}}}
```

#### E54 — GET `/api/v1/revision-recommendations`

- **Resource and semantics:** AR-27 — Read. Order owner-approved priority then recommendation_id, null priority last. Current supported rationale and permitted references, if no gap offer continuation/collect evidence explicitly; withdraw affected recs. No forced path.
- **Authentication and authorization:** L current owned eligible recommendations and dependencies. Path: none. Query: limit?: Count, cursor?: Cursor.
- **Headers/body:** R profile. No body.
- **Responses:** 200 Recommendation[]. Common errors plus business failures: 404 resource_not_found, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-17/18 LE-04/05/07. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/revision-recommendations?limit=2` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000054`.

```json
{"data":[{"recommendation_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","concept_id":"88888888-8888-4888-8888-888888888888","rationale":"Review the verified concept.","kind":"review","support_observation_ids":["bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"],"disposition":"current"}],"meta":{"request_id":"80000000-0000-4000-8000-000000000054","pagination":{"has_more":false,"next_cursor":null}}}
```

#### E55 — GET `/api/v1/revision-recommendations/{recommendation_id}`

- **Resource and semantics:** AR-27 — Read. Read current rationale/eligible support with ETag; no stale source/retired summary. Refresh current alternatives on withdrawal.
- **Authentication and authorization:** L current visible recommendation/support; editable choice validator. Path: `recommendation_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** V profile. No body.
- **Responses:** 200 Recommendation. Common errors plus business failures: 404 resource_not_found, 409 state_conflict, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. Return selected current strong ETag. LE-04/05. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/revision-recommendations/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; ETag: "current-edit-v1"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000055`.

```json
{"data":{"recommendation_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","concept_id":"88888888-8888-4888-8888-888888888888","rationale":"Review the verified concept.","kind":"review","support_observation_ids":["bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"],"disposition":"current"},"meta":{"request_id":"80000000-0000-4000-8000-000000000055"}}
```

#### E56 — POST `/api/v1/revision-recommendations/{recommendation_id}/choices`

- **Resource and semantics:** AR-27 — Action. Record explicit accept/dismiss/alternate/reassess choice as owner fact once; new Teaching lesson E33 and fresh reassessment E41 as applicable; no forced auto-generation, score or longitudinal mastery update. Withdraw/recalc dependent choice rationale on source instability.
- **Authentication and authorization:** L owned current eligible recommendation with validator and optional alternate topic. Path: `recommendation_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** M profile. RevisionChoiceInput (Section 3, exact fields/conditions).
- **Responses:** 200 RevisionChoice. Common errors plus business failures: 404 resource_not_found, 409 state_conflict/incompatible_revision, 412 precondition_failed, 422 validation_failed, 428 precondition_required, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. Strong If-Match required for new action, prior accepted duplicate recovered before stale write. TX-17/18 LE-04/05, T-07, A-05. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/revision-recommendations/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa/choices` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; If-Match: "current-edit-v1"; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000056"; Content-Type: application/json.

```json
{"choice_kind":"accept"}
```

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000056`.

```json
{"data":{"choice_id":"bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb","recommendation_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","choice_kind":"accept","chosen_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000056"}}
```

#### E57 — POST `/api/v1/accessibility-representations`

- **Resource and semantics:** AR-29 — Workflow submission. Request approved semantic/translation representation of exact eligible target; owner validates educational/exposure and Access equivalence. Underlying immutable target, verified source representation for translation, no arbitrary model or source. Required alternatives already available for usable objective; failure cannot force inaccessible items.
- **Authentication and authorization:** L current eligible target/version and exposure; W owner and Access equivalence. Path: none. Query: none.
- **Headers/body:** C profile. RepresentationInput (Section 3, exact fields/conditions).
- **Responses:** 202 Operation; 201 Representation if verified synchronously. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision/budget_unavailable, 422 validation_failed, 429 rate_limited, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. TX-25 AC-01–03. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/accessibility-representations` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000057"; Content-Type: application/json.

```json
{"target":{"kind":"lesson_revision","target_id":"22222222-2222-4222-8222-222222222222"},"kind":"translation","language":"hindi"}
```

**Example response:** `HTTP 202 Accepted; Location: /api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000057`.

```json
{"data":{"operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee","operation_state":"queued","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000057"},"links":{"status":"/api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"}}
```

#### E58 — GET `/api/v1/accessibility-representations/{representation_id}`

- **Resource and semantics:** AR-29 — Read. Only verified accessible blocks for ready representation. Safe limitation if visible unmet equivalence; revoked denied. Not an alternate source of semantic/assessment truth.
- **Authentication and authorization:** L current target and exact eligible representation, issued occurrence exposure if item. Path: `representation_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** R profile. No body.
- **Responses:** 200 Representation. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. AC-01/02/03, A-04. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/accessibility-representations/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000058`.

```json
{"data":{"representation_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","representation_revision_id":"bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb","target":{"kind":"lesson_revision","target_id":"22222222-2222-4222-8222-222222222222"},"kind":"semantic","language":"english","status":"ready","blocks":[{"block_ref":"b1","kind":"paragraph","language_tag":"en","text":"A verified example.","source_refs":[{"reference_id":"33333333-3333-4333-8333-333333333333","material_id":"11111111-1111-4111-8111-111111111111","source_revision_id":"22222222-2222-4222-8222-222222222222","locator_kind":"page","position":1,"readable_label":"Page 1"}],"origin":"source"}]},"meta":{"request_id":"80000000-0000-4000-8000-000000000058"}}
```

#### E59 — POST `/api/v1/narrations`

- **Resource and semantics:** AR-30 — Workflow submission. Request optional narration with exact verified text/language, approved pronunciation and timing. No user voice cloning or arbitrary utterance; transcript remains independent, status recoverable on failure. Reserve external AI spending where applicable.
- **Authentication and authorization:** L current authorized validated semantic text source revision; W Access owner qualification. Path: none. Query: none.
- **Headers/body:** C profile. NarrationInput (Section 3, exact fields/conditions).
- **Responses:** 202 Operation; 201 Narration if verified synchronously. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision/budget_unavailable, 422 validation_failed, 429 rate_limited, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. TX-25/19–21 AC-04/05. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/narrations` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000059"; Content-Type: application/json.

```json
{"source_representation_revision_id":"bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb"}
```

**Example response:** `HTTP 202 Accepted; Location: /api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000059`.

```json
{"data":{"operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee","operation_state":"queued","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000059"},"links":{"status":"/api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"}}
```

#### E60 — GET `/api/v1/narrations/{narration_id}`

- **Resource and semantics:** AR-30 — Read. Return approved narration state, aligned captions, independent complete transcript/equivalent text and optional authorized audio link; no fake timing, unsupported alternative remains explicit. Controls playback/pause/replay/stop/rate are browser behavior.
- **Authentication and authorization:** L current target/text/representation and private media scope. Path: `narration_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** R profile. No body.
- **Responses:** 200 Narration. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. AC-04/05. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/narrations/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000060`.

```json
{"data":{"narration_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","narration_revision_id":"bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb","source_representation_revision_id":"22222222-2222-4222-8222-222222222222","language":"english","status":"ready","transcript":[{"ordinal":0,"text":"A verified example."}],"captions":[{"ordinal":0,"text":"A verified example.","start_ms":0,"end_ms":1000}],"audio_ref":"/api/v1/narrations/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa/audio"},"meta":{"request_id":"80000000-0000-4000-8000-000000000060"}}
```

#### E61 — GET `/api/v1/narrations/{narration_id}/audio`

- **Resource and semantics:** AR-30 — Read. Serve approved qualified audio media only, no range baseline. Current scope every read, safe failure does not block independent text/captions; stop further transfer on detected denial where possible.
- **Authentication and authorization:** L current eligible private audio representation and dependencies. Path: `narration_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** D profile. No body.
- **Responses:** 200 AudioBytes. Common errors plus business failures: 404 resource_not_found, 409 state_conflict, 406 not_acceptable, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. AC-04, INF-01; TX-25. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/narrations/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa/audio` — Cookie: {qualified-session}; Accept: */*.

No body.

**Example response:** `HTTP 200 OK; Content-Type: {qualified audio media type}; Content-Disposition: inline; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000061`.

Verified authorized audio bytes, not JSON.

#### E62 — POST `/api/v1/lesson-exports`

- **Resource and semantics:** AR-31 — Workflow submission. Prepare private standalone validated UTF-8 with objectives/explanations/examples/glossary/visual alternatives/source locations/revision. Warn local copies and shared device before download; no interactive offline state. Verify exact content completeness/owner at publication.
- **Authentication and authorization:** L current verified compatible lesson revision and complete accessible text. Path: none. Query: none.
- **Headers/body:** C profile. StaticExportInput (Section 3, exact fields/conditions).
- **Responses:** 202 Operation; 201 StaticExport if complete synchronously. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 422 validation_failed, 429 rate_limited, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. TX-25 AC-06, INF-01/02. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/lesson-exports` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000062"; Content-Type: application/json.

```json
{"lesson_revision_id":"22222222-2222-4222-8222-222222222222"}
```

**Example response:** `HTTP 202 Accepted; Location: /api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000062`.

```json
{"data":{"operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee","operation_state":"queued","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000062"},"links":{"status":"/api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"}}
```

#### E63 — GET `/api/v1/lesson-exports/{export_id}`

- **Resource and semantics:** AR-31 — Read. Private validated ready state and link only if current, incomplete/pending not available. No old source link after deletion.
- **Authentication and authorization:** L current owned export/lesson dependencies and exact revision. Path: `export_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** R profile. No body.
- **Responses:** 200 StaticExport. Common errors plus business failures: 404 resource_not_found, 409 incompatible_revision, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. AC-06. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/lesson-exports/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000063`.

```json
{"data":{"export_id":"aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa","lesson_revision_id":"22222222-2222-4222-8222-222222222222","representation_revision_id":"bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb","state":"ready","created_at":"2026-12-20T12:00:00.000Z","download_ref":"/api/v1/lesson-exports/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa/download","local_copy_notice":"Downloaded copies remain on your device. Take care on shared devices."},"meta":{"request_id":"80000000-0000-4000-8000-000000000063"}}
```

#### E64 — GET `/api/v1/lesson-exports/{export_id}/download`

- **Resource and semantics:** AR-31 — Read. Mediated text/plain UTF-8 attachment, transport integrity and retry same current version. No range support baseline; no product read after deletion, local copy remains learner-controlled.
- **Authentication and authorization:** L current authorization over exact verified complete UTF-8 artifact/dependencies. Path: `export_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** D profile. No body.
- **Responses:** 200 TextBytes. Common errors plus business failures: 404 resource_not_found, 409 state_conflict, 406 not_acceptable, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. TX-25 AC-06, INF-01. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/lesson-exports/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa/download` — Cookie: {qualified-session}; Accept: */*.

No body.

**Example response:** `HTTP 200 OK; Content-Type: text/plain; charset=utf-8; Content-Disposition: attachment; filename={safe-name}; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000064`.

Illustrative UTF-8 text body (not JSON; verified complete in the actual contract):

```text
Lesson: Example relationship
Revision: 22222222-2222-4222-8222-222222222222
Objectives: Explain the verified relationship.
Explanation: A verified example.
Example: Source-based example.
Glossary: Example term — approved meaning.
Visual alternatives: No additional visual is required for this example.
Source location: Page 1.
```

#### E65 — GET `/api/v1/operations/{operation_id}`

- **Resource and semantics:** AR-32 AR-10 — Read. Current authorized logical status; ETag for allowed state commands. 200 may contain needs_attention/failed, no job/claim/bill/provider raw refs. Scope recheck before any result_ref; status polling not generation.
- **Authentication and authorization:** L current allowed operation and all required dependent scope; post-revocation only approved minimal context via E18, not ordinary status. Path: `operation_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** V profile. No body.
- **Responses:** 200 Operation. Common errors plus business failures: 404 resource_not_found, 503 service_unavailable. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** No mutation key for this profile, current authority always checked. Return selected current strong ETag. INF-03–09. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `GET /api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee` — Cookie: {qualified-session}; Accept: application/json.

No body.

**Example response:** `HTTP 200 OK; ETag: "current-edit-v1"; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000065`.

```json
{"data":{"operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee","operation_state":"queued","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000065"}}
```

#### E66 — POST `/api/v1/operations/{operation_id}/retry`

- **Resource and semantics:** AR-32 AR-10 — Action. Retry permitted recoverable same immutable action under current source/version/claim/budget; do not initiate unknown external replay unless reconciled/qualified, separate potentially billable attempt explicit review and new all-cap reserve. Deleted/superseded ordinary action blocked. Retain logical identity, protected new generation; return current status if existing effect.
- **Authentication and authorization:** L current own recoverable operation and ETag, owner approves safe replay; W scoped continuation. Path: `operation_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** M profile. RetryInput (Section 3, exact fields/conditions).
- **Responses:** 202 Operation; 200 Operation if already recovered or no repeat required. Common errors plus business failures: 404 resource_not_found, 409 state_conflict/budget_unavailable, 412 precondition_failed, 428 precondition_required, 429 rate_limited, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. Strong If-Match required for new action, prior accepted duplicate recovered before stale write. TX-06/07/12/19–21 INF-03–09. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee/retry` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; If-Match: "current-edit-v1"; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000066"; Content-Type: application/json.

```json
{}
```

**Example response:** `HTTP 202 Accepted; Location: /api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000066`.

```json
{"data":{"operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee","operation_state":"queued","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000066"},"links":{"status":"/api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee"}}
```

#### E67 — POST `/api/v1/operations/{operation_id}/cancel`

- **Resource and semantics:** AR-32 — Action. Confirm cancelled only after effective ordinary claim/dispatch/publication fence. Already completed returns existing outcome/appropriate owner action; no promise external cancellation/purge/charge reversal. Durable pending cancellation status explicit, no new ordinary transfer once fenced. Cleanup/reconciliation separately scoped.
- **Authentication and authorization:** L current own allowed cancellation and validator; W owner fence. Path: `operation_id` required ID; verify exact related scope. Query: none.
- **Headers/body:** M profile. CancelInput (Section 3, exact fields/conditions).
- **Responses:** 200 Operation; 202 Operation if durable cancellation processing not confirmed. Common errors plus business failures: 404 resource_not_found, 409 state_conflict, 412 precondition_failed, 428 precondition_required, 503 outcome_unconfirmed. Error body Problem unless already accepted status.
- **Idempotency, concurrency and audit:** Same semantic key recovery, current owner and immutable action. Strong If-Match required for new action, prior accepted duplicate recovered before stale write. TX-22 INF-03–07, AI-05/06. Preserve exact authoritative facts/provenance, minimal request/effect correlation.

**Example request:** `POST /api/v1/operations/eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee/cancel` — Cookie: {qualified-session}; X-CSRF-Token: {bound-proof}; If-Match: "current-edit-v1"; Accept: application/json; Idempotency-Key: "90000000-0000-4000-8000-000000000067"; Content-Type: application/json.

```json
{}
```

**Example response:** `HTTP 200 OK; Content-Type: application/json; Content-Language: en; Cache-Control: no-store; X-Request-ID: 80000000-0000-4000-8000-000000000067`.

```json
{"data":{"operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee","operation_state":"cancelled","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:00:00.000Z"},"meta":{"request_id":"80000000-0000-4000-8000-000000000067"}}
```

### 5.2 Shared representative error and uncertain operation

The 422 validation failure below is delivered as application/problem+json with matching X-Request-ID. Valid wrong learner answers use Assessment outcomes, not field validation errors.

```json
{"type":"urn:myteacher:error:validation_failed","title":"Check the input","status":422,"code":"validation_failed","request_id":"dddddddd-dddd-4ddd-8ddd-dddddddddddd","retryable":false,"recovery_action":"correct_input","detail":"Choose an allowed value.","field_errors":[{"field":"/language","code":"unsupported_value","message":"Choose a supported language."}]}
```

A concealed 404 resource_not_found response is equivalent for absent, foreign and revoked hidden resources. A visible current stale validator uses 412 precondition_failed with refresh. A same-key changed semantic request uses 409 idempotency_conflict with permitted current recovery. 429 rate_limited only includes reliable Retry-After. 503 outcome_unconfirmed never asserts an invented accepted operation. Accepted E65 status when provider outcome subsequently uncertain remains 200 needs_attention with safe limitation and held exposure:

```json
{"data":{"operation_id":"eeeeeeee-eeee-4eee-8eee-eeeeeeeeeeee","operation_state":"needs_attention","created_at":"2026-12-20T12:00:00.000Z","updated_at":"2026-12-20T12:00:00.000Z","limitation":{"code":"outcome_unconfirmed","message":"We are checking the outcome.","retryable":false,"recovery_action":"check_operation"}},"meta":{"request_id":"dddddddd-dddd-4ddd-8ddd-dddddddddddd"}}
```

## 6. Internal and restricted owner contracts

The following resource responsibilities are intentionally internal typed application calls, not network routes. These still have explicit logical contract input/return and ownership conditions. No client may set current claim, eligible status, canonical fact, scoring keys, cap counters, receipt or reviewer authority. Where an approved restricted review UI is later required, Q-08/Q-06 must qualify actor/field exposure before transport is selected. No invented generic admin, teacher dashboard, purge trigger, budget edit or arbitrary internal HTTP endpoint.

Notation: all internal calls carry verified server-established purpose and actor, current applicable fences, relevant exact owner/resource/version references and stable operation/fact identity. Claim generation where worker-owned, expected revision when mutable. Input/return types below refer to scoped logical information groups (not a new DB model or external JSON schema). Protected facts never become default learner responses. Learnable outcome validation remains with owner.

| Internal ID and owner/resource | Authorized input / return | Required effect, failure and audit |
| --- | --- | --- |
| I01 Identity/DI intake authority, AR-01/04/06/08/09 | Verified learner and upload permission, approved actual byte/metadata scope; return authorized scope/intake decision. Identity deletion choice uses immutable authorized scope/choice. | TX-01–06/22. Actual type limits, private object stage, stable source/intent; no other owner authorization or hidden binding. Consent and source permission separate. |
| I02 DI extraction/quality, AR-10/11 | Current accepted source revision, claim and restricted parser/task context; return source/extraction revision, ordered validated spans/locators and quality findings. | TX-08/12. Owner publishes only validated accessible portions; malformed/unsupported/unknown source excluded; later finding/withdrawal fact and provenance. No DB access or credentials to parser. |
| I03 CLO preparation and Assessment item suitability, AR-12/13/15 | Valid source spans, exact objective/schema/content/blueprint, verified accessibility and permitted key/rubric/role requirements; return canonical revision/readiness + Assessment suitability fact. | TX-09. CLO authoritative for content, objective/prerequisite and blueprint; Assessment owns executable items, item/rubric compatibility and exposure. Publish only compatible ready subset or limitation. Keys and unseen items restricted even from Teaching. No learner blueprint CRUD. |
| I04 DI authorized retrieval, AR-14 | Verified current actor/material/objective, exact source/extraction/quality dependencies and bounded query language/context; return authorized validated snippets/locators, or abstain. | Filter owner/scope before ranking and recheck on use; no model-created source ref. Mandatory comparative retrieval; no vector commitment. Audit minimal source/version context. |
| I05 Teaching prepare/turn/correction, AR-17–19/27 | Exact CLO/objective, eligible pref/evidence/choice, permitted conversation/source and current claim; return verified lesson/reply revision and dependencies or limitation. | TX-10/12/19–21. Use I11–I13 for AI, label supplements, preserve position/end fact, do not score/modify Evidence; correction supersedes verified guidance through owner/authorized review. |
| I06 Assessment issue/score/feedback/correct, AR-15/16/20–24 | Valid blueprint, exact issued item/key/rubric/exposure role, frozen response revision/finish, current eligible evidence and purpose; return Assessment facts, feedback/evaluation revision or uncertain/invalid/withdrawn. | TX-14–16/18. MCQ deterministic, qualified rubric task when needed; current claim/fences and validated equivalence; correction by authorized Assessment only, no direct client score. Dedup by owner effect, invalidate consumers. |
| I07 Evidence project/withdraw/recommend, AR-25/26/27 | Committed authorized lesson-end and following-assessment finish and eligible Assessment evaluations/exposure/current source/compatibility, recommendation choice context; return eligible observation/state/progress/recommendation and recalculation status. | TX-17/18. Separate progress and eligible observations; remove invalid/withdrawn support immediately and recompute independently surviving evidence, no score mutation, no inactive summary use. |
| I08 Evidence measurement and aggregate reporting, AR-28 (restricted only) | Consented approved cohort/protocol, exact independent pre/fresh comparable post facts and eligible rubric/source/exposure, approved cost attribution from Spend (AI-08), cycle/pair denominator. Return authorized aggregate view, eligibility status/exclusions/revision and cost totals, no individual learner exposure without independent permission. | LE-06/08/09, TX-17/18/21. Require first independent pre-teaching response and fresh unseen reviewed comparable objective/difficulty/scoring; normalize within-learner difference in percentage points, report distribution/count/denominator/exclusions separately; zero/missing/invalid pairs not zero scores. Distinguish completion, learning-cycle completion, pair gain, factual correctness/rubric agreement and cost. Preserve consent and recompute surviving eligible facts. No causal claim. Q-05 thresholds/corpus/report scope and Q-06 consent unresolved; no broad learner/teacher analytics endpoint. |
| I09 Access equivalent representations, AR-29–31 | Authorized owner target exact revision, source validated semantic representation, language, exposure and quality, current operation and claim. Return equivalent verified Access artifact/finding/caption/transcript/static text or limitation. | TX-25/12. Independent text; captions synchronized with product narration, notation/units/meaning unchanged, no key leak, body incomplete on failure not ready, authorized private access and cleanup. |
| I10 Runtime operation/job/claim and owner effect, AR-32 | Stable operation context + approved immutable semantics/key, current authorization/claim expected generation; owner candidate, publication fact or consumer input; return confirmed accepted/current disposition/result/effect identity. | TX-06/07/11–13/22. Lease/claim generation monotonic, old claim fenced, current resulting owner and outbox commit, dedup consumer; unknown provider/store reconcile before repeat. Not a client job mutation/lease endpoint. |
| I11 Spend qualify and reserve, AR-33 | Internal operation/task and immutable qualified basis/model/pricing/FX/maximum limits, stable distinct billing-attempt identity, current eligible scope and policy; return confirmed reservation (complete original allocation set) or refusal/unknown. | TX-19 AI-01–04. Stable policy guard and canonical typed U219 cap/window C254/C255, every applicable operation/learner/cohort/approved cap checked and locked in stable cap-ID order; all-or-nothing actual settled + outstanding uncertainty + candidate max <= limit. Reject absent qualification, no external dispatch if failed/unresolved reserve. Same attempt returns same valid reservation, cap revision continuity without reset or bypass. |
| I12 Spend authorize dispatch / adapter invoke, AR-33 | Current scope/fences, operation + qualified claim, confirmed active covering reservation, internal billing/application correlation, immutable task terms. Return unique authorization or denied/unconfirmed; provider candidate/status reference only when available. | TX-20/22 AI-05/06. Authorization transaction serialized with applicable revocation. Revocation-first no dispatch. Authorization-first in-flight, recheck before transport, suppress observed-revoked demonstrably uninitiated where possible. If transport ambiguous, retain exposure and reconcile; stop transfer where feasible, reject late publication. No locks held across network. Provider-assigned ID may arrive later or never; qualified client replay only. Local auth commit not atomic external write. |
| I13 Spend status/settlement/release/verified adjustment, AR-33 | Billing attempt/dispatch and original allocation set, minimal qualified verified provider status/usage/charge/economic-effect identity or disputed evidence; return ledger/counter reconciliation or unknown retained exposure, permitted cost association. | TX-21 AI-06–08. Missing/delayed usage or ambiguous dispatch retains outstanding. Verified actual/release/adjustment once atomically across original set; actual overage recorded and affected dispatch suspended, no duplicate double release. New separately billed attempt requires approval and new all-cap reservation while original unknown counted. No educational replay after revocation; scoped status/removal/accounting reconciliation only. Report one economic event once, not allocation sum. No exactly-once external guarantee. |
| I14 Recovery protected revocation, purge and restore, AR-06/34 | Identity owner decision and explicit history choice; current fence and independently protected receipt/scope/sequence; per-owner purge and exact object/processor/backup obligations; restricted approved recovery authorization. Return denial/protected decision confirmation evidence, scoped purge verification or blocked recovery. | TX-22–24. Application confirmation only after irrevocable effective denial and independent evidence; pending failure remains denied/unconfirmed. Each owner purges own records, minimal retired summary if explicitly chosen only, Evidence recomputes. Verify restore isolated latest complete independent decisions outside rollback before normal access; stale worker/charge/orphan reconcile, no ordinary resurrection. Q-06 recovery objectives/retention pending. |
| I15 Assigned review/security/ops, AR-07/34 | Assigned minimal report/incident context, current purpose and resource, qualification/authority check; return confirmation/safe status and responsible owner correction intent. Approved reviewer can request owner correction only via I02/I05/I06. | TX-04/18/26, INF-15. No generic privileged source or key reads, arbitrary score mutation or classroom analytics. Q-08/Q-09 role/appeal/resolution/exposure scope and Q-06 audit retention pending; do not enable unrestricted reviewer routes. |
| I16 Identity export orchestration, AR-05 | Current own-account verified request/scope, authorized owner views (including inactive summary when retained), lifecycle/consent/role and private object preparation. Return available permitted data view/private ready object or safe limitation/pending. | TX-04/12/25. Domain data only through owner contracts, no keys/secrets/internal provider details, recheck read/transfer, current deletion revokes product downloads. Export contents/format/expiry Q-06 approval required. |

## 7. Async workflows, invariants and recovery

All long-running user-facing operations submit via appropriate E endpoint and share E65 status, E66 restricted safe retry, E67 scoped cancellation. 202 Operation with status Location only after durable acceptance; initial state queued or current processing if already claimed. Result link becomes eligible only when owner verifies committed publication and current authorization. Retrieval via listed resource GET; never use status possession as permission. Need no public worker/job/claim route. A request timeout is not an accepted operation or absent dispatch; recover exact key before re-execution. Durable operation IDs and stage/claim/attempt/effect identities distinct. Shared [Async Processing](../architecture/ASYNC_PROCESSING.md) job states and database transaction design apply.

| Existing flow | Submission / status / result | Terminal and recovery conditions |
| --- | --- | --- |
| W1 authentication and onboarding | E01/E02 then E03, E05–E12; protocol round trip separate from ordinary jobs | Single-use login/no session on ambiguity; current safe fresh recovery. |
| W2 upload/processing | E24 → E65 + E25 → E22/E26/E27 | Private upload stage plus verified durable source intent; 5 FR-011 statuses. Confirmed usable subset only; E66 scoped retry, E24 changed source; E67 if cancellable; object/db orphan/promotion reconcile, deletion wins. |
| W3 source validation/CLO | I02/I03/I04 triggered by accepted intake; E25/E65 → E27–E30 | Exact validated source, compatible CLO and Assessment suitability/Access equivalence; no unverified objective; correction revalidate or withdraw. |
| W4 lesson/tutoring | E33/E38 → E65 → E34/E40; E35–E37 confirmed position | Budget qualification, current verified context and owner result. Bounded immediate results 201 where available; unknown provider status stays reconcile, not retry by timeout; canceled/revoked publication rejected. |
| W5 assessment and feedback | E31/E41 → E65/E42/E43 → E45/E46; evaluation operation if needed → E47/E48 | Issued exposure and version checks, response finish race, 200 confirmed freeze independent of later scoring. Duplicate finish returns existing; no need for async response save. |
| W6 topic completion/evidence | I07 consumes E37 end + E46 following finish and valid I06 facts; E51–E55 current results, I08 approved restricted measurement | Dirty/withdrawn support suppressed, recalculation from surviving eligible facts. Completion independent of uncertainty/score. No client evidence mutation. |
| W7 revision/reassessment | E54/E55 → E56 → E33 or E41 (new current authorized learner choice), E65 then respective result | Tentative evidence-backed suggestion or unknown continuation, optional choice/dismissal; fresh objective comparable role. Stale support withdrawn; no compulsory learning path. |
| W8 accessibility/export | E57/E59/E62 or E13 → E65 → E58/E60/E61/E63/E64 or E14–E16 | Only authorized verified equivalents/artifacts, independent text, current same target/version, optional narration; failure safe text, incomplete delivery safe retry, no offline synchronization. |
| W9 deletion/restore | E17 → confirmed decision or durable pending E18/E65 only if visibility/qualified proof; I14 owner purge/recovery | Effective denial before confirmation, independent durable decision evidence, physical purge separate; no ordinary retry/read after revocation, protected cleanup/status/charge only. Restore isolated/reconcile and current decisions before access. |

### 7.1 Client recovery decision table

| Observed outcome | Client action and owner rule |
| --- | --- |
| Request not accepted (validation/ownership/limit) | Correct allowed input or sign in/current refresh; no effect or queued result asserted. |
| Lost acknowledgement/timeout/unknown commit | Recover same idempotency scope/key or known E65, resolve durable owner state first; no new key or repeat external transfer. |
| 202 accepted | Poll authorized E65 with bounded qualified timing; do not repeat creation. If response has result_ref, follow only documented current owner route after published result. |
| Known recoverable failure | E66 with current operation ETag, fresh command idempotency key for retry *request* while preserving original business operation. No prior ambiguous send repeated. |
| Cancellation | E67 with current validator; current terminal state may recover existing effect, effective fence before cancelled confirmation, separately reconcile already initiated media/external/financial work. |
| Stale/withdrawn/revoked | Stop ordinary operation, get safe current allowed context, separate authorized intent only if new valid action. Revoked ordinary replay prohibited. |
| Unknown charge or accepted provider status | I13 holds exposure/qualified reconciliation, no default zero/release. User sees safe status/limitation; no provider credential/detail. |
| Restore / web-worker-store outage | Required authority unavailable denies affected operation with safe 503; preserve independent authorized confirmed records, reconcile current protected decision history, owner objects/claims/charges before reopening. |

## 8. Data, authorization and acceptance cross-check

All 83 logical information groups, 234 relationship roles, 109 candidate tables, 363 FKs, 973 enforcement rules (109 PK, 363 FK, 225 ordinary unique, 21 partial unique, 255 checks) and 571 candidate index access paths retain their existing design semantics. The API contract never treats nullable foreign references as authority or assumes owner equality solely from ID; UI DTOs are semantic owner projections. Use source FK/cardinality and ownership rules under current database authority; cross-owner joins must use authorized application contracts. Coverages below are design checks, not execution evidence.

| Boundary | Required evidence before implementation/pilot acceptance |
| --- | --- |
| Identity and HTTP security | Actual qualified OIDC profile, origin/CSRF/callback/cookie/cache/recovery, two-owner and pooled runtime tests incl. mismatched parent/child, hidden existence, old source/download/status, restricted reviewer and pending account deletion. |
| Schema/ownership | Exact allowed fields, required/optional/null constraints, no arbitrary direct write, validation of every candidate payload and permitted projection, version/relationship checks; ETag races and compatible history. |
| Durable DB and external effects | Concurrent duplicate keys/finish, server commit lost, queue/lease/claim stale, publication fact/consumer dedup and storage promotion/cleanup race. Qualify actual transaction modes, implicit FK/U locks, policy guards, deadlock/serialization rollback independently. |
| Assessment and evidence | Independent diagnostic optional/skipped, exact issued/exposed item/rubric, frozen finish; wrong vs skipped/uncertain/invalid outcome, authoritative scoring, later invalidation and separate completion derived; fresh matched comparable pair and excluded invalid pairs, no retired summary use. |
| Spend | Hypothetical ₹60 and ₹50 competing for ₹100 shared balance: cannot both reserve; all-cap rollback and policy-window continuity, unique typed identity; duplicate settlement/release/actual adjustment, unknown dispatch and both commit orderings with revocation. No exactly-once external guarantee. |
| Privacy and recovery | Both material history choices, account/summary deletion, consent, private export, effective fence before confirmed decision and independent receipt under backup rollback, provider/active/backup evidence, authorized isolated restore and reconciliation. Proposed 30/90 days Q-06. |
| Accessibility, content and performance | Genuine PPT/PPTX independent gate, PDF/TXT, verified table/notation/visual fixtures, no hidden answers, language equivalents, accessible error and status/read-only download, real users all applicable journeys. Qualify retrieval four methods, AI output/quality, queue and query plans/load, latency and cost against approved pilot metrics. |

## 9. Requirement, journey and ADR traceability

### 9.1 MVP functional requirements

Exact requirements in [PRD Section 12](../product/PRD.md#12-functional-requirements) and [API Requirements Section 18](API_REQUIREMENTS.md#18-prd-functional-requirement-traceability) remain governing. E HTTP and I internal coverage do not assert acceptance success.

| Requirement | HTTP contracts | Internal | Acceptance concern |
| --- | --- | --- | --- |
| FR-001 Account access | E01–E04 | I01 | Registration, eligibility, auth recovery and local logout. |
| FR-002 Learner profile | E05–E06 | Owner contract | Optional own profile, skip/update. |
| FR-003 Language preference | E07–E10,E57,E58 | I09 | English/Hindi/Hinglish own defaults/lesson override and equivalent presentation. |
| FR-004 Learning preferences | E07–E10,E33 | Owner contract | Optional depth/pacing/examples, own preference and compatible lesson context. |
| FR-005 Accessibility preferences | E07–E10,E57–E61 | I09 | Optional access settings, immediate where applicable; audio/text independent. |
| FR-006 Privacy controls | E11–E20,E50 | I14–I16 | Privacy choice, export/access, independent history deletion and account deletion, privacy/security report. |
| FR-007 PDF upload | E21–E26 | I01,I02 | PDF true-format validation and durable usable material. |
| FR-008 Presentation upload | E21–E26,E30 | I01,I02 | Independent genuine PPT/PPTX support and slide references. |
| FR-009 Plain text upload | E21–E26,E30 | I01,I02 | UTF-8 TXT and preserved paragraph locators. |
| FR-010 File validation | E24 | I01,I02 | Rights confirmation, actual format, safety limits and restricted parsing. |
| FR-011 Processing status | E25,E65 | I10 | Exact five material states, reconnect and accessible status. |
| FR-012 Material library | E17–E18,E21–E24,E50 | I14 | Library read/rename/delete default and explicit minimal history choice. |
| FR-013 Error recovery | E24–E25,E65–E67 | I10,I14 | Recover accepted source, same retry, replacement, permanent incompatibility and deletion. |
| FR-014 Ordered text extraction | E26,E30 | I02 | Ordered validated text and notation. |
| FR-015 Heading and topic identification | E26–E28 | I02,I03 | Heading/topic candidate and ready outline. |
| FR-016 Concept identification | E26,E28–E29 | I02,I03 | Concept and prerequisite with source/inferred labels. |
| FR-017 Basic table extraction | E26,E58 | I02,I09 | Verified simple table association/value/unit equivalence. |
| FR-018 Diagram and image handling | E26,E30,E58 | I02,I09 | Supported validated visuals, limitation and source. |
| FR-019 Source references | E26,E28,E30,E34,E40,E48,E64 | I04,I05 | Authorized original location and validated snippet, deletion fence. |
| FR-020 Content quality validation | E25–E30,E43,E58 | I02,I03,I06,I07,I09 | Quality readiness and dependent invalidation/limitation. |
| FR-021 Standard learning representation | E27–E29 | I03 | Published CLO complete required representation/objective/provenance. |
| FR-022 Assessment blueprint | E28,E31,E41–E43 | I03,I06,I08 | Blueprint/suitability internal, released item mapping and comparable roles. |
| FR-023 CLO versioning | E27–E30,E34,E49,E50,E17 | I03,I14 | Exact content/schema/source revisions, historic context and deletion. |
| FR-024 Topic selection and diagnosis | E27–E29,E31–E33,E42–E46 | I06,I08 | Usable topic, independent optional diagnostic, skip unknown, baseline eligibility. |
| FR-025 Structured lesson | E33–E37 | I05 | Structured ready lesson and confirmed resume/end. |
| FR-026 Examples and analogies | E33–E34,E38–E40 | I05 | Source examples and labeled generated analogies/limitations. |
| FR-027 In-lesson conversation | E35–E40,E65 | I04,I05,I11–I13 | Context turn and position, authorized history, safe retry. |
| FR-028 Multilingual teaching | E07–E10,E33–E34,E38–E40,E57–E61 | I05,I09 | Equivalent three-language teaching with references/terms. |
| FR-029 Grounding and uncertainty | E30,E34,E38–E40 | I04,I05 | Grounded verified answer, citation, supplementary/uncertain states. |
| FR-030 Misconception correction | E19–E20,E38–E40 | I05,I15 | Correction/reference and safe learner report. |
| FR-031 Formative assessment | E31,E41–E46,E48 | I03,I06 | Formative roles, three item types, skip/unsure, explicit finish and accessible fresh reassessment. |
| FR-032 Answer evaluation | E45–E48 | I06 | Frozen response, key/rubric owner evaluation, unknown/invalid and idempotent correction. |
| FR-033 Explanatory feedback | E19,E47–E48 | I06,I15 | Accessible factual feedback/reason/reference and invalidation. |
| FR-034 Knowledge gap identification | E51–E55 | I07 | Tentative supported gap, uncertain not error, provenance/recalc. |
| FR-035 Adaptive teaching step | E33,E41,E54–E56 | I05,I06,I07 | Transparent learner-selected revision/continuation and fresh reassessment. |
| FR-036 Assistive navigation | E01–E67 | I09 | Accessible semantic controls/status/errors all applicable essential operations; UI actual-user gate. |
| FR-037 Text-to-speech | E59–E61 | I09,I11–I13 | On-demand narration, validated pronunciation/position controls in client, fallback text. |
| FR-038 Text, captions and transcripts | E57–E60,E34,E48 | I09 | Complete text, independent transcript and synchronized captions. |
| FR-039 Readability and motion controls | E07–E10,E34,E58 | I09 | Presentation controls, UI real-user reflow/contrast and magnification. |
| FR-040 Accessible diagram and notation alternatives | E26,E28,E43,E48,E57–E58 | I02,I03,I06,I09 | Verified simple visual/table/notation equivalents, no invalid dependent item. |
| FR-041 Topic progress | E35–E37,E46,E53,E17 | I07 | Exact end+following finish, separate validity and deletion. |
| FR-042 Assessment history | E47–E50,E17–E18 | I06,I14 | Distinct authorized attempts/feedback and explicitly inactive summary. |
| FR-043 Concept mastery evidence | E51–E52 | I07,I08 | Conservative concept state and eligible provenance/conflict. |
| FR-044 Revision recommendations | E51–E56 | I07 | Current supported recommendation, learner choice and invalidation/recalc. |
| FR-045 Downloaded lesson text | E62–E64 | I09 | Complete authorized static UTF-8 text, local copies warning, no sync. |

### 9.2 Non-functional requirements

| ID | Contract coverage and required verification |
| --- | --- |
| NFR-001 | E01–E67 applicable essential path semantics and I09 equivalence; keyboard, screen-reader, audio-disabled and real-user access evidence, target applicable WCAG 2.2 AA, not verified compliance. |
| NFR-002 | E24/E31/E33/E38/E41/E57/E59/E62, E65–E67 bounded interactive or durable wait. PRD draft p95 essential navigation within 2 s, wait indicator within 2 s, normal tutor provisional p95 within 30 s on approved baseline. Not per-route SLA. |
| NFR-003 | Text-first E26/E28/E34/E40/E43/E48/E58–E64, bounded lists/status and stable resume; draft 400 kbps down/150 ms RTT pending Q-07. Static UTF-8 only offline. |
| NFR-004 | E13/E17/E24/E38/E45/E46/E65–E67, I10/I14; durable ID, guarded replay, known versus ambiguous commit, storage/restore and no deleted resurrection. |
| NFR-005 | All protected routes and internal contracts, trusted identity, verified scope and exposure, CSRF, no cross-user leak, authorized private transfer and current fences. |
| NFR-006 | E05–E20, E30/E38/E43/E48, I11–I16: minimized optional consent/purpose, qualified provider input and diagnostic/log/export scope. |
| NFR-007 | E11–E18/E50/E64, I14/I16 effective revocation, explicit history choice, owner purge, separate status/backup expiry and independent restored denial; Q-06 pending. |
| NFR-008 | E26/E28–E31/E34/E40/E43/E47–E48/E58, I02–I09; valid grounded facts and educational quality, no fabricated citations/unvalidated items; PRD provisional ≥90% factual correctness and ≥90% rubric agreement among reviewed scorable answers, denominators and uncertainty. |
| NFR-009 | E24/E26/E30/E38/E43/E48, I02/I04/I05/I06/I11–I13; isolated true format parser, scoped retrieval, untrusted prompt/content and protected key tests. |
| NFR-010 | E28/E35–E56, I06–I08, exact revisions and eligible observations, current completion independent, correction/invalidation and measurement pairs. |
| NFR-011 | E07–E10/E34/E40/E43/E48/E57–E61; verified same objective in English, Hindi and Hinglish and notation/source fidelity. |
| NFR-012 | E20/E25/E65 and I10/I13–I15 minimal status, correlation and approved failure/cost/purge/recovery evidence, no confidential logs. |
| NFR-013 | E33/E38/E41/E57/E59/E65–E67, I11–I13 and I08; all-cap atomic reserve/settlement/unknown and accurate cost denominators, approved budget/overload and rate/FX. |
| NFR-014 | All E and I, typed owner resources, no cross-domain writes/circular coupling, versioned contracts and independently testable owner decisions. |
| NFR-015 | All learner flows, supported desktop/mobile/browser/assistive configurations, text and no-audio, actual user acceptance and Q-07 matrix. |
| NFR-016 | E01/E19/E25/E26/E32/E40/E43/E48/E54/E56/E65–E67; localized safe problem/status/remediation and independent real-user completion with accessible deletion/history choice. |

### 9.3 User journeys and principal endpoint coverage

| Journey | Principal endpoints and owner responsibility | Failure/recovery |
| --- | --- | --- |
| UJ-01 New user registration and onboarding | E01–E12, E13–E20, Identity own-account proof and optional preferences/privacy | Invalid/expired authentication, rejected age, accessible skip, recovery/logout, privacy choices. |
| UJ-02 Uploading a PDF and processing it | E21–E30,E65–E67, DI source and CLO only verified ready | Decline permission/unsafe/protected/scanned/oversized, interrupted intake, safe retry or replacement. |
| UJ-03 Uploading a PPT or PPTX and processing it | E21–E30,E65–E67; true format, slide locators | Separate legacy/modern feasibility, unsupported visual and corrupt/protected input, no fake readiness. |
| UJ-04 Selecting a topic and starting a lesson | E27–E37,E42–E46; CLO ready, optional Assessment diagnostic then Teaching | Skip/uncertain unknown, unavailable or incompatible content explicit, current confirmed resume. |
| UJ-05 Asking questions during a lesson | E35–E40,E65–E67; Teaching/DI/Spend | Lost answer, provider failure/refusal, unknown acceptance, budget limit, preserve position and no duplicate send. |
| UJ-06 Receiving source-grounded explanations | E28–E30,E33–E34,E38–E40,E57–E58; verified exact source | Unsupported evidence explicit, no fabricated references, old deleted source concealed. |
| UJ-07 Taking an assessment | E41–E48,E57–E58,E65; Assessment issue, response, finish and authorized feedback | Skip/unsure, accessible equivalent, save/finish/concurrent retry and no hidden key. |
| UJ-08 Receiving assessment feedback | E19–E20,E47–E50,E52,E57–E58; owner results and correction | Evaluation pending/uncertain, invalidated feedback and safe report. |
| UJ-09 Identifying knowledge gaps and reteaching | E51–E56,E33,E38,E41–E48; Evidence/Teaching/Assessment | Tentative support, no forced revision; fresh reassessment, stale support withdrawal/recalc. |
| UJ-10 Reviewing learning progress | E49–E56,E17–E18,E50,E62–E64; Evidence/history/privacy | Permanent deletion denial, explicit summary choice, independent removal, surviving evidence only. |
| UJ-11 Blind learner completing an audio-first learning journey | Applicable E01–E67, especially E57–E61 and assessment/privacy | Verified nonvisual meaning, keyboard/screen reader and optional controllable narration, fallback text and understandable errors. |
| UJ-12 Deaf learner using text and caption-based learning | E07–E10,E33–E48,E51–E61; Access and Teaching/Assessment | Complete independent text/transcripts and timed captions, no audio-only dependency. |
| UJ-13 Hindi-preferring learner studying English educational material | E07–E10,E28–E30,E33–E48,E57–E61 | Hindi/Hinglish equivalents and original English sources; notation/units preserved, uncertain translation safe. |
| UJ-14 Low-connectivity learner accessing previously downloaded learning material | E21–E25,E32–E37,E62–E67 | Complete static UTF-8, local warning, interruption recovery and denial of new download after deletion. |

### 9.4 ADR and design maturity

All 24 decisions from the [ADR register](../architecture/ARCHITECTURE_DECISIONS.md) retain recorded status. The listed choices are carried forward as proposals, not accepted implementation or vendor decisions.

| ADR | Status | Contract effect |
| --- | --- | --- |
| ADR-001 | proposed | Modular application, separate bounded web/worker orchestration. |
| ADR-002 | proposed | Owner-specific commands and cross-domain rules, no duplicate writer. |
| ADR-003 | proposed | Browser consumers, accessibility and explicit safe states. |
| ADR-004 | proposed | Candidate FastAPI, validation and bounded work; routes remain transport contracts. |
| ADR-005 | proposed | PostgreSQL transactional owner/intent/effect persistence, role and restore proof. |
| ADR-006 | proposed | E65–67/I10 durable job, lease, logical dedup, retry and fairness. |
| ADR-007 | proposed | Mediated private source/export/media with current authorization. |
| ADR-008 | proposed | E24/I02 independent PDF/PPT/PPTX/TXT validation and restricted parsing. |
| ADR-009 | proposed | Exact revisions, source lineage, compatibility and invalidation. |
| ADR-010 | proposed | I04 four-way multilingual retrieval evaluation before selection. |
| ADR-011 | proposed | I05/I06/I09/I11–13 qualified task adapter and verified output. |
| ADR-012 | proposed | E01–04 verified identity and local revocable sessions/role, qualify RLS. |
| ADR-013 | proposed | E17–18/I14 immediate denial, retention/history policy, restore evidence. |
| ADR-014 | proposed | E57–64 validated equivalents, narration and independent text. |
| ADR-015 | proposed | Contract, security, reviewed quality and real-user acceptance. |
| ADR-016 | proposed | Isolated parser/runtime execution; no added infrastructure. |
| ADR-017 | proposed | Scoped monitoring, hosting/cost comparison and operations qualification. |
| ADR-018 | deferred | Dedicated broker/cache only if measured need justifies reconsideration. |
| ADR-019 | deferred | Vector deployment conditional on retrieval comparison and isolation/deletion evidence. |
| ADR-020 | deferred | Independent services only if measured justification and verified boundaries. |
| ADR-021 | deferred | No provider/vendor selected. |
| ADR-022 | proposed | Assessment facts/evidence eligibility/FR-041 completion separation and comparable pairs. |
| ADR-023 | proposed | I11–13 atomic all-cap spending, uncertain outcomes, idempotent economics. |
| ADR-024 | proposed | I14 isolated restore, protected current decisions and compatible recovery. |

## 10. Open decisions and unfinalized contract dependencies

The 67 HTTP contracts are complete **design proposals** to the extent supported by the product/architecture/database baseline. No hidden assumption converts an unresolved policy into an accepted value. The following are explicit gates to final executable schemas, implementation or release. Each affected operation must fail closed or report the safe limitation until the necessary policy/authority exists.

| Open product question | Affected endpoint/internal contract | Decision and provisional safe behavior |
| --- | --- | --- |
| Q-01 | E24–30/E31/E33/E38/E41, I02–I08 | Approved STEM subjects/levels/corpus, objectives and review fixtures. Maintain validated scoped source only and abstain/withhold unsupported content. |
| Q-02 | E24–26/E65–67, I02/I10/I11, all lists/body limits | True PPT/PPTX feasibility and file/safety, admission, time/queue/retry/paging limits. Exact numeric schema bounds and approved default/max page sizes cannot be finalized; no unbounded processing or automatic retries. |
| Q-03 | E07–10/E33/E38/E57–61 | Supported Hindi/Hinglish scripts, terminology, voices/audio codec and precise option codes, equivalence. Three required modes remain. Narration media type/validated settings published only on qualification; text fallback. |
| Q-04 | E01–04, E17–18, all authenticated routes | Adult eligibility details, OIDC provider/configuration, callback allowed optional protocol params, session/challenge/CSRF transport, linking/recovery, shared-device and sensitive-action recent-auth. Profile provisional same-origin session; no scheme/vendor chosen. Verify before exposure. |
| Q-05 | E31/E33/E38/E41–48/E51–56/E65–67, I06–I13 | Approved assessment item corpus, comparability/valid-pair thresholds, rubric agreement and gain metrics, qualified AI pricing/model/FX and cap/budget/time policy. Numeric limits and reporting schema cannot finalize; block when qualification/reservation absent, uncertainty explicit. |
| Q-06 | E11–18/E50/E62–67, I08/I14/I16 | Consent/notice text, export content/media/schema/deadline, retention and deletion policy/independent proof, processor terms, 30/90 proposed periods, protected audit/receipt/idempotency retention and restore objectives. Pending account deletion status after revocation needs narrow proof scheme/credential issuance, loss recovery and expiry approved independently (E18); ordinary revoked session cannot access. Physical purge/backup evidence not promised, deny until safe. |
| Q-07 | All learner-facing routes, E57–64 | Actual device/browser/AT/network and timing matrix, accessible status and language rendering, text-size/option vocabulary and user testing. No unsupported configuration or conformance certainty. |
| Q-08 | E19–20/E48, I06/I15/I08 | Authorized reviewer assignment, appeals resolution/outcome visibility, correction/dispute workflows and audit role. Report submission/status allowed; full reviewer HTTP routes, field-level access/transition schema pending approval. No direct score edit. |
| Q-09 | E24–30/E41/E43/E57–60, I02/I03/I06/I09/I15 | Source visual/notation quality classification limits and validation/review owner/escalation fixtures; only independently validated accessible dependencies used. |
| Q-10 | Section 11 | Future-scope prioritization, not a finalized MVP contract. |

Additional implementation qualifications: specific PostgreSQL lock/role/conditional update semantics and input/idempotency canonicalization/retention, durable queue library and claim recovery, object-store transfer/expiry/access profile, provider status/idempotent replay terms, actual error localization and field vocabularies, OpenAPI/JSON Schema representation tooling, protected independent revocation/storage recovery and approved operational role/capacity. These are not alternate architecture decisions. Numeric performance and retention gates retain source status. All applicable product acceptance remains required.

### 10.1 Contracts not yet finalizable

The logical API contract is defined even where detailed policy is open; the following parts cannot be safely finalized without owner approval/evidence:

- Authentication cookies/token/challenge and authentication redirect/callback adapter profile, recovery/linking and recent-auth verification (E01–04, E17–18, Q-04). E18's separately scoped post-revocation status proof must include secure issue-before/at confirmation, replay/expiry and lost-ack handling without restoring session; absent approved mechanism, do not grant ordinary account access.
- Full privacy-access/export content and file format/approved expiry, consent wording and explicit minimal accounting/audit windows (E11–18 and I16, Q-06). Account export media example is provisional; no claimed public schema for unapproved fields or provider terms.
- Restricted reviewer/aggregate/operational interface, authorization and report field policies (AR-28/33/34, I08/I11–I15), Q-05/Q-06/Q-08/Q-09. No public HTTP route for private infrastructure or generalized admin. Existing learner report/status remains covered.
- Exact per-operation numerical limits, queue capacity/lease/retry, idle/overall session horizons, key/cursor expiration, timeouts, retry/poll and quota/rate policies; Q-02/Q-04/Q-05/Q-06/Q-07. Current authority and logical work recovery remain mandatory without these values.
- Approved option vocabularies, provider/model/voice/file/parser and storage choices, audio media types, retrieval method, cost basis and quality corpus/thresholds; qualification before executing affected operation; no unverified educational output.
- Actual requirement acceptance, privacy/security, runtime concurrency/performance and accessibility evidence. Wire contracts do not establish passing tests or WCAG/provider guarantees.

## 11. Scope and final coverage disposition

FR-001–FR-045 have explicit HTTP or owner-contract relationships and NFR-001–NFR-016 and UJ-01–UJ-14 have traceability above. The counts describe coverage of designed contracts including named open dependencies, not all acceptance criteria already fulfilled. FR-046 (expanded document support), FR-047 (Learning Genome), FR-048 (Adaptive Teaching Engine), FR-049 (Explain-back mechanism) remain Post-MVP. FR-050 (Virtual AI teacher), FR-051 (Interactive diagrams), FR-052 (Simulations), FR-053 (Multi-agent workflows), FR-054 (Advanced offline learning), FR-055 (Regional language expansion), FR-056 (Advanced sign-language support) remain Advanced. No endpoints introduced for these features. No new constraints are asserted as implemented or ADR accepted.

This document ends before implementation, endpoint generation, database/ORM/migrations or OpenAPI artifact creation. Independent endpoint/contract review precedes later async/security/validation deliverables and implementation evidence.
