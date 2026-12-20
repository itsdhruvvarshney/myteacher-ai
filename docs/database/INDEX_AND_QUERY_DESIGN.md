# MyTeacher AI — Index and Query Design

## 1. Scope and maturity

This proposed access-path design uses the exact candidate tables, columns and constraints in [Physical Schema Design](PHYSICAL_SCHEMA_DESIGN.md), and follows the [Database Requirements](DATABASE_REQUIREMENTS.md#14-query-patterns-performance-and-operational-data-requirements), [Logical Data Model](LOGICAL_DATA_MODEL.md) and [ER relationship catalog](ER_DIAGRAM.md). Transactions, locking and recovery are described in [Transaction and Integrity Design](TRANSACTION_AND_INTEGRITY_DESIGN.md). Product/architecture authority remains unchanged. Index candidates are reviewable choices, not DDL, implemented indexes or benchmark results. PostgreSQL remains proposed. No separate database, broker, vector extension or vendor is selected. Q-01–Q-10 open. 20 proposed, 4 deferred, 0 accepted ADRs. Deletion windows remain pending Q-06.

Actual cardinalities, data distribution, corpus, rate limits, approved workloads, resource capacity, device/network and measured recovery are unknown. PRD responsiveness budgets remain draft end-to-end pilot budgets, not DB-only SLA. Measure feasible database contribution and queue/recovery effects before implementation choice. Use representative approved/adversarial fixtures with multiple unrelated learners, cross-version lineage and mixed concurrent web, workers, purge and budget work.

## 2. Index policy and candidate counters

| Group | Count | Meaning |
| --- | ---: | --- |
| Primary-key-backed candidate indexes | 109 | Required row identity, B-tree under the proposed default. |
| Ordinary unique-constraint-backed candidate indexes | 225 | Unconditional unique rules, including scoped parent keys and identity/effect uniqueness. |
| Partial unique index candidates | 21 | Predicate-limited uniqueness rules from physical design. Separate unique indexes, not ordinary unique constraints. |
| Additional workload access-path candidates | 64 | Explicit hot-path filter/order and maintenance patterns, trial against backed indexes. |
| Additional FK path candidates | 152 | Only where a proposed backed/workload path lacks useful leading equality coverage. Evaluate individually before creation. |
| Additional B-tree candidates total | 216 | Proposed secondary candidates, not an unconditional creation list. |
| Total cataloged index candidates | 571 | 109 + 225 + 21 + 64 + 152. The secondary subtotal of 216 is already included. |
| FK relationships covered by a proposed access path | 363 | Every FK has a mapped candidate or existing backed/workload index, including optional/reference paths. |

Counts reconcile the detailed catalog, namely 246 unique enforcement rules split into 225 unconditional ordinary unique-constraint candidates and 21 predicate-limited partial unique index candidates. PostgreSQL implements ordinary primary-key and unique constraints using backing unique indexes. Conditional uniqueness applies through a partial unique index rather than an ordinary unique constraint. [PostgreSQL constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) and [partial indexes](https://www.postgresql.org/docs/current/indexes-partial.html). Count each once. The catalog contains 571 logical candidates, not an installation list or predicted disk size. The 216 additional workload/FK paths especially require benchmarking for actual creation and consolidation. Integrity rules remain required even if their eventual enforcement/index realization is revised and approved. Do not remove uniqueness, referential integrity, owner scope or add redundant copies merely to optimize the count.

B-tree candidates use equality scope/filter columns first, followed by range, order and stable tie-break values. Equality columns may be re-ordered only when query patterns and reference access remain efficient. Partial predicates must be understood by the chosen PostgreSQL version and actual query shape. Parameterized statements and generic plans need proof of partial-predicate applicability. Foreign keys do not automatically create indexes on referencing columns. The coverage catalog below ensures deletion and parent joins have a measured path. If a FK includes owner scope plus a globally unique parent identity, an index leading on that target identity is a reasonable equality candidate because all legitimate matches have the same owner. Still enforce owner predicate and test with row policies. Exact composite paths are candidates when required. Partial indexes are not counted as general FK coverage unless applicability is established, so the catalog uses unconditional candidates for referencing paths.

See [PostgreSQL multicolumn indexes](https://www.postgresql.org/docs/current/indexes-multicolumn.html), [partial indexes](https://www.postgresql.org/docs/current/indexes-partial.html) and [foreign-key constraints](https://www.postgresql.org/docs/current/ddl-constraints.html). These engine mechanisms do not establish selected PostgreSQL version, measured performance or accepted architecture.

## 3. Query catalog by domain

The table access patterns in Physical Schema Design are the detailed per-table inventory. These are principal multi-table queries. All enforce current scope and approved fields, exact revisions and transaction gating. No query is executable SQL.

| Query family | Records and filters / ordering | Consistency and read requirements |
| --- | --- | --- |
| Account authentication | identity.bindings by exact issuer/subject, identity.login_transactions by state_digest/current one-time transaction, identity.sessions by proof digest and current expiry/revocation, identity.learners and identity.access_fences by verified identity. | Current local session, eligibility and effective account fence. Protected credentials, no foreign ownership. Session revocation status always current. |
| Account/privacy and scope recovery | identity.preferences and consent_choices current learner/purpose revision. Identity.privacy_requests owned chronological status. Deletion_decisions via logical confirmation, scope and fence. Recovery receipts/obligations by decision. | Restore same logical status, no queued export implying access. Retired summaries separate, access-safe deleted-account status does not reopen account. |
| Learner dashboard/library | doc.materials by learner, current state, date or approved name sort. Resolve current source and topic/CLO readiness. Evidence.topic_progress by learner/topic only when clean/current. Evidence.concept_states and recommendations for eligible view. | Combine authorized metadata rather than object bytes, no cross-user counts, no invalidated/stale recommendations. Topic completion distinct from understanding. |
| Source details and retrieval | doc.source_revisions → extractions → spans, span_locators/locators and doc.evidence_links/quality_findings. Scope exact learner/material/revision before and after rank. | Verify current source/quality and authorization, no hidden keys, withdrawn data or unsupported visual dependencies. Compare lexical, translated lexical, multilingual vector and hybrid under ADR-010/019 without adopting vector storage. |
| Topic and lesson retrieval | clo.topics, content_versions, objective_versions, blueprint_objectives and sources plus teaching.lessons → lesson_versions, lesson_objectives, confirmed lesson_events and overrides. | Follow compatible current version, only validated accessible ready objective. Contextual ordered turns and verified replies. Derive position from committed event, current content pointer not entitlement. |
| Lesson Q&A and accessibility | teaching.turns by owner/lesson/conversation/ordinal. Reply_versions and citations exact version, accessibility.representations by owner target/revision/kind, caption_text_units by narration/version. Private object read using owner contract. | Query bounded recent permitted context. Validate owner/exposure/source references before transfer/result. No unverified output, audio optional and independent text. |
| Assessment issuance/freshness | assessment.item_targets by blueprint/objective and current eligibility. Item_versions, rubric_versions, prior issuances/exposure_events scoped to learner. Verify equivalent item/translation exposure. | Only appropriate executable item/role and exact scoring contract, held-back solutions never returned to ordinary client/content context. Freshness is semantic/exposure review, not SQL ID difference alone. |
| Assessment history/evaluation | attempts by owner/time or lesson role, issuances/responses by exact occurrence/revision, finishes/finish_responses and evaluations by current revision, feedback_versions by permissible field/exposure. | Confirmed submission distinct from pending evaluation, authoritative scoring only in Assessment, old history owner-authorized and exact revision. Retired summary separate. |
| Evidence recalculation and revision | observations via evaluation/objective, observation_concepts/support_links reverse dependencies, topic_progress, concept_states, recommendations, revision_choices and related choice_assessments, recalculations by trigger fact/dirty state. | Dirty/suppressed projection hidden until current authoritative source checked. Recompute only eligible independent surviving state, no stale score or summary as evidence. |
| Learning measurement | measurement_pairs and pair_matches scoped objective/protocol/window/current eligibility, referenced exact evaluations/issuance/exposure and consent. Cycle_milestones and approved reports/cost attribution. | First independent pre/fresh comparable post, exclusion reasons and consent. Different denominators for completed topic, completed journey cycle, valid pair. Economic spend once from ledger, no cap sum. |
| Queue claim and lease | runtime.jobs due class/priority/age, runtime.admission_policy/scopes and job_admissions, current job_claims open/expiry, operations and owner scope/fences. | Select eligible fairly, protect purge and assessment capacity. Use scoped candidate query and transaction gates, conditional claim generation. No external I/O while locked. |
| Outbox/dedup and effects | runtime.outbox_events due pending, publication_guards by fixed operation/revision, consumer_effects by fact/consumer/effect. | Current owner/dependency before effect, unique logical result/effect and atomic downstream intent. Late old facts cannot revive withdrawn data. |
| AI admission and settlement | spend.policy_guard, caps applicable scope/window, billing_attempts via internal attempt/ref and operations, reservations and cap_allocations by attempt/cap, dispatch_claims, provider_evidence by internal identity, ledger_events/ledger_evidence/allocation_events. | All applicable caps locked/updated atomically. Unknown exposure counted once. Actual settlement/release/adjustment idempotent. No provider ID prerequisite. |
| Deletion and purge | Identity fence/decision, recovery.revocation_receipts and latest independent evidence, owner reverse dependency links (source span → CLO/assessment/lesson/derivative/evidence), artifact_effects and exact object refs, outstanding processor/purge and backup evidence. | Deny immediately, chunk physical removal under narrow scope and preserve unrelated current references. Source-dependent joins address exact versions. Avoid broad cascade or best-effort scan only. |
| Restore/maintenance | Isolated current independent history verification, recovery backup runs/checks and owner scopes/revocation receipts, job/ledger/object/version reconciliation and projection rebuild. | No normal learner serving or external educational dispatch until authorized recovery. Latest independent evidence, current compatibility and no-resurrection verified. |
| Operational monitoring | Minimized runtime.review_events or qualified telemetry by approved purpose, bounded timestamps/status/reason, ownership and retention. | No index over learner raw content, prompts, private secrets or hidden answers in diagnostic system. |

## 4. Unique enforcement access paths

Every primary key PK001–PK109 is a B-tree candidate on the single id column for its named table. It supports exact identity lookup, parent target existence checks and row-lock acquisition by stable identity. The unique owner-plus-id path separately supports scoped references. A single-column identity needs no additional ordering column. Table ownership and owner/composite keys are enumerated in [Physical Schema Design Section 3](PHYSICAL_SCHEMA_DESIGN.md#3-proposed-table-catalog). The following 246 unique enforcement rules each have one candidate index access path. Rows marked Unconditional (including null-safe equality where indicated) constitute 225 ordinary unique-constraint-backed paths. The 21 other rows are partial unique index candidates limited by their specified predicate. They are not FK parent uniqueness targets. Column order shown is the uniqueness lookup/equality path. A null-safe identity rule is proposed where optional components are part of a logical composite key, subject to supported version or equivalent subtype construction. Do not duplicate these with additional non-unique indexes of the same prefix.

| Unique rule | Table | Ordered columns | Predicate / special rule | Supports |
| --- | --- | --- | --- | --- |
| U001 | identity.bindings | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U002 | identity.bindings | issuer, subject | Unconditional | Duplicate exclusion and exact lookup by issuer then subject (equality over full identity) |
| U003 | identity.login_transactions | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U004 | identity.login_transactions | state_digest | Unconditional | Duplicate exclusion and exact lookup by state_digest (equality over full identity) |
| U005 | identity.sessions | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U006 | identity.sessions | token_digest | Unconditional | Duplicate exclusion and exact lookup by token_digest (equality over full identity) |
| U007 | identity.sessions | login_transaction_id | present | Duplicate exclusion and exact lookup by login_transaction_id (equality over full identity) |
| U008 | identity.preferences | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U009 | identity.preferences | learner_id, revision | Unconditional | Duplicate exclusion and exact lookup by learner_id then revision (scope equality first for protected joins and FK target) |
| U010 | identity.preferences | learner_id | superseded_at absent | Duplicate exclusion and exact lookup by learner_id (scope equality first for protected joins and FK target) |
| U011 | identity.consent_choices | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U012 | identity.consent_choices | learner_id, purpose, revision | Unconditional | Duplicate exclusion and exact lookup by learner_id then purpose then revision (scope equality first for protected joins and FK target) |
| U013 | identity.consent_choices | learner_id, purpose | superseded_at absent | Duplicate exclusion and exact lookup by learner_id then purpose (scope equality first for protected joins and FK target) |
| U014 | identity.privacy_requests | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U015 | identity.privacy_requests | operation_id | present | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U016 | identity.deletion_decisions | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U017 | identity.deletion_decisions | operation_id | present | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U018 | identity.deletion_decisions | scope_key, confirmation_key | Unconditional | Duplicate exclusion and exact lookup by scope_key then confirmation_key (equality over full identity) |
| U019 | identity.deletion_decisions | decision_sequence | present | Duplicate exclusion and exact lookup by decision_sequence (equality over full identity) |
| U020 | identity.access_fences | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U021 | identity.access_fences | scope_key | Unconditional | Duplicate exclusion and exact lookup by scope_key (equality over full identity) |
| U022 | identity.access_fences | scope_type, target_ref | Unconditional | Duplicate exclusion and exact lookup by scope_type then target_ref (equality over full identity) |
| U023 | identity.access_fences | scope_learner_id, scope_key | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then scope_key (scope equality first for protected joins and FK target) |
| U024 | doc.materials | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U025 | doc.source_revisions | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U026 | doc.source_revisions | learner_id, material_id, revision | Unconditional | Duplicate exclusion and exact lookup by learner_id then material_id then revision (scope equality first for protected joins and FK target) |
| U027 | doc.source_revisions | intake_id | Unconditional | Duplicate exclusion and exact lookup by intake_id (equality over full identity) |
| U028 | doc.intakes | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U029 | doc.intakes | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U030 | doc.extractions | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U031 | doc.extractions | learner_id, source_id, revision | Unconditional | Duplicate exclusion and exact lookup by learner_id then source_id then revision (scope equality first for protected joins and FK target) |
| U032 | doc.extractions | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U033 | doc.spans | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U034 | doc.spans | learner_id, extraction_id, sequence_no | Unconditional | Duplicate exclusion and exact lookup by learner_id then extraction_id then sequence_no (scope equality first for protected joins and FK target) |
| U035 | doc.locators | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U036 | doc.locators | learner_id, source_id, locator_kind, position, readable_label, span_range | Unconditional, null-safe equality | Duplicate exclusion and exact lookup by learner_id then source_id then locator_kind then position then readable_label then span_range (scope equality first for protected joins and FK target) |
| U037 | doc.span_locators | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U038 | doc.span_locators | span_id, locator_id, ordinal | Unconditional | Duplicate exclusion and exact lookup by span_id then locator_id then ordinal (equality over full identity) |
| U039 | doc.interpretations | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U040 | doc.candidates | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U041 | doc.candidates | extraction_id, sequence_no | Unconditional | Duplicate exclusion and exact lookup by extraction_id then sequence_no (equality over full identity) |
| U042 | doc.quality_findings | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U043 | doc.quality_findings | learner_id, extraction_id, finding_key, review_revision | Unconditional | Duplicate exclusion and exact lookup by learner_id then extraction_id then finding_key then review_revision (scope equality first for protected joins and FK target) |
| U044 | doc.evidence_links | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U045 | doc.evidence_links | interpretation_id, candidate_id, finding_id, span_id, target_interpretation_id, locator_id, role, ordinal | Unconditional, null-safe equality | Duplicate exclusion and exact lookup by interpretation_id then candidate_id then finding_id then span_id then target_interpretation_id then locator_id then role then ordinal (equality over full identity) |
| U046 | clo.topics | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U047 | clo.topics | material_id, navigation_order | Unconditional | Duplicate exclusion and exact lookup by material_id then navigation_order (equality over full identity) |
| U048 | clo.content_versions | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U049 | clo.content_versions | topic_id, revision | Unconditional | Duplicate exclusion and exact lookup by topic_id then revision (equality over full identity) |
| U050 | clo.content_versions | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U051 | clo.concept_versions | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U052 | clo.concept_versions | concept_key, revision | Unconditional | Duplicate exclusion and exact lookup by concept_key then revision (equality over full identity) |
| U053 | clo.concepts_in_content | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U054 | clo.concepts_in_content | content_id, concept_id | Unconditional | Duplicate exclusion and exact lookup by content_id then concept_id (equality over full identity) |
| U055 | clo.concept_edges | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U056 | clo.concept_edges | content_id, from_concept_id, to_concept_id, role | Unconditional | Duplicate exclusion and exact lookup by content_id then from_concept_id then to_concept_id then role (equality over full identity) |
| U057 | clo.objective_versions | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U058 | clo.objective_versions | objective_key, revision | Unconditional | Duplicate exclusion and exact lookup by objective_key then revision (equality over full identity) |
| U059 | clo.objective_versions | content_id, ordinal | Unconditional | Duplicate exclusion and exact lookup by content_id then ordinal (equality over full identity) |
| U060 | clo.objective_concepts | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U061 | clo.objective_concepts | objective_id, concept_id, role | Unconditional | Duplicate exclusion and exact lookup by objective_id then concept_id then role (equality over full identity) |
| U062 | clo.source_dependencies | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U063 | clo.source_dependencies | content_id, objective_id, span_id, role, ordinal | Unconditional, null-safe equality | Duplicate exclusion and exact lookup by content_id then objective_id then span_id then role then ordinal (equality over full identity) |
| U064 | clo.dependency_quality | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U065 | clo.dependency_quality | dependency_id, finding_id | Unconditional | Duplicate exclusion and exact lookup by dependency_id then finding_id (equality over full identity) |
| U066 | clo.blueprint_versions | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U067 | clo.blueprint_versions | blueprint_key, revision | Unconditional | Duplicate exclusion and exact lookup by blueprint_key then revision (equality over full identity) |
| U068 | clo.blueprint_objectives | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U069 | clo.blueprint_objectives | blueprint_id, objective_id, guidance_role | Unconditional | Duplicate exclusion and exact lookup by blueprint_id then objective_id then guidance_role (equality over full identity) |
| U070 | clo.compatibility_findings | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U071 | clo.compatibility_findings | learner_id, review_key, revision | Unconditional | Duplicate exclusion and exact lookup by learner_id then review_key then revision (scope equality first for protected joins and FK target) |
| U072 | clo.compatibility_targets | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U073 | clo.compatibility_targets | finding_id, content_id, objective_id, blueprint_id, suitability_id, access_finding_id, role | Unconditional, null-safe equality | Duplicate exclusion and exact lookup by finding_id then content_id then objective_id then blueprint_id then suitability_id then access_finding_id then role (equality over full identity) |
| U074 | teaching.lessons | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U075 | teaching.lessons | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U076 | teaching.lesson_versions | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U077 | teaching.lesson_versions | lesson_id, revision | Unconditional | Duplicate exclusion and exact lookup by lesson_id then revision (equality over full identity) |
| U078 | teaching.lesson_versions | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U079 | teaching.lesson_objectives | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U080 | teaching.lesson_objectives | lesson_id, lesson_version_id, objective_id, role | Unconditional, null-safe equality | Duplicate exclusion and exact lookup by lesson_id then lesson_version_id then objective_id then role (equality over full identity) |
| U081 | teaching.lesson_events | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U082 | teaching.lesson_events | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U083 | teaching.lesson_events | lesson_id, sequence_no | Unconditional | Duplicate exclusion and exact lookup by lesson_id then sequence_no (equality over full identity) |
| U084 | teaching.lesson_events | lesson_version_id | event_kind=end | Duplicate exclusion and exact lookup by lesson_version_id (equality over full identity) |
| U085 | teaching.overrides | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U086 | teaching.overrides | lesson_id, revision | Unconditional | Duplicate exclusion and exact lookup by lesson_id then revision (equality over full identity) |
| U087 | teaching.overrides | lesson_id | superseded_at absent | Duplicate exclusion and exact lookup by lesson_id (equality over full identity) |
| U088 | teaching.turns | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U089 | teaching.turns | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U090 | teaching.turns | lesson_id, conversation_key, ordinal | Unconditional | Duplicate exclusion and exact lookup by lesson_id then conversation_key then ordinal (equality over full identity) |
| U091 | teaching.reply_versions | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U092 | teaching.reply_versions | turn_id, revision | Unconditional | Duplicate exclusion and exact lookup by turn_id then revision (equality over full identity) |
| U093 | teaching.reply_versions | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U094 | teaching.citations | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U095 | teaching.citations | lesson_version_id, reply_version_id, objective_id, span_id, claim_ref, ordinal | Unconditional, null-safe equality | Duplicate exclusion and exact lookup by lesson_version_id then reply_version_id then objective_id then span_id then claim_ref then ordinal (equality over full identity) |
| U096 | teaching.activities | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U097 | teaching.activities | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U098 | assessment.suitability | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U099 | assessment.suitability | blueprint_id, review_revision | Unconditional | Duplicate exclusion and exact lookup by blueprint_id then review_revision (equality over full identity) |
| U100 | assessment.suitability_targets | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U101 | assessment.suitability_targets | suitability_id, objective_id, item_id, rubric_id, access_finding_id, role | Unconditional, null-safe equality | Duplicate exclusion and exact lookup by suitability_id then objective_id then item_id then rubric_id then access_finding_id then role (equality over full identity) |
| U102 | assessment.item_versions | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U103 | assessment.item_versions | item_key, revision | Unconditional | Duplicate exclusion and exact lookup by item_key then revision (equality over full identity) |
| U104 | assessment.item_choices | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U105 | assessment.item_choices | item_id, ordinal | Unconditional | Duplicate exclusion and exact lookup by item_id then ordinal (equality over full identity) |
| U106 | assessment.item_targets | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U107 | assessment.item_targets | item_id, blueprint_id, objective_id, span_id, role | Unconditional, null-safe equality | Duplicate exclusion and exact lookup by item_id then blueprint_id then objective_id then span_id then role (equality over full identity) |
| U108 | assessment.rubric_versions | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U109 | assessment.rubric_versions | item_id, revision | Unconditional | Duplicate exclusion and exact lookup by item_id then revision (equality over full identity) |
| U110 | assessment.attempts | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U111 | assessment.attempts | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U112 | assessment.issuances | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U113 | assessment.issuances | attempt_id, ordinal | Unconditional | Duplicate exclusion and exact lookup by attempt_id then ordinal (equality over full identity) |
| U114 | assessment.exposure_events | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U115 | assessment.exposure_events | issuance_id, event_key | Unconditional | Duplicate exclusion and exact lookup by issuance_id then event_key (equality over full identity) |
| U116 | assessment.responses | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U117 | assessment.responses | issuance_id, revision | Unconditional | Duplicate exclusion and exact lookup by issuance_id then revision (equality over full identity) |
| U118 | assessment.responses | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U119 | assessment.responses | issuance_id | first_independent true | Duplicate exclusion and exact lookup by issuance_id (equality over full identity) |
| U120 | assessment.finishes | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U121 | assessment.finishes | attempt_id | Unconditional | Duplicate exclusion and exact lookup by attempt_id (equality over full identity) |
| U122 | assessment.finishes | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U123 | assessment.finish_responses | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U124 | assessment.finish_responses | response_id | Unconditional | Duplicate exclusion and exact lookup by response_id (equality over full identity) |
| U125 | assessment.finish_responses | finish_id, issuance_id | Unconditional | Duplicate exclusion and exact lookup by finish_id then issuance_id (equality over full identity) |
| U126 | assessment.evaluations | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U127 | assessment.evaluations | response_id, revision | Unconditional | Duplicate exclusion and exact lookup by response_id then revision (equality over full identity) |
| U128 | assessment.evaluations | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U129 | assessment.evaluations | response_id | state=current | Duplicate exclusion and exact lookup by response_id (equality over full identity) |
| U130 | assessment.feedback_versions | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U131 | assessment.feedback_versions | evaluation_id, revision | Unconditional | Duplicate exclusion and exact lookup by evaluation_id then revision (equality over full identity) |
| U132 | assessment.feedback_sources | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U133 | assessment.feedback_sources | feedback_id, span_id, role | Unconditional | Duplicate exclusion and exact lookup by feedback_id then span_id then role (equality over full identity) |
| U134 | assessment.corrections | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U135 | assessment.corrections | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U136 | assessment.correction_targets | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U137 | assessment.correction_targets | correction_id, item_id, rubric_id, attempt_id, evaluation_id, role | Unconditional, null-safe equality | Duplicate exclusion and exact lookup by correction_id then item_id then rubric_id then attempt_id then evaluation_id then role (equality over full identity) |
| U138 | assessment.retired_summaries | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U139 | assessment.retired_summaries | decision_id, retired_attempt_ref, retired_version_ref | retired_attempt_ref present (nulls not distinct), null-safe equality | Duplicate exclusion and exact lookup by decision_id then retired_attempt_ref then retired_version_ref (equality over full identity) |
| U140 | assessment.retired_summaries | decision_id, summary_key | Unconditional | Duplicate exclusion and exact lookup by decision_id then summary_key (equality over full identity) |
| U141 | evidence.observations | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U142 | evidence.observations | evaluation_id, objective_id, derivation_revision | Unconditional | Duplicate exclusion and exact lookup by evaluation_id then objective_id then derivation_revision (equality over full identity) |
| U143 | evidence.observations | evaluation_id, objective_id | is_current true | Duplicate exclusion and exact lookup by evaluation_id then objective_id (equality over full identity) |
| U144 | evidence.observation_concepts | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U145 | evidence.observation_concepts | observation_id, concept_id | Unconditional | Duplicate exclusion and exact lookup by observation_id then concept_id (equality over full identity) |
| U146 | evidence.topic_progress | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U147 | evidence.topic_progress | learner_id, topic_id | Unconditional | Duplicate exclusion and exact lookup by learner_id then topic_id (scope equality first for protected joins and FK target) |
| U148 | evidence.concept_states | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U149 | evidence.concept_states | learner_id, concept_id | Unconditional | Duplicate exclusion and exact lookup by learner_id then concept_id (scope equality first for protected joins and FK target) |
| U150 | evidence.recommendations | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U151 | evidence.recommendations | recommendation_key, revision | Unconditional | Duplicate exclusion and exact lookup by recommendation_key then revision (equality over full identity) |
| U152 | evidence.recommendations | recommendation_key | is_current true | Duplicate exclusion and exact lookup by recommendation_key (equality over full identity) |
| U153 | evidence.support_links | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U154 | evidence.support_links | concept_state_id, recommendation_id, observation_id, role | Unconditional, null-safe equality | Duplicate exclusion and exact lookup by concept_state_id then recommendation_id then observation_id then role (equality over full identity) |
| U155 | evidence.revision_choices | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U156 | evidence.revision_choices | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U157 | evidence.choice_assessments | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U158 | evidence.choice_assessments | choice_id, attempt_id, role | Unconditional | Duplicate exclusion and exact lookup by choice_id then attempt_id then role (equality over full identity) |
| U159 | evidence.measurement_pairs | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U160 | evidence.measurement_pairs | learner_id, objective_id, protocol_ref, window_ref, revision | Unconditional | Duplicate exclusion and exact lookup by learner_id then objective_id then protocol_ref then window_ref then revision (scope equality first for protected joins and FK target) |
| U161 | evidence.measurement_pairs | learner_id, objective_id, protocol_ref, window_ref | is_current true | Duplicate exclusion and exact lookup by learner_id then objective_id then protocol_ref then window_ref (scope equality first for protected joins and FK target) |
| U162 | evidence.pair_matches | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U163 | evidence.pair_matches | pair_id, match_no | Unconditional | Duplicate exclusion and exact lookup by pair_id then match_no (equality over full identity) |
| U164 | evidence.pair_matches | pair_id, pre_evaluation_id | present | Duplicate exclusion and exact lookup by pair_id then pre_evaluation_id (equality over full identity) |
| U165 | evidence.pair_matches | pair_id, post_evaluation_id | present | Duplicate exclusion and exact lookup by pair_id then post_evaluation_id (equality over full identity) |
| U166 | evidence.recalculations | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U167 | evidence.recalculations | fact_id, progress_id, concept_state_id, recommendation_id, pair_id, observation_id, derivation_revision | Unconditional, null-safe equality | Duplicate exclusion and exact lookup by fact_id then progress_id then concept_state_id then recommendation_id then pair_id then observation_id then derivation_revision (equality over full identity) |
| U168 | evidence.pilot_reports | protocol_ref, cohort_ref, window_start, window_end, revision, purpose | Unconditional | Duplicate exclusion and exact lookup by protocol_ref then cohort_ref then window_start then window_end then revision then purpose (equality over full identity) |
| U169 | evidence.cycle_milestones | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U170 | evidence.cycle_milestones | lesson_id, milestone_key | Unconditional | Duplicate exclusion and exact lookup by lesson_id then milestone_key (equality over full identity) |
| U171 | accessibility.representations | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U172 | accessibility.representations | representation_key, revision | Unconditional | Duplicate exclusion and exact lookup by representation_key then revision (equality over full identity) |
| U173 | accessibility.representations | operation_id | Unconditional | Duplicate exclusion and exact lookup by operation_id (equality over full identity) |
| U174 | accessibility.findings | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U175 | accessibility.findings | learner_id, review_key, revision | Unconditional | Duplicate exclusion and exact lookup by learner_id then review_key then revision (scope equality first for protected joins and FK target) |
| U176 | accessibility.caption_text_units | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U177 | accessibility.caption_text_units | narration_id, version, unit_kind, ordinal | Unconditional | Duplicate exclusion and exact lookup by narration_id then version then unit_kind then ordinal (equality over full identity) |
| U178 | accessibility.caption_text_units | narration_id, version | unit_kind=transcript | Duplicate exclusion and exact lookup by narration_id then version (equality over full identity) |
| U179 | doc.retrieval_profiles | strategy, revision | Unconditional | Duplicate exclusion and exact lookup by strategy then revision (equality over full identity) |
| U180 | runtime.object_versions | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U181 | runtime.object_versions | store_scope, object_ref, object_version | Unconditional | Duplicate exclusion and exact lookup by store_scope then object_ref then object_version (equality over full identity) |
| U182 | runtime.artifact_effects | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U183 | runtime.artifact_effects | object_id, effect_key | Unconditional | Duplicate exclusion and exact lookup by object_id then effect_key (equality over full identity) |
| U184 | runtime.operations | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U185 | runtime.operations | scope_key, action_kind, client_key | Unconditional | Duplicate exclusion and exact lookup by scope_key then action_kind then client_key (equality over full identity) |
| U186 | runtime.jobs | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U187 | runtime.jobs | origin_key, stage_kind, intended_revision | Unconditional | Duplicate exclusion and exact lookup by origin_key then stage_kind then intended_revision (equality over full identity) |
| U188 | runtime.job_claims | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U189 | runtime.job_claims | job_id, generation | Unconditional | Duplicate exclusion and exact lookup by job_id then generation (equality over full identity) |
| U190 | runtime.job_claims | job_id | released_at absent | Duplicate exclusion and exact lookup by job_id (equality over full identity) |
| U191 | runtime.job_events | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U192 | runtime.job_events | job_id, event_key | Unconditional | Duplicate exclusion and exact lookup by job_id then event_key (equality over full identity) |
| U193 | runtime.publication_guards | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U194 | runtime.publication_guards | operation_id, result_kind, intended_revision | Unconditional | Duplicate exclusion and exact lookup by operation_id then result_kind then intended_revision (equality over full identity) |
| U195 | runtime.outbox_events | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U196 | runtime.outbox_events | fact_owner, owner_fact_key, fact_revision, route | Unconditional | Duplicate exclusion and exact lookup by fact_owner then owner_fact_key then fact_revision then route (equality over full identity) |
| U197 | runtime.consumer_effects | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U198 | runtime.consumer_effects | fact_id, consumer_kind, effect_kind, intended_revision | Unconditional | Duplicate exclusion and exact lookup by fact_id then consumer_kind then effect_kind then intended_revision (equality over full identity) |
| U199 | runtime.admission_scopes | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U200 | runtime.admission_scopes | admission_key, policy_revision, resource_kind | Unconditional | Duplicate exclusion and exact lookup by admission_key then policy_revision then resource_kind (equality over full identity) |
| U201 | runtime.admission_scopes | admission_key, resource_kind | effective true | Duplicate exclusion and exact lookup by admission_key then resource_kind (equality over full identity) |
| U202 | runtime.job_admissions | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U203 | runtime.job_admissions | job_id, admission_id | Unconditional | Duplicate exclusion and exact lookup by job_id then admission_id (equality over full identity) |
| U204 | recovery.revocation_receipts | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U205 | recovery.revocation_receipts | decision_id | Unconditional | Duplicate exclusion and exact lookup by decision_id (equality over full identity) |
| U206 | recovery.revocation_receipts | decision_sequence | Unconditional | Duplicate exclusion and exact lookup by decision_sequence (equality over full identity) |
| U207 | recovery.revocation_receipts | independent_ref | Unconditional | Duplicate exclusion and exact lookup by independent_ref (equality over full identity) |
| U208 | recovery.purge_obligations | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U209 | recovery.purge_obligations | receipt_id, owner_domain, effect_key | Unconditional | Duplicate exclusion and exact lookup by receipt_id then owner_domain then effect_key (equality over full identity) |
| U210 | recovery.processor_obligations | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U211 | recovery.processor_obligations | processor_ref, effect_key | Unconditional | Duplicate exclusion and exact lookup by processor_ref then effect_key (equality over full identity) |
| U212 | recovery.backup_runs | record_kind, backup_ref, restore_run_key | Unconditional, null-safe equality | Duplicate exclusion and exact lookup by record_kind then backup_ref then restore_run_key (equality over full identity) |
| U213 | recovery.run_checks | run_id, check_key | Unconditional | Duplicate exclusion and exact lookup by run_id then check_key (equality over full identity) |
| U214 | runtime.review_events | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U215 | runtime.review_events | event_key | Unconditional | Duplicate exclusion and exact lookup by event_key (equality over full identity) |
| U216 | spend.task_bases | task_kind, provider_ref, model_ref, template_version, output_schema_version, pricing_revision, basis_revision | Unconditional | Duplicate exclusion and exact lookup by task_kind then provider_ref then model_ref then template_version then output_schema_version then pricing_revision then basis_revision (equality over full identity) |
| U217 | spend.policy_guard | authority_key | Unconditional | Duplicate exclusion and exact lookup by authority_key (equality over full identity) |
| U218 | spend.caps | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U219 | spend.caps | cap_kind, cap_scope_namespace, cap_subject_id, window_start, window_end | Unconditional | Stable typed cap subject/window identity with all components non-null. Equality on kind, canonical namespace and authoritative subject before exact window. Policy revisions do not create a new balance. Live optional scope references are authorization context, not alternative identity keys. |
| U221 | spend.billing_attempts | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U222 | spend.billing_attempts | application_ref | Unconditional | Duplicate exclusion and exact lookup by application_ref (equality over full identity) |
| U223 | spend.reservations | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U224 | spend.reservations | billing_attempt_id | Unconditional | Duplicate exclusion and exact lookup by billing_attempt_id (equality over full identity) |
| U225 | spend.cap_allocations | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U226 | spend.cap_allocations | reservation_id, cap_id | Unconditional | Duplicate exclusion and exact lookup by reservation_id then cap_id (equality over full identity) |
| U227 | spend.dispatch_claims | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U228 | spend.dispatch_claims | reservation_id | Unconditional | Duplicate exclusion and exact lookup by reservation_id (equality over full identity) |
| U229 | spend.dispatch_claims | operation_ref | Unconditional | Duplicate exclusion and exact lookup by operation_ref (equality over full identity) |
| U230 | spend.provider_evidence | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U231 | spend.provider_evidence | billing_attempt_id, evidence_key | Unconditional | Duplicate exclusion and exact lookup by billing_attempt_id then evidence_key (equality over full identity) |
| U232 | spend.ledger_events | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U233 | spend.ledger_events | reservation_id, event_key | Unconditional | Duplicate exclusion and exact lookup by reservation_id then event_key (equality over full identity) |
| U234 | spend.ledger_events | reservation_id | event_kind=initial_settlement | Duplicate exclusion and exact lookup by reservation_id (equality over full identity) |
| U235 | spend.ledger_events | reservation_id | event_kind=unused_release | Duplicate exclusion and exact lookup by reservation_id (equality over full identity) |
| U236 | spend.ledger_evidence | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U237 | spend.ledger_evidence | ledger_event_id, evidence_id | Unconditional | Duplicate exclusion and exact lookup by ledger_event_id then evidence_id (equality over full identity) |
| U238 | spend.allocation_events | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U239 | spend.allocation_events | ledger_event_id, allocation_id | Unconditional | Duplicate exclusion and exact lookup by ledger_event_id then allocation_id (equality over full identity) |
| U240 | spend.cost_attribution | scope_learner_id, id | Unconditional | Duplicate exclusion and exact lookup by scope_learner_id then id (scope equality first for protected joins and FK target) |
| U241 | spend.cost_attribution | billing_attempt_id, billing_window_key, purpose | Unconditional | Duplicate exclusion and exact lookup by billing_attempt_id then billing_window_key then purpose (equality over full identity) |
| U242 | runtime.admission_policy | authority_key | Unconditional | Duplicate exclusion and exact lookup by authority_key (equality over full identity) |
| U243 | clo.blueprint_concepts | learner_id, id | Unconditional | Duplicate exclusion and exact lookup by learner_id then id (scope equality first for protected joins and FK target) |
| U244 | clo.blueprint_concepts | blueprint_objective_id, concept_id | Unconditional | Duplicate exclusion and exact lookup by blueprint_objective_id then concept_id (equality over full identity) |
| U245 | spend.ledger_events | economic_effect_key | Unconditional | Shared economic-effect lookup rejects the same qualified charge/adjustment across different reservations |
| U246 | runtime.operation_scope_links | scope_learner_id, id | Unconditional | Same-scope reference and exact owner lookup |
| U247 | runtime.operation_scope_links | operation_id, dispatch_id, fence_key, resource_kind, resource_version_ref, role | Unconditional, null-safe equality | Distinct typed input scope or dispatch snapshot per operation; leading operation_id for full scope-set lookup |

## 5. Additional B-tree workload candidates

The following are review candidates, not immediate creation commitments. Each has an explicit query and order rationale. Predicate paths require an equivalent query condition, current scope checks remain independent. Compare against constraint indexes before deciding which actually help.

| Index | Table | Ordered key columns | Partial predicate | Query and order rationale |
| --- | --- | --- | --- | --- |
| IX001 | identity.learners | access_state, id | None | Approved scoped operations, account retirement scan by state then stable ID. No global learner dashboard. |
| IX002 | identity.bindings | learner_id, binding_state, id | None | Learner bindings and account revocation. Owner equality then disposition and stable key. |
| IX003 | identity.login_transactions | expires_at, id | status=pending | Expiry scan of pending transactions. Ordered expiry then stable tie-break. |
| IX004 | identity.sessions | learner_id, revoked_at, id | None | Account session revoke/current active lookup. Owner then revocation and ID. |
| IX005 | identity.sessions | expires_at, id | revoked_at absent | Expiry cleanup of live sessions, time then stable ID. |
| IX006 | identity.privacy_requests | learner_id, opened_at DESC, id DESC | None | Own privacy request history, equality then descending time and tie-break. |
| IX007 | identity.deletion_decisions | scope_learner_id, state, confirmed_at DESC, id | None | Current deletion decision/review within allowed scope, filter state before ordered confirmation. |
| IX008 | doc.materials | learner_id, uploaded_at DESC, id DESC | None | Library cursor page newest-first. Owner prior to time and stable ID. |
| IX009 | doc.materials | learner_id, state, uploaded_at DESC, id DESC | None | Filtered library ready/processing status by owner and state then date. Evaluate against generic list. |
| IX010 | doc.materials | learner_id, display_name, id | None | Owned name-sorted listing, explicit approved sort/collation, tie by ID. Not a substring text index. |
| IX011 | doc.extractions | learner_id, source_id, state, revision DESC | None | Exact source extraction readiness/history, equality before most recent revision. |
| IX012 | doc.quality_findings | learner_id, extraction_id, finding_key, review_revision DESC | None | Latest quality review per finding, exact extraction and key before descending review. |
| IX013 | doc.spans | learner_id, extraction_id, sequence_no | quality_state=validated | Read ordered eligible candidate spans, recheck current quality and owner. Partial only when matching predicate. |
| IX014 | doc.retrieval_profiles | strategy, state, revision DESC | None | Select approved strategy revision after qualification, strategy/state first. |
| IX015 | clo.topics | learner_id, material_id, state, navigation_order, id | None | Owned ready topic outline, filter readiness and order. |
| IX016 | clo.content_versions | learner_id, topic_id, state, revision DESC | None | Current/compatible content revision lookup and history with explicit pointer check. |
| IX017 | clo.objective_versions | learner_id, content_id, readiness, ordinal, id | None | Published independently ready objective list in order. |
| IX018 | clo.source_dependencies | learner_id, span_id, content_id | None | Reverse source withdrawal by exact span, owner first then content. Evaluate FK-only alternative. |
| IX019 | clo.blueprint_versions | learner_id, content_id, readiness, revision DESC | None | Current blueprint/ready validation context. |
| IX020 | clo.compatibility_findings | learner_id, review_key, revision DESC | None | Latest comparison finding by authorized key. |
| IX021 | teaching.lessons | learner_id, created_at DESC, id DESC | None | Current owner lesson history/resume list. |
| IX022 | teaching.lesson_events | learner_id, lesson_id, sequence_no DESC | None | Latest confirmed position, stable lesson equality then descending event order. |
| IX023 | teaching.turns | learner_id, lesson_id, conversation_key, ordinal DESC, id DESC | None | Bounded latest conversational context, scope before chronological turn order. |
| IX024 | teaching.reply_versions | learner_id, turn_id, state, revision DESC | None | Recover current verified answer for authorized turn. |
| IX025 | assessment.item_targets | learner_id, blueprint_id, item_id | blueprint_id present | Candidate eligible item set by exact blueprint, verify objective, exposure and item state via joins. |
| IX026 | assessment.item_targets | learner_id, objective_id, item_id | objective_id present | Objective-aligned item selection. Distinct from blueprint target filter. |
| IX027 | assessment.issuances | learner_id, item_id, issued_at DESC, id DESC | None | Freshness/prior item exposure across owned attempts. Verify equivalents through source/version. |
| IX028 | assessment.attempts | learner_id, context_at DESC, id DESC | None | Authorized attempt history cursor newest first. |
| IX029 | assessment.attempts | learner_id, lesson_id, role, context_at DESC | None | Following-lesson role lookup for progress and attempt state. |
| IX030 | assessment.responses | learner_id, issuance_id, revision DESC | None | Latest accepted response revision under issued occurrence. Finish snapshots remain authoritative. |
| IX031 | assessment.evaluations | learner_id, response_id, state, revision DESC | None | Current scoring result plus historical revisions and invalidation. Restricted owner only. |
| IX032 | assessment.feedback_versions | learner_id, evaluation_id, state, revision DESC | None | Current released feedback exact evaluation and scope. |
| IX033 | assessment.retired_summaries | learner_id, attempt_date DESC, id DESC | None | Inactive summary separately labelled history/export. No active evidence join. |
| IX034 | evidence.observations | learner_id, objective_id, observed_at DESC, id DESC | is_current true and eligibility=eligible | Current valid objective observations, authorized only. Exact Assessment lookup still required. |
| IX035 | evidence.topic_progress | learner_id, state, updated_at DESC, id DESC | dirty false | Current clean topic state dashboard. Revoke check before returning. |
| IX036 | evidence.concept_states | learner_id, state, updated_at DESC, id DESC | dirty false | Current eligible concept evidence list. Benchmark against owner-only list. |
| IX037 | evidence.recommendations | learner_id, disposition, priority, id | is_current true and dirty false | Explainable current recommendation choices, filtered before prioritized ordering. |
| IX038 | evidence.measurement_pairs | learner_id, protocol_ref, window_ref, objective_id | is_current true and inclusion_state=eligible | Current eligible pair basis for approved report and recalculation. |
| IX039 | evidence.recalculations | state, fact_id, id | state in dirty/suppressed | Pending recalculation by status then fact and stable ID. |
| IX040 | evidence.cycle_milestones | learner_id, milestone_kind, occurred_at, id | None | Approved cohort cycle milestones, learner and kind before window bound. |
| IX041 | evidence.pilot_reports | protocol_ref, cohort_ref, window_start, revision DESC | None | Approved reporting context, current revision and window. |
| IX042 | accessibility.representations | learner_id, representation_key, revision DESC | None | Latest revision lookup with exact owner-target and ready state validation. |
| IX043 | accessibility.caption_text_units | learner_id, narration_id, version, unit_kind, ordinal | None | Exact narration caption order or full transcript, owner scope. |
| IX044 | runtime.operations | scope_key, state, created_at DESC, id DESC | None | Authorized durable operation history/status. Same-key lookup uses uniqueness. |
| IX045 | runtime.jobs | queue_class, priority_bucket, due_at, created_at, id | state in queued/retry_waiting | Claim candidate ordered class/approved priority then due/age/tie. Validate owner fairness, eligibility, lease/fence. |
| IX046 | runtime.jobs | scope_learner_id, queue_class, state, due_at, id | None | Per-learner backlog, fairness and revocation scans (scope and class before state/due). |
| IX047 | runtime.job_claims | expires_at, job_id | released_at absent | Expired open lease scan, current generation checked under job lock. |
| IX048 | runtime.job_events | job_id, recorded_at DESC, id DESC | None | Retry/reconciliation disposition history for job. |
| IX049 | runtime.outbox_events | state, due_at, id | state=pending | Due committed downstream dispatch scan. No inference from publication candidate. |
| IX050 | runtime.object_versions | state, cleanup_fenced, id | None | Reconcile staged/orphan/cleanup candidate states, exact version reference checked before effect. |
| IX051 | runtime.artifact_effects | state, object_id, id | state in pending/unknown/failed | Pending ambiguous object effect resolution, exact target key. |
| IX052 | runtime.admission_scopes | policy_id, queue_class, last_served_at, id | effective true | Policy-scoped learner rotation evidence. Actual scheduling must respect resource scope and protected capacity. |
| IX053 | runtime.review_events | event_kind, recorded_at DESC, id DESC | None | Restricted operational incident chronology. No private text index. |
| IX054 | recovery.purge_obligations | state, deadline_at, id | state in pending/running/unknown/overdue | Due/overdue reconciliation work, state then time and stable tie. |
| IX055 | recovery.purge_obligations | receipt_id, owner_domain, state, id | None | Deletion decision progress by owner and status. Scoped purge. |
| IX056 | recovery.processor_obligations | status, processor_ref, id | status in requested/pending/unverifiable/overdue | Processor removal reconciliation queue, restrict evidence scope. |
| IX057 | recovery.backup_runs | state, expiry_at, id | record_kind=backup | Restricted backup expiry candidates, no ordinary read. |
| IX058 | recovery.run_checks | run_id, result, id | None | Recovery run outstanding/failed security checks. |
| IX059 | spend.caps | policy_id, cap_kind, cap_scope_namespace, cap_subject_id, window_start, window_end, state, id | None | Resolve all applicable caps under stable policy guard, equality on policy and typed canonical subject then relevant time range/state; verify exact complete set. Measure against U219 and actual guard/query plans before creating. |
| IX060 | spend.billing_attempts | operation_id, created_at, id | None | Same operation multiple explicitly billable attempts ordered, inspect previous exposure. |
| IX061 | spend.billing_attempts | state, created_at, id | state in unknown/disputed | Unknown exposure reconciliation queue, no dispatch retry from status. |
| IX062 | spend.provider_evidence | scope_learner_id, provider_request_ref, billing_attempt_id | provider_request_ref present | Scoped qualified provider ID lookup once known. ID can be absent, internal ref remains authority. |
| IX063 | spend.ledger_events | reservation_id, recorded_at, id | None | Ordered economic effects and adjustment reconciliation. Unique event key for replay. |
| IX064 | spend.cost_attribution | cohort_ref, billing_window_key, billing_attempt_id | None | Approved cohort/window reporting, one economic attempt path and no cap-allocation double count. |

## 6. Foreign-key lookup and deletion access paths

The following additional candidates cover referencing-side equality queries where a constraint-backed or workload index did not provide an adequate leading key. Exact parent identity equality (including owner where applicable) supports dependency traversal, parent delete/update referential checks, reverse invalidation and scoped reconciliation. All are B-tree candidates. For optional/review-only/system metadata paths, measure actual join and purge cost before creating. No blanket create-all instruction. Unique target-side scope keys are required independently of referencing-path optimization.

| Index | Referencing table | Ordered key columns | Supports and rationale |
| --- | --- | --- | --- |
| IX065 | identity.learners | id, fence_key | Reverse dependency lookup for F001 from identity.access_fences. Equality on id, fence_key supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX066 | identity.login_transactions | scope_learner_id, binding_id | Reverse dependency lookup for F003 from identity.bindings. Equality on scope_learner_id, binding_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX067 | identity.sessions | learner_id, binding_id | Reverse dependency lookup for F005 from identity.bindings. Equality on learner_id, binding_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX068 | identity.sessions | learner_id, login_transaction_id | Reverse dependency lookup for F006 from identity.login_transactions. Equality on learner_id, login_transaction_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX069 | identity.sessions | learner_id, predecessor_id | Reverse dependency lookup for F007 from identity.sessions. Equality on learner_id, predecessor_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX070 | identity.privacy_requests | learner_id, operation_id | Reverse dependency lookup for F011 from runtime.operations. Equality on learner_id, operation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX071 | identity.privacy_requests | learner_id, result_object_id | Reverse dependency lookup for F012 from runtime.object_versions. Equality on learner_id, result_object_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX072 | identity.deletion_decisions | operation_id | Reverse dependency lookup for F013 from runtime.operations. Equality on operation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX073 | identity.access_fences | latest_decision_id | Reverse dependency lookup for F015 from identity.deletion_decisions. Equality on latest_decision_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX074 | doc.materials | learner_id, fence_key | Reverse dependency lookup for F018 from identity.access_fences. Equality on learner_id, fence_key supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX075 | doc.materials | learner_id, current_source_id | Reverse dependency lookup for F019 from doc.source_revisions. Equality on learner_id, current_source_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX076 | doc.source_revisions | learner_id, object_id | Reverse dependency lookup for F022 from runtime.object_versions. Equality on learner_id, object_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX077 | doc.source_revisions | learner_id, predecessor_id | Reverse dependency lookup for F024 from doc.source_revisions. Equality on learner_id, predecessor_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX078 | doc.intakes | learner_id, material_id | Reverse dependency lookup for F027 from doc.materials. Equality on learner_id, material_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX079 | doc.intakes | learner_id, candidate_object_id | Reverse dependency lookup for F028 from runtime.object_versions. Equality on learner_id, candidate_object_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX080 | doc.extractions | task_basis_id | Reverse dependency lookup for F032 from spend.task_bases. Equality on task_basis_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX081 | doc.extractions | learner_id, predecessor_id | Reverse dependency lookup for F033 from doc.extractions. Equality on learner_id, predecessor_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX082 | doc.span_locators | learner_id, locator_id | Reverse dependency lookup for F040 from doc.locators. Equality on learner_id, locator_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX083 | doc.interpretations | learner_id, extraction_id | Reverse dependency lookup for F042 from doc.extractions. Equality on learner_id, extraction_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX084 | doc.quality_findings | learner_id, report_id | Reverse dependency lookup for F047 from identity.privacy_requests. Equality on learner_id, report_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX085 | doc.quality_findings | learner_id, prior_id | Reverse dependency lookup for F048 from doc.quality_findings. Equality on learner_id, prior_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX086 | doc.evidence_links | learner_id, candidate_id | Reverse dependency lookup for F051 from doc.candidates. Equality on learner_id, candidate_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX087 | doc.evidence_links | learner_id, finding_id | Reverse dependency lookup for F052 from doc.quality_findings. Equality on learner_id, finding_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX088 | doc.evidence_links | learner_id, span_id | Reverse dependency lookup for F053 from doc.spans. Equality on learner_id, span_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX089 | doc.evidence_links | learner_id, target_interpretation_id | Reverse dependency lookup for F054 from doc.interpretations. Equality on learner_id, target_interpretation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX090 | doc.evidence_links | learner_id, locator_id | Reverse dependency lookup for F055 from doc.locators. Equality on learner_id, locator_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX091 | clo.topics | learner_id, current_version_id | Reverse dependency lookup for F058 from clo.content_versions. Equality on learner_id, current_version_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX092 | clo.content_versions | learner_id, prior_id | Reverse dependency lookup for F062 from clo.content_versions. Equality on learner_id, prior_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX093 | clo.concepts_in_content | learner_id, concept_id | Reverse dependency lookup for F066 from clo.concept_versions. Equality on learner_id, concept_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX094 | clo.concept_edges | learner_id, from_concept_id | Reverse dependency lookup for F069 from clo.concept_versions. Equality on learner_id, from_concept_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX095 | clo.concept_edges | learner_id, to_concept_id | Reverse dependency lookup for F070 from clo.concept_versions. Equality on learner_id, to_concept_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX096 | clo.objective_concepts | learner_id, concept_id | Reverse dependency lookup for F075 from clo.concept_versions. Equality on learner_id, concept_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX097 | clo.source_dependencies | learner_id, objective_id | Reverse dependency lookup for F078 from clo.objective_versions. Equality on learner_id, objective_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX098 | clo.dependency_quality | learner_id, finding_id | Reverse dependency lookup for F082 from doc.quality_findings. Equality on learner_id, finding_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX099 | clo.blueprint_objectives | learner_id, objective_id | Reverse dependency lookup for F087 from clo.objective_versions. Equality on learner_id, objective_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX100 | clo.compatibility_findings | learner_id, predecessor_id | Reverse dependency lookup for F089 from clo.compatibility_findings. Equality on learner_id, predecessor_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX101 | clo.compatibility_targets | learner_id, content_id | Reverse dependency lookup for F092 from clo.content_versions. Equality on learner_id, content_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX102 | clo.compatibility_targets | learner_id, objective_id | Reverse dependency lookup for F093 from clo.objective_versions. Equality on learner_id, objective_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX103 | clo.compatibility_targets | learner_id, blueprint_id | Reverse dependency lookup for F094 from clo.blueprint_versions. Equality on learner_id, blueprint_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX104 | clo.compatibility_targets | learner_id, suitability_id | Reverse dependency lookup for F095 from assessment.suitability. Equality on learner_id, suitability_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX105 | clo.compatibility_targets | learner_id, access_finding_id | Reverse dependency lookup for F096 from accessibility.findings. Equality on learner_id, access_finding_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX106 | teaching.lessons | learner_id, initial_content_id | Reverse dependency lookup for F098 from clo.content_versions. Equality on learner_id, initial_content_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX107 | teaching.lessons | learner_id, current_revision_id | Reverse dependency lookup for F100 from teaching.lesson_versions. Equality on learner_id, current_revision_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX108 | teaching.lesson_versions | learner_id, content_id | Reverse dependency lookup for F103 from clo.content_versions. Equality on learner_id, content_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX109 | teaching.lesson_objectives | learner_id, lesson_version_id | Reverse dependency lookup for F107 from teaching.lesson_versions. Equality on learner_id, lesson_version_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX110 | teaching.lesson_objectives | learner_id, objective_id | Reverse dependency lookup for F108 from clo.objective_versions. Equality on learner_id, objective_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX111 | teaching.lesson_events | learner_id, lesson_version_id | Reverse dependency lookup for F110 from teaching.lesson_versions. Equality on learner_id, lesson_version_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX112 | teaching.overrides | learner_id, preference_id | Reverse dependency lookup for F115 from identity.preferences. Equality on learner_id, preference_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX113 | teaching.reply_versions | learner_id, lesson_version_id | Reverse dependency lookup for F121 from teaching.lesson_versions. Equality on learner_id, lesson_version_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX114 | teaching.citations | learner_id, reply_version_id | Reverse dependency lookup for F125 from teaching.reply_versions. Equality on learner_id, reply_version_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX115 | teaching.citations | learner_id, objective_id | Reverse dependency lookup for F126 from clo.objective_versions. Equality on learner_id, objective_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX116 | teaching.citations | learner_id, span_id | Reverse dependency lookup for F127 from doc.spans. Equality on learner_id, span_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX117 | teaching.activities | learner_id, lesson_id | Reverse dependency lookup for F129 from teaching.lessons. Equality on learner_id, lesson_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX118 | teaching.activities | learner_id, lesson_version_id | Reverse dependency lookup for F130 from teaching.lesson_versions. Equality on learner_id, lesson_version_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX119 | teaching.activities | learner_id, choice_id | Reverse dependency lookup for F131 from evidence.revision_choices. Equality on learner_id, choice_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX120 | teaching.activities | learner_id, report_id | Reverse dependency lookup for F132 from identity.privacy_requests. Equality on learner_id, report_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX121 | assessment.suitability_targets | learner_id, objective_id | Reverse dependency lookup for F138 from clo.objective_versions. Equality on learner_id, objective_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX122 | assessment.suitability_targets | learner_id, item_id | Reverse dependency lookup for F139 from assessment.item_versions. Equality on learner_id, item_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX123 | assessment.suitability_targets | learner_id, rubric_id | Reverse dependency lookup for F140 from assessment.rubric_versions. Equality on learner_id, rubric_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX124 | assessment.suitability_targets | learner_id, access_finding_id | Reverse dependency lookup for F141 from accessibility.findings. Equality on learner_id, access_finding_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX125 | assessment.item_targets | learner_id, blueprint_id | Reverse dependency lookup for F147 from clo.blueprint_versions. Equality on learner_id, blueprint_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX126 | assessment.item_targets | learner_id, objective_id | Reverse dependency lookup for F148 from clo.objective_versions. Equality on learner_id, objective_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX127 | assessment.item_targets | learner_id, span_id | Reverse dependency lookup for F149 from doc.spans. Equality on learner_id, span_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX128 | assessment.rubric_versions | learner_id, key_choice_id | Reverse dependency lookup for F152 from assessment.item_choices. Equality on learner_id, key_choice_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX129 | assessment.attempts | learner_id, blueprint_id | Reverse dependency lookup for F154 from clo.blueprint_versions. Equality on learner_id, blueprint_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX130 | assessment.issuances | learner_id, rubric_id | Reverse dependency lookup for F160 from assessment.rubric_versions. Equality on learner_id, rubric_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX131 | assessment.responses | learner_id, choice_id | Reverse dependency lookup for F165 from assessment.item_choices. Equality on learner_id, choice_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX132 | assessment.finish_responses | learner_id, issuance_id | Reverse dependency lookup for F173 from assessment.issuances. Equality on learner_id, issuance_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX133 | assessment.evaluations | learner_id, finish_id | Reverse dependency lookup for F176 from assessment.finishes. Equality on learner_id, finish_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX134 | assessment.evaluations | learner_id, rubric_id | Reverse dependency lookup for F177 from assessment.rubric_versions. Equality on learner_id, rubric_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX135 | assessment.evaluations | task_basis_id | Reverse dependency lookup for F179 from spend.task_bases. Equality on task_basis_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX136 | assessment.feedback_sources | learner_id, span_id | Reverse dependency lookup for F184 from doc.spans. Equality on learner_id, span_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX137 | assessment.corrections | learner_id, report_id | Reverse dependency lookup for F187 from identity.privacy_requests. Equality on learner_id, report_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX138 | assessment.correction_targets | learner_id, item_id | Reverse dependency lookup for F190 from assessment.item_versions. Equality on learner_id, item_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX139 | assessment.correction_targets | learner_id, rubric_id | Reverse dependency lookup for F191 from assessment.rubric_versions. Equality on learner_id, rubric_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX140 | assessment.correction_targets | learner_id, attempt_id | Reverse dependency lookup for F192 from assessment.attempts. Equality on learner_id, attempt_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX141 | assessment.correction_targets | learner_id, evaluation_id | Reverse dependency lookup for F193 from assessment.evaluations. Equality on learner_id, evaluation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX142 | assessment.retired_summaries | learner_id, fence_key | Reverse dependency lookup for F196 from identity.access_fences. Equality on learner_id, fence_key supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX143 | evidence.observations | learner_id, objective_id | Reverse dependency lookup for F199 from clo.objective_versions. Equality on learner_id, objective_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX144 | evidence.observation_concepts | learner_id, concept_id | Reverse dependency lookup for F202 from clo.concept_versions. Equality on learner_id, concept_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX145 | evidence.topic_progress | learner_id, content_id | Reverse dependency lookup for F205 from clo.content_versions. Equality on learner_id, content_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX146 | evidence.topic_progress | learner_id, end_event_id | Reverse dependency lookup for F206 from teaching.lesson_events. Equality on learner_id, end_event_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX147 | evidence.topic_progress | learner_id, finish_id | Reverse dependency lookup for F207 from assessment.finishes. Equality on learner_id, finish_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX148 | evidence.recommendations | learner_id, concept_id | Reverse dependency lookup for F211 from clo.concept_versions. Equality on learner_id, concept_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX149 | evidence.recommendations | learner_id, objective_id | Reverse dependency lookup for F212 from clo.objective_versions. Equality on learner_id, objective_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX150 | evidence.support_links | learner_id, recommendation_id | Reverse dependency lookup for F215 from evidence.recommendations. Equality on learner_id, recommendation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX151 | evidence.support_links | learner_id, observation_id | Reverse dependency lookup for F216 from evidence.observations. Equality on learner_id, observation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX152 | evidence.revision_choices | learner_id, recommendation_id | Reverse dependency lookup for F218 from evidence.recommendations. Equality on learner_id, recommendation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX153 | evidence.choice_assessments | learner_id, attempt_id | Reverse dependency lookup for F222 from assessment.attempts. Equality on learner_id, attempt_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX154 | evidence.measurement_pairs | learner_id, consent_id | Reverse dependency lookup for F225 from identity.consent_choices. Equality on learner_id, consent_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX155 | evidence.pair_matches | learner_id, pre_evaluation_id | Reverse dependency lookup for F228 from assessment.evaluations. Equality on learner_id, pre_evaluation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX156 | evidence.pair_matches | learner_id, post_evaluation_id | Reverse dependency lookup for F229 from assessment.evaluations. Equality on learner_id, post_evaluation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX157 | evidence.pair_matches | learner_id, pre_observation_id | Reverse dependency lookup for F230 from evidence.observations. Equality on learner_id, pre_observation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX158 | evidence.pair_matches | learner_id, post_observation_id | Reverse dependency lookup for F231 from evidence.observations. Equality on learner_id, post_observation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX159 | evidence.recalculations | learner_id, progress_id | Reverse dependency lookup for F234 from evidence.topic_progress. Equality on learner_id, progress_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX160 | evidence.recalculations | learner_id, concept_state_id | Reverse dependency lookup for F235 from evidence.concept_states. Equality on learner_id, concept_state_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX161 | evidence.recalculations | learner_id, recommendation_id | Reverse dependency lookup for F236 from evidence.recommendations. Equality on learner_id, recommendation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX162 | evidence.recalculations | learner_id, pair_id | Reverse dependency lookup for F237 from evidence.measurement_pairs. Equality on learner_id, pair_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX163 | evidence.recalculations | learner_id, observation_id | Reverse dependency lookup for F238 from evidence.observations. Equality on learner_id, observation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX164 | evidence.cycle_milestones | learner_id, finish_id | Reverse dependency lookup for F241 from assessment.finishes. Equality on learner_id, finish_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX165 | evidence.cycle_milestones | learner_id, feedback_id | Reverse dependency lookup for F242 from assessment.feedback_versions. Equality on learner_id, feedback_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX166 | evidence.cycle_milestones | learner_id, recommendation_id | Reverse dependency lookup for F243 from evidence.recommendations. Equality on learner_id, recommendation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX167 | evidence.cycle_milestones | learner_id, choice_id | Reverse dependency lookup for F244 from evidence.revision_choices. Equality on learner_id, choice_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX168 | accessibility.representations | learner_id, source_representation_id | Reverse dependency lookup for F246 from accessibility.representations. Equality on learner_id, source_representation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX169 | accessibility.representations | learner_id, span_id | Reverse dependency lookup for F247 from doc.spans. Equality on learner_id, span_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX170 | accessibility.representations | learner_id, interpretation_id | Reverse dependency lookup for F248 from doc.interpretations. Equality on learner_id, interpretation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX171 | accessibility.representations | learner_id, content_id | Reverse dependency lookup for F249 from clo.content_versions. Equality on learner_id, content_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX172 | accessibility.representations | learner_id, lesson_version_id | Reverse dependency lookup for F250 from teaching.lesson_versions. Equality on learner_id, lesson_version_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX173 | accessibility.representations | learner_id, reply_id | Reverse dependency lookup for F251 from teaching.reply_versions. Equality on learner_id, reply_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX174 | accessibility.representations | learner_id, item_id | Reverse dependency lookup for F252 from assessment.item_versions. Equality on learner_id, item_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX175 | accessibility.representations | learner_id, feedback_id | Reverse dependency lookup for F253 from assessment.feedback_versions. Equality on learner_id, feedback_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX176 | accessibility.representations | learner_id, issuance_id | Reverse dependency lookup for F254 from assessment.issuances. Equality on learner_id, issuance_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX177 | accessibility.representations | learner_id, object_id | Reverse dependency lookup for F255 from runtime.object_versions. Equality on learner_id, object_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX178 | accessibility.representations | task_basis_id | Reverse dependency lookup for F257 from spend.task_bases. Equality on task_basis_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX179 | accessibility.findings | learner_id, representation_id | Reverse dependency lookup for F259 from accessibility.representations. Equality on learner_id, representation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX180 | accessibility.findings | learner_id, item_id | Reverse dependency lookup for F260 from assessment.item_versions. Equality on learner_id, item_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX181 | accessibility.findings | learner_id, objective_id | Reverse dependency lookup for F261 from clo.objective_versions. Equality on learner_id, objective_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX182 | accessibility.findings | learner_id, lesson_version_id | Reverse dependency lookup for F262 from teaching.lesson_versions. Equality on learner_id, lesson_version_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX183 | accessibility.findings | learner_id, interpretation_id | Reverse dependency lookup for F263 from doc.interpretations. Equality on learner_id, interpretation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX184 | runtime.object_versions | origin_operation_id | Reverse dependency lookup for F266 from runtime.operations. Equality on origin_operation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX185 | runtime.artifact_effects | operation_id | Reverse dependency lookup for F270 from runtime.operations. Equality on operation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX186 | runtime.artifact_effects | claim_id | Reverse dependency lookup for F272 from runtime.job_claims. Equality on claim_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX187 | runtime.artifact_effects | purge_id | Reverse dependency lookup for F274 from recovery.purge_obligations. Equality on purge_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX188 | runtime.jobs | operation_id | Reverse dependency lookup for F276 from runtime.operations. Equality on operation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX189 | runtime.jobs | fact_id | Reverse dependency lookup for F278 from runtime.outbox_events. Equality on fact_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX190 | runtime.job_events | claim_id | Reverse dependency lookup for F284 from runtime.job_claims. Equality on claim_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX191 | runtime.publication_guards | claim_id | Reverse dependency lookup for F288 from runtime.job_claims. Equality on claim_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX192 | runtime.outbox_events | operation_id | Reverse dependency lookup for F290 from runtime.operations. Equality on operation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX193 | runtime.outbox_events | publication_id | Reverse dependency lookup for F292 from runtime.publication_guards. Equality on publication_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX194 | runtime.consumer_effects | job_id | Reverse dependency lookup for F296 from runtime.jobs. Equality on job_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX195 | runtime.admission_scopes | policy_id | Reverse dependency lookup for F298 from runtime.admission_policy. Equality on policy_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX196 | runtime.job_admissions | admission_id | Reverse dependency lookup for F301 from runtime.admission_scopes. Equality on admission_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX197 | recovery.purge_obligations | object_id | Reverse dependency lookup for F306 from runtime.object_versions. Equality on object_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX198 | recovery.processor_obligations | operation_id | Reverse dependency lookup for F308 from runtime.operations. Equality on operation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX199 | recovery.processor_obligations | billing_attempt_id | Reverse dependency lookup for F310 from spend.billing_attempts. Equality on billing_attempt_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX200 | recovery.processor_obligations | purge_id | Reverse dependency lookup for F312 from recovery.purge_obligations. Equality on purge_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX201 | recovery.run_checks | receipt_id | Reverse dependency lookup for F315 from recovery.revocation_receipts. Equality on receipt_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX202 | recovery.run_checks | purge_id | Reverse dependency lookup for F316 from recovery.purge_obligations. Equality on purge_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX203 | runtime.review_events | operation_id | Reverse dependency lookup for F317 from runtime.operations. Equality on operation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX204 | runtime.review_events | billing_attempt_id | Reverse dependency lookup for F319 from spend.billing_attempts. Equality on billing_attempt_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX205 | runtime.review_events | run_id | Reverse dependency lookup for F321 from recovery.backup_runs. Equality on run_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX206 | spend.caps | operation_id | Reverse dependency lookup for F323 from runtime.operations. Equality on operation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX207 | spend.billing_attempts | basis_id | Reverse dependency lookup for F327 from spend.task_bases. Equality on basis_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX208 | spend.billing_attempts | prior_attempt_id | Reverse dependency lookup for F328 from spend.billing_attempts. Equality on prior_attempt_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX209 | spend.cap_allocations | cap_id | Reverse dependency lookup for F334 from spend.caps. Equality on cap_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX210 | spend.dispatch_claims | claim_id | Reverse dependency lookup for F337 from runtime.job_claims. Equality on claim_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX211 | spend.provider_evidence | dispatch_id | Reverse dependency lookup for F341 from spend.dispatch_claims. Equality on dispatch_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX212 | spend.ledger_evidence | evidence_id | Reverse dependency lookup for F347 from spend.provider_evidence. Equality on evidence_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX213 | spend.allocation_events | allocation_id | Reverse dependency lookup for F351 from spend.cap_allocations. Equality on allocation_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX214 | clo.blueprint_concepts | learner_id, concept_id | Reverse dependency lookup for F357 from clo.concept_versions. Equality on learner_id, concept_id supports parent deletion/reconciliation and scoped join. Evaluate measured necessity before creating. |
| IX215 | runtime.operation_scope_links | fence_key | Reverse lookup of linked operations/dispatch snapshots on resource revocation. Equality on globally unique fence key plus checked current scope. |
| IX216 | runtime.operation_scope_links | dispatch_id | Exact one-time dispatch scope snapshot lookup and referencing-side cleanup, dispatch identity globally unique. |

### 6.1 Coverage of every candidate FK

The following map references exactly the candidate F constraints in Physical Schema Design. Each mapped index is unconditional for general FK lookup. Where an index leads on globally unique target identity alone, row scope remains enforced by the FK/owner check and the index narrows to that target's referencing rows. Exact owner/key prefix candidates are otherwise shown. Evaluate actual EXPLAIN plans with RLS/runtime role, maintenance locks and approved workload. A coverage candidate can be replaced with a measured equivalent path only when the referential and purge requirements still hold.

| FK | Child table and referencing columns | Parent table | Supporting index candidate |
| --- | --- | --- | --- |
| F001 | identity.learners (id, fence_key) | identity.access_fences | IX065 |
| F002 | identity.bindings (learner_id) | identity.learners | U001 |
| F003 | identity.login_transactions (scope_learner_id, binding_id) | identity.bindings | IX066 |
| F004 | identity.sessions (learner_id) | identity.learners | U005 |
| F005 | identity.sessions (learner_id, binding_id) | identity.bindings | IX067 |
| F006 | identity.sessions (learner_id, login_transaction_id) | identity.login_transactions | IX068 |
| F007 | identity.sessions (learner_id, predecessor_id) | identity.sessions | IX069 |
| F008 | identity.preferences (learner_id) | identity.learners | U008 |
| F009 | identity.consent_choices (learner_id) | identity.learners | U011 |
| F010 | identity.privacy_requests (learner_id) | identity.learners | U014 |
| F011 | identity.privacy_requests (learner_id, operation_id) | runtime.operations | IX070 |
| F012 | identity.privacy_requests (learner_id, result_object_id) | runtime.object_versions | IX071 |
| F013 | identity.deletion_decisions (operation_id) | runtime.operations | IX072 |
| F014 | identity.deletion_decisions (scope_learner_id, operation_id) | runtime.operations | IX072 |
| F015 | identity.access_fences (latest_decision_id) | identity.deletion_decisions | IX073 |
| F016 | identity.access_fences (scope_learner_id, latest_decision_id) | identity.deletion_decisions | IX073 |
| F017 | doc.materials (learner_id) | identity.learners | U024 |
| F018 | doc.materials (learner_id, fence_key) | identity.access_fences | IX074 |
| F019 | doc.materials (learner_id, current_source_id) | doc.source_revisions | IX075 |
| F020 | doc.source_revisions (learner_id) | identity.learners | U025 |
| F021 | doc.source_revisions (learner_id, material_id) | doc.materials | U026 |
| F022 | doc.source_revisions (learner_id, object_id) | runtime.object_versions | IX076 |
| F023 | doc.source_revisions (learner_id, intake_id) | doc.intakes | U027 |
| F024 | doc.source_revisions (learner_id, predecessor_id) | doc.source_revisions | IX077 |
| F025 | doc.intakes (learner_id) | identity.learners | U028 |
| F026 | doc.intakes (learner_id, operation_id) | runtime.operations | U029 |
| F027 | doc.intakes (learner_id, material_id) | doc.materials | IX078 |
| F028 | doc.intakes (learner_id, candidate_object_id) | runtime.object_versions | IX079 |
| F029 | doc.extractions (learner_id) | identity.learners | U030 |
| F030 | doc.extractions (learner_id, source_id) | doc.source_revisions | U031 |
| F031 | doc.extractions (learner_id, operation_id) | runtime.operations | U032 |
| F032 | doc.extractions (task_basis_id) | spend.task_bases | IX080 |
| F033 | doc.extractions (learner_id, predecessor_id) | doc.extractions | IX081 |
| F034 | doc.spans (learner_id) | identity.learners | U033 |
| F035 | doc.spans (learner_id, extraction_id) | doc.extractions | U034 |
| F036 | doc.locators (learner_id) | identity.learners | U035 |
| F037 | doc.locators (learner_id, source_id) | doc.source_revisions | U036 |
| F038 | doc.span_locators (learner_id) | identity.learners | U037 |
| F039 | doc.span_locators (learner_id, span_id) | doc.spans | U038 |
| F040 | doc.span_locators (learner_id, locator_id) | doc.locators | IX082 |
| F041 | doc.interpretations (learner_id) | identity.learners | U039 |
| F042 | doc.interpretations (learner_id, extraction_id) | doc.extractions | IX083 |
| F043 | doc.candidates (learner_id) | identity.learners | U040 |
| F044 | doc.candidates (learner_id, extraction_id) | doc.extractions | U041 |
| F045 | doc.quality_findings (learner_id) | identity.learners | U042 |
| F046 | doc.quality_findings (learner_id, extraction_id) | doc.extractions | U043 |
| F047 | doc.quality_findings (learner_id, report_id) | identity.privacy_requests | IX084 |
| F048 | doc.quality_findings (learner_id, prior_id) | doc.quality_findings | IX085 |
| F049 | doc.evidence_links (learner_id) | identity.learners | U044 |
| F050 | doc.evidence_links (learner_id, interpretation_id) | doc.interpretations | U045 |
| F051 | doc.evidence_links (learner_id, candidate_id) | doc.candidates | IX086 |
| F052 | doc.evidence_links (learner_id, finding_id) | doc.quality_findings | IX087 |
| F053 | doc.evidence_links (learner_id, span_id) | doc.spans | IX088 |
| F054 | doc.evidence_links (learner_id, target_interpretation_id) | doc.interpretations | IX089 |
| F055 | doc.evidence_links (learner_id, locator_id) | doc.locators | IX090 |
| F056 | clo.topics (learner_id) | identity.learners | U046 |
| F057 | clo.topics (learner_id, material_id) | doc.materials | U047 |
| F058 | clo.topics (learner_id, current_version_id) | clo.content_versions | IX091 |
| F059 | clo.content_versions (learner_id) | identity.learners | U048 |
| F060 | clo.content_versions (learner_id, topic_id) | clo.topics | U049 |
| F061 | clo.content_versions (learner_id, operation_id) | runtime.operations | U050 |
| F062 | clo.content_versions (learner_id, prior_id) | clo.content_versions | IX092 |
| F063 | clo.concept_versions (learner_id) | identity.learners | U051 |
| F064 | clo.concepts_in_content (learner_id) | identity.learners | U053 |
| F065 | clo.concepts_in_content (learner_id, content_id) | clo.content_versions | U054 |
| F066 | clo.concepts_in_content (learner_id, concept_id) | clo.concept_versions | IX093 |
| F067 | clo.concept_edges (learner_id) | identity.learners | U055 |
| F068 | clo.concept_edges (learner_id, content_id) | clo.content_versions | U056 |
| F069 | clo.concept_edges (learner_id, from_concept_id) | clo.concept_versions | IX094 |
| F070 | clo.concept_edges (learner_id, to_concept_id) | clo.concept_versions | IX095 |
| F071 | clo.objective_versions (learner_id) | identity.learners | U057 |
| F072 | clo.objective_versions (learner_id, content_id) | clo.content_versions | U059 |
| F073 | clo.objective_concepts (learner_id) | identity.learners | U060 |
| F074 | clo.objective_concepts (learner_id, objective_id) | clo.objective_versions | U061 |
| F075 | clo.objective_concepts (learner_id, concept_id) | clo.concept_versions | IX096 |
| F076 | clo.source_dependencies (learner_id) | identity.learners | U062 |
| F077 | clo.source_dependencies (learner_id, content_id) | clo.content_versions | U063 |
| F078 | clo.source_dependencies (learner_id, objective_id) | clo.objective_versions | IX097 |
| F079 | clo.source_dependencies (learner_id, span_id) | doc.spans | IX018 |
| F080 | clo.dependency_quality (learner_id) | identity.learners | U064 |
| F081 | clo.dependency_quality (learner_id, dependency_id) | clo.source_dependencies | U065 |
| F082 | clo.dependency_quality (learner_id, finding_id) | doc.quality_findings | IX098 |
| F083 | clo.blueprint_versions (learner_id) | identity.learners | U066 |
| F084 | clo.blueprint_versions (learner_id, content_id) | clo.content_versions | IX019 |
| F085 | clo.blueprint_objectives (learner_id) | identity.learners | U068 |
| F086 | clo.blueprint_objectives (learner_id, blueprint_id) | clo.blueprint_versions | U069 |
| F087 | clo.blueprint_objectives (learner_id, objective_id) | clo.objective_versions | IX099 |
| F088 | clo.compatibility_findings (learner_id) | identity.learners | U070 |
| F089 | clo.compatibility_findings (learner_id, predecessor_id) | clo.compatibility_findings | IX100 |
| F090 | clo.compatibility_targets (learner_id) | identity.learners | U072 |
| F091 | clo.compatibility_targets (learner_id, finding_id) | clo.compatibility_findings | U073 |
| F092 | clo.compatibility_targets (learner_id, content_id) | clo.content_versions | IX101 |
| F093 | clo.compatibility_targets (learner_id, objective_id) | clo.objective_versions | IX102 |
| F094 | clo.compatibility_targets (learner_id, blueprint_id) | clo.blueprint_versions | IX103 |
| F095 | clo.compatibility_targets (learner_id, suitability_id) | assessment.suitability | IX104 |
| F096 | clo.compatibility_targets (learner_id, access_finding_id) | accessibility.findings | IX105 |
| F097 | teaching.lessons (learner_id) | identity.learners | U074 |
| F098 | teaching.lessons (learner_id, initial_content_id) | clo.content_versions | IX106 |
| F099 | teaching.lessons (learner_id, operation_id) | runtime.operations | U075 |
| F100 | teaching.lessons (learner_id, current_revision_id) | teaching.lesson_versions | IX107 |
| F101 | teaching.lesson_versions (learner_id) | identity.learners | U076 |
| F102 | teaching.lesson_versions (learner_id, lesson_id) | teaching.lessons | U077 |
| F103 | teaching.lesson_versions (learner_id, content_id) | clo.content_versions | IX108 |
| F104 | teaching.lesson_versions (learner_id, operation_id) | runtime.operations | U078 |
| F105 | teaching.lesson_objectives (learner_id) | identity.learners | U079 |
| F106 | teaching.lesson_objectives (learner_id, lesson_id) | teaching.lessons | U080 |
| F107 | teaching.lesson_objectives (learner_id, lesson_version_id) | teaching.lesson_versions | IX109 |
| F108 | teaching.lesson_objectives (learner_id, objective_id) | clo.objective_versions | IX110 |
| F109 | teaching.lesson_events (learner_id) | identity.learners | U081 |
| F110 | teaching.lesson_events (learner_id, lesson_version_id) | teaching.lesson_versions | IX111 |
| F111 | teaching.lesson_events (learner_id, lesson_id) | teaching.lessons | U083 |
| F112 | teaching.lesson_events (learner_id, operation_id) | runtime.operations | U082 |
| F113 | teaching.overrides (learner_id) | identity.learners | U085 |
| F114 | teaching.overrides (learner_id, lesson_id) | teaching.lessons | U086 |
| F115 | teaching.overrides (learner_id, preference_id) | identity.preferences | IX112 |
| F116 | teaching.turns (learner_id) | identity.learners | U088 |
| F117 | teaching.turns (learner_id, lesson_id) | teaching.lessons | U090 |
| F118 | teaching.turns (learner_id, operation_id) | runtime.operations | U089 |
| F119 | teaching.reply_versions (learner_id) | identity.learners | U091 |
| F120 | teaching.reply_versions (learner_id, turn_id) | teaching.turns | U092 |
| F121 | teaching.reply_versions (learner_id, lesson_version_id) | teaching.lesson_versions | IX113 |
| F122 | teaching.reply_versions (learner_id, operation_id) | runtime.operations | U093 |
| F123 | teaching.citations (learner_id) | identity.learners | U094 |
| F124 | teaching.citations (learner_id, lesson_version_id) | teaching.lesson_versions | U095 |
| F125 | teaching.citations (learner_id, reply_version_id) | teaching.reply_versions | IX114 |
| F126 | teaching.citations (learner_id, objective_id) | clo.objective_versions | IX115 |
| F127 | teaching.citations (learner_id, span_id) | doc.spans | IX116 |
| F128 | teaching.activities (learner_id) | identity.learners | U096 |
| F129 | teaching.activities (learner_id, lesson_id) | teaching.lessons | IX117 |
| F130 | teaching.activities (learner_id, lesson_version_id) | teaching.lesson_versions | IX118 |
| F131 | teaching.activities (learner_id, choice_id) | evidence.revision_choices | IX119 |
| F132 | teaching.activities (learner_id, report_id) | identity.privacy_requests | IX120 |
| F133 | teaching.activities (learner_id, operation_id) | runtime.operations | U097 |
| F134 | assessment.suitability (learner_id) | identity.learners | U098 |
| F135 | assessment.suitability (learner_id, blueprint_id) | clo.blueprint_versions | U099 |
| F136 | assessment.suitability_targets (learner_id) | identity.learners | U100 |
| F137 | assessment.suitability_targets (learner_id, suitability_id) | assessment.suitability | U101 |
| F138 | assessment.suitability_targets (learner_id, objective_id) | clo.objective_versions | IX121 |
| F139 | assessment.suitability_targets (learner_id, item_id) | assessment.item_versions | IX122 |
| F140 | assessment.suitability_targets (learner_id, rubric_id) | assessment.rubric_versions | IX123 |
| F141 | assessment.suitability_targets (learner_id, access_finding_id) | accessibility.findings | IX124 |
| F142 | assessment.item_versions (learner_id) | identity.learners | U102 |
| F143 | assessment.item_choices (learner_id) | identity.learners | U104 |
| F144 | assessment.item_choices (learner_id, item_id) | assessment.item_versions | U105 |
| F145 | assessment.item_targets (learner_id) | identity.learners | U106 |
| F146 | assessment.item_targets (learner_id, item_id) | assessment.item_versions | U107 |
| F147 | assessment.item_targets (learner_id, blueprint_id) | clo.blueprint_versions | IX125 |
| F148 | assessment.item_targets (learner_id, objective_id) | clo.objective_versions | IX126 |
| F149 | assessment.item_targets (learner_id, span_id) | doc.spans | IX127 |
| F150 | assessment.rubric_versions (learner_id) | identity.learners | U108 |
| F151 | assessment.rubric_versions (learner_id, item_id) | assessment.item_versions | U109 |
| F152 | assessment.rubric_versions (learner_id, key_choice_id) | assessment.item_choices | IX128 |
| F153 | assessment.attempts (learner_id) | identity.learners | U110 |
| F154 | assessment.attempts (learner_id, blueprint_id) | clo.blueprint_versions | IX129 |
| F155 | assessment.attempts (learner_id, lesson_id) | teaching.lessons | IX029 |
| F156 | assessment.attempts (learner_id, operation_id) | runtime.operations | U111 |
| F157 | assessment.issuances (learner_id) | identity.learners | U112 |
| F158 | assessment.issuances (learner_id, attempt_id) | assessment.attempts | U113 |
| F159 | assessment.issuances (learner_id, item_id) | assessment.item_versions | IX027 |
| F160 | assessment.issuances (learner_id, rubric_id) | assessment.rubric_versions | IX130 |
| F161 | assessment.exposure_events (learner_id) | identity.learners | U114 |
| F162 | assessment.exposure_events (learner_id, issuance_id) | assessment.issuances | U115 |
| F163 | assessment.responses (learner_id) | identity.learners | U116 |
| F164 | assessment.responses (learner_id, issuance_id) | assessment.issuances | U117 |
| F165 | assessment.responses (learner_id, choice_id) | assessment.item_choices | IX131 |
| F166 | assessment.responses (learner_id, operation_id) | runtime.operations | U118 |
| F167 | assessment.finishes (learner_id) | identity.learners | U120 |
| F168 | assessment.finishes (learner_id, attempt_id) | assessment.attempts | U121 |
| F169 | assessment.finishes (learner_id, operation_id) | runtime.operations | U122 |
| F170 | assessment.finish_responses (learner_id) | identity.learners | U123 |
| F171 | assessment.finish_responses (learner_id, finish_id) | assessment.finishes | U125 |
| F172 | assessment.finish_responses (learner_id, response_id) | assessment.responses | U124 |
| F173 | assessment.finish_responses (learner_id, issuance_id) | assessment.issuances | IX132 |
| F174 | assessment.evaluations (learner_id) | identity.learners | U126 |
| F175 | assessment.evaluations (learner_id, response_id) | assessment.responses | U127 |
| F176 | assessment.evaluations (learner_id, finish_id) | assessment.finishes | IX133 |
| F177 | assessment.evaluations (learner_id, rubric_id) | assessment.rubric_versions | IX134 |
| F178 | assessment.evaluations (learner_id, operation_id) | runtime.operations | U128 |
| F179 | assessment.evaluations (task_basis_id) | spend.task_bases | IX135 |
| F180 | assessment.feedback_versions (learner_id) | identity.learners | U130 |
| F181 | assessment.feedback_versions (learner_id, evaluation_id) | assessment.evaluations | U131 |
| F182 | assessment.feedback_sources (learner_id) | identity.learners | U132 |
| F183 | assessment.feedback_sources (learner_id, feedback_id) | assessment.feedback_versions | U133 |
| F184 | assessment.feedback_sources (learner_id, span_id) | doc.spans | IX136 |
| F185 | assessment.corrections (learner_id) | identity.learners | U134 |
| F186 | assessment.corrections (learner_id, operation_id) | runtime.operations | U135 |
| F187 | assessment.corrections (learner_id, report_id) | identity.privacy_requests | IX137 |
| F188 | assessment.correction_targets (learner_id) | identity.learners | U136 |
| F189 | assessment.correction_targets (learner_id, correction_id) | assessment.corrections | U137 |
| F190 | assessment.correction_targets (learner_id, item_id) | assessment.item_versions | IX138 |
| F191 | assessment.correction_targets (learner_id, rubric_id) | assessment.rubric_versions | IX139 |
| F192 | assessment.correction_targets (learner_id, attempt_id) | assessment.attempts | IX140 |
| F193 | assessment.correction_targets (learner_id, evaluation_id) | assessment.evaluations | IX141 |
| F194 | assessment.retired_summaries (learner_id) | identity.learners | U138 |
| F195 | assessment.retired_summaries (learner_id, decision_id) | identity.deletion_decisions | U140 |
| F196 | assessment.retired_summaries (learner_id, fence_key) | identity.access_fences | IX142 |
| F197 | evidence.observations (learner_id) | identity.learners | U141 |
| F198 | evidence.observations (learner_id, evaluation_id) | assessment.evaluations | U142 |
| F199 | evidence.observations (learner_id, objective_id) | clo.objective_versions | IX143 |
| F200 | evidence.observation_concepts (learner_id) | identity.learners | U144 |
| F201 | evidence.observation_concepts (learner_id, observation_id) | evidence.observations | U145 |
| F202 | evidence.observation_concepts (learner_id, concept_id) | clo.concept_versions | IX144 |
| F203 | evidence.topic_progress (learner_id) | identity.learners | U146 |
| F204 | evidence.topic_progress (learner_id, topic_id) | clo.topics | U147 |
| F205 | evidence.topic_progress (learner_id, content_id) | clo.content_versions | IX145 |
| F206 | evidence.topic_progress (learner_id, end_event_id) | teaching.lesson_events | IX146 |
| F207 | evidence.topic_progress (learner_id, finish_id) | assessment.finishes | IX147 |
| F208 | evidence.concept_states (learner_id) | identity.learners | U148 |
| F209 | evidence.concept_states (learner_id, concept_id) | clo.concept_versions | U149 |
| F210 | evidence.recommendations (learner_id) | identity.learners | U150 |
| F211 | evidence.recommendations (learner_id, concept_id) | clo.concept_versions | IX148 |
| F212 | evidence.recommendations (learner_id, objective_id) | clo.objective_versions | IX149 |
| F213 | evidence.support_links (learner_id) | identity.learners | U153 |
| F214 | evidence.support_links (learner_id, concept_state_id) | evidence.concept_states | U154 |
| F215 | evidence.support_links (learner_id, recommendation_id) | evidence.recommendations | IX150 |
| F216 | evidence.support_links (learner_id, observation_id) | evidence.observations | IX151 |
| F217 | evidence.revision_choices (learner_id) | identity.learners | U155 |
| F218 | evidence.revision_choices (learner_id, recommendation_id) | evidence.recommendations | IX152 |
| F219 | evidence.revision_choices (learner_id, operation_id) | runtime.operations | U156 |
| F220 | evidence.choice_assessments (learner_id) | identity.learners | U157 |
| F221 | evidence.choice_assessments (learner_id, choice_id) | evidence.revision_choices | U158 |
| F222 | evidence.choice_assessments (learner_id, attempt_id) | assessment.attempts | IX153 |
| F223 | evidence.measurement_pairs (learner_id) | identity.learners | U159 |
| F224 | evidence.measurement_pairs (learner_id, objective_id) | clo.objective_versions | U160 |
| F225 | evidence.measurement_pairs (learner_id, consent_id) | identity.consent_choices | IX154 |
| F226 | evidence.pair_matches (learner_id) | identity.learners | U162 |
| F227 | evidence.pair_matches (learner_id, pair_id) | evidence.measurement_pairs | U163 |
| F228 | evidence.pair_matches (learner_id, pre_evaluation_id) | assessment.evaluations | IX155 |
| F229 | evidence.pair_matches (learner_id, post_evaluation_id) | assessment.evaluations | IX156 |
| F230 | evidence.pair_matches (learner_id, pre_observation_id) | evidence.observations | IX157 |
| F231 | evidence.pair_matches (learner_id, post_observation_id) | evidence.observations | IX158 |
| F232 | evidence.recalculations (learner_id) | identity.learners | U166 |
| F233 | evidence.recalculations (learner_id, fact_id) | runtime.outbox_events | U167 |
| F234 | evidence.recalculations (learner_id, progress_id) | evidence.topic_progress | IX159 |
| F235 | evidence.recalculations (learner_id, concept_state_id) | evidence.concept_states | IX160 |
| F236 | evidence.recalculations (learner_id, recommendation_id) | evidence.recommendations | IX161 |
| F237 | evidence.recalculations (learner_id, pair_id) | evidence.measurement_pairs | IX162 |
| F238 | evidence.recalculations (learner_id, observation_id) | evidence.observations | IX163 |
| F239 | evidence.cycle_milestones (learner_id) | identity.learners | U169 |
| F240 | evidence.cycle_milestones (learner_id, lesson_id) | teaching.lessons | U170 |
| F241 | evidence.cycle_milestones (learner_id, finish_id) | assessment.finishes | IX164 |
| F242 | evidence.cycle_milestones (learner_id, feedback_id) | assessment.feedback_versions | IX165 |
| F243 | evidence.cycle_milestones (learner_id, recommendation_id) | evidence.recommendations | IX166 |
| F244 | evidence.cycle_milestones (learner_id, choice_id) | evidence.revision_choices | IX167 |
| F245 | accessibility.representations (learner_id) | identity.learners | U171 |
| F246 | accessibility.representations (learner_id, source_representation_id) | accessibility.representations | IX168 |
| F247 | accessibility.representations (learner_id, span_id) | doc.spans | IX169 |
| F248 | accessibility.representations (learner_id, interpretation_id) | doc.interpretations | IX170 |
| F249 | accessibility.representations (learner_id, content_id) | clo.content_versions | IX171 |
| F250 | accessibility.representations (learner_id, lesson_version_id) | teaching.lesson_versions | IX172 |
| F251 | accessibility.representations (learner_id, reply_id) | teaching.reply_versions | IX173 |
| F252 | accessibility.representations (learner_id, item_id) | assessment.item_versions | IX174 |
| F253 | accessibility.representations (learner_id, feedback_id) | assessment.feedback_versions | IX175 |
| F254 | accessibility.representations (learner_id, issuance_id) | assessment.issuances | IX176 |
| F255 | accessibility.representations (learner_id, object_id) | runtime.object_versions | IX177 |
| F256 | accessibility.representations (learner_id, operation_id) | runtime.operations | U173 |
| F257 | accessibility.representations (task_basis_id) | spend.task_bases | IX178 |
| F258 | accessibility.findings (learner_id) | identity.learners | U174 |
| F259 | accessibility.findings (learner_id, representation_id) | accessibility.representations | IX179 |
| F260 | accessibility.findings (learner_id, item_id) | assessment.item_versions | IX180 |
| F261 | accessibility.findings (learner_id, objective_id) | clo.objective_versions | IX181 |
| F262 | accessibility.findings (learner_id, lesson_version_id) | teaching.lesson_versions | IX182 |
| F263 | accessibility.findings (learner_id, interpretation_id) | doc.interpretations | IX183 |
| F264 | accessibility.caption_text_units (learner_id) | identity.learners | U176 |
| F265 | accessibility.caption_text_units (learner_id, narration_id) | accessibility.representations | U177 |
| F266 | runtime.object_versions (origin_operation_id) | runtime.operations | IX184 |
| F267 | runtime.object_versions (scope_learner_id, origin_operation_id) | runtime.operations | IX184 |
| F268 | runtime.artifact_effects (object_id) | runtime.object_versions | U183 |
| F269 | runtime.artifact_effects (scope_learner_id, object_id) | runtime.object_versions | U183 |
| F270 | runtime.artifact_effects (operation_id) | runtime.operations | IX185 |
| F271 | runtime.artifact_effects (scope_learner_id, operation_id) | runtime.operations | IX185 |
| F272 | runtime.artifact_effects (claim_id) | runtime.job_claims | IX186 |
| F273 | runtime.artifact_effects (scope_learner_id, claim_id) | runtime.job_claims | IX186 |
| F274 | runtime.artifact_effects (purge_id) | recovery.purge_obligations | IX187 |
| F275 | runtime.artifact_effects (scope_learner_id, purge_id) | recovery.purge_obligations | IX187 |
| F276 | runtime.jobs (operation_id) | runtime.operations | IX188 |
| F277 | runtime.jobs (scope_learner_id, operation_id) | runtime.operations | IX188 |
| F278 | runtime.jobs (fact_id) | runtime.outbox_events | IX189 |
| F279 | runtime.jobs (scope_learner_id, fact_id) | runtime.outbox_events | IX189 |
| F280 | runtime.job_claims (job_id) | runtime.jobs | U189 |
| F281 | runtime.job_claims (scope_learner_id, job_id) | runtime.jobs | U189 |
| F282 | runtime.job_events (job_id) | runtime.jobs | U192 |
| F283 | runtime.job_events (scope_learner_id, job_id) | runtime.jobs | U192 |
| F284 | runtime.job_events (claim_id) | runtime.job_claims | IX190 |
| F285 | runtime.job_events (scope_learner_id, claim_id) | runtime.job_claims | IX190 |
| F286 | runtime.publication_guards (operation_id) | runtime.operations | U194 |
| F287 | runtime.publication_guards (scope_learner_id, operation_id) | runtime.operations | U194 |
| F288 | runtime.publication_guards (claim_id) | runtime.job_claims | IX191 |
| F289 | runtime.publication_guards (scope_learner_id, claim_id) | runtime.job_claims | IX191 |
| F290 | runtime.outbox_events (operation_id) | runtime.operations | IX192 |
| F291 | runtime.outbox_events (scope_learner_id, operation_id) | runtime.operations | IX192 |
| F292 | runtime.outbox_events (publication_id) | runtime.publication_guards | IX193 |
| F293 | runtime.outbox_events (scope_learner_id, publication_id) | runtime.publication_guards | IX193 |
| F294 | runtime.consumer_effects (fact_id) | runtime.outbox_events | U198 |
| F295 | runtime.consumer_effects (scope_learner_id, fact_id) | runtime.outbox_events | U198 |
| F296 | runtime.consumer_effects (job_id) | runtime.jobs | IX194 |
| F297 | runtime.consumer_effects (scope_learner_id, job_id) | runtime.jobs | IX194 |
| F298 | runtime.admission_scopes (policy_id) | runtime.admission_policy | IX195 |
| F299 | runtime.job_admissions (job_id) | runtime.jobs | U203 |
| F300 | runtime.job_admissions (scope_learner_id, job_id) | runtime.jobs | U203 |
| F301 | runtime.job_admissions (admission_id) | runtime.admission_scopes | IX196 |
| F302 | recovery.revocation_receipts (decision_id) | identity.deletion_decisions | U205 |
| F303 | recovery.revocation_receipts (scope_learner_id, decision_id) | identity.deletion_decisions | U205 |
| F304 | recovery.purge_obligations (receipt_id) | recovery.revocation_receipts | U209 |
| F305 | recovery.purge_obligations (scope_learner_id, receipt_id) | recovery.revocation_receipts | U209 |
| F306 | recovery.purge_obligations (object_id) | runtime.object_versions | IX197 |
| F307 | recovery.purge_obligations (scope_learner_id, object_id) | runtime.object_versions | IX197 |
| F308 | recovery.processor_obligations (operation_id) | runtime.operations | IX198 |
| F309 | recovery.processor_obligations (scope_learner_id, operation_id) | runtime.operations | IX198 |
| F310 | recovery.processor_obligations (billing_attempt_id) | spend.billing_attempts | IX199 |
| F311 | recovery.processor_obligations (scope_learner_id, billing_attempt_id) | spend.billing_attempts | IX199 |
| F312 | recovery.processor_obligations (purge_id) | recovery.purge_obligations | IX200 |
| F313 | recovery.processor_obligations (scope_learner_id, purge_id) | recovery.purge_obligations | IX200 |
| F314 | recovery.run_checks (run_id) | recovery.backup_runs | U213 |
| F315 | recovery.run_checks (receipt_id) | recovery.revocation_receipts | IX201 |
| F316 | recovery.run_checks (purge_id) | recovery.purge_obligations | IX202 |
| F317 | runtime.review_events (operation_id) | runtime.operations | IX203 |
| F318 | runtime.review_events (scope_learner_id, operation_id) | runtime.operations | IX203 |
| F319 | runtime.review_events (billing_attempt_id) | spend.billing_attempts | IX204 |
| F320 | runtime.review_events (scope_learner_id, billing_attempt_id) | spend.billing_attempts | IX204 |
| F321 | runtime.review_events (run_id) | recovery.backup_runs | IX205 |
| F322 | spend.caps (policy_id) | spend.policy_guard | IX059 |
| F323 | spend.caps (operation_id) | runtime.operations | IX206 |
| F324 | spend.caps (scope_learner_id, operation_id) | runtime.operations | IX206 |
| F325 | spend.billing_attempts (operation_id) | runtime.operations | IX060 |
| F326 | spend.billing_attempts (scope_learner_id, operation_id) | runtime.operations | IX060 |
| F327 | spend.billing_attempts (basis_id) | spend.task_bases | IX207 |
| F328 | spend.billing_attempts (prior_attempt_id) | spend.billing_attempts | IX208 |
| F329 | spend.billing_attempts (scope_learner_id, prior_attempt_id) | spend.billing_attempts | IX208 |
| F330 | spend.reservations (billing_attempt_id) | spend.billing_attempts | U224 |
| F331 | spend.reservations (scope_learner_id, billing_attempt_id) | spend.billing_attempts | U224 |
| F332 | spend.cap_allocations (reservation_id) | spend.reservations | U226 |
| F333 | spend.cap_allocations (scope_learner_id, reservation_id) | spend.reservations | U226 |
| F334 | spend.cap_allocations (cap_id) | spend.caps | IX209 |
| F335 | spend.dispatch_claims (reservation_id) | spend.reservations | U228 |
| F336 | spend.dispatch_claims (scope_learner_id, reservation_id) | spend.reservations | U228 |
| F337 | spend.dispatch_claims (claim_id) | runtime.job_claims | IX210 |
| F338 | spend.dispatch_claims (scope_learner_id, claim_id) | runtime.job_claims | IX210 |
| F339 | spend.provider_evidence (billing_attempt_id) | spend.billing_attempts | U231 |
| F340 | spend.provider_evidence (scope_learner_id, billing_attempt_id) | spend.billing_attempts | U231 |
| F341 | spend.provider_evidence (dispatch_id) | spend.dispatch_claims | IX211 |
| F342 | spend.provider_evidence (scope_learner_id, dispatch_id) | spend.dispatch_claims | IX211 |
| F343 | spend.ledger_events (reservation_id) | spend.reservations | U233 |
| F344 | spend.ledger_events (scope_learner_id, reservation_id) | spend.reservations | U233 |
| F345 | spend.ledger_evidence (ledger_event_id) | spend.ledger_events | U237 |
| F346 | spend.ledger_evidence (scope_learner_id, ledger_event_id) | spend.ledger_events | U237 |
| F347 | spend.ledger_evidence (evidence_id) | spend.provider_evidence | IX212 |
| F348 | spend.ledger_evidence (scope_learner_id, evidence_id) | spend.provider_evidence | IX212 |
| F349 | spend.allocation_events (ledger_event_id) | spend.ledger_events | U239 |
| F350 | spend.allocation_events (scope_learner_id, ledger_event_id) | spend.ledger_events | U239 |
| F351 | spend.allocation_events (allocation_id) | spend.cap_allocations | IX213 |
| F352 | spend.allocation_events (scope_learner_id, allocation_id) | spend.cap_allocations | IX213 |
| F353 | spend.cost_attribution (billing_attempt_id) | spend.billing_attempts | U241 |
| F354 | spend.cost_attribution (scope_learner_id, billing_attempt_id) | spend.billing_attempts | U241 |
| F355 | clo.blueprint_concepts (learner_id) | identity.learners | U243 |
| F356 | clo.blueprint_concepts (learner_id, blueprint_objective_id) | clo.blueprint_objectives | U244 |
| F357 | clo.blueprint_concepts (learner_id, concept_id) | clo.concept_versions | IX214 |
| F358 | runtime.operation_scope_links (operation_id) | runtime.operations | U247 |
| F359 | runtime.operation_scope_links (scope_learner_id, operation_id) | runtime.operations | U247 |
| F360 | runtime.operation_scope_links (fence_key) | identity.access_fences | IX215 |
| F361 | runtime.operation_scope_links (scope_learner_id, fence_key) | identity.access_fences | IX215 |
| F362 | runtime.operation_scope_links (dispatch_id) | spend.dispatch_claims | IX216 |
| F363 | runtime.operation_scope_links (scope_learner_id, dispatch_id) | spend.dispatch_claims | IX216 |

## 7. Queue, stale leases and concurrent accounting query design

Queue claim is a short conditional selection on due eligible class and approved policy. Use ordered candidate scan by queue_class, priority_bucket, due_at, created_at and id, then enforce learner rotation, batch aging, protected assessment/purge capacity and current authorized admission scope. Reads to discover a candidate can be non-locking. In claim transaction acquire applicable current scope gates first, policy and class/admission guards in deterministic order, then recheck due candidate/state/generation and claim with conditional row update or qualified skip-locked row selection for that candidate. Do not rely on queue ordering to decide authorization, cap or revocation. A skipped locked row gives an inconsistent selection and is suitable for concurrent queue consumption only. Fairness and eligibility require separate tested controls. PostgreSQL reference: [SELECT locking behavior](https://www.postgresql.org/docs/current/sql-select.html).

Open-lease expiry scan uses expires_at/job_id with released_at absent. Recover by revalidating exact current generation, lease authority and owner outcome/dispatch intent. Close old open claim and advance generation in one transaction. Renew only live same generation. A worker that returns after expiry cannot publish. due_at and retry reason persist in durable states. Lost acknowledgement resolves stable operation or result guard, not duplicate job. For unknown provider acceptance, reconcile authoritative status/ledger exposure before any permitted new billing. Query queue backlog and age separately by scope/class and due status. Reserve protected capacity for purge and interactive assessments. Skip-locked safety on queue row locks does not justify using skip-locked when reserving budgets, deciding current ownership, checking deletion or settling charges.

For atomic spending, resolve all applicable cap rows under stable policy guard using kind, canonical namespace, authoritative subject identity and applicable exact windows. Check approved subject membership and explicit live references independently of U219; never identify a balance by ambiguous encoded text or optional scope references. Lock all applicable cap rows sorted by stable IDs, then reserve all in one transaction. Identity checks and dispatch fence guard must be acquired prior to the relevant spend transaction locks. Unique attempt/reservation/dispatch IDs and exact cap allocations provide bounded lookups. Settlement/release resolves the original allocation set, acquires the same ordered cap locks and current reservation/effect guards, and rechecks applicable records under lock. Policy revisions preserve the same balance and original obligations, including approved cross-window carry-forward. Query immutable ledger/adjustments by reservation and identity. Cap state/counters are not independently updated by reporting. Unknown attempts scanned by state/creation for reconciliation. No speculative repeated send. The dispatch-authorization commit orders lifecycle with revocation while external handoff remains a separate potentially ambiguous action. A final current-scope check can suppress a demonstrably uninitiated transfer on observed revocation, it cannot eliminate that race. Economic total uses one ledger event per verified effect, excludes cap allocation duplication, reports uncertain exposure separately. Review actual cost and current policy when overage or rate basis changes.

## 8. Pagination, payloads, maintenance and trade-offs

- Use stable cursor/keyset pagination for owned library and history ordered by uploaded/context/attempt date plus ID, or ordered conversation via lesson/conversation/ordinal. For name sort use approved collation and ID tie-break, validate cursor scope and filter version. No client-provided offset causes unbounded read. An offset option for small controlled data may be evaluated but not mandated. Subsequent page always reauthorizes current scope and respects revocation. A previous cursor isn't a snapshot permission. Use bounded pages and stable ordering under concurrent addition/withdrawal. Show current state and avoid promising immutable cross-request snapshot.
- Query only needed permitted columns. Never include private credentials, keys/rubrics or held-back prompts by generic full-row serialization. Stream authorized private object reads through current reference checks outside long DB locks. Keep structured lesson/metadata/text independent from optional media. Output may be stale after transport starts. Reauthorize and fence all new reads/transfers and do not issue reusable bypass links. Current pointer reads join exact published context and current revocation.
- Measure index size/write amplification, uniqueness/row locks, counter churn, outbox/queue churn, maintenance/vacuum overhead, plans under real bound parameters and protected role policies, selectivity by owner/scope/revision and reverse dependency traversal. Avoid unnecessary indexes on frequently updated state/status alone. For active queue/cap contention, measure row order and lock duration, protected capacity, age, connection use, stale generation and recovery. Do not run broad reporting scans in foreground.
- Purge/rebuild in bounded scoped chunks after immediate denial. Monitor actual purge/backup expiry evidence and owner-specific progress under approved Q-06, with reverse FK but current live attachment guard. Purge private rows and indexes/caches/derivatives. Analyze/vacuum/update statistics as qualified operation, not physical erasure proof alone. Restore revalidates row policies, indexes and current compatible state, reapply independent latest revocations before authorized reopening.
- Candidate GIN lexical search is benchmark-only against a qualified tokenization/expression over eligible doc.spans structured_text and scoped lookup. It is not counted among concrete B-tree candidates because final tokenizer, field/expression, supported language and strategy are undecided. Compare all required strategies. Apply owner/source filters before/after ranking. Do not create arbitrary JSONB GIN on every payload, vector indexes/extension, full-text index on protected keys/answers or raw diagnostics, trigram/name search without actual product/query need, unqualified multilingual text configuration, BRIN chronological indexes or table partitioning without measured scale/correlation. A conditional BRIN time-path for large append-only minimized evidence may be reconsidered only after measured volume, retention and plans. No new infrastructure/vendor.
- Do not create indexes merely for every non-key scalar, redundant prefix indexes duplicated by constraints, speculative covering INCLUDE payloads containing sensitive data, whole JSONB blobs, every sort permutation or broad global learner analytics access. For FK paths rarely traversed, test approved deletion/recovery query plans and decide whether to implement proposed path. Never remove uniqueness/security integrity to improve speed.

## 9. Validation and open performance decisions

For each implemented candidate record query shape, predicate, order, plan under representative actual stats/data and approved security roles, latency contribution and write/lock/storage cost. Confirm FK parent-delete/join use and source/deletion traversal, queue age and fair admission, cap contention and unknown settlement. Test with separate learners, similar sources and stale/deleted versions, protected assessment content, current row-policy context/connection pools, concurrent worker retries/claims, physical deletion scope, backup restore and constrained-network flows. Validate expected query results before optimization. No benchmark results are claimed.

Q-01 corpus, Q-02 workload/admission/file limits and queue feasibility, Q-03 multilingual strategy/representation, Q-04 credential/session access, Q-05 measurement and AI cost bounds, Q-06 retention/purge/restore and privacy, Q-07 device/network/timing acceptance, Q-08 disputes/review, Q-09 source quality and Q-10 future scope remain open. The selected PostgreSQL supported version, physical table/index choices, statistics, partitioning, data volume, workload capacity, retry and recovery timings, SLO and benchmarking approach await measured evidence and approved review. Stop before implementation.
