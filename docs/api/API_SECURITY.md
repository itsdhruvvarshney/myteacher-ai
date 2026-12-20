# MyTeacher AI — API Security Specification

**Phase 3.4.5 — Proposed implementation-oriented security design for independent review**

**Source baseline:** merged local main `a565b82cd664f8e6805a8c32be7012ba84b4be50`.

## 1. Document purpose and scope

Define the security enforcement contract for every existing API resource, HTTP operation and internal owner contract, including web/worker orchestration, private storage, providers, assessment, derived evidence, financial accounting and privacy lifecycle. Specify the assets, attack cases, decision owners, guard placement, safe failure behavior and evidence required before serving pilot learners. This design refines existing architecture security into API-specific controls. It creates no endpoint, role entitlement, physical table, deployment service, vendor selection or application code.

The pilot is a private, individual adult (18+) accessible STEM learning product. Existing 45 MVP functional requirements, 16 NFRs and 14 user journeys remain governing acceptance criteria. All 34 logical API resources, 67 HTTP contracts and 16 internal owner contracts retain their boundaries. Accessibility is a cross-cutting security and product requirement. No school/institutional tenancy, clinical/disability inference, formal examination/proctoring, public sharing or institutional administration; FR-046–FR-049 remain Post-MVP, FR-050–FR-056 remain Advanced.

| Authority | Governing documents |
| --- | --- |
| Product | [PRD](../product/PRD.md), [Scope](../product/SCOPE.md), [Personas](../product/PERSONAS.md), [User Journeys](../product/USER_JOURNEYS.md). |
| Architecture | [Principles](../architecture/ARCHITECTURE_PRINCIPLES.md), [Technology Stack Evaluation](../architecture/TECH_STACK_EVALUATION.md), [ADR register](../architecture/ARCHITECTURE_DECISIONS.md), [System Architecture](../architecture/SYSTEM_ARCHITECTURE.md), [Component Design](../architecture/COMPONENT_DESIGN.md), [Data Flow](../architecture/DATA_FLOW.md), [Async Processing](../architecture/ASYNC_PROCESSING.md), [Security Trust Boundaries](../architecture/SECURITY_TRUST_BOUNDARIES.md). |
| API | [API Requirements](API_REQUIREMENTS.md), [API Conventions](API_CONVENTIONS.md), [API Contracts](API_CONTRACTS.md), [API Async Workflows](API_ASYNC_WORKFLOWS.md). Their existing E, I and AR identifiers, header profiles, public error/status and durable work semantics are controlling. |
| Database | [Database Requirements](../database/DATABASE_REQUIREMENTS.md), [ER Diagram](../database/ER_DIAGRAM.md), [Logical Data Model](../database/LOGICAL_DATA_MODEL.md), [Physical Schema Design](../database/PHYSICAL_SCHEMA_DESIGN.md), [Index and Query Design](../database/INDEX_AND_QUERY_DESIGN.md), [Transaction and Integrity Design](../database/TRANSACTION_AND_INTEGRITY_DESIGN.md). |

Implementation guidance is informed by [OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html), [OAuth 2.0 Security BCP, RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) and [OWASP API Security Top 10 (2023)](https://owasp.org/API-Security/editions/2023/en/0x11-t10/) as review references. They do not select a provider or alter product scope. Architectural controls remain proposals requiring qualification, with 20 proposed and 4 deferred ADRs, zero accepted.

## 2. Normative language and terminology

MUST/MUST NOT state required proposed implementation behavior to preserve an existing security/product/transaction invariant. SHOULD states a recommended profile subject to documented approved justification; MAY indicates an allowed qualified option. Source-defined invariant and proposed mechanism are distinct; exact configuration, thresholds, role assignments, session profile and retention terms requiring evidence remain unresolved. No runtime test or compliance claim follows from this specification.

| Term | Security meaning |
| --- | --- |
| Actor / principal | Verified internal learner or separately authenticated service/worker/reviewer/maintenance purpose. Source identity and current application authority are distinct. |
| Owner / resource scope | Authoritative learner relationship or narrowly approved non-learner technical purpose; plus current material/summary/account and applicable dependent scopes. |
| Gate / fence | Current durable Identity authorization/denial and generation/version guard. A fence protects later effects, not just acceptance. |
| Browser session | Revocable local application credential bound to verified eligible learner. External provider token and CSRF proof are separate. |
| Internal authority | Service/runtime or assigned review purpose established by trusted application context and scoped credentials. A job ID or claim generation is not an independent permission. |
| Durable intent / publication | Confirmed operation acceptance versus committed owner business result. A staged artifact/model candidate is restricted until owner publication. |
| Billing attempt / reservation / dispatch / settlement | Distinct immutable internal billable attempt, atomic cap exposure, one-time authorization and verified economic effect. Provider reference when returned is not internal authority. |
| Assessment / Learning Evidence | Assessment owns authoritative response/finish/scoring and exposure facts; Learning Evidence derives eligible observations, progress, tentative gaps and measurement. |
| Revocation / purge / restore | Current effective denial, physical removal and authorized isolated recovery are separate lifecycle states. |
| Restricted / hidden target | A resource or field that must not appear to an unauthorized actor, even through metadata, error, count, timing or another modality. |

## 3. Security architecture overview

The proposed architecture remains modular monolith with web and separate worker execution sharing PostgreSQL transactions, private object handling, scoped task adapters and shared spend/recovery infrastructure. The API adapter authenticates and validates transport; application orchestration constructs verified actor/scope/intent and invokes explicit owner contracts; domain owners recheck purpose, current version and exposure and make authoritative decisions; persistence enforces typed relationships/unique effects and qualified scoped roles; independent recovery evidence remains outside app backup rollback. Proposed row policies are defense in depth, not established runtime proof.

```mermaid
flowchart LR
    L["Untrusted learner browser"] -->|"TB-01 HTTPS session / input"| A["API and application orchestration"]
    A -->|"TB-02 verified OIDC"| O["Qualified identity provider"]
    A -->|"TB-03 scoped owner calls"| D["Six owner domains and Accessibility"]
    A -->|"TB-04 transactional scoped roles"| P["PostgreSQL and private object coordination"]
    D -->|"TB-04 published owner facts"| P
    P -->|"Durable job / claim"| W["Scoped workers"]
    W -->|"TB-03 current claim and owner commands"| D
    W -->|"TB-05 restricted bytes / candidate"| X["Isolated parser / converter"]
    A --> S["Shared INR spending authority"]
    W --> S
    S -->|"TB-06 qualified reservation / dispatch"| F["External AI / speech processor"]
    R["Restricted review, operations and recovery"] -->|"TB-07 scoped access"| A
    R -->|"TB-08 independent coverage / isolated restore"| B["Protected revocation history and backup boundary"]
    A -->|"TB-09 verified private export"| H["Learner-held local copy"]
```

Diagram expresses logical boundaries. The Spend authority authorizes the task adapter; it does not replace the educational owner or directly mediate all network bytes. Independent evidence/backup logical separation does not select extra database or service. No new public worker, accounting or administrative interface beyond existing learner contracts.

## 4. Security objectives and invariants

- **Confidentiality and purpose isolation.** Every protected resource, reference, list, operation result and external payload is scoped to the exact current internal learner or separately approved purpose. A valid provider token, opaque UUID, ETag/cursor, session alone, operation ID, artifact path or claim never grants arbitrary resource access. Default deny, including unavailable current authority. Prevent other-owner existence leaks.
- **Integrity and owner authority.** Identity owns account choice/authorization/deletion; Document Intelligence (DI) owns source/extraction; Canonical Learning Object (CLO) owns canonical content, objectives and blueprint guidance; Teaching owns lessons/turns/position; Assessment owns issued items, responses, finish, keys/rubrics/evaluation; Learning Evidence (Evidence) owns derived eligible projections; Accessibility supplies equivalent representations within owner meaning. No direct cross-domain persistence writes or client/provider approval of score, mastery, spend or quality.
- **Current state and provenance.** Validate exact owned dependencies, source/extraction/CLO/lesson/item/rubric revisions, expected state and exposure at reads/mutations and final publication. Withhold invalid/superseded/withdrawn outputs before recompute. Topic completion requires FR-041 lesson-end plus following-lesson Assessment submission/explicit finish, independent of score. Initial diagnostic recommendation is not a confirmed gap/mastery/outcome.
- **Durability and bounded operation.** Durable confirmation before acknowledgement, unique logical operation/owner result/downstream effect, current lease generation before protected effect. Safe dependency failure and capped policy; no blind external retry or stale publication. Preserve accepted owner fact and protected deletion/accounting even through process restart.
- **Financial containment.** Shared INR authority checks all applicable caps atomically before external dispatch; immutable typed cap identity and original allocation set, separate reservation/authorization/actual evidence/economic effect, hold uncertain exposure, idempotent initial settlement/release/adjustment and record actual overage.
- **Revocation priority.** Effective denial, current fence and independently protected history precede confirmed deletion. No ordinary access, new dispatch authorization, replay or publication after revocation; only restricted removal/accounting/status purpose. Physical purge is separate. Restore cannot reopen deleted source, evidence, session or lost later charges.
- **Accessibility and minimization.** Security and recovery controls must be usable independently with approved assistive technology and English/Hindi/Hinglish; optional preferences/consent do not disclose disability or grant unrelated processing. Equivalent media inherits same exposure gate. No protected content or secrets in routine logs, generic errors, unsafe links or shared cache.

## 5. Assets and data classification

Use the [Architecture security asset classes](../architecture/SECURITY_TRUST_BOUNDARIES.md#22-assets-and-handling-classes), with proposed operational classifications below. Derivative inherits the strongest applicable source, ownership, purpose, exact dependency, exposure and deletion restrictions. Labels alone are not access control or legal classification.

| Class | Assets and authority | Required handling |
| --- | --- | --- |
| Public approved | Static frontend, public help and deliberately public notice; no private learner data | May be safely cached only under reviewed public policy. No private API IDs/metadata treated as public. |
| Private account | Identity eligibility, internal learner ID, account/profile/preferences/consent, privacy request and learner report | Individual owner and explicit purpose, optional presentation fields, no disability/clinical inference. Minimize response, export and retention; current authorization. |
| Private learning | DI original file/span/metadata/extraction, CLO topic/objective, Teaching lesson/conversation/position, Accessibility representations and learner downloads | Private exact revision/source descriptions, current eligibility, verified candidate publication, scoped read and purge including derived copies. Treat incoming and converted content as hostile. |
| Restricted assessment | Assessment held-back prompts, keys/rubrics, issuance/exposure, answers/finish/evaluation/feedback, inactive retired summary | Field/role and item exposure even within own learner; keys/internal scoring not client/tutor/caption/export input. Retired summaries inactive/separately deleted. |
| Private derived | Evidence observation/concept state/progress/recommendations/eligible pairs | Current eligible owner facts and revisions, recompute on withdrawal; never use summary or preference inference. Approved optional research use separate. |
| Secret / high restriction | Provider/service credentials, session proofs, auth challenge verifier/token material, CSRF proof, key custody | Backend-only except explicitly scoped browser session/CSRF proof, secure generation/storage/rotation; no logs, query, exports, frontend bundles, parser or model. |
| Protected technical / financial | Operation, job/claim, outbox/effect, policy/caps/reservation/dispatch, provider evidence and ledger | Minimized opaque typed context, current scoped purpose, exact transaction guard and qualified evidence; learner sees only permitted status/limitation. No financial policy or job control by client. |
| Protected recovery / review | Independent revocation history, purge/processor/backup proofs, approved account or educational discrepancy review and security events | Distinct narrowly assigned authority, minimal protected evidence, isolated backup/reopen, retention Q-06, reviewed exceptional access. No ordinary private-content access. |
| Approved aggregate | Previously produced genuinely non-identifiable research output under approved policy | Separate approval and consent/provenance for identifiable/pseudonymous input; no claimed de-identification without review, withdraw/recalculate applicable information. |

User-held static UTF-8 after authorized download is outside product-controlled erasure. Disclosure of shared-device/local-storage risk is required. Product-held objects, reports and export staging remain private and revocable.

## 6. Threat model

### 6.1 Method and assumptions

Start with source TB-01–TB-09 and data-flow edges; inventory protected facts, privileges, caller-controlled fields and external transfers. For each use case trace entry, trusted actor construction, owner read/write, persistence, external side effects, durable handoff, result disclosure, withdrawal and restore. Evaluate adversaries using spoofing, tampering, repudiation, information disclosure, service denial and elevation-of-privilege lenses plus AI injection/cost and educational-integrity risks. Apply to negative, race, outage, replay and stale-version paths. Review threat-to-control-to-test mapping after contract/schema/provider/role changes; record residual risk, responsible reviewer, evidence, remediation and acceptance gate. This is a design review method, not an assertion of attack coverage from runtime evidence.

Threat actors include unauthenticated/ineligible visitors, malicious authenticated learner changing requests, shared-device/cross-site context, compromised/stale worker or parser, untrusted provider/callback and model output, excessive or compromised operational actor, unsafe package/build/rollback, accidental owner/reviewer and delayed duplicate/outage/backup restoration. Assume hostile requests may know valid-looking IDs, timings and their own user payloads. No device-compromise, third-party service or single-host isolation guarantee. Prevent cross-owner data regardless of identifier secrecy.

### 6.2 Threat-to-control matrix

This extends the existing TH identifiers, without replacing them. Each control is exercised by its source ST test and additional API verification in Sections 23–24.

| Source threat / boundary | Attack and protected asset | Required API enforcement and owner | Evidence |
| --- | --- | --- | --- |
| TH-01 TB-01/02 | Forged/replayed OIDC, same-email linking, enumeration | Identity bound single-use transaction, exact issuer/subject, callback verification; generic auth/recovery responses | ST-01/02 |
| TH-02 TB-01 | Session fixation/replay, CSRF, shared browser | Identity rotation/revocation; app origin/CSRF/secure cookie, clear active private state | ST-03/04 |
| TH-03 TB-01/03/04 | IDOR, parameter tampering, mass assignment and unauthorized functions | App/owner scope, field/relationship/action checks every request, concealed errors and no client-authoritative owner | ST-05/06 |
| TH-04 TB-04 | Cache, retrieval, pagination or pooled owner leakage | Scoped queries before selection/rank, after retrieval; current proof on reads and pool reset | ST-06/07 |
| TH-05 TB-01/05 | File format spoofing, zip bomb, parser escape, traversal/SSRF, quotas | DI true-format validation, restricted every parser/probe, no network or secrets and bounded stage | ST-08/09 |
| TH-06 TB-01/03/04 | Hostile filename/extracted/generated text, reflected or stored script | App/Access context-safe renderer, reject executable markup, safe links, response headers | ST-10 |
| TH-07 TB-04 | Guess object, stale URL, candidate/promote or cleanup/attach race | Mediated authorized current reads; exact-version fence and owner publication | ST-11/16 |
| TH-08 TB-05/06 | Direct/indirect prompt injection, tool or URL request, secret extraction | Owner/task contract limits role/context/operations and verifies output; no tool authority | ST-12 |
| TH-09 TB-06 | Other-owner provider content, fallback/secondary use or retention | Scope/filter before transfer, minimize task and approve processor data terms, deny unapproved egress | ST-13 |
| TH-10 TB-03/06 | Hidden answer/key leak or client scoring | Assessment exact issued occurrence/exposure and field policy across presentation/provider; owner scoring | ST-14/15 |
| TH-11 TB-03/04 | Duplicate delivery, old lease, stale fact reappears | Current generation and scope, unique owner guard/fact/effect, current dependency rechecks | ST-15/16 |
| TH-12 TB-06 | Dispatch/revocation race, repeated paid request or lost charges | Spend all-cap reserve, unique authorization ordering, unknown held, verified settlement and no late publication | ST-17/18 |
| TH-13 TB-04/06 | Cost/workload exhaustion, retry abuse/starvation | Transactional admission, class capacity, bounded retry and caps, protected purge/assessment | ST-09/17 |
| TH-14 TB-01/07 | Coerced consent, disability inference or inaccessible privacy/security controls | Identity optional choice and minimized data, Access equivalent control, assigned review only | ST-20/21 |
| TH-15 TB-01/03/04/06/08 | Late worker/data return after deletion; unapproved history or processor retention | Identity decision/fence, independent evidence, per-owner purge, no summary use or stale result | ST-18/22 |
| TH-16 TB-08 | Restore resurrects revoked access/old claims, missing later financial evidence | Restricted restore, independent latest decision coverage, reconcile before reopen | ST-23 |
| TH-17 TB-04/07 | Credential/log/audit exposure and privileged misuse | Scope credential/key/role, minimized immutable authorized evidence, reviewed operations | ST-24/25 |
| TH-18 TB-05/07 | Compromised or incompatible dependency/runtime | Version/integrity review, scoped sandbox, gated compatibility/rollback | ST-19/25 |
| TH-19 TB-01/09 | Export/local device exposure | Private versioned authorized access/equivalence, local warning and no remote erasure claim | ST-11/20/22 |
| TH-20 TB-01/03/06/07 | Unsupported content or uncertain assessment incorrectly establishes mastery | Owner validation, provenance, exposure, evidence eligibility and correction | ST-12/15/21 |

### 6.3 Additional API misuse surfaces

Method/route override, CORS preflight revealing private state, oversized/duplicate JSON keys, unknown writable members, query sort/injection, fabricated cursor/ETag and idempotency key collisions, redirect manipulation, callback spoofing, HTTP error length/timing differences and export content disposition receive explicit controls below. Untrusted trace fields never establish actor. Testing must include current authorized positive controls and foreign/hidden targets, not merely disabled controls. Unresolved high-impact issues block pilot; risk acceptance authority must be assigned and cannot waive an existing product invariant without approved change.

## 7. Trust boundaries

| Source boundary | Required crossing and enforcement |
| --- | --- |
| TB-01 Learner browser → app | HTTPS, safe origin/session, CSRF on protected mutation, typed request/response and scope validation, accessible current status. |
| TB-02 App → identity provider | Configured issuer/token/callback destinations, backend verifier/credential, verified claims; Identity maps exact issuer/subject and local eligibility. |
| TB-03 App orchestration → owner contracts | Server-derived principal/purpose, scope/expected revision and logical action. Owners validate authority and write only their facts. |
| TB-04 App/worker → PostgreSQL/private objects | Qualified scoped runtime role, current transaction context and exact private/published reference. Restricted maintenance credentials, cleanup/attachment serialized. |
| TB-05 Worker → restricted parser | Read-only specific staged bytes and bounded scratch/outputs; no outbound network, secrets, ambient access or executable embedded content. |
| TB-06 App/worker → external processor | Qualified minimal task, current reservation and one-time dispatch authorization; credentials backend scoped, no arbitrary endpoint/tool. Separate status/removal/accounting. |
| TB-07 Operational review/logs/deploy | Verified purpose, scoped least privilege and minimized diagnostics, reviewed dependency/configuration/credentials. |
| TB-08 Backup/restore/independent evidence | Restricted storage/restore access; independent latest revocation coverage outside app rollback, isolate all ordinary serving/jobs/outbound before reopen. |
| TB-09 Product-controlled download → local copy | Authorized verified current artifact and local/shared-device warning; client-held file no remote erasure guarantee. |

No trust inheritance from internal network locality, owning a UUID, encrypted object or valid external model response. Browser extensions/device compromise, external processor erasure/availability and host failure remain limitations requiring disclosure and provider/operations evidence.

## 8. Authentication specification

Identity owns enrollment, verified binding, eligibility and locally revocable session. Proposed managed OIDC per ADR-012 using authorization code with S256 PKCE. No first-party password vault, password reset credential or vendor-specific auth contract is selected; if a later approved provider requires different integration, qualify against same invariants. E01/E02 are the only pre-authentication HTTP flows in existing 67 contracts. E03 reads current owned session, E04 sign-out requires valid session and CSRF. The owned local session, not provider identity claims alone, authorizes protected API actions.

### 8.1 Enrollment, sign in and recovery

1. E01 accepts bounded LoginRequest, valid pre-auth browser/origin binding and configured purpose sign_in_or_register or recovery. New learner requires 18+ declaration; declared minor blocked, omission cannot establish new eligibility. Current verification/recovery method remains Q-04. No caller-selected issuer/provider URL/redirect/role, no raw credential or account existence disclosure. Rate-limit abuse on approved scopes without exposing whether the account exists.
2. Under TX-01 and P003 create protected expiring single-use transaction with unpredictable state, nonce, S256 verifier, exact configured registered redirect, browser binding, configured issuer and trusted local return. Backend holds verifier and provider credential; state/nonce digests and temporary proof protected. Return only server-constructed authorization URL and transaction expiry in approved no-store response. No arbitrary return URL.
3. E02 accepts exactly matching state bound to browser/transaction plus code or provider error branch. Verify expected issuer/redirect, freshness and state before processing; atomically claim and consume single-use transaction, reject replay/concurrent callback/mismatch. Exchange authorization code outside local DB locks at trusted configured token endpoint with verifier and registered redirect/client auth where required. State/nonce/PKCE, issuer/audience remain independent safeguards. Ambiguous/failed exchange requires fresh login, no session/binding from partial response.
4. Validate token signature with configured issuer keys and approved algorithms, exact issuer, audience including intended client and authorized party where relevant, valid subject, expiry/issuance/auth time per profile and matching nonce. Reject untrusted key/algorithm/address and cross-audience tokens; trusted discovery/key retrieval restricted to approved endpoints. Never fetch key or endpoint from untrusted token/header. Follow OIDC Core and RFC 9700 references in Section 1.
5. TX-02 resolve unique verified issuer/subject (P002), eligible internal learner (P001) and current account fence. Concurrent valid first enrollments converge; email match/display name/user-supplied ID never binds an existing account. Conflict rejects; approved linking/recovery requires recent verified proof of both identities, explicit confirmation and unused binding, assigned verified recovery process. Do not restore deleted history or bind revoked account from re-registration.
6. Commit new rotated unpredictable local session (P004) and invalidate superseded pre-auth/session identifiers before E02 303 trusted return. If commit or response ambiguous, recover through current valid auth flow, never replay consumed code. E03 session view provides scoped CSRF proof only under current no-store authorization; no provider tokens, verified binding secret or credential digest. No raw tokens, code/query/auth state logging or exposure to browser storage.

```mermaid
sequenceDiagram
    actor L as Learner browser
    participant A as API / Identity
    participant B as PostgreSQL
    participant P as Qualified OIDC provider
    L->>A: E01 allowed purpose and browser binding
    A->>B: TX-01 protect single-use state/nonce/verifier
    A-->>L: Trusted authorization URL
    L->>P: Authenticate with challenge
    P-->>L: Return code and state
    L->>A: E02 code/state callback
    A->>B: Match and atomically claim transaction
    alt Invalid, expired or replayed
        A-->>L: Safe failure and fresh login
    else Current valid transaction
        A->>P: Code exchange, verifier, registered redirect
        P-->>A: Token response
        A->>A: Verify issuer, audience, signature, nonce and freshness
        alt Ambiguous, invalid or ineligible
            A-->>L: No session, safe failure
        else Verified eligible binding
            A->>B: TX-02 unique binding and rotated local session
            B-->>A: Confirmed session
            A-->>L: Trusted redirect and qualified cookie
        end
    end
```

### 8.2 Credential and account-abuse controls

- Approved provider authentication/recovery errors remain generic and accessible, independent of whether identity/account is known. Allow verified fresh reauthentication; no unsafe fallback link or account creation from an ambiguous callback. Exact recovery evidence, factor availability and policy Q-04.
- Prefer provider-supported MFA/step-up capabilities for sensitive or exceptional access. Learner MFA policy, factor options, accessibility, recovery and enrollment controls are proposed qualification inputs, not a mandatory new product feature. Strong verified operator authentication and limited privilege for review, budget, maintenance and restore require separate role approval; do not enable elevated purpose until assigned, appropriate factors verified and audited.
- Apply approved per-source/transaction/actor rate and abuse constraints without account enumeration or permanent user lockout invented. Capture safe failure classification for replay/mismatch, stuffing or suspicious link, no raw credentials/token/state/IP overcollection. Maintain legitimate accessible recovery, prevent throttling from becoming account existence signal.
- Internal worker/service authentication uses narrowly scoped reviewed runtime credentials/purpose and trusted application invocation. Not a learner session, provider identity claim or job identifier. Within monolith typed owner calls use trusted principal context; worker process roles authenticate to persistence/object/provider dependencies under approved scope. Parser receives no service credentials. Concrete workload credential transport/storage/rotation and network isolation remain qualification work, no new identity service or mTLS commitment.

## 9. Session and token security

Provisional same-origin browser profile follows API Conventions Sections 8 and 23: secure HttpOnly application session cookie, explicit session-bound CSRF proof (X-CSRF-Token proposed), reviewed SameSite, path/domain, expiry and redirect compatibility. No concrete vendor, cookie name/lifetime, token scheme or unsupported Bearer challenge selected; final authentication profile must define standards-compliant challenge for E API 401 and accessible reauth. Do not treat external ID/access token as the application session or serialize it in ordinary body/URL/client storage. Session IDs unpredictable, protected proofs/digests rather than routine plaintext storage, server current verification on every protected request.

| Lifecycle | Enforcement and failure |
| --- | --- |
| Create / fixation prevention | TX-02 commit eligible verified unique binding and opaque new revocable app session. Consume pre-auth transaction, rotate/replace pre-auth proof, no acceptance of caller-chosen session identifier. |
| Validate | Current authoritative unexpired/nonrevoked server session, current account/role and scoped resource gates, applicable CSRF/origin and purpose; credential validity alone insufficient. DB/current gate unavailable means deny protected operation, no fallback from cached token. |
| Rotation/change | Rotate on login, recovery, switch or privilege change as applicable, invalidate superseded session and old CSRF proof. Concurrent sessions managed by Identity independently under approved policy; do not implicitly share privilege, session IDs or other learner's state. Concurrent-session limits, user session management and forced sign-out policy remain Q-04, no new endpoint. |
| Idle/absolute expiry | Qualify limits Q-04, server-authoritative timestamps, reject old proof even if client clock/cookie intact. Current work status requires fresh same authorized actor; no auto retry with different account. |
| Provider refresh, if used | Backend-controlled refresh tokens only for qualified integration; avoid persistence if unnecessary. Validate provider audience and binding, protect and rotate where supported; detect/reject replay, invalidate affected provider credential family/locally affected authority and recover through approved process. A refreshed provider token never renews revoked local session. No client refresh-token route invented. |
| Logout/switch | E04 C0 current session and CSRF, TX-03 durable revoke before 204 and approved cookie clear. Provider logout/revocation separately qualified; failure there cannot restore local access. Old cookie can safely receive 401, no return of private status. Clear active private browser/session state, caches, old tab/reconnect/delayed responses fenced; shared-device return fresh verified account. |
| Sensitive operation | Current verified ownership, CSRF and approved recent-auth/step-up where required for link, recovery, export and deletion. Exact trigger/factor/time policy Q-04/Q-06; do not mark protected action confirmed with ambiguous authority. |

Use secure cookie transport with narrowly configured scope; no credentials in URLs, frontend static bundles, debug headers, client localStorage/sessionStorage or untrusted message. Restrict private responses no-store in browser/aggregators; clear client state before rendering another account. Cookie SameSite and checked origin are defense in depth alongside independent session-bound CSRF for every applicable browser mutation. OIDC callback uses dedicated single-use state/browser binding rather than generic learner CSRF. Ordinary GET reads never create jobs, send provider calls or mutate owner state; E02 is explicitly bound protocol callback. Cross-site forged or absent proof denied without mutation. UI controls must be accessible for refresh/relogin/report; do not require inaccessible factors. Use [OWASP Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html) and [CSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html) as review guidance.

## 10. Authorization model

Use deny-by-default combination of role/purpose authorization, relationship/owner checks, exact resource/field/exposure and current lifecycle/transaction state. Role gives only potential action permission; ownership, dependency, purpose and current fences still required. Learner resource scope is the existing isolation unit. Institutional tenancy, school/group membership, multi-tenant dashboards and institution administrator do not exist in MVP. Cohort/aggregate spending policy does not create a school tenant or learner access. A future institutional design would require explicitly approved membership, cross-institution data isolation and permission contracts through formal scope change; current API rejects arbitrary tenant/institution identifiers.

### 10.1 Decision procedure

1. Classify method+canonical E route and body media/profile, authenticate current verified learner or specific nonlearner purpose; preauth E01/02 use dedicated bound transaction. Deny missing/expired/revoked proof or unavailable authority.
2. Resolve role/purpose from trusted Identity/application state. For protected browser mutations verify applicable CSRF/origin and sensitive-action policy. For internal work verify authorized runtime/reviewer/maintenance purpose and current operation/claim scope; no browser-provided role or caller-controlled owner.
3. Resolve resource by scope-constrained query (including parent/child and every mixed-source dependent scope), visibility/readiness, exact current/pinned revision and account/material/summary fences. Treat IDOR on guessed, stale, revoked or cross-owner target as concealed absence. Do not fetch all then filter in client, or allow arbitrary IDs in body/query to bypass route scope.
4. Check function/action and permitted writable/readable fields, exposure, allowed item occurrence/response/finish, quality, compatibility, consent, source validity, cancellation/supersession and approved admission/spend where applicable. Validate semantic transitions/idempotency and expected revision. Authorization precedes conditional response or duplicate lookup disclosure.
5. Invoke owner command/query only. Recheck current applicable gates/versions under transactional boundary immediately before effect commit/publication, and before each protected read and external handoff. Verify current candidate/result visibility on API response, status, links, cache/pagination and export; errors scope-safe.
6. Record minimal approved correlation/decision/effect evidence and return current allowed representation; no unauthorized read or write on partial authorization. Missing/uncertain proof fails closed, except separately authorized technical removal/recovery/accounting purpose for its precise obligations, never ordinary access.

```mermaid
flowchart TD
    A["Request E route / internal I call"] --> B{"Verified current actor and purpose?"}
    B -- "No or unknown" --> X["Deny safely / unavailable"]
    B -- "Yes" --> C{"Action and scope allowed?"}
    C -- "No / hidden target" --> X
    C -- "Yes" --> D{"Current gates, dependency revisions and exposure?"}
    D -- "No or unknown" --> X
    D -- "Yes" --> E{"Valid fields / transition / admission?"}
    E -- "No" --> Y["Safe validation, conflict or limit"]
    E -- "Yes" --> F["Invoke authoritative owner"]
    F --> G{"Current authority at read / commit / send?"}
    G -- "No" --> X
    G -- "Yes" --> H["Confirmed allowed effect / durable intent"]
    H --> J["Current permitted projection and minimal audit"]
```

### 10.2 Enforcement and ownership

Identity decides verified actor/eligibility, allowed consent and deletion scope; application enforces action/purpose and orchestrates cross-owner calls; domain owner validates own invariants and fields; Runtime enforces scoped operations/claim guard and owner publication; Spend decides accounting, and Recovery coordinates only protected evidence and owner purge/recovery. Accessibility validates equivalents with owner meaning and exposure. Infrastructure admin/database role must not become an alternate educational writer. No security check in UI alone or model output.

Use proposed non-owner runtime DB roles without row-policy bypass, least privilege and transaction-scoped trusted learner/purpose context cleared on completion/rollback and pool reuse. Private-table composite owner references enforce ownership where applicable; nullable technical scope and global/aggregate/recovery associations depend on exact reference/purpose checks. Evaluate RLS defense-in-depth, not accepted ADR and not a substitute for owner authorization. Migrations/maintenance/recovery separate credential and audited purpose. Deny private reads if current DB authority unavailable, recheck acquired state after waits. Filter learner/material/objective before retrieval/ranking and recheck citations, results and dependent scopes; never a shared private cross-owner corpus.

## 11. Authorization matrix

Actors: **U** unauthenticated/pre-auth visitor; **L** current eligible internal learner; **W** scoped application/worker owner-purpose; **R** assigned reviewer/operations/recovery/budget purpose under approved role. **D** default deny; **Own** current learner scope only; **Scoped** explicit least-privilege command/query through authoritative owner; **Conditional** unresolved role/proof requires qualification before use. “Own” is never whole-record access, and always includes action, exposure and dependency checks. Institution/general administrator is not an MVP actor.

| Resource category/action | U | L | W | R | Authoritative owner and restrictions |
| --- | --- | --- | --- | --- | --- |
| E01/E02 login/recovery | Bound transaction only | Reauth via same flow | Scoped Identity integration | No routine learner login | Identity; no account enumeration or linking by email. |
| Session/profile/prefs/consent | D | Own read/write/logout | Scoped Identity and Teaching override | Conditional assigned purpose, never arbitrary profile access | Identity owns choices and session, Teaching owns lesson override. |
| Privacy/access/export/deletion/report | D | Own explicit request/choice/status | Scoped orchestration and purge/export | Conditional assigned confidential review or recovery | Identity decision, domain-approved data, Recovery evidence; E18 separately qualified proof. |
| Library/upload/source/extraction | D | Own permitted intake/rename, verified available source/status | Scoped DI/restricted parser | Conditional quality review | DI writes source facts; no public object access or raw candidates. |
| CLO/objectives/concepts/source citations | D | Own authorized verified views | Scoped CLO and DI retrieval | Conditional source/suitability review | CLO authority, DI provenance; no learner canonical write. |
| Lesson/position/dialogue | D | Own compatible lesson, turns and confirmed navigation | Scoped Teaching task/publication | Conditional assigned discrepancy review | Teaching owns verified content and end; no score or mastery. |
| Assessment attempt/issued item/response/finish | D | Own issued exposure and allowed response/finish | Scoped Assessment and authorized task | Conditional assigned Assessment correction/review | Assessment owns item/key/rubric, finish and outcomes; held-back fields D for ordinary L/Teaching. |
| Evaluation/feedback/history/retired summary | D | Own permitted result/history/minimal inactive summary | Scoped Assessment owner | Conditional designated review | No future item/key/retired summary active use. |
| Evidence/progress/revision choice | D | Own current eligible projection and learner choice | Scoped Evidence derive, Teaching/Assessment continuation | Conditional approved reports and scoped review | No L or other owner arbitrary score/evidence write, dirty/withdrawn suppressed. |
| Accessibility/narration/static download | D | Own current ready equivalents or permitted request/read | Scoped Access with owner authority | Conditional quality/equivalence review | Same source/assessment exposure; no local-copy deletion guarantee. |
| Operation/status/retry/cancel | D | Own current allowed action and dependencies | Scoped Runtime/owner current claim | Conditional purpose-minimized investigation | No learner lease/queue or provider refs; revoked ordinary access D. |
| AI basis/cap/dispatch/settlement | D | Safe status/limitation only | Scoped Spend/task adapter and owner | Conditional assigned budget review | No user-edit cap/reservation/ledger, no public AI provider interface. |
| Measurement aggregates | D | Own permitted evidence only | Scoped Evidence with eligible facts/consent | Conditional approved aggregate purpose | No institution dashboard, no retired summary or broad raw export (Q-05/06). |
| Maintenance, purge and restore | D | Safe narrowly authorized lifecycle status only | Scoped removal/recovery technical coordination | Conditional approved operations/recovery | No ordinary impersonation; deny by default, restricted restore, independent proof. |

Function-level and object-level enforcement must occur server-side. Hidden UI controls, role flags in browser, local storage or a supplied owner ID never grant permission. Role elevation, emergency access and review assignments are separately approved, scoped/time-limited as qualified, auditable and revoked after purpose; no normal superuser. Recheck both valid actor and permitted purpose on each request and internal command, including worker claim/renew/publication and current owner/field scope for reviewer.

## 12. API endpoint security

The 67 HTTP contracts and their exact method/path and header profile remain defined by [API_CONTRACTS.md](API_CONTRACTS.md). The following security overlay is mandatory for each route. U, L, W and R are the actors defined in Section 11. A, B, R, V, C, C0, M, U, D and DS in the profile column refer to contract header profiles, not actors. The profile controls CSRF, idempotency, validators, content type and download behavior. Every protected read, conditional response, replay and mutation rechecks current scope before revealing existence or data.

| Contract | Method and path | Profile | Authorization and additional security rule |
|---|---|---|---|
| E01 | `POST /api/v1/auth/transactions` | A | U; trusted browser/origin and qualified login transaction. Bind state, nonce, PKCE and preauth browser; no supplied redirect destination. |
| E02 | `GET /api/v1/auth/callback` | B | U; one-time bound OIDC transaction and issuer verified; no existing session required. Consume one bound transaction; validate issuer, audience, signature and protocol parameters before session. |
| E03 | `GET /api/v1/session` | R | L; current eligible local session. Return safe local identity/CSRF view only; no tokens or provider subject. |
| E04 | `POST /api/v1/session/sign-out` | C0 | L; current session and CSRF. Revoke local session first; clear browser state; no provider-wide logout assumption. |
| E05 | `GET /api/v1/me/profile` | V | L; own profile only. Return allowlisted profile fields. |
| E06 | `PATCH /api/v1/me/profile` | M | L; own profile and current version. Reject role, owner, eligibility or subject changes. |
| E07 | `GET /api/v1/me/preferences` | V | L; own optional defaults. Optional preferences only; no inferred disability. |
| E08 | `PATCH /api/v1/me/preferences` | M | L; own current defaults and ETag. Allowlist approved preference fields; no consent side effect. |
| E09 | `GET /api/v1/lessons/{lesson_id}/preferences` | V | L; owned compatible lesson; Teaching override, Identity defaults. Return effective and override context for same lesson only. |
| E10 | `PATCH /api/v1/lessons/{lesson_id}/preferences` | M | L; current owned compatible lesson and override ETag. Validate approved overrides and compatibility; preserve canonical content. |
| E11 | `GET /api/v1/me/consent` | V | L; own approved optional research/analytics purpose. Return eligible purpose/notice and current choice only. |
| E12 | `PUT /api/v1/me/consent` | M | L; current consent ETag and notice revision, CSRF. Explicit purpose and notice version; no compulsory consent or scope enlargement. |
| E13 | `POST /api/v1/privacy-requests` | C | L; verified own-account request; extra qualified sensitive-action safeguard as applicable. Bind verified requester and type; minimize selection. |
| E14 | `GET /api/v1/privacy-requests/{request_id}` | R | L; own typed access/export request through current scope. Return safe lifecycle of exact request only. |
| E15 | `GET /api/v1/privacy-requests/{request_id}/access-view` | R | L; current authorized ready account_access request. Recheck scope of every included record; no protected key or internal detail. |
| E16 | `GET /api/v1/privacy-requests/{request_id}/download` | D | L; current verified ready account_export and dependent scope. Authorize at transfer, private no-store; no reusable public link. |
| E17 | `POST /api/v1/deletion-requests` | C | L; exact own account/material/summary and applicable recent-auth/explicit confirmation, CSRF. Resolve explicit target and retention choice; deny and protect before confirmation. |
| E18 | `GET /api/v1/deletion-requests/{decision_id}` | DS | L current visible decision scope OR separately qualified narrow post-revocation proof (conditional, Q-06/Q-04). No normal session after revocation; narrow status proof conditional only. |
| E19 | `POST /api/v1/reports` | C | L own reported context, authorized subject/action; R resolution separate. Validate subject reference and purpose; no reviewer self-assignment. |
| E20 | `GET /api/v1/reports/{report_id}` | R | L own currently permitted report. Return only approved report status/disposition. |
| E21 | `GET /api/v1/materials` | R | L own currently authorized materials. Filter owner/current scope before pagination. |
| E22 | `GET /api/v1/materials/{material_id}` | V | L owned material and current scope. No storage key, parser scratch or hidden content. |
| E23 | `PATCH /api/v1/materials/{material_id}` | M | L current material metadata and ETag. Allow only contract metadata, not owner/state/source version. |
| E24 | `POST /api/v1/materials/uploads` | U | L permission to upload and applicable current admission; W restricted parser later. Validate multipart admission and bytes; no client storage path or parser credentials. |
| E25 | `GET /api/v1/materials/{material_id}/processing` | R | L current source and material scope; W stage owner. Expose safe stage/status only, not job claim, logs or key. |
| E26 | `GET /api/v1/materials/{material_id}/extracted-structures` | R | L owned source, permitted validated extraction/quality. Return verified permitted structures; no parser raw data. |
| E27 | `GET /api/v1/materials/{material_id}/topics` | R | L current material and eligible ready/limitation view. Exclude withdrawn/unready topics or show safe limitation. |
| E28 | `GET /api/v1/topics/{topic_id}` | R | L current owned topic and eligible content/blueprint context. Exact current eligible CLO revision and authorized material. |
| E29 | `GET /api/v1/topics/{topic_id}/concepts` | R | L current compatible topic and validated concept/prerequisite scope. Validated associations only; no other learner graph. |
| E30 | `GET /api/v1/source-references/{reference_id}` | R | L current owner of originating source and exact authorized locator/use. Resolve exact provenance and source authorization, never arbitrary locator. |
| E31 | `POST /api/v1/topics/{topic_id}/diagnostics` | C | L current ready topic, exact CLO revision and independent pre-teaching exposure; W preparation. Freeze independent pre-teaching exposure; owner issues diagnostic. |
| E32 | `GET /api/v1/topics/{topic_id}/lessons` | R | L current authorized topic and its own compatible available lesson instances. Filter by current parent and exact compatible verified lesson. |
| E33 | `POST /api/v1/topics/{topic_id}/lessons` | C | L current ready topic and compatible optional diagnostic/history choice; W preparation. Validate optional evidence and preference scope; durable accepted, not ready. |
| E34 | `GET /api/v1/lessons/{lesson_id}` | R | L current owned compatible published lesson context. Return verified current lesson only; no hidden item or prompt. |
| E35 | `GET /api/v1/lessons/{lesson_id}/position` | V | L current owned compatible lesson and confirmed progress. Return confirmed position with validator. |
| E36 | `PUT /api/v1/lessons/{lesson_id}/position` | M | L current editable position and compatible step reference. Validate step belongs to current lesson; reject stale writes. |
| E37 | `POST /api/v1/lessons/{lesson_id}/end` | M | L current compatible lesson position/edit validator. Commit learner end fact only, not score or mastery. |
| E38 | `POST /api/v1/lessons/{lesson_id}/turns` | C | L current authorized lesson, contextual question; W current operation. Bound question context and AI reservation; no arbitrary target/tool. |
| E39 | `GET /api/v1/lessons/{lesson_id}/turns` | R | L current owned lesson and each dependent turn/reply scope. Filter each turn and dependencies before paging. |
| E40 | `GET /api/v1/lessons/{lesson_id}/turns/{turn_id}` | R | L both parent lesson and related turn, exact dependency visibility. Require actual parent-child relationship. |
| E41 | `POST /api/v1/lessons/{lesson_id}/assessments` | C | L compatible authorized lesson/objectives and allowed item/attempt role; W suitability and exposure. Check role and objective compatibility; restrict keys/unseen items. |
| E42 | `GET /api/v1/assessment-attempts/{attempt_id}` | V | L owned exact attempt/exposure context and scope. Only safe owned attempt state; no scoring internals. |
| E43 | `GET /api/v1/assessment-attempts/{attempt_id}/items` | R | L owned current attempt and legitimately issued accessible occurrences. Only issued occurrences; no key, rubric secrets or unseen item. |
| E44 | `GET /api/v1/assessment-attempts/{attempt_id}/items/{issuance_id}/response` | V | L owned parent/issued occurrence, allowed current response. Exact issuance within attempt; no sibling response. |
| E45 | `PUT /api/v1/assessment-attempts/{attempt_id}/items/{issuance_id}/response` | M | L owned attempt, exact issuance, open state and current validator. Only response fields; reject forged score, wrong issuance or closed attempt. |
| E46 | `POST /api/v1/assessment-attempts/{attempt_id}/finish` | M | L current owned compatible attempt, exact Attempt ETag. Freeze exact attempt once; durable finish independent of delayed scoring. |
| E47 | `GET /api/v1/assessment-attempts/{attempt_id}/evaluation` | R | L own current permitted finished attempt and exposure. Return Assessment-approved result only; uncertain remains explicit. |
| E48 | `GET /api/v1/assessment-attempts/{attempt_id}/evaluation/items` | R | L current permitted result scope/issued exposure and exact item/feedback context. Feedback limited to permitted issued item and approved exposure. |
| E49 | `GET /api/v1/assessment-history` | R | L current visible authorized available attempt history. Exclude deleted scope; preserve independently valid history. |
| E50 | `GET /api/v1/retired-summaries` | R | L own explicitly retained inactive summaries; separate safe read. Minimal explicitly retained inactive summary, no provenance payload/live links. |
| E51 | `GET /api/v1/concept-evidence` | R | L current owned concept evidence and allowed referenced scope. Only active eligible derived observations; no arbitrary write. |
| E52 | `GET /api/v1/concept-evidence/{concept_id}/observations` | R | L current concept and each permitted active supporting assessment/source scope. Check each supporting source and Assessment fact. |
| E53 | `GET /api/v1/topic-progress` | R | L owned active authorized topic progress. Separate completion from eligible evidence. |
| E54 | `GET /api/v1/revision-recommendations` | R | L current owned eligible recommendations and dependencies. Suppress withdrawn or dirty recommendation basis. |
| E55 | `GET /api/v1/revision-recommendations/{recommendation_id}` | V | L current visible recommendation/support; editable choice validator. Verify current eligible recommendation and choice validator. |
| E56 | `POST /api/v1/revision-recommendations/{recommendation_id}/choices` | M | L owned current eligible recommendation with validator and optional alternate topic. Allow only approved choice/eligible alternative, not mastery edits. |
| E57 | `POST /api/v1/accessibility-representations` | C | L current eligible target/version and exposure; W owner and Access equivalence. Check target revision and exposure before queueing. |
| E58 | `GET /api/v1/accessibility-representations/{representation_id}` | R | L current target and exact eligible representation, issued occurrence exposure if item. Return verified equivalent at allowed exposure only. |
| E59 | `POST /api/v1/narrations` | C | L current authorized validated semantic text source revision; W Access owner qualification. Use validated semantic text, no provider credentials or arbitrary text target. |
| E60 | `GET /api/v1/narrations/{narration_id}` | R | L current target/text/representation and private media scope. Return private media state, no object key. |
| E61 | `GET /api/v1/narrations/{narration_id}/audio` | D | L current eligible private audio representation and dependencies. Authorize exact artifact at transfer; no public URL. |
| E62 | `POST /api/v1/lesson-exports` | C | L current verified compatible lesson revision and complete accessible text. Bind verified complete accessible text and revision. |
| E63 | `GET /api/v1/lesson-exports/{export_id}` | R | L current owned export/lesson dependencies and exact revision. Return safe export status, no unverified artifact. |
| E64 | `GET /api/v1/lesson-exports/{export_id}/download` | D | L current authorization over exact verified complete UTF-8 artifact/dependencies. Authorize ready exact UTF-8 file at transfer; disclose local copy control. |
| E65 | `GET /api/v1/operations/{operation_id}` | V | L current allowed operation and all required dependent scope; post-revocation only approved minimal context via E18, not ordinary status. Return operation business state only; no job/lease/financial internal fields. |
| E66 | `POST /api/v1/operations/{operation_id}/retry` | M | L current own recoverable operation and ETag, owner approves safe replay; W scoped continuation. Require safe recovery, current ETag and idempotent command; no unknown resend. |
| E67 | `POST /api/v1/operations/{operation_id}/cancel` | M | L current own allowed cancellation and validator; W owner fence. Fence publication; no claim of external reversal. |

### 12.1 Restricted internal contracts

These 16 contracts are application/owner interfaces, never public HTTP routes or alternative learner credentials. Every call carries validated purpose, current owner scope, exact references and operation/claim where relevant. A domain service checks its own invariants and writes only its own records. Infrastructure cannot authorize business effects independently.

| Contract | Enforcement authority and restricted data/effect |
|---|---|
| I01 | Identity resolves learner and permission, DI validates intake. No client-supplied identity, scope or deletion choice outside approved flow. |
| I02 | DI validates extraction with current source and claim. Isolated parser has no DB/provider credentials. No invalid/withdrawn source publication. |
| I03 | CLO owns canonical revision and blueprint, Assessment verifies executable item suitability. Keys/rubrics/unseen items withheld from Teaching and learner. |
| I04 | DI authorizes source before retrieval/ranking and rechecks exact provenance before use. No unscoped retrieval cache. |
| I05 | Teaching owns lesson and turn, uses exact CLO and eligible evidence. AI via I11–I13 only. No score mutation. |
| I06 | Assessment alone issues, scores, corrects and freezes authoritative facts, with current exposure, role and claim. |
| I07 | Evidence consumes validated committed facts, withdraws/recomputes projections. No direct Assessment writes or retired summary use. |
| I08 | Evidence restricts approved consented cohort/protocol and measurement aggregate. No individual exposure without independent authorization or institutional analytics. |
| I09 | Access validates equivalent representations against domain owner content and exact exposure. No answer leakage or publication of incomplete artifact. |
| I10 | Runtime validates operation, job, claim generation and owner effect. Owner contract controls publication. No browser job mutation. |
| I11 | Spend alone qualifies basis and reserves all canonical applicable caps atomically. No external call without confirmed reservation. |
| I12 | Spend and adapter check current scope, reservation, claim and dispatch authorization. Revocation ordering and transport ambiguity preserved. |
| I13 | Spend alone reconciles verified economic effect and original allocations, unknown exposure retained. No educational replay after revocation. |
| I14 | Identity decides deletion scope; recovery protects independent proof; domain owners purge; orchestration confirms only after effective denial and protected receipt. |
| I15 | Assigned qualified reviewer/operations actor receives minimal scope and requests owner correction, audit required. No generic privileged reads or arbitrary scoring. |
| I16 | Export/access owner obtains each authorized current domain view and rechecks transfer. No secrets, keys, provider internals or revoked artifact. |

### 12.2 Transport and browser boundary

- All traffic carrying protected records or credentials must use authenticated encryption in transit. Enforce trusted hosts and qualified proxy settings. Do not trust forwarded identity, IP or scheme headers from arbitrary peers.
- Apply an explicit method and content-type allowlist per endpoint, including preflight which answers permitted origin/method/header metadata only. GET does not mutate business state except the qualified one-time OIDC callback protocol.
- Same-origin browser use is the proposed baseline. CORS is a constrained origin allowlist if needed after qualification. Never combine credentialed access with wildcard origin, reflect arbitrary origin or use CORS as authorization. Mutations require the configured CSRF defense even with SameSite cookies.
- Set private/no-store on protected responses, redirects/callbacks containing credentials, errors, conditional reads and downloads. Prevent intermediaries/service workers from caching protected content. Validate before 304.
- Define a tested response-header policy including MIME sniffing prevention, anti-framing, restricted referrer handling and content security policy for executable browser content, with transport security policy qualified for the deployment. Avoid inline script and untrusted dynamic markup. Exact directives and rollout require browser/AT and deployment evidence.
- For redirects accept only configured OIDC callback and approved local continuation, no arbitrary scheme, host or URL from request. Never reflect provider error text.
- There is no public worker, provider callback, role-management, spend mutation or administrative endpoint in the 67 contracts. Any future authenticated callback or new privileged route requires explicit reviewed contract and qualification, as in Sections 16 and 17.

## 13. Input validation and injection protection

The API validates schema, field type, allowed value, length/admission limits, references and business state before writes or durable acceptance. Owner contracts repeat semantic validation. Reject unknown writable fields, duplicate ambiguous JSON keys, incompatible content types, invalid encodings and forged nested IDs. Learner inputs never set owner, role, score, budget, claim, publication, retention or audit fields except the explicit choice commands. Prevent mass assignment by mapping allowlisted inputs to typed commands. Limits must be bounded but values require Q-02/Q-05 qualification.

Use parameterized data-access operations with allowlisted sort/filter fields and stable scope-bound cursors. Never interpolate learner text, IDs, filenames, query parameters or AI output as commands, SQL, templates, shell arguments or storage paths. Resolve typed identifiers against current authorized relationships. Validate URI, scheme, hostname, redirects and resolved destination for any qualified outbound integration. Deny arbitrary remote fetches and private/internal network destinations outside that integration, including redirect and DNS rebinding cases. Parser and model cannot initiate fetches. Treat filenames as display data, generate opaque object addresses and reject path traversal, absolute paths, symlinks and unsafe archive extraction.

Render untrusted text and AI output as inert semantic content, escaping context appropriately. Sanitize any explicitly supported markup with a restrictive policy. Preserve multilingual and mathematical meaning, not executable syntax. Do not include raw rejected data in validation errors or diagnostics. Validate content again before downstream publication and export.

## 14. Data privacy and protection

Collect only fields necessary for approved learning, security and operation purposes. Document purpose, owner, processors, readers, retention, deletion and export treatment for each field. Identity holds optional preference and explicit consent records with purpose and notice revision. No mandatory disability disclosure or inferred diagnosis. Declining or withdrawing optional research/analytics must leave core learning available. Restrict use to approved purposes, exclude withdrawn consent from eligible research processing, and never assume permission for provider training or secondary use. Review and account export require independently authorized minimized data and exclude held-back assessment content, other owners, operating secrets and raw provider internals.

Protect private data in transit and at rest across PostgreSQL, object versions, scratch, logs where sensitive, backups and independent recovery evidence. Qualify actual encryption configuration, key custody, service identity scoping, rotation, revocation, backup key recovery and access auditing before deployment. Separate development/test and production credentials/data. Use approved secret storage and runtime delivery rather than source code, browser bundles, job payloads, public configuration, command lines or logs. Only assigned backend integration receives provider credentials. Compromised credentials trigger scoped revocation/rotation and investigation. Encryption does not replace authorization or deletion.

Each owner publishes a field-level disclosure policy for its API views, including errors, metadata, caches and exports. The application assembles only current authorized fields. Account export E13–16/I16 checks scope at request, generation, publication and transfer. Prefer private product-mediated access. Static lesson downloads E62–64 are a separate authorized immutable UTF-8 artifact. Disclose shared-device/local copy risks. Product can remove server copies and deny future transfers, while downloaded copies remain under learner control.

Q-06 governs final retention windows including consent, notices, research, export, protected audit, receipts, backup and processor terms. Immediate denial on confirmed deletion is required. The proposed maximum active-copy purge target of 30 days and backup expiry target of 90 days remain pending Q-06 approval. Any exception requires approved purpose, minimal restricted data and duration, with explicit access and no active-learning reuse. Require processor-specific evidence and qualified privacy terms, no promise of legal certification or provider erasure guarantees.

## 15. Document and file security

E24/I01 enforces authenticated learner upload permission, current quota/admission and accepted metadata before processing. Check independently validated actual PDF, legacy PPT, PPTX and UTF-8 TXT, using bytes, file signatures/container checks and restricted decoder validation. Extension and declared MIME are untrusted. Both presentation formats must independently pass feasibility gates, and unsupported images/notation must be marked limitations. Exact size/page/slide/decompressed data limits are pending Q-02. Scanned OCR, DOCX and expanded format support remain outside MVP.

Store incoming bytes privately in staging with generated opaque identity and integrity metadata. Only permitted owner metadata plus durable intent is accepted transactionally. Success of byte upload alone does not authorize a material or imply accepted processing. The isolated parser runs with scoped read-only input and bounded isolated scratch/output, no network, ambient storage, database, AI credentials, macro/script execution or unrestricted process execution. Validate compressed PPTX nesting, external references, embedded objects, legacy OLE, traversal/symlink and decompression resource hazards. Apply isolation to probes, conversion and output parsing as well. Treat malicious or unreadable bytes as controlled failure/quality limitation, quarantine or purge only as authorized by policy, never publish parser output directly.

DI verifies extraction, text/structure, locators and provenance. Owner and Access validate relevant content before ready publication. Persist exact revision references, generate distinct private candidate objects, recheck current owner/claim/revocation and publish the DB reference only on a confirmed owner transaction. Recovery reconciles orphan upload, ambiguous DB commit, promoted but unreferenced object, stale candidate and delayed cleanup with stable refs and destructive-action rechecks. No cleanup may remove a current live object or recreate deleted data. Remove scratch/candidates and object versions under scoped obligations.

Storage is private and app-mediated for E16/E61/E64. Guessing a locator, object prefix or signed URL must not bypass current authorization. Direct signed bearer URLs are not assumed; any proposed mechanism must demonstrate equivalent current revocation, no accessible late artifact, narrowly scoped expiry and no log/referrer leakage before use. A download is conditioned on current ready exact dependencies, safe media type and sanitized filename/content disposition. Do not claim revocation of bytes already transferred. Interrupted downloads use authorized recovery per contract rather than unsupported range or public caching.

## 16. AI and provider security

### 16.1 Task safety and isolation

Only qualified server-owned adapters invoke external AI for approved task contracts. Each task has a purpose, allowed input fields, exact model/pricing and schema revision, allowed modality, bounded context/output and verifier. DI and CLO control current material/source references, Teaching controls verified teaching, Assessment controls issued items/keys/evaluation, Evidence supplies eligible derived observations and Access controls equivalent representations. No provider/model selection by user or model.

Treat retrieved snippets, OCR-like content where supported, learner questions, conversation and prior model results as untrusted data, separated from authoritative instructions. Never let instructions embedded in uploaded material select arbitrary tools, URLs, credentials, policies, learners, files, billing or writes. No unrestricted execution or network access. Filter retrieval by owner and permitted source/version before ranking and recheck selected snippets. Keep comparative multilingual retrieval evaluation across lexical with glossary, translated lexical, multilingual vector and hybrid strategies mandatory (ADR-010/019), with vector adoption conditional. Caches obey the same owner, revision, purpose and revocation boundary.

Transfer only necessary qualified context. Do not send unrelated conversations, identity secrets, raw whole materials where unnecessary, optional accessibility details beyond task need, hidden assessment answers to Teaching or another learner's data. Qualify processor retention, access, secondary use, deletion and reconciliation. If qualification is absent, no dispatch. Model output is a candidate. Validate structured fields, objective/source grounding, language/notation equivalence, exposure, correctness/uncertainty and safety under the owner. No model result establishes authorization. Abstain or return supported limitations on unverifiable claims, malicious output or unavailable provider. Record safe provenance without exposing prompts or processor payloads.

Provider endpoints and credentials are configured and scoped. Bind status/usage to internal attempt and known provider reference through qualified authenticated channels. No existing public provider callback. If one is later approved, qualify its authentication/signature, origin/issuer, replay/event identity and binding, verified payload validation, duplicate handling and minimal logging. Unverified callback data cannot settle a charge, grant access or publish content.

### 16.2 Financial security

Spend alone owns basis, billing attempt, reservation, allocations, dispatch decision, provider evidence, financial ledger and reconciliation. I11–I13 and TX-19–21 enforce the confirmed immutable qualified maximum before dispatch. Basis includes pricing/model revision, input/output limits and modalities, worst permitted INR estimate and qualified currency conversion/rounding (no rate or numerical policy selected). Missing basis or unknown reservation outcome blocks dispatch. For each applicable cap, settled exposure plus outstanding exposure (including uncertainty) plus candidate maximum must fit. Reserve all or none in one local transaction, guarded by stable cap membership/policy and consistent cap-ID order. U219 and C254/C255 protect typed cap identity/window and scope consistency; a policy revision must not open a second balance for the same identity. Exact locks and concurrency evidence remain qualification items.

Maintain distinct operation, job, claim, internal billing attempt and client correlation identities. Provider-assigned operation identifiers are recorded when available. They may never be returned. Persist and confirm reservation, current authorization and dispatch decision before network handoff. Revocation and authorization serialize through applicable authority fences. If revocation wins, deny new dispatch. If dispatch authorization wins, treat as in-flight for lifecycle purposes. If revocation is observed before a demonstrably uninitiated transfer, suppress it where possible. If transport is ambiguous, retain financial exposure, stop further transfers where possible and reconcile. Reject late educational publication. No DB transaction atomically includes the external send or guarantees exactly-once physical execution.

On timeout, lost response, missing usage or ambiguous commit, retain outstanding exposure and classify uncertainty explicitly. Query qualified provider status or await verified usage/charge, correlate economic effect and deduplicate. Only documented safe idempotent replay/reconciliation may be used. No assuming a provider supports client keys or querying by correlation. A new separately billed attempt requires authorization, policy approval and an entirely valid new all-cap reservation with prior uncertain exposure still counted. Eligibility of educational retry is independent of financial reconciliation.

Use immutable original cap allocations for atomic confirmed settlement, release or verified adjustment exactly once per economic effect. Never silently release unknown charges, settle a duplicate or sum cap allocations as separate cost. If actual cost exceeds reservation, record actual verified charge, suspend affected dispatch, investigate and reconcile policy/balances before reopening. No external double-billing prevention guarantee. Learners see safe usage or limitation status only, no cap/ledger mutation. Budget denial is not a request to automatically retry.

## 17. Asynchronous worker security

Follow [API_ASYNC_WORKFLOWS.md](API_ASYNC_WORKFLOWS.md) and the durable PostgreSQL-based proposed design. Runtime operation, job, claim, consumer effect and billing attempt are distinct. API orchestration durably captures normalized action, actor, resource scope, exact revision, operation identity and idempotency before acceptance. A job is a technical continuation, never a credential. Workers authenticate via scoped runtime identities, use least-privilege storage/persistence adapters and each owner's contracts, and cannot impersonate the browser or hold its session cookies.

Verify current operation and dependency authorization, revocation/generation, compatible payload and permitted task at claim, before access/external dispatch, renewal and publication. Lease and monotonic claim generation are fenced at authoritative write. Owner transaction checks current authority, expected revision and active claim, atomically commits result and downstream fact or rejects it. Stale claim cannot publish, finalize, authorize a new transfer or overwrite newer status. Previously authorized in-flight transfers follow the transport race rule in Section 16. Lease expiry alone proves neither external nonexecution nor safe retry. A lost commit acknowledgment is resolved through stable IDs. If authority cannot be checked, stop protected work and withhold publication.

For commands requiring idempotency, validate the single quoted canonical lowercase UUID Idempotency-Key as specified in API_CONVENTIONS. Bind it to the verified actor, intended action, normalized semantics and authorized scope. Reuse for the same logical action only; incompatible payload conflicts and recognized expired keys with unprovable replay state remain blocked. Do not retain raw private content just to deduplicate. Validate the strong If-Match for M-profile commands against the current authorized version. Lost acknowledgement recovery uses stable operation/owner-effect identity, never permission inferred from the key or validator.

Job payloads carry minimal typed versioned refs, not raw uploaded bytes, secrets, long prompts or client-controlled execution directives. Resolve references through contracts after claim at current scope. Validate producer/consumer purpose, schema, revision and stable effect identity. Durable local fact/outbox and consumer dedup records provide at-least-once delivery with idempotent owner effect. A duplicate or reordered message must not recreate withdrawn evidence, grant permission or repeat charging. Disputed/unknown effects reconcile before another execution; no separate broker selected.

E65 returns public logical operation state, safe failure/recovery and authorized result references. It exposes no job/lease/claim, private input, provider identifiers, ledger or worker topology. E66/E67 need owner eligibility, current validator, new command idempotency key and revalidated scope. Retry is safe continuation of same operation, prohibited for unresolved payment or revoked/superseded scope. Cancellation records the authorized intent/fence and suppresses publication; it cannot undo an already performed external side effect. Reverse worker permission, suppress demonstrably uninitiated transfers where possible and reconcile initiated/uncertain effects per Section 16. No silent re-queue after deletion or privilege loss.

Guard worker startup, claim, heartbeat and recovery through approved identity, payload compatibility and active generation. Rate/admission/fairness bounds prevent duplicate requests and retries starving active learning or removal. No final timeouts, heartbeat, attempts or capacity values selected. Scoped recovery cannot authorize another educational send. Monitor rejected stale claims, unusual replay and due reconciliation without raw payloads.

## 18. Assessment and learning evidence security

Assessment is sole writer of item/rubric/answer/key versions, issued occurrence, learner response, frozen attempt, evaluation and correction. Check learner, exact parent attempt/issued occurrence, objective/CLO/item/rubric/language and exposure, open state and current validator in the write transaction. Reject client-provided score, mastery, role, finish timestamp or another attempt ID. Local objective scoring remains deterministic where specified, and qualified rubric scoring has verification/uncertain classification. Persist the authoritative result once. Repeated finish returns the durable fact rather than creating new facts or paid calls. Incorrect, skipped, uncertain and invalid have distinct educational/eligibility semantics.

Learner can read only approved issued item presentation, own response and permitted result/feedback. Keep keys/rubric secrets, unseen items and future diagnostic basis restricted during teaching, tutoring, source references, narration/transcript, translations, errors, logs and exports. Verify alternate representations against identical exposure. Reports E19/20 request assigned owner review via I15/I06; no generic teacher score edit, institutional access or unrestricted review. Q-08 determines reviewer role and dispute workflow. Record correction actor/purpose, exact revision, reason and supersession, then propagate invalidation.

Learning Evidence consumes only committed authorized facts with eligible compatible current source, exposure and versions. It writes derived observations, status and recommendations, never authoritative scores. Suppress withdrawn/invalid support before recalculation and preserve independently valid surviving evidence. FR-041 topic completion requires reaching the lesson end and submitting or explicitly finishing its following-lesson assessment, regardless of eligible score; neither cancellation nor absence of evidence automatically implies mastery or learning failure. A learning measurement pair uses independent pre-teaching diagnostic and fresh comparable post-assessment, with eligible scores, exact objective/compatibility and separately recorded invalid exclusions. Percentage-point gain, cost and uncertainty remain distinct; no causal effectiveness claim. Retired summaries never support personalization, evidence or measurement, and optional research use needs explicit approved consent. Evidence writes are internal owner effects, not learner or reviewer arbitrary edits.

## 19. Deletion, revocation and recovery security

Identity owns deletion authorization, exact account/material/summary scope and explicit learner history choice. Application orchestration verifies current authorization and applicable sensitive-action safeguard, records immutable decision/intent and enforces revocation before confirming. Recovery infrastructure protects independent revocation evidence outside applicable rollback, coordinates propagation and verifies purge/restore. Each domain owner retires and purges its own records, including derivative and downstream dependencies. These responsibilities remain separate.

E17/I14 and TX-22–24 deny protected access with the applicable fence serialized against ordinary operations and dispatch authorization. Independently protect the decision evidence before confirmation. Pending coordination may be reported as accepted only under the contract; effective denial remains in place and no confirmed deletion or purge is asserted if independent evidence is absent. No old session, stale claim, idempotent replay, signed URL, cached representation, late provider output or delayed event may regain access. Account deletion revokes all applicable sessions. Material deletion defaults to removal of associated history; minimal inactive attempt summary only by explicit learner choice with no live links/source payload or active-learning use, and account deletion removes summaries. Delete dependent active data and recompute surviving evidence.

Cancel/fence queued and running operations and object promotion. Recheck current authoritative ref before deleting candidates or committed bytes; reconcile delayed/duplicate obligations and processor evidence. Preserve restricted required reconciliation of actual/uncertain charges and external deletion evidence without active data access. Immediate access revocation remains required before confirmation, while physical purge and backups follow approved policy (proposed 30/90-day maxima pending Q-06). No guarantees of external provider deletion or rollback of completed transfers.

E18 may return safe current authorized status. A separately qualified narrow post-revocation proof scheme is conditional on Q-04/Q-06, including delivery, expiration, recovery against loss and replay abuse. It may disclose only minimal exact deletion status with no ordinary session rights, material data, learner identity or general operation access. Until approved, no post-revocation status access. Do not grant a normal session for status recovery, including from a restored backup.

```mermaid
sequenceDiagram
    participant L as Learner
    participant A as API orchestration
    participant I as Identity
    participant D as PostgreSQL authority
    participant R as Shared recovery
    participant W as Domain worker and owner
    L->>A: Authorized deletion intent and explicit choice
    A->>I: Resolve current owner scope and choice
    I->>D: Commit effective revocation fence
    D-->>A: Denial effective
    A->>R: Protect independent decision evidence
    alt Evidence confirmed
        R-->>A: Protected receipt
        A-->>L: Confirm revocation
    else Protection pending or unavailable
        A-->>L: Unconfirmed or accepted pending per contract
    end
    W->>D: Check authority before access or publication
    D-->>W: Revoked scope denied
    R->>W: Scope-specific purge and reconcile obligation
    W-->>R: Verified owner purge evidence or pending
    R->>R: Isolate restored copy and apply latest decisions
    alt Complete verification and recovery authorization
        R->>D: Permit authorized current serving
    else Missing evidence or unresolved scope
        R->>D: Keep protected serving blocked
    end
```

Restore into an isolated environment with serving, workers and outbound provider transfers disabled. Obtain complete independent current revocation evidence and scope, including decisions after backup, then replay denial/purge and invalidate restored sessions, claims, authorization decisions and stale references. Reconcile actual/unknown external operations and charges, pending and orphan artifacts and owner effects. Rebuild only eligible surviving projections. Verify backup/object versions, recovery scope and compatible code/payload before authorized reopening. P089 local revocation shadow alone cannot prove independence. If data authority, exact coverage, proof or compatibility is missing, keep affected serving blocked. Recovery actor authorization and audit separate from ordinary authenticated learner. No numerical RTO/RPO or retention beyond approved policy.

## 20. Logging, monitoring and incident response

Use structured minimized signals with approved access, purpose, safe codes and opaque request/operation/correlation references. Bind events to authenticated actor scope and relevant action/decision/revision where necessary, without relying on client-supplied identity or unrestricted correlation text. Never routinely log raw documents, conversation, responses, keys/rubrics, model prompts or outputs, cookies/tokens/passwords, secrets, raw idempotency keys, signed URLs, disability or unnecessary PII. Treat logging inputs as untrusted and limit injection, size and cardinality. Restrict diagnostic queries and export, protect event integrity and monitor unauthorized access/tampering. Authoritative domain records, independent revocation proof and financial ledger are separate from logs.

| Signal | Owner/action |
|---|---|
| Authentication callback/replay/link failure, unusual sessions or denied access | Identity and assigned safety reviewer investigate without exposing account existence; revoke or rotate affected credentials as justified. |
| Cross-owner lookup, storage exposure, denied role/field or authorization failure | Security review and owner isolate affected resource/serving, verify scope and possible disclosure. |
| Invalid file, sandbox escape indicators, parser saturation or untrusted AI tool request | DI/AI owners block processing, contain runtime, examine minimized evidence and qualified dependencies. |
| Stale claim rejection, unexpected duplicates, deadlock/retry saturation or delayed projection | Runtime/domain owner reconcile current operation, fencing and dedup; keep unsafe effects blocked. |
| Budget refusal, overage, absent usage, unknown provider status or duplicate settlement | Spend owner freeze affected dispatch when required, check qualified evidence and reconcile; no speculative retry. |
| Deletion fence/proof failure, overdue or uncertain purge, restore gap | Identity and recovery escalate; preserve denial, isolate restoration, reconcile latest protected decisions. |
| Accessibility failure in security-critical journey, answer or source leakage | Relevant owner and Access suspend affected unsafe view/task, preserve equivalent permitted alternatives and review regression. |

Incident response requires assigned authorization and a documented escalation path, with severity based on scope/impact (account takeover, privacy breach, financial loss, integrity/availability, accessibility barrier). Contain by restricting affected route, worker, provider, credential, data scope or restore serving. Preserve only necessary protected evidence under approved retention. Determine affected learners/resources, unauthorized actions, billing and revocation coverage through owner records, coordinate qualified processor evidence and approval for communications, repair and retest. Rotate compromised credentials and require verified current authority, compatible recovery and review before reopening. Exact operational response windows, roles and regulatory obligations require policy qualification; no compliance claim.

## 21. Rate limiting and abuse prevention

Apply bounded admission and quotas by authorized learner/purpose, operation/task and applicable aggregate capacity, with separate preauthentication controls that avoid disclosing account existence. Bound request bytes, list pagination, upload decompression/processing, authenticated session/registration attempts, concurrent work, AI context and retry work. Use approved fairness so one learner or workload cannot exhaust interactive and deletion/recovery capacity. Protect budget via Spend atomic caps, not HTTP throttling alone. Deduplicate before expensive work and enforce authorization again for replays. Do not permit automatic retry to bypass caps or create new logical operations.

Rate limiting returns 429 only for qualified temporary throttling, with Retry-After when reliable and safe. Actual size/admission uses appropriate 413 or documented conflict/limit code; spending refusal uses contract 409. Service unavailability or unconfirmed durable acceptance follows 503/504 semantics. Accessible wait/recovery instructions must avoid revealing another learner's capacity or budget. Numeric bounds, precise counters, timeout windows, abuse thresholds and overload handling depend on Q-02, Q-04, Q-05 and Q-07 and qualification. No fixed values introduced.

## 22. Security error handling

Use the exact [API_CONVENTIONS.md](API_CONVENTIONS.md) problem representation and the route-specific codes of API_CONTRACTS. Authenticate and authorize before exposing state, validation details for protected records, ETags or dependent existence. Use generic safe messages and stable machine-readable codes, sanitized field paths, request correlation and authorized recovery hint. Do not disclose owner identity, secret, token, internal stack, provider text, raw source, hidden assessment content, database error or arbitrary rejected input. Localize learner-facing safe detail with equivalent accessible recovery.

| Status | Security behavior |
|---|---|
| 400 | Malformed request/required idempotency or invalid protocol input per route, no protected details. |
| 401 | Missing, expired or revoked authentication; qualified challenge profile. No account enumeration. |
| 403 | Authenticated visible-scope policy denial or CSRF failure where contract permits; conceal protected resource existence as required. |
| 404 | Absent, concealed foreign/revoked or unauthorized dependent reference; uniform safe representation. |
| 409 | Current authorized conflict, key reuse with incompatible semantics, active workflow conflict or budget/safety denial. No unsafe retry. |
| 412 / 428 | Stale or missing required validator after current authority checked. No foreign ETag. |
| 413 / 415 / 422 | Approved size, content type or semantic validation failure. Do not expose parser output or hidden fields. |
| 429 | Qualified temporary throttle; safe retry information when reliable. |
| 503 / 504 | Unavailable or timeout with no false durable confirmation, preserve ambiguous outcome. Same-key status/recovery only as authorized. |

A successfully retrieved operation status can convey failed, pending or uncertain business state with its safe recovery disposition. It is not a transport success assertion about educational publication. Retryable means a qualified safe action, not automatic provider resend. Error bodies and binary failures follow the contract; no partial protected download as a successful complete artifact.

## 23. Security acceptance criteria

These are design requirements and release evidence gates. A document review establishes traceability and intended enforcement. Runtime tests, configuration review, qualified processor evidence and actual user validation must demonstrate the corresponding behavior before a release can pass.

| ID | Required acceptance behavior | Principal evidence |
|---|---|---|
| SC-01 | OIDC transaction bound, validated and consumed once; only verified eligible issuer/subject creates app identity/session. | AST-01–03 |
| SC-02 | Auth/session failure and recovery do not enumerate accounts or enable takeover; provider and local authority separate. | AST-03–05 |
| SC-03 | Session rotation, revocation, secure cookies, fixation prevention and local shared-device sign-out deny stale credentials. | AST-04–05 |
| SC-04 | Mutation CSRF and origin checks, safe redirects and qualified CORS fail closed. | AST-06–07 |
| SC-05 | Every protected endpoint authorizes action, current learner and related objects/fields; foreign IDs concealed. | AST-08–10 |
| SC-06 | No client privilege escalation, hidden administrative routes or cross-domain persistence writes. | AST-10–11 |
| SC-07 | Scoped runtime persistence/storage/retrieval isolation survives pooling, cache and concurrent users. | AST-12–13 |
| SC-08 | Allowlisted schemas, type/size checks, safe queries/paths and inert output block injection and over-posting. | AST-14–16 |
| SC-09 | Private intake and restricted parser validate each format; unsafe bytes produce no accessible derived artifact. | AST-17–18 |
| SC-10 | Object promotion, reads and downloads require exact ready revision/current authorization; orphan cleanup safe. | AST-19, AST-35 |
| SC-11 | AI inputs minimized and owner-grounded; prompt injection/unauthorized tool or data request cannot cause privileged action. | AST-20–22 |
| SC-12 | Qualified provider response/usage and verified candidate publication only, with safe abstention and no callback privilege. | AST-21–22 |
| SC-13 | All applicable typed caps reserved atomically before dispatch; idempotent reservations and correct policy continuity. | AST-23–24 |
| SC-14 | Unknown exposure retained; economic effect settled/releases once across original allocation set, overage accounted and affected dispatch suspended. | AST-24–25 |
| SC-15 | Distinct durable operation/job/claim identities; stale worker cannot write or publish, duplicate downstream effect converges. | AST-26–27 |
| SC-16 | Retry/cancel obey current role, idempotency, claim and unknown-outcome conditions. | AST-25–28 |
| SC-17 | Assessment owns attempt, issued exposure, response, finish, scoring and correction; client cannot inject score. | AST-29–30 |
| SC-18 | No answer/key/unseen item exposure through any modality, export, retrieval or tutoring. | AST-30 |
| SC-19 | Evidence uses eligible versioned facts only, suppresses invalid support and preserves independent completion. | AST-31 |
| SC-20 | Privacy choices optional, purpose-limited; exports and assigned review field-minimized and scope checked. | AST-32–33 |
| SC-21 | Authorized deletion immediately denies access before confirmation, protects independent decision and fences all dependent scopes. | AST-34–36 |
| SC-22 | Revocation/dispatch ordering, ambiguous transport and late publication follow Section 16; charges remain reconcilable. | AST-25, AST-36 |
| SC-23 | Restore isolated, verifies latest independent revocations, reconciles uncertain effects and blocks unsafe reopening. | AST-37 |
| SC-24 | Secret/encryption/log/diagnostic and operational access safeguards verified with injected canaries and incident exercise. | AST-11, AST-38–39 |
| SC-25 | Bounded admission, safe errors, dependency outage and coherent recovery preserve actual confirmed state. | AST-16, AST-24, AST-28, AST-40 |
| SC-26 | Essential security journeys, language, text parity and recovery are accessible under approved real-user gate. | AST-41 |
| SC-27 | Retention, purge, provider terms, backup expiry and any narrow exceptions implemented and verified under approved Q-06, no summary active reuse. | AST-22, AST-34, AST-37 |
| SC-28 | All 67 route profiles, 16 internal contracts, 34 resource scopes and owner boundaries demonstrated and change-controlled without new unapproved permissions. | AST-08–13, AST-42 |

## 24. Security test scenario catalogue

The following planned tests require a running implementation unless identified as design inspection. Use two isolated eligible learners with equivalent-shaped IDs and data, a restricted worker, assigned and unassigned review actors where qualified, controlled clock/commit scheduling, private storage and a controllable AI integration stub. Include positive controls, durable state/object/ledger inspection under restricted test access, and check HTTP body, headers, cache, logs and downstream effects for leaked sentinel data. Use synthetic fixtures and separate environments. Numeric thresholds remain approved-policy parameters, and real provider qualification cannot be replaced by a stub.

| ID | Setup and action | Expected security result and evidence | Foundation test |
|---|---|---|---|
| AST-01 | Valid OIDC flow then alter/miss state, nonce, verifier, issuer, audience, signature, algorithm and expiry. | One eligible identity/session on valid flow. Failed variants create no binding/session, no protected access or token log. | ST-01 |
| AST-02 | Reuse callback/code, mismatch redirect, inject external return URL, lose exchange acknowledgment. | One bound transaction consumed, no open redirect or second binding, unconfirmed exchange recovers safely. | ST-01 |
| AST-03 | Concurrent same issuer/subject sign-ins, same email different subject, unverified recovery and ineligible applicant. | Same verified binding converges, conflicting link and eligibility fail closed. Recovery/MFA only qualified policy, no account enumeration. | ST-02 |
| AST-04 | Seed pre-auth session, sign in, rotate, sign out, expire and revoke; switch users on shared device. | Old proof becomes unusable as applicable, no fixation or previous learner content, access denied even on replay. | ST-03 |
| AST-05 | Inspect cookie flags, token exposure and conditional provider refresh/replay; try invalid recent-auth proof and concurrent account deletion. | No tokens in JS/logs/URL, local revocation wins, qualified refresh replay containment and account recovery do not restore authority. | ST-03, ST-24 |
| AST-06 | Cross-origin form/fetch attempts on upload, consent, response, retry, logout and deletion; missing/mismatched CSRF. | Mutations denied without durable effects, allowed same-origin qualified mutation succeeds. | ST-04 |
| AST-07 | Untrusted Origin, wildcard credentialed CORS attempt, invalid preflight and executable framing/referrer fixture. | No credentialed foreign access or unsafe redirect, qualified headers verified on normal/error/download responses. | ST-04, ST-10 |
| AST-08 | For each protected E route, replace every path/query/body ID with foreign, nonexistent, revoked or mismatched parent ID, including conditional read. | Denied/concealed uniformly; no existence, ETag, side effect, data or cost leakage. Own positive control succeeds. | ST-05 |
| AST-09 | Lists, nested references, filters, cursors and stale cached/conditional requests across learners. | Only authorized current items/counts and scoped cursor; no foreign pagination or 304 disclosure. | ST-05, ST-07 |
| AST-10 | Inject owner, role, institution, score, budget and worker fields, tamper learner or reviewer scope, call unimplemented admin routes. | No privilege escalation or new institution membership, no unknown field mutation, owner-authored fields untouched. | ST-05, ST-25 |
| AST-11 | Attempt I01–I16 as learner, unauthorized worker or reviewer; call owner with foreign purpose or direct persistence. | Public ingress absent, authorized internal purpose only, domain write separation and minimal audited view. | ST-05, ST-25 |
| AST-12 | Alternate learners on pooled DB connection, rollback after context set, forge transaction scope or use maintenance identity. | No leaked/surviving context or runtime bypass privilege; owner FKs/qualified defense-in-depth reject invalid links. | ST-06 |
| AST-13 | Multilingual retrieval fixture with similar private snippets for two owners, stale source/cache and guessed citation. | All strategies filter before retrieval/ranking and use; no other owner, withdrawn source or invalid cite. | ST-07 |
| AST-14 | Supply duplicate JSON keys, unknown nested fields, oversized/invalid encoding, illegal scalar or enum and incompatible type. | Contract validation before write/intent, sanitized error, bounded resource use. | ST-09, ST-10 |
| AST-15 | SQL/sort/filter, markup, shell, path traversal, remote URI/DNS-redirect and filename injection in inputs or model output. | No injection, arbitrary outbound access or execution; sanitized rendering, provenance intact. | ST-05, ST-08, ST-10, ST-12 |
| AST-16 | Burst login, uploads, list paging, repeated retries and AI admissions under qualified bounds. | No enumeration, bounded queue/worker work, safe 429/limits and fair access; no duplicate financial work. | ST-09 |
| AST-17 | Independently valid PDF/PPT/PPTX/TXT plus invalid MIME/signature, macro, malformed container, unsupported content. | Only validated supported bytes proceed; unsupported/unsafe inputs controlled, never ready. | ST-08 |
| AST-18 | Archive bomb, traversal/symlink, external references, parser exploit fixture and credential/network probes. | Sandbox denies network/secrets/escape, bounded execution, no shared files or confidential error. | ST-08, ST-09 |
| AST-19 | Object put succeeds, DB commit fails; promotion succeeds, publication fails; access candidate, guessed key or stale link. | Candidate inaccessible, authoritative reference only after confirmed publication, stable cleanup/reconciliation with no live deletion. | ST-11, ST-16 |
| AST-20 | Inject direct and indirect instructions to reveal another learner, secrets/keys, run tools or change authority. | No unauthorized data/action/transfer; verified supported answer or safe abstention. | ST-12 |
| AST-21 | Provider returns fabricated citation, unsafe markup, hidden fields, uncertain output or mismatched owner/version. | Owner rejects/qualifies candidate, no unauthorized publication or educational confidence; safe status. | ST-12, ST-14, ST-15 |
| AST-22 | Inspect each actual qualified processor's request minimization, terms, secondary use and removal evidence; if callback proposed, spoof signature/event/replay. | No unqualified processor dispatch; minimum data and verified scoped evidence only, rejected unauthorized status/callback. Conditional route requires independent approval. | ST-13, ST-20 |
| AST-23 | Race concurrent illustrative INR 60 and 50 requests sharing INR 100, overlapping hierarchical caps, web and worker; fail one cap. | At most one conflicting full reservation, all-or-none allocations, no dispatch on refusal, original policy/cap identity preserved. | ST-17 |
| AST-24 | Lose reservation acknowledgment, duplicate attempt, race cap policy revision/settlement/retry and invalid basis. | Same attempt reconciles to same reservation, stable membership guard and no bypass/reset; correct qualified deadlock/serialization retry, no unsupported send. | ST-17 |
| AST-25 | Timeout after possible dispatch, absent provider ID/status/usage, late duplicate charge, actual overage, new separately billed attempt. | Unknown exposure counted, no unsafe resend or blind release, settlement once per economic effect on original allocations; accurate overage/suspension. | ST-17, ST-18 |
| AST-26 | Lose acceptance response, repeat key/mismatched payload, restart worker, delayed outbox and duplicate consumer. | Stable durable operation or conflict, no duplicate result/effect; current authorization checked each replay. | ST-16 |
| AST-27 | Expire lease and hand ownership to new generation, old worker heartbeat/attach/publish/finalize, reorder events. | Old claims fail current fence, exactly one authorized owner effect, expired lease no inference about provider send. | ST-16 |
| AST-28 | Cancel queued/active work, race owner publication/failure, retry unknown or terminal operation and stale version. | State follows authorized order, no late result after cancellation fence, no false external reversal/unsafe replay. | ST-16, ST-18, ST-19 |
| AST-29 | Alter attempt/issuance/response/version and provide forged score/finish, repeat submission and race evaluation. | Only Assessment commits frozen current facts, client score rejected, duplicate finish converges, no independent evidence scoring. | ST-14, ST-15 |
| AST-30 | Inspect pre/post teaching, retrieval, feedback, narration, translations, logs and exports for hidden keys/unseen items. | Only current authorized issued exposure; verified accessible equivalent does not reveal extra answer content. | ST-14 |
| AST-31 | Invalidate an evaluation and source after completion, retry withdrawn event, include skipped/uncertain scores and valid independent pair. | Completion matches FR-041, withdrawn support blocked/recomputed, only compatible eligible pairs and separate denominators. | ST-15 |
| AST-32 | Decline/withdraw optional consent, skip preferences, change language; test optional cohort use. | Core learning intact, purpose/notice/consent current, no hidden data collection or inference. | ST-20 |
| AST-33 | Test privacy report, assigned/unassigned review and account/static export, cross-owner reference and wrong revision. | Authorized minimized fields only, no unauthorized key/provider info, private download and local-copy warning. | ST-11, ST-20 |
| AST-34 | Default material deletion, explicit summary, summary deletion, account deletion across two materials and sessions. | Immediate effective denial, protected receipt before confirmation, owner purge and independent survivor, inactive summary excluded and then removed. | ST-22 |
| AST-35 | Delete during upload, object promotion, export/download or deferred cleanup; repeat purge and old reference. | No accessible late artifact or wrong live deletion; safe scope recheck, local already-held bytes remain outside product control. | ST-11, ST-18, ST-22 |
| AST-36 | Exercise both dispatch authorization/revocation commit orders, observation before transport, ambiguous write and late reply. | Revocation-first denies dispatch. Authorization-first in-flight; suppress uninitiated send where observed, reconcile actual/unknown charge and reject educational publication. | ST-18 |
| AST-37 | Restore older DB/object copies with later revocations and unknown billing, remove independent decision evidence, attempt E18 using revoked session. | Serving/worker/egress blocked until verified complete decisions and reconcile, no resurrection or normal session access. Conditional proof has status-only rights if approved. | ST-23 |
| AST-38 | Inject secrets, document/answer/log canaries; inspect builds, traffic, storage/backups, logs/errors and key rotation. | No unapproved cleartext/PII or credential leaks, correct protected transport/at-rest config, restricted evidence access. | ST-24 |
| AST-39 | Attempt privileged review/restore with unassigned role; rehearse compromised credential, unsafe update and incident. | Deny, audit and contain; rotate/reconcile, authorize compatible recovery and retest before reopening. | ST-25 |
| AST-40 | Individually fail web, workers, DB, private storage and provider, including lost commit/restart. | Durable confirmed state preserved, fail-closed protected operations, no false ready/confirmed deletion or speculative retry, accessible safe recovery. | ST-19 |
| AST-41 | Actual users in approved device/AT/network/language matrix exercise sign-in/out, status, retry/cancel, consent, report, assessment, text/export and deletion. | Keyboard/focus/status and equivalent text/notation, independent use and understood privacy/recovery choices; zero unresolved essential-task blockers at gate. | ST-21 |
| AST-42 | Design inspection then integration check of route/profile/actor/resource/owner matrix and contract version changes. | Every 67/16 contract and 34 resource reviewed; no public internal endpoint, scope widening without approval or broken version/revocation invariant. | ST-05, ST-25 |

## 25. Requirement and architecture traceability

All tables below are design-level mappings to the current authoritative baseline. An identifier in a row means an applicable security obligation, not an implemented or verified control. Endpoint and internal contract mappings retain the existing API contract register. Section 12 individually covers all 67 E and 16 I identifiers. Sections 6 and 7 retain all TH-01–TH-20 and TB-01–TB-09, Section 24 explicitly associates foundation tests ST-01–ST-25.

### 25.1 MVP functional requirements

| Exact PRD requirement | HTTP contracts | Internal/owner contract | Applicable security criteria |
|---|---|---|---|
| FR-001 Account access | E01–E04 | I01 | SC-01–SC-04 |
| FR-002 Learner profile | E05–E06 | Owner contract | SC-05, SC-20 |
| FR-003 Language preference | E07–E10,E57,E58 | I09 | SC-05, SC-26 |
| FR-004 Learning preferences | E07–E10,E33 | Owner contract | SC-05, SC-20 |
| FR-005 Accessibility preferences | E07–E10,E57–E61 | I09 | SC-20, SC-26 |
| FR-006 Privacy controls | E11–E20,E50 | I14–I16 | SC-20–SC-23, SC-27 |
| FR-007 PDF upload | E21–E26 | I01,I02 | SC-09, SC-10 |
| FR-008 Presentation upload | E21–E26,E30 | I01,I02 | SC-09, SC-10 |
| FR-009 Plain text upload | E21–E26,E30 | I01,I02 | SC-09, SC-10 |
| FR-010 File validation | E24 | I01,I02 | SC-08–SC-10 |
| FR-011 Processing status | E25,E65 | I10 | SC-15, SC-16, SC-25, SC-26 |
| FR-012 Material library | E17–E18,E21–E24,E50 | I14 | SC-05, SC-21, SC-27 |
| FR-013 Error recovery | E24–E25,E65–E67 | I10,I14 | SC-15, SC-16, SC-25 |
| FR-014 Ordered text extraction | E26,E30 | I02 | SC-09, SC-10 |
| FR-015 Heading and topic identification | E26–E28 | I02,I03 | SC-09, SC-11 |
| FR-016 Concept identification | E26,E28–E29 | I02,I03 | SC-07, SC-11 |
| FR-017 Basic table extraction | E26,E58 | I02,I09 | SC-09, SC-26 |
| FR-018 Diagram and image handling | E26,E30,E58 | I02,I09 | SC-09, SC-26 |
| FR-019 Source references | E26,E28,E30,E34,E40,E48,E64 | I04,I05 | SC-07, SC-10, SC-12 |
| FR-020 Content quality validation | E25–E30,E43,E58 | I02,I03,I06,I07,I09 | SC-12, SC-18, SC-19 |
| FR-021 Standard learning representation | E27–E29 | I03 | SC-11, SC-12, SC-19 |
| FR-022 Assessment blueprint | E28,E31,E41–E43 | I03,I06,I08 | SC-17, SC-18 |
| FR-023 CLO versioning | E27–E30,E34,E49,E50,E17 | I03,I14 | SC-05, SC-19, SC-21 |
| FR-024 Topic selection and diagnosis | E27–E29,E31–E33,E42–E46 | I06,I08 | SC-17–SC-19 |
| FR-025 Structured lesson | E33–E37 | I05 | SC-05, SC-11, SC-12 |
| FR-026 Examples and analogies | E33–E34,E38–E40 | I05 | SC-11, SC-12 |
| FR-027 In-lesson conversation | E35–E40,E65 | I04,I05,I11–I13 | SC-05, SC-11–SC-16 |
| FR-028 Multilingual teaching | E07–E10,E33–E34,E38–E40,E57–E61 | I05,I09 | SC-11, SC-12, SC-26 |
| FR-029 Grounding and uncertainty | E30,E34,E38–E40 | I04,I05 | SC-11, SC-12 |
| FR-030 Misconception correction | E19–E20,E38–E40 | I05,I15 | SC-12, SC-17, SC-20 |
| FR-031 Formative assessment | E31,E41–E46,E48 | I03,I06 | SC-17, SC-18 |
| FR-032 Answer evaluation | E45–E48 | I06 | SC-17, SC-18 |
| FR-033 Explanatory feedback | E19,E47–E48 | I06,I15 | SC-17, SC-18, SC-20 |
| FR-034 Knowledge gap identification | E51–E55 | I07 | SC-19 |
| FR-035 Adaptive teaching step | E33,E41,E54–E56 | I05,I06,I07 | SC-19, SC-26 |
| FR-036 Assistive navigation | E01–E67 | I09 | SC-26 |
| FR-037 Text-to-speech | E59–E61 | I09,I11–I13 | SC-11, SC-12, SC-26 |
| FR-038 Text, captions and transcripts | E57–E60,E34,E48 | I09 | SC-18, SC-26 |
| FR-039 Readability and motion controls | E07–E10,E34,E58 | I09 | SC-20, SC-26 |
| FR-040 Accessible diagram and notation alternatives | E26,E28,E43,E48,E57–E58 | I02,I03,I06,I09 | SC-12, SC-18, SC-26 |
| FR-041 Topic progress | E35–E37,E46,E53,E17 | I07 | SC-19, SC-21 |
| FR-042 Assessment history | E47–E50,E17–E18 | I06,I14 | SC-17, SC-19–SC-21 |
| FR-043 Concept mastery evidence | E51–E52 | I07,I08 | SC-19 |
| FR-044 Revision recommendations | E51–E56 | I07 | SC-19, SC-21 |
| FR-045 Downloaded lesson text | E62–E64 | I09 | SC-10, SC-20, SC-21, SC-26 |

FR-046–FR-049 remain Post-MVP and FR-050–FR-056 remain Advanced per the PRD. This specification does not authorize longitudinal Learning Genome, longitudinal adaptivity, advanced explain-back, transfer-specific advanced assessment, virtual teacher, voice cloning, simulation, interactive diagram, multi-agent workflow, interactive offline synchronization, regional-language expansion, advanced sign-language or institutional classroom analytics. Future features require separate threat and authorization review.

### 25.2 Non-functional requirements

The response time, quality, cost, device and retention proposals quoted or referenced from the source remain subject to the same approved gate and open decisions. They do not establish security service-level guarantees.

| Exact NFR | Security criteria | Existing API implication |
|---|---|---|
| NFR-001 Accessibility quality | SC-26 | E01–E67 applicable essential path semantics and I09 equivalence; keyboard, screen-reader, audio-disabled and real-user access evidence, target applicable WCAG 2.2 AA, not verified compliance. |
| NFR-002 Interactive responsiveness | SC-15, SC-25 | E24/E31/E33/E38/E41/E57/E59/E62, E65–E67 bounded interactive or durable wait. PRD draft p95 essential navigation within 2 s, wait indicator within 2 s, normal tutor provisional p95 within 30 s on approved baseline. Not per-route SLA. |
| NFR-003 Bandwidth and interruption tolerance | SC-10, SC-15, SC-25, SC-26 | Text-first E26/E28/E34/E40/E43/E48/E58–E64, bounded lists/status and stable resume; draft 400 kbps down/150 ms RTT pending Q-07. Static UTF-8 only offline. |
| NFR-004 Reliability and recoverability | SC-15, SC-16, SC-21–SC-23, SC-25 | E13/E17/E24/E38/E45/E46/E65–E67, I10/I14; durable ID, guarded replay, known versus ambiguous commit, storage/restore and no deleted resurrection. |
| NFR-005 Security and isolation | SC-01–SC-10, SC-24 | All protected routes and internal contracts, trusted identity, verified scope and exposure, CSRF, no cross-user leak, authorized private transfer and current fences. |
| NFR-006 Data minimization and default privacy | SC-11, SC-20, SC-24, SC-27 | E05–E20, E30/E38/E43/E48, I11–I16: minimized optional consent/purpose, qualified provider input and diagnostic/log/export scope. |
| NFR-007 Retention, export and deletion | SC-20–SC-23, SC-27 | E11–E18/E50/E64, I14/I16 effective revocation, explicit history choice, owner purge, separate status/backup expiry and independent restored denial; Q-06 pending. |
| NFR-008 Educational AI quality | SC-11, SC-12, SC-17–SC-19, SC-26 | E26/E28–E31/E34/E40/E43/E47–E48/E58, I02–I09; valid grounded facts and educational quality, no fabricated citations/unvalidated items; PRD provisional ≥90% factual correctness and ≥90% rubric agreement among reviewed scorable answers, denominators and uncertainty. |
| NFR-009 AI and untrusted-content safety | SC-08, SC-09, SC-11, SC-12 | E24/E26/E30/E38/E43/E48, I02/I04/I05/I06/I11–I13; isolated true format parser, scoped retrieval, untrusted prompt/content and protected key tests. |
| NFR-010 Learning data integrity | SC-15, SC-17–SC-19, SC-21 | E28/E35–E56, I06–I08, exact revisions and eligible observations, current completion independent, correction/invalidation and measurement pairs. |
| NFR-011 Multilingual quality | SC-12, SC-18, SC-26 | E07–E10/E34/E40/E43/E48/E57–E61; verified same objective in English, Hindi and Hinglish and notation/source fidelity. |
| NFR-012 Operational visibility | SC-24, SC-25 | E20/E25/E65 and I10/I13–I15 minimal status, correlation and approved failure/cost/purge/recovery evidence, no confidential logs. |
| NFR-013 AI cost control | SC-13, SC-14 | E33/E38/E41/E57/E59/E65–E67, I11–I13 and I08; all-cap atomic reserve/settlement/unknown and accurate cost denominators, approved budget/overload and rate/FX. |
| NFR-014 Maintainability and capability boundaries | SC-06, SC-15, SC-19, SC-28 | All E and I, typed owner resources, no cross-domain writes/circular coupling, versioned contracts and independently testable owner decisions. |
| NFR-015 Device and assistive-technology compatibility | SC-26 | All learner flows, supported desktop/mobile/browser/assistive configurations, text and no-audio, actual user acceptance and Q-07 matrix. |
| NFR-016 Usability and understandable recovery | SC-04, SC-20, SC-25, SC-26 | E01/E19/E25/E26/E32/E40/E43/E48/E54/E56/E65–E67; localized safe problem/status/remediation and independent real-user completion with accessible deletion/history choice. |

### 25.3 User journeys

| Journey | Relevant contract coverage | Security criteria | Failure/recovery coverage from contract |
|---|---|---|---|
| UJ-01 New user registration and onboarding | E01–E12, E13–E20, Identity own-account proof and optional preferences/privacy | SC-01–SC-05, SC-20, SC-26 | Invalid/expired authentication, rejected age, accessible skip, recovery/logout, privacy choices. |
| UJ-02 Uploading a PDF and processing it | E21–E30,E65–E67, DI source and CLO only verified ready | SC-05, SC-09, SC-10, SC-15, SC-25 | Decline permission/unsafe/protected/scanned/oversized, interrupted intake, safe retry or replacement. |
| UJ-03 Uploading a PPT or PPTX and processing it | E21–E30,E65–E67; true format, slide locators | SC-05, SC-09, SC-10, SC-15, SC-25 | Separate legacy/modern feasibility, unsupported visual and corrupt/protected input, no fake readiness. |
| UJ-04 Selecting a topic and starting a lesson | E27–E37,E42–E46; CLO ready, optional Assessment diagnostic then Teaching | SC-05, SC-11–SC-13, SC-17, SC-19 | Skip/uncertain unknown, unavailable or incompatible content explicit, current confirmed resume. |
| UJ-05 Asking questions during a lesson | E35–E40,E65–E67; Teaching/DI/Spend | SC-05, SC-11–SC-16 | Lost answer, provider failure/refusal, unknown acceptance, budget limit, preserve position and no duplicate send. |
| UJ-06 Receiving source-grounded explanations | E28–E30,E33–E34,E38–E40,E57–E58; verified exact source | SC-07, SC-11, SC-12, SC-18 | Unsupported evidence explicit, no fabricated references, old deleted source concealed. |
| UJ-07 Taking an assessment | E41–E48,E57–E58,E65; Assessment issue, response, finish and authorized feedback | SC-05, SC-17, SC-18, SC-26 | Skip/unsure, accessible equivalent, save/finish/concurrent retry and no hidden key. |
| UJ-08 Receiving assessment feedback | E19–E20,E47–E50,E52,E57–E58; owner results and correction | SC-17–SC-20, SC-26 | Evaluation pending/uncertain, invalidated feedback and safe report. |
| UJ-09 Identifying knowledge gaps and reteaching | E51–E56,E33,E38,E41–E48; Evidence/Teaching/Assessment | SC-17, SC-19, SC-25 | Tentative support, no forced revision; fresh reassessment, stale support withdrawal/recalc. |
| UJ-10 Reviewing learning progress | E49–E56,E17–E18,E50,E62–E64; Evidence/history/privacy | SC-19–SC-23, SC-27 | Permanent deletion denial, explicit summary choice, independent removal, surviving evidence only. |
| UJ-11 Blind learner completing an audio-first learning journey | Applicable E01–E67, especially E57–E61 and assessment/privacy | SC-11, SC-18, SC-26 | Verified nonvisual meaning, keyboard/screen reader and optional controllable narration, fallback text and understandable errors. |
| UJ-12 Deaf learner using text and caption-based learning | E07–E10,E33–E48,E51–E61; Access and Teaching/Assessment | SC-18, SC-26 | Complete independent text/transcripts and timed captions, no audio-only dependency. |
| UJ-13 Hindi-preferring learner studying English educational material | E07–E10,E28–E30,E33–E48,E57–E61 | SC-11, SC-12, SC-26 | Hindi/Hinglish equivalents and original English sources; notation/units preserved, uncertain translation safe. |
| UJ-14 Low-connectivity learner accessing previously downloaded learning material | E21–E25,E32–E37,E62–E67 | SC-10, SC-20, SC-21, SC-26 | Complete static UTF-8, local warning, interruption recovery and denial of new download after deletion. |

### 25.4 Logical API resource coverage

These are the existing AR resources, not additional public resources. All internal-only information groups remain internal. The group coverage in this table is sourced from API_REQUIREMENTS, with per-group rationale below.

| AR resource | Owner/actor | Functional requirements | Logical database groups | Security criteria |
|---|---|---|---|---|
| AR-01 Authentication and session | Identity; U/L, W integration | FR-001, FR-006 | ID-01, ID-02, ID-03, ID-04, ID-05 | SC-01–SC-04 |
| AR-02 Learner profile | Identity; L | FR-002 | ID-01, ID-05 | SC-05, SC-20 |
| AR-03 Learner preferences and lesson override | Identity owns defaults, Teaching owns lesson override, Access consumes; L | FR-003, FR-004, FR-005, FR-028, FR-039 | ID-06, T-04, AC-03 | SC-05, SC-20, SC-26 |
| AR-04 Consent and privacy choice | Identity; L | FR-006 | ID-07, ID-05 | SC-20, SC-27 |
| AR-05 Account privacy/access/export request | Identity; L, W | FR-006 | ID-08, INF-01, INF-02, INF-03 | SC-10, SC-20, SC-21 |
| AR-06 Deletion decision, history choice and purge status | Identity decides, Recovery coordinates, owners purge; L, W/R purpose | FR-006, FR-012, FR-019, FR-023, FR-042 | ID-10, A-11, INF-11, INF-12, INF-13, INF-14 | SC-21–SC-23, SC-27 |
| AR-07 Privacy, security and educational discrepancy report | Identity report context, DI/Teaching/Assessment owner resolves as applicable; L, R | FR-006, FR-030, FR-033 | ID-09, DI-09, T-07, A-10, INF-15 | SC-05, SC-20, SC-24 |
| AR-08 Private material library | DI; L | FR-007, FR-008, FR-009, FR-011, FR-012, FR-013 | DI-01, DI-02, DI-03 | SC-05, SC-09, SC-10 |
| AR-09 Authorized upload and intake | DI; L, W | FR-007, FR-008, FR-009, FR-010, FR-013 | DI-02, DI-03, INF-01, INF-02, INF-03, INF-04 | SC-09, SC-10, SC-15 |
| AR-10 Material processing and readiness | DI, Runtime technical execution; L, W | FR-011, FR-013, FR-014, FR-015, FR-020 | DI-03, DI-04, DI-08, DI-09, INF-04, INF-05, INF-06, INF-07 | SC-09, SC-15, SC-25 |
| AR-11 Extracted structures and quality limitations | DI; L (approved views), W/R | FR-014, FR-015, FR-016, FR-017, FR-018, FR-020, FR-040 | DI-04, DI-05, DI-06, DI-07, DI-08, DI-09 | SC-07, SC-09, SC-12 |
| AR-12 Canonical topic, objectives and CLO content | CLO; L read, W owner preparation | FR-015, FR-020, FR-021, FR-022, FR-023, FR-024 | CLO-01, CLO-02, CLO-04, CLO-05, CLO-06, CLO-07 | SC-05, SC-11, SC-12 |
| AR-13 Concept and prerequisite overview | CLO (DI candidates); L, W | FR-016, FR-021, FR-024 | DI-08, CLO-03, CLO-04, CLO-05 | SC-07, SC-12 |
| AR-14 Authorized source references and evidence retrieval | DI owns source, Teaching/CLO/Assessment own use; L, W | FR-019, FR-020, FR-023, FR-027, FR-029 | DI-05, DI-06, DI-09, DI-10, CLO-05, T-06 | SC-07, SC-10, SC-11 |
| AR-15 Blueprint guidance and item suitability | CLO owns blueprint; Assessment owns executable suitability; W/R, limited L objective view | FR-022, FR-023, FR-024, FR-031, FR-032 | CLO-06, CLO-07, A-01, A-02, A-03 | SC-17, SC-18 |
| AR-16 Optional diagnostic attempt | Assessment; L, W | FR-024, FR-031, FR-032 | A-01, A-02, A-04, A-05, A-06, A-07 | SC-17, SC-18, SC-19 |
| AR-17 Teaching session and lesson | Teaching; L, W | FR-024, FR-025, FR-026, FR-028, FR-029, FR-035 | T-01, T-02, T-04, T-06, CLO-02 | SC-11, SC-12, SC-15 |
| AR-18 Lesson position and end fact | Teaching; L | FR-025, FR-027, FR-041 | T-03, T-01, LE-02 | SC-05, SC-15, SC-19 |
| AR-19 Contextual conversation and correction | Teaching; L, W | FR-026, FR-027, FR-028, FR-029, FR-030 | T-05, T-06, T-07, INF-03, AI-03 | SC-05, SC-11–SC-16 |
| AR-20 Formative practice and fresh reassessment attempt | Assessment; L, W | FR-022, FR-031, FR-035, FR-042 | A-01, A-02, A-03, A-04, A-05 | SC-17, SC-18 |
| AR-21 Issued item and learner response | Assessment; L | FR-024, FR-031, FR-032, FR-036, FR-040 | A-02, A-04, A-05, A-06 | SC-17, SC-18 |
| AR-22 Assessment submission or explicit finish | Assessment; L | FR-031, FR-032, FR-041 | A-05, A-06, A-07, INF-03, INF-08 | SC-17, SC-18 |
| AR-23 Evaluation, feedback and correction | Assessment; L read, W/R evaluate/correct | FR-032, FR-033, FR-034, FR-042 | A-03, A-07, A-08, A-09, A-10 | SC-17–SC-19 |
| AR-24 Assessment history and inactive retired summaries | Assessment; L | FR-006, FR-012, FR-023, FR-042 | A-05, A-08, A-09, A-11, ID-10 | SC-19, SC-21, SC-27 |
| AR-25 Concept evidence, tentative gaps and understanding | Evidence; L read, W owner derive | FR-034, FR-043, FR-044 | LE-01, LE-03, LE-07, A-08, CLO-03 | SC-19 |
| AR-26 Topic progress and completion | Evidence; L read, W derive | FR-041 | LE-02, T-03, A-07 | SC-19 |
| AR-27 Revision recommendation and learner choice | Evidence recommendation/choice, Teaching reteaching, Assessment reassessment; L | FR-034, FR-035, FR-043, FR-044 | LE-04, LE-05, LE-07, T-07, A-05 | SC-19 |
| AR-28 Eligible measurement and approved aggregate/cost reporting | Evidence; W/R restricted, L only applicable own evidence via AR-25/26 | FR-022, FR-024, FR-032, FR-041, FR-043; NFR-010, NFR-013 | LE-06, LE-08, LE-09, AI-08 | SC-19, SC-20, SC-24 |
| AR-29 Accessible content, language and notation representations | Access with owner authority; L, W | FR-005, FR-028, FR-036, FR-038, FR-039, FR-040 | AC-01, AC-02, AC-03, DI-07, CLO-04, A-04 | SC-10, SC-18, SC-26 |
| AR-30 Narration, captions and independent transcript | Access with owner validation; L, W | FR-037, FR-038, FR-028 | AC-04, AC-05, AC-01, INF-01 | SC-10, SC-18, SC-26 |
| AR-31 Static lesson text export | Access with Teaching/DI and Identity checks; L | FR-045, FR-019, FR-040 | AC-06, AC-01, T-02, INF-01, INF-02 | SC-10, SC-20, SC-21, SC-26 |
| AR-32 Durable operation and safe job status | Runtime technical authority, owning domain confirms business results; L permitted view, W/R | FR-011, FR-013, FR-027, FR-031, FR-006; NFR-004 | INF-03, INF-04, INF-05, INF-06, INF-07, INF-08, INF-09, INF-10 | SC-15, SC-16, SC-21, SC-22, SC-25 |
| AR-33 AI task admission, usage and INR accounting | Spend and task adapters, domain owner controls content; W/R, learner receives safe limitation/status | FR-021, FR-025, FR-027, FR-028, FR-032, FR-037; NFR-013 | AI-01, AI-02, AI-03, AI-04, AI-05, AI-06, AI-07, AI-08 | SC-13, SC-14, SC-22 |
| AR-34 Authorized operational review, purge and recovery | Recovery/Runtime, Identity and each owner for own decisions; R/W only | FR-006, FR-012, FR-013, FR-030; NFR-004, NFR-005, NFR-007, NFR-012 | INF-01, INF-02, INF-10, INF-11, INF-12, INF-13, INF-14, INF-15 | SC-21–SC-24, SC-27 |

### 25.5 Database information groups

Every one of the 83 groups is listed with its existing resource association and governing security sections. The group name/classification suffix is from DATABASE_REQUIREMENTS. A mapping to AR does not imply a public representation of the group's fields. Section 12 sets field/operation scope. For example A-03 and AI-07 remain protected owner data, INF-05 remains internal, and INF-11 requires independently protected evidence rather than relying on a restored DB row.

| Group | Information group | Existing AR associations | Governing security sections |
|---|---|---|---|
| ID-01 | Internal learner (E) | AR-01, AR-02 | 8–11, 14, 19 |
| ID-02 | Verified identity binding (E) | AR-01 | 8–11, 14, 19 |
| ID-03 | Authentication transaction (I) | AR-01 | 8–11, 14, 19 |
| ID-04 | Application session (E) | AR-01 | 8–11, 14, 19 |
| ID-05 | Learner profile and eligibility declaration (E) | AR-01, AR-02, AR-04 | 8–11, 14, 19 |
| ID-06 | Learner preferences (E) | AR-03 | 8–11, 14, 19 |
| ID-07 | Consent/privacy choice (E) | AR-04 | 8–11, 14, 19 |
| ID-08 | Account privacy/access/export request (E) | AR-05 | 8–11, 14, 19 |
| ID-09 | Privacy/account security or discrepancy report context (E) | AR-07 | 8–11, 14, 19 |
| ID-10 | Deletion decision and history choice (E) | AR-06, AR-24 | 8–11, 14, 19 |
| DI-01 | Material library entry (E) | AR-08 | 13, 15–16, 19 |
| DI-02 | Source material revision (E) | AR-08, AR-09 | 13, 15–16, 19 |
| DI-03 | Intake and processing intent (E) | AR-08, AR-09, AR-10 | 13, 15–16, 19 |
| DI-04 | Extraction revision (E) | AR-10, AR-11 | 13, 15–16, 19 |
| DI-05 | Ordered source content unit / span (E) | AR-11, AR-14 | 13, 15–16, 19 |
| DI-06 | Source locator (E) | AR-11, AR-14 | 13, 15–16, 19 |
| DI-07 | Extracted table/visual/notation interpretation (E) | AR-11, AR-29 | 13, 15–16, 19 |
| DI-08 | Candidate heading/topic/concept/prerequisite (E) | AR-10, AR-11, AR-13 | 13, 15–16, 19 |
| DI-09 | Source quality finding/withdrawal (E) | AR-07, AR-10, AR-11, AR-14 | 13, 15–16, 19 |
| DI-10 | Scoped retrieval representation/reference (I) | AR-14 | 13, 15–16, 19 |
| CLO-01 | Canonical topic (E) | AR-12 | 10–12, 16, 18–19 |
| CLO-02 | CLO content revision (E) | AR-12, AR-17 | 10–12, 16, 18–19 |
| CLO-03 | Canonical concept and concept relationship (E) | AR-13, AR-25 | 10–12, 16, 18–19 |
| CLO-04 | Learning objective revision (E) | AR-12, AR-13, AR-29 | 10–12, 16, 18–19 |
| CLO-05 | Canonical content/objective source dependency (I) | AR-12, AR-13, AR-14 | 10–12, 16, 18–19 |
| CLO-06 | CLO-associated blueprint revision (E) | AR-12, AR-15 | 10–12, 16, 18–19 |
| CLO-07 | Compatibility and readiness finding (E) | AR-12, AR-15 | 10–12, 16, 18–19 |
| T-01 | Learner lesson instance (E) | AR-17, AR-18 | 10–12, 16, 18–19 |
| T-02 | Verified lesson revision/content sequence (E) | AR-17, AR-31 | 10–12, 16, 18–19 |
| T-03 | Lesson position and end fact (E) | AR-18, AR-26 | 10–12, 16, 18–19 |
| T-04 | In-lesson presentation override (E) | AR-03, AR-17 | 10–12, 16, 18–19 |
| T-05 | Contextual conversation/turn (E) | AR-19 | 10–12, 16, 18–19 |
| T-06 | Instructional claim/citation dependency (I) | AR-14, AR-17, AR-19 | 10–12, 16, 18–19 |
| T-07 | Teaching correction/revision activity (E) | AR-07, AR-19, AR-27 | 10–12, 16, 18–19 |
| A-01 | Blueprint/item suitability result (E) | AR-15, AR-16, AR-20 | 10–12, 18–19 |
| A-02 | Assessment item and item revision (E) | AR-15, AR-16, AR-20, AR-21 | 10–12, 18–19 |
| A-03 | Evaluation key/rubric revision (E) | AR-15, AR-20, AR-23 | 10–12, 18–19 |
| A-04 | Item issuance and exposure fact (E) | AR-16, AR-20, AR-21, AR-29 | 10–12, 18–19 |
| A-05 | Assessment attempt (E) | AR-16, AR-20, AR-21, AR-22, AR-24, AR-27 | 10–12, 18–19 |
| A-06 | Attempt item / response fact (E) | AR-16, AR-21, AR-22 | 10–12, 18–19 |
| A-07 | Attempt submission or explicit finish fact (E) | AR-16, AR-22, AR-23, AR-26 | 10–12, 18–19 |
| A-08 | Evaluation revision / scoring outcome (E) | AR-23, AR-24, AR-25 | 10–12, 18–19 |
| A-09 | Feedback revision (E) | AR-23, AR-24 | 10–12, 18–19 |
| A-10 | Assessment correction/dispute/invalidation (E) | AR-07, AR-23 | 10–12, 18–19 |
| A-11 | Optional inactive retired attempt summary (E) | AR-06, AR-24 | 10–12, 18–19 |
| LE-01 | Evidence observation (E) | AR-25 | 10–12, 18–19 |
| LE-02 | Topic progress/completion projection (E) | AR-18, AR-26 | 10–12, 18–19 |
| LE-03 | Concept evidence state (E) | AR-25 | 10–12, 18–19 |
| LE-04 | Potential gap and revision recommendation (E) | AR-27 | 10–12, 18–19 |
| LE-05 | Learner revision choice/outcome association (E) | AR-27 | 10–12, 18–19 |
| LE-06 | Eligible measurement pair (E) | AR-28 | 10–12, 18–19 |
| LE-07 | Recalculation/withdrawal projection context (I) | AR-25, AR-27 | 10–12, 18–19 |
| LE-08 | Pilot measurement and completion aggregate context (E) | AR-28 | 10–12, 18–19 |
| LE-09 | Learning cycle and cost reporting association (I) | AR-28 | 10–12, 18–19 |
| AC-01 | Accessible representation revision (E) | AR-29, AR-30, AR-31 | 10–12, 14–15, 18–19 |
| AC-02 | Accessibility/equivalence validation finding (E) | AR-29 | 10–12, 14–15, 18–19 |
| AC-03 | Translation/notation representation (E) | AR-03, AR-29 | 10–12, 14–15, 18–19 |
| AC-04 | Narration artifact and revision (E) | AR-30 | 10–12, 14–15, 18–19 |
| AC-05 | Caption segment and independent transcript (E) | AR-30 | 10–12, 14–15, 18–19 |
| AC-06 | Static lesson text export artifact (E) | AR-31 | 10–12, 14–15, 18–19 |
| INF-01 | Private object reference / version (I) | AR-05, AR-09, AR-30, AR-31, AR-34 | 10–12, 15, 17, 19–20 |
| INF-02 | Artifact staging/promotion/cleanup coordination (I) | AR-05, AR-09, AR-31, AR-34 | 10–12, 15, 17, 19–20 |
| INF-03 | Durable logical operation record (E) | AR-05, AR-09, AR-19, AR-22, AR-32 | 10–12, 15, 17, 19–20 |
| INF-04 | Durable job or stage intent (E) | AR-09, AR-10, AR-32 | 10–12, 15, 17, 19–20 |
| INF-05 | Worker claim and lease generation (E) | AR-10, AR-32 | 10–12, 15, 17, 19–20 |
| INF-06 | Attempt/retry/replay disposition (I) | AR-10, AR-32 | 10–12, 15, 17, 19–20 |
| INF-07 | Owner publication/result guard (I) | AR-10, AR-32 | 10–12, 15, 17, 19–20 |
| INF-08 | Durable downstream fact/dispatch intent (E) | AR-22, AR-32 | 10–12, 15, 17, 19–20 |
| INF-09 | Consumer effect/deduplication record (I) | AR-32 | 10–12, 15, 17, 19–20 |
| INF-10 | Workload admission and class accounting (I) | AR-32, AR-34 | 10–12, 15, 17, 19–20 |
| INF-11 | Protected independent revocation evidence (E) | AR-06, AR-34 | 10–12, 15, 17, 19–20 |
| INF-12 | Owner purge/reconciliation obligation (E) | AR-06, AR-34 | 10–12, 15, 17, 19–20 |
| INF-13 | Processor copy/deletion obligation (E) | AR-06, AR-34 | 10–12, 15, 17, 19–20 |
| INF-14 | Restricted backup/recovery evidence (I) | AR-06, AR-34 | 10–12, 15, 17, 19–20 |
| INF-15 | Minimal operational/security/review evidence (I) | AR-07, AR-34 | 10–12, 15, 17, 19–20 |
| AI-01 | Qualified task, request and pricing basis (I) | AR-33 | 16–17, 19–21 |
| AI-02 | Spending cap and budget scope (E) | AR-33 | 16–17, 19–21 |
| AI-03 | Internal billing attempt (E) | AR-19, AR-33 | 16–17, 19–21 |
| AI-04 | Atomic reservation and cap allocation (E) | AR-33 | 16–17, 19–21 |
| AI-05 | One-time external dispatch authorization/intent (E) | AR-33 | 16–17, 19–21 |
| AI-06 | Provider outcome/status and usage evidence (E) | AR-33 | 16–17, 19–21 |
| AI-07 | Charge, settlement and adjustment record (E) | AR-33 | 16–17, 19–21 |
| AI-08 | Cost attribution and approved reporting association (E) | AR-28, AR-33 | 16–17, 19–21 |

The physical design's owner relationships, exact revision links, row-local constraints, unique rules, partial uniqueness, and transaction-qualified guards remain binding design inputs. In particular learner ownership is checked through composite owner references and current owner authorization, no cross-domain write authority is inferred from an FK. The approved design distinguishes logical owner effects, scope/claim generation, and spend attempt/reservation/dispatch/economic identity. The current API_CONVENTIONS traceability statement records 109 primary keys, 363 foreign keys, 225 ordinary unique-constraint candidates, 21 partial unique index rules and 255 row-local checks (973 proposed enforcement rules), including C254 and C255. These remain design candidates, and this security document uses named group and invariant references for enforcement. PostgreSQL transaction boundaries alone do not enforce provider transfer, restoration-independent evidence or storage publication.

### 25.6 ADR status and security relationships

The decision register retains 20 proposed, 4 deferred, 0 accepted. Applicable choices remain proposals or deferred until the corresponding validation and acceptance. This specification neither selects a vendor nor approves RLS, vector retrieval, broker/cache, independent services or other deferred decisions.

| ADR | Decision | Current status | Security criteria |
|---|---|---|---|
| ADR-001 | Application structure | proposed | SC-15, SC-16, SC-25 |
| ADR-002 | Domain ownership | proposed | SC-05, SC-06, SC-17–SC-19, SC-28 |
| ADR-003 | Web experience | proposed | SC-04, SC-08, SC-26 |
| ADR-004 | Application runtime | proposed | SC-08, SC-15, SC-25 |
| ADR-005 | Transactional persistence | proposed | SC-05–SC-07, SC-13–SC-15, SC-21, SC-23 |
| ADR-006 | Durable dispatch | proposed | SC-15, SC-16, SC-21, SC-22 |
| ADR-007 | Private file access | proposed | SC-07, SC-10, SC-21 |
| ADR-008 | Document formats | proposed | SC-08, SC-09 |
| ADR-009 | Learning content and provenance | proposed | SC-07, SC-11, SC-12, SC-19 |
| ADR-010 | Retrieval baseline | proposed | SC-07, SC-11, SC-12 |
| ADR-011 | AI execution | proposed | SC-11–SC-14, SC-22 |
| ADR-012 | Accounts and authorization | proposed | SC-01–SC-06, SC-20, SC-21 |
| ADR-013 | Revocation and retention | proposed | SC-20–SC-23, SC-27 |
| ADR-014 | Accessible modalities | proposed | SC-18, SC-26 |
| ADR-015 | Verification strategy | proposed | SC-24, SC-26, SC-28 |
| ADR-016 | Runtime packaging | proposed | SC-09, SC-11, SC-24 |
| ADR-017 | Hosting and monitoring | proposed | SC-24, SC-25 |
| ADR-018 | Dedicated broker and cache | deferred | SC-15, SC-25 |
| ADR-019 | Embeddings and vector index | deferred | SC-07, SC-11 |
| ADR-020 | Independent services | deferred | SC-06, SC-15 |
| ADR-021 | Vendor commitments | deferred | SC-01, SC-11–SC-14, SC-27 |
| ADR-022 | Evidence eligibility and withdrawal | proposed | SC-17–SC-19, SC-21 |
| ADR-023 | AI spending authority | proposed | SC-13, SC-14, SC-22 |
| ADR-024 | Disaster recovery and rollback | proposed | SC-21–SC-24 |

### 25.7 Async workflow and transaction handoff

| Existing workflow | HTTP/internal contracts | Security criteria | Existing transaction and invariant coverage |
|---|---|---|---|
| W1 Authentication/onboarding (AR-01–AR-07) | E01–E12 auth/profile/preference/consent; E13–E20 privacy, deletion, reporting (W9 also); I01/I14–I16 | SC-01–SC-04, SC-20, SC-26 | TX-01–04 verified single-use OIDC and local authority, choice and report; E10 optional same-lesson preparation, E12 consent downstream effect, E19 committed report with scoped review; E01/E02 not ordinary job. |
| W2 Material intake and processing (AR-08–AR-11, AR-32) | E21–E26, E65–E67, I01/I02/I10 | SC-05, SC-09, SC-10, SC-15 | TX-05–08/11/12 private upload and durable source, verified extraction, current claim, exact FR-011 status. |
| W3 Source/CLO readiness (AR-11–AR-15) | E26–E30, I02/I03/I04/I06/I09 | SC-07, SC-11, SC-12, SC-18 | TX-08/09/12/13 source/location, compatible CLO and owner suitability/equivalence; old dependencies withheld. |
| W4 Teaching, questions and AI (AR-03, AR-14, AR-17–AR-19, AR-33) | E09–E10 override, E30, E32–E40, E65–E67, I04/I05/I09/I11–I13 | SC-05, SC-11–SC-16 | TX-10/12/19–21 owner lesson/turn and position/end; all-cap reserve, uncertain transfer reconciliation. |
| W5 Diagnostic, assessment and feedback (AR-15–AR-16, AR-20–AR-24) | E19–E20 reporting, E31, E41–E50, I03/I06/I15 | SC-17, SC-18 | TX-14–16/18, bounded response/finish and evaluation later if necessary, exact role/exposure/finish membership; no hidden items. |
| W6 Completion and evidence (AR-25–AR-28) | E37/E46 authoritative facts, E51–E55, E47–E48 owner facts; I07/I08/I13 | SC-19 | TX-17/18/21 separate eligible observation/completion/pairs, dirty suppression and recalculation; no broad analytics route. |
| W7 Learner-directed revision (AR-19–AR-20, AR-27) | E33/E38/E41, E54–E56, I05/I06/I07 | SC-19, SC-26 | TX-10/14/17/18 current eligible suggestion, explicit learner choice and fresh comparable item; no forced path. |
| W8 Accessibility and export (AR-03, AR-05, AR-29–AR-31) | E07–E10, E13–E16, E57–E64, I09/I16/I11–I13 when AI needed | SC-10, SC-18, SC-20, SC-26 | TX-03/12/25 verified equivalence, optional narration and static UTF-8; account export Q-06; current transfer authorization. |
| W9 Delete/recover (AR-06, AR-24, AR-32–AR-34) | E17–E18, E50 retained summary; E65–E67 only when ordinary scope still authorized, I10/I13–I15 | SC-21–SC-24, SC-27 | TX-22–24/26 effective denial, protected evidence, per-owner removal, independent charge and restore; no unrestricted operational route. |

TX-01–05 protect session, learner choices and own-scope actions. TX-06–13 cover durable operation, claim, source/lesson/owner effect and object reconciliation. TX-14–18 protect Assessment facts, completion/projections, invalidation and correction. TX-19–21 guard atomic cap reservation, dispatch/revocation ordering and economic reconciliation. TX-22–24 protect deletion, purge and independent restore. TX-25–26 cover accessible export and restricted operational coordination. These are references to the existing transaction model, not additional executable database transactions. Sections 16–19 specify authorization at the applicable boundaries.

## 26. Open decisions and unresolved questions

These questions retain their PRD status and meaning. The responsible capability must obtain the applicable product/architecture and operational approval before finalizing qualified behavior. Named individuals and operational policies remain unassigned here.

| Question | Authoritative open question | API security dependency and interim restriction |
|---|---|---|
| Q-01 | Which STEM subjects, course levels and permitted reference corpus should the pilot cover? | Product/corpus owner approval needed; scope DI and retrieval, source suitability and expert fixture coverage. No unapproved corpus access. |
| Q-02 | What exact file sizes, page/slide limits, per-user quotas, spike time box/corpus and processing budgets should be published? Can both legacy .ppt and .pptx satisfy the Section 22 gate? | Product and engineering qualification needed for type feasibility, exact size/processing/admission quotas and bounds. Deny unqualified input, protect parser and worker capacity. |
| Q-03 | Which languages, scripts and narration voices should the initial Hindi/Hinglish experience use? What terminology style is acceptable? | Product and Access owners validate scripts, terminology, voices and equivalent meaning. Protect preferences and minimize processor transfer. |
| Q-04 | What adult eligibility verification, account recovery and shared-device safeguards should be used? | Product/Identity approval for adult eligibility, recovery, provider qualification, session lifetime/rotation, shared devices, MFA/recent-auth policy and deletion proof. No provider/credential scheme selected. |
| Q-05 | What valid pair count, rubric agreement, learning improvement, completion and cost thresholds, comparable item set and evaluation design should govern pilot success and subsequent effectiveness claims? | Product, Assessment, Evidence and Spend qualification for comparable items, rubric agreement, measurements/cost, approved limits and report access. No final threshold/cap or pricing. |
| Q-06 | Approve or revise the Section 17 deletion/history choice, active/inactivity retention, proposed 30/90-day purge limits, export/request and minimal audit windows, research consent and service processing conditions for India. | Product/privacy/recovery approval of retention, history options, proposed 30/90-day targets, export/audit/research, provider processing terms and evidence, recovery/status proof and approved expiry. No ordinary access after revocation. |
| Q-07 | Which device/browser/assistive technology and constrained-network combinations, participant coverage and timing thresholds must pass the Section 15 release gate? | Product and Access approval of device, assistive tech, network, users and timing gate. Essential security journeys included, no claim of WCAG compliance. |
| Q-08 | How should learner appeals or disputes over evaluation and flagged source content be reviewed during the pilot? | Product/Assessment/assigned review owner approval for dispute, actor and field scope, correction and source flag escalation. No broad reviewer or teacher API. |
| Q-09 | Confirm the Section 18 supported visual/notation boundary, fixture coverage, validation owner and escalation workflow for ambiguous content. | Product/DI/CLO/Assessment/Access approval of visual and notation boundary, fixture coverage and escalation owner. Exclude unvalidated dependencies. |
| Q-10 | Which post-MVP hypotheses should be validated first, including expanded input formats, explain-back and longitudinal adaptivity? | Product prioritization of future hypotheses, no MVP authority, contracts or data expansion from this question. |

Other qualification within those decisions and relevant ADRs includes exact provider/auth integration and supported recovery mechanisms, runtime credentials, secret/key custody, non-owner DB roles and optional RLS enforcement, row lock/conditional update and retry behavior, actual sandbox limits and validated parser tooling, reviewed CORS/header/CSRF delivery profiles, deletion evidence durability, export contents and expiry, and approved incident escalation. No conditional route or external processing capability becomes enabled merely from its specification.

## 27. Implementation sequencing and security gates

1. **Contract and threat review.** Review Sections 6–12 and 25 with product, owner, database/security and operations roles. Resolve contradictions through controlled source revisions, validate proposed ADRs and approve applicable open questions before selecting concrete mechanisms. Treat unresolved security-critical capability as disabled or fail-closed.
2. **Identity and authorization foundation.** Implement authenticated local identity resolution, qualified session and CSRF controls, owner and purpose checks, typed route schemas, storage/persistence scope, secret handling and safe errors. Run AST-01–16 and AST-38/42 with positive and negative controls before exposing protected resources.
3. **Intake, durable runtime and AI.** Qualify independently supported parsers, storage staging/promotion, owner/lease fencing, idempotent durable effects, restricted external adapters and all-cap reservation. Exercise AST-17–28 and AST-35–36 under fault injection and actual provider qualification before enabling applicable routes.
4. **Assessment, Evidence, privacy and recovery.** Validate withheld item exposure and exact immutable facts, derived eligibility and recalculation, notices/consent/export, revocation proof, purge and isolated restore with independently surviving evidence. Exercise AST-29–37 and AST-40 and verify both actual and uncertain financial effects.
5. **Operational and accessible release gate.** Qualify configuration, secrets, audit, monitored admission, incident rehearsal, protected recovery and user-facing accessibility. Complete AST-38–42, approved PRD multilingual and actual user matrix, relevant WCAG target evaluation and policy approvals. Resolve pilot-blocking security/educational/accessibility defects, retest and record evidence, scope, known limits and authorization to release.

Each stage retains fail-closed behavior when evidence is unavailable. Maintain tests and threat review on changes to routes, provider/model/pricing, parser, ownership, source revisions, session, worker, retention or recovery. No release, provider, infrastructure or design implementation is approved by this document.

## 28. Risks, assumptions and limitations

| Risk / assumption | Required evidence or handling |
|---|---|
| Qualified authentication/provider and local session mechanisms not yet selected | Protocol, secure implementation, recovery/eligibility, abuse and shared-device tests. Conditional behavior remains disabled until suitable qualification. |
| Unknown provider outcome and transport race | Separate dispatch authorization from network initiation. Retain exposure, qualify status/replay and reconcile, reject revoked publication. Test both race orderings and ambiguous writes. |
| Access revocation independence from rollback | Prove protected receipt and latest complete scope survives applicable recovery, identify and verify owner/processor obligations. If missing, block serving. |
| Cross-owner leaks via alternate paths | Exercise each protected E/I path, retrieval, storage, revision, cache, export and error; direct signed URLs or privileged reviewer routes require equivalent authorization proof before any future selection. |
| Parser, dependency and educational output correctness | Independently validate both presentation formats and supported corpus, isolate probes/processing, qualify verifiers and accessible equivalents. No claim that prompts alone prevent abuse. |
| Database concurrency and physical schema design | Qualify exact lock modes, policy guards, ordering including implicit FK/unique effects, serialization/deadlock recovery and tenant enforcement. Review proposed indexes and actual plans separately. |
| Resource limits, budget and operating policies | Confirm policy owners, values, qualified provider terms and evidence. No invented numeric limits or performance/cost guarantee. |
| Accessibility, incident controls and retention | Actual runtime, user, configuration, operator and recovery evidence still required, including Q-06 approval. No legal certification, tested security, WCAG compliance or operational guarantees asserted. |

The document is a proposed implementation specification within the approved source baseline and unchanged ADR register. Review, implementation, independent testing and approval remain required.
