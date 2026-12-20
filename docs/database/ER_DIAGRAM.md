# MyTeacher AI — Conceptual and Logical ER Diagrams

## 1. Scope and authority

This Phase 3.3.2 diagram set models all 83 logical inventory groups from the approved [Database Requirements](DATABASE_REQUIREMENTS.md#4-domain-wise-logical-entity-inventory). The companion [Logical Data Model](LOGICAL_DATA_MODEL.md) supplies candidate identifiers, semantic attributes, referenced targets, uniqueness, lifecycle and authorization for every group. Source contracts remain the [PRD](../product/PRD.md), [Scope](../product/SCOPE.md), [Architecture Decisions](../architecture/ARCHITECTURE_DECISIONS.md), [System Architecture](../architecture/SYSTEM_ARCHITECTURE.md), [Component Design](../architecture/COMPONENT_DESIGN.md), [Data Flow](../architecture/DATA_FLOW.md), [Async Processing](../architecture/ASYNC_PROCESSING.md) and [Security and Trust Boundaries](../architecture/SECURITY_TRUST_BOUNDARIES.md). All diagrams describe proposed logical relationships for independent review.

The inventory includes 83 groups, including entities, independent revisions, associations, projections, technical records and external/protected references. It does not specify 83 physical PostgreSQL tables. PostgreSQL-backed transactional persistence, private object storage and separate web/worker roles remain the proposed foundation. No Redis, additional database, broker, vector deployment, provider or vendor is selected. FR-046–FR-049 remain Post-MVP and FR-050–FR-056 remain Advanced. All Q-01 through Q-10 remain open, including proposed maximum 30-day active-copy purge and 90-day backup expiry from confirmation pending Q-06. ADR statuses remain 20 proposed, 4 deferred and 0 accepted.

## 2. Notation, cardinality and model boundary

- Node names encode the inventory identifier and a short name. For example, ID_01_LEARNER_IDENTITY refers to ID-01. Repeated nodes in different diagrams identify the same logical group. No additional inventory IDs are introduced.
- Every relationship has one stable local relationship label R001–R234. The detailed diagrams in Section 4 contain each relationship once. The conceptual view in Section 3 repeats selected relationships for navigation and is excluded from the unique count.
- Each catalog row reads from parent/source (left) to child/dependent (right). The cardinality columns mean **parents per child** and **children per parent**, respectively. 1 means exactly one, 0..1 optional, 0..* zero or many and 1..* one or many. Solid lines denote candidate identifying relations where a child identity includes the parent key. Dotted lines denote logical non-identifying relationships, including typed, associative, derived and external references. They do not assert that every relation is a physical FK.
- F = candidate live scoped FK/reference. A = explicit association or bridge component, normally a key containing exact endpoint IDs/versions and a typed role. P = conditional typed reference (required only when the applicable variant/state requires it). X = external/opaque reference or historical scope, deliberately without a mandatory live FK across deletion or a store rollback boundary. D = derivation/validation reference or approved query membership, materialized only if useful and consistent.
- Minimum cardinalities for usable/published/committed contexts apply at the owner gate. Draft, candidate, missing or withdrawn input may have no verified links before readiness, and must remain ineligible. For state-dependent relationships, see the row's qualification. A material with accepted bytes has at least one source revision. A ready CLO has at least one usable objective and matching blueprint. A committed reservation covers every applicable cap. A complete valid pair has qualified pre and post matches. An excluded or incomplete candidate can lack a side with explicit reason. No unsupported read or dispatch becomes authorized because an ER cardinality is satisfied.
- Polymorphic/alternative relations are explicitly typed, conditionally required and subject to owner/version checks. For example, each AC-01 representation has one primary typed owner content revision (other source lineage comes from the owner's dependencies), each T-06 link targets either a lesson revision or reply revision, and ID-10 targets one verified deletion scope. A learner or system/cohort scope is decided by trusted application authority. Do not implement unrestricted generic cross-domain or cross-learner IDs.

### 2.1 Logical group classifications

| Candidate form | Inventory IDs | Count |
| --- | --- | ---: |
| Entity | ID-01, ID-05, ID-06, ID-07, ID-08, ID-09, ID-10, DI-01, CLO-01, T-01, A-05, A-11, AI-02, AI-03 | 14 |
| Association | ID-02, DI-06, CLO-05, T-06, LE-05 | 5 |
| Technical record | ID-03, ID-04, DI-03, DI-09, CLO-07, A-01, LE-07, AC-02, INF-02, INF-03, INF-04, INF-05, INF-06, INF-07, INF-08, INF-09, INF-12, AI-05 | 18 |
| Revision entity | DI-02, DI-04, DI-05, DI-07, DI-08, CLO-02, CLO-04, CLO-06, T-02, T-04, T-05, A-02, A-03, A-06, A-08, A-09, AC-01, AC-03, AC-04, AC-05 | 20 |
| Projection | DI-10, LE-01, LE-02, LE-03, LE-04, LE-08 | 6 |
| Entity + association | CLO-03 | 1 |
| Technical fact | T-03, T-07, A-04, A-07, A-10 | 5 |
| Association + projection | LE-06, LE-09, AI-08 | 3 |
| External reference + entity | AC-06 | 1 |
| External reference | INF-01 | 1 |
| Projection + technical record | INF-10 | 1 |
| Independent external reference / authority evidence | INF-11 | 1 |
| External reference + technical record | INF-13, INF-14, AI-06 | 3 |
| Technical record / external reference | INF-15 | 1 |
| Revision entity / external reference | AI-01 | 1 |
| Association + entity | AI-04 | 1 |
| Technical record / ledger | AI-07 | 1 |
| Total | All approved inventory groups | 83 |

### 2.2 Ownership coverage

| Owning domain / authority | Inventory IDs | Count |
| --- | --- | ---: |
| Identity & Learner Management | ID-01, ID-02, ID-03, ID-04, ID-05, ID-06, ID-07, ID-08, ID-09, ID-10 | 10 |
| Document Intelligence | DI-01, DI-02, DI-03, DI-04, DI-05, DI-06, DI-07, DI-08, DI-09, DI-10 | 10 |
| Canonical Learning Object Engine | CLO-01, CLO-02, CLO-03, CLO-04, CLO-05, CLO-06, CLO-07 | 7 |
| AI Teaching Engine | T-01, T-02, T-03, T-04, T-05, T-06, T-07 | 7 |
| Assessment Engine | A-01, A-02, A-03, A-04, A-05, A-06, A-07, A-08, A-09, A-10, A-11 | 11 |
| Learning Evidence Engine | LE-01, LE-02, LE-03, LE-04, LE-05, LE-06, LE-07, LE-08, LE-09 | 9 |
| Accessibility Layer | AC-01, AC-02, AC-03, AC-04, AC-05, AC-06 | 6 |
| Shared infrastructure and application coordination | INF-01, INF-02, INF-03, INF-04, INF-05, INF-06, INF-07, INF-08, INF-09, INF-10, INF-11, INF-12, INF-13, INF-14, INF-15 | 15 |
| Shared INR spending authority | AI-01, AI-02, AI-03, AI-04, AI-05, AI-06, AI-07, AI-08 | 8 |

The application coordinates typed operations and does not own educational records. Domain owners write their own data. Shared recovery protects independent revocation evidence, shared spend owns accounting, and protected object storage holds bytes outside relational metadata. Learner scope is carried from verified Identity into each owned aggregate and exact dependency. A technical record is scoped to learner/operation or approved maintenance/cohort purpose as applicable, not implicit cross-owner access.

## 3. Conceptual learning lifecycle overview

This condensed view connects owned material and original source revisions through extraction, canonical objectives, teaching and assessment facts to Learning Evidence. The CLO-associated blueprint and the issued assessment context retain independent version references. Link tables in Section 4 give complete cardinalities and integrity rationale. Assessment outcome and finish facts are separate. Learning Evidence derives eligible observations and progress, never the authoritative result. Revocation applies to the entire dependency chain even when technical jobs or representations remain pending.

```mermaid
erDiagram
    ID_01_LEARNER_IDENTITY ||..o{ DI_01_MATERIAL_LIBRARY_ENTRY : R018_owner
    DI_01_MATERIAL_LIBRARY_ENTRY ||--|{ DI_02_SOURCE_MATERIAL_REVISION : R019_source_revisions
    DI_02_SOURCE_MATERIAL_REVISION ||--o{ DI_04_EXTRACTION_REVISION : R026_extraction_revisions
    DI_04_EXTRACTION_REVISION ||--o{ DI_05_ORDERED_SOURCE_SPAN : R028_ordered_spans
    CLO_02_CLO_CONTENT_REVISION ||..o{ CLO_05_CANONICAL_DEPENDENCY_LINK : R047_canonical_dependencies
    DI_05_ORDERED_SOURCE_SPAN |o..o{ CLO_05_CANONICAL_DEPENDENCY_LINK : R049_evidence_span
    DI_01_MATERIAL_LIBRARY_ENTRY ||..o{ CLO_01_CANONICAL_TOPIC : R041_material_topics
    CLO_01_CANONICAL_TOPIC ||--o{ CLO_02_CLO_CONTENT_REVISION : R042_content_revisions
    CLO_02_CLO_CONTENT_REVISION ||..o{ CLO_04_LEARNING_OBJECTIVE_REVISION : R045_objective_revisions
    CLO_04_LEARNING_OBJECTIVE_REVISION }|..o{ T_01_LEARNER_LESSON_INSTANCE : R061_selected_objectives
    T_01_LEARNER_LESSON_INSTANCE ||--o{ T_02_VERIFIED_LESSON_REVISION_CONTENT_SEQUENCE : R063_lesson_revisions
    CLO_02_CLO_CONTENT_REVISION ||..o{ CLO_06_ASSOCIATED_BLUEPRINT_REVISION : R051_blueprint_revisions
    CLO_06_ASSOCIATED_BLUEPRINT_REVISION ||..o{ A_05_ASSESSMENT_ATTEMPT : R089_attempt_blueprint
    T_01_LEARNER_LESSON_INSTANCE |o..o{ A_05_ASSESSMENT_ATTEMPT : R090_lesson_association
    A_05_ASSESSMENT_ATTEMPT ||--o{ A_04_ITEM_ISSUANCE_AND_EXPOSURE_FACT : R092_issued_occurrences
    A_04_ITEM_ISSUANCE_AND_EXPOSURE_FACT ||--o{ A_06_ATTEMPT_ITEM_RESPONSE_FACT : R095_response_revisions
    A_06_ATTEMPT_ITEM_RESPONSE_FACT ||..o{ A_08_EVALUATION_REVISION_SCORING_OUTCOME : R098_evaluation_revisions
    A_07_ATTEMPT_SUBMISSION_OR_EXPLICIT_FINISH_FACT ||..o{ A_08_EVALUATION_REVISION_SCORING_OUTCOME : R231_confirmed_finish_basis
    A_08_EVALUATION_REVISION_SCORING_OUTCOME ||..o{ LE_01_EVIDENCE_OBSERVATION : R110_authoritative_evaluation
    LE_01_EVIDENCE_OBSERVATION }o..o{ LE_03_CONCEPT_EVIDENCE_STATE : R119_support_observations
    A_05_ASSESSMENT_ATTEMPT ||--o| A_07_ATTEMPT_SUBMISSION_OR_EXPLICIT_FINISH_FACT : R096_finish_fact
    A_07_ATTEMPT_SUBMISSION_OR_EXPLICIT_FINISH_FACT }o..o{ LE_02_TOPIC_PROGRESS_AND_COMPLETION : R116_following_assessment_finish
    T_03_LESSON_POSITION_AND_LESSON_END_FACT }o..o{ LE_02_TOPIC_PROGRESS_AND_COMPLETION : R115_lesson_end_basis
    T_02_VERIFIED_LESSON_REVISION_CONTENT_SEQUENCE ||..o{ T_03_LESSON_POSITION_AND_LESSON_END_FACT : R066_position_end_context
```

## 4. Domain diagrams and relationship catalog

Each relationship entry identifies the exact inventory endpoints, candidate cardinalities, relationship classification and ownership/integrity rationale. Candidate key references for each dependent record are also enumerated in the [Logical Data Model](LOGICAL_DATA_MODEL.md#3-domain-entity-specifications). M:N edges are condensed views of explicit typed associative components, not hidden cross-domain writes.

### 4.1 Identity and learner ownership

```mermaid
erDiagram
    ID_01_LEARNER_IDENTITY ||..o{ ID_02_VERIFIED_PROVIDER_BINDING : R001_learner
    ID_01_LEARNER_IDENTITY |o..o{ ID_03_BOUND_SIGN_IN_TRANSACTION : R002_resolved_learner
    ID_01_LEARNER_IDENTITY ||..o{ ID_04_APPLICATION_SESSION : R003_learner
    ID_02_VERIFIED_PROVIDER_BINDING ||..o{ ID_04_APPLICATION_SESSION : R004_verified_binding
    ID_03_BOUND_SIGN_IN_TRANSACTION |o..o| ID_04_APPLICATION_SESSION : R005_login_transaction
    ID_02_VERIFIED_PROVIDER_BINDING |o..o{ ID_03_BOUND_SIGN_IN_TRANSACTION : R232_resolved_binding
    ID_01_LEARNER_IDENTITY ||..o{ ID_05_PROFILE_AND_ELIGIBILITY : R006_profile_learner
    ID_01_LEARNER_IDENTITY ||..o{ ID_06_LEARNER_PREFERENCE : R007_preferences_learner
    ID_01_LEARNER_IDENTITY ||..o{ ID_07_CONSENT_AND_PRIVACY_DECISION : R008_consent_learner
    ID_01_LEARNER_IDENTITY ||..o{ ID_08_PRIVACY_ACCESS_EXPORT_REQUEST : R009_requester
    ID_01_LEARNER_IDENTITY ||..o{ ID_09_PRIVACY_SECURITY_OR_DISCREPANCY_REPORT : R010_reporter
    ID_01_LEARNER_IDENTITY ||..o{ ID_10_DELETION_DECISION_AND_HISTORY_CHOICE : R011_decision_owner
    DI_01_MATERIAL_LIBRARY_ENTRY |o..o{ ID_10_DELETION_DECISION_AND_HISTORY_CHOICE : R012_material_scope
    A_11_OPTIONAL_INACTIVE_RETIRED_ATTEMPT_SUMMARY |o..o{ ID_10_DELETION_DECISION_AND_HISTORY_CHOICE : R013_summary_scope
    INF_03_DURABLE_LOGICAL_OPERATION ||..o| ID_08_PRIVACY_ACCESS_EXPORT_REQUEST : R014_privacy_operation
    INF_01_PRIVATE_OBJECT_REFERENCE_VERSION |o..o{ ID_08_PRIVACY_ACCESS_EXPORT_REQUEST : R015_account_export_object
    INF_03_DURABLE_LOGICAL_OPERATION |o..o| ID_09_PRIVACY_SECURITY_OR_DISCREPANCY_REPORT : R016_report_operation
    INF_03_DURABLE_LOGICAL_OPERATION ||..o| ID_10_DELETION_DECISION_AND_HISTORY_CHOICE : R017_deletion_operation
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R001 | ID-01 | ID-02 | 1 | 0..* | Live reference (candidate FK) | Each verified binding belongs to one learner, issuer and subject unique independently. |
| R002 | ID-01 | ID-03 | 0..1 | 0..* | Conditional typed reference | Pre-auth transaction initially has no learner. Resolved identity can be associated after verification only. |
| R003 | ID-01 | ID-04 | 1 | 0..* | Live reference (candidate FK) | Current product session belongs to one verified eligible learner. |
| R004 | ID-02 | ID-04 | 1 | 0..* | Live reference (candidate FK) | Session binding matches the learner and verified issuer and subject. Revocation invalidates access. |
| R005 | ID-03 | ID-04 | 0..1 | 0..1 | Conditional typed reference | Initial login may establish one session from a consumed transaction. Session rotation does not require a new OIDC transaction. |
| R232 | ID-02 | ID-03 | 0..1 | 0..* | Conditional typed reference | If a sign-in transaction retains the resolved binding, reference the verified issuer/subject mapping only after validation. No binding is required for unverified or failed transactions. |
| R006 | ID-01 | ID-05 | 1 | 0..* | Live reference (candidate FK) | Versioned optional profile and eligibility owned by learner. One applicable current state. |
| R007 | ID-01 | ID-06 | 1 | 0..* | Live reference (candidate FK) | Preference revisions scoped to learner, one current applicable choice per setting. |
| R008 | ID-01 | ID-07 | 1 | 0..* | Live reference (candidate FK) | Purpose-specific decisions scoped to learner and notice context. |
| R009 | ID-01 | ID-08 | 1 | 0..* | Live reference (candidate FK) | Privacy/export request is verified and belongs to one learner while available. |
| R010 | ID-01 | ID-09 | 1 | 0..* | Live reference (candidate FK) | Report belongs to verified scoped learner, exceptional review restrictions apply. |
| R011 | ID-01 | ID-10 | 1 | 0..* | Opaque / external reference | One verified learner at decision. Minimal opaque scope survives removal of the live account, never a dangling mandatory FK. |
| R012 | DI-01 | ID-10 | 0..1 | 0..* | Opaque / external reference | Exactly one material target for material deletion. Decision retains opaque scope after purge. |
| R013 | A-11 | ID-10 | 0..1 | 0..* | Opaque / external reference | Independent summary deletion targets opaque summary identity, without live FK after summary removal. |
| R014 | INF-03 | ID-08 | 1 | 0..1 | Live reference (candidate FK) | One stable scoped accepted privacy request per originating logical action. |
| R015 | INF-01 | ID-08 | 0..1 | 0..* | Conditional typed reference | When export produced, exact authorized private version associated with request. No object for access-only request. |
| R016 | INF-03 | ID-09 | 0..1 | 0..1 | Conditional typed reference | Acknowledgement may use durable operation identity. Owner report remains separately scoped. |
| R017 | INF-03 | ID-10 | 1 | 0..1 | Opaque / external reference | Decision originates in stable confirmation identity. Protected minimal decision must remain recoverable after operation purge. |

### 4.2 Material intake and source versions

```mermaid
erDiagram
    ID_01_LEARNER_IDENTITY ||..o{ DI_01_MATERIAL_LIBRARY_ENTRY : R018_owner
    DI_01_MATERIAL_LIBRARY_ENTRY ||--|{ DI_02_SOURCE_MATERIAL_REVISION : R019_source_revisions
    INF_01_PRIVATE_OBJECT_REFERENCE_VERSION ||..o{ DI_02_SOURCE_MATERIAL_REVISION : R020_original_object_version
    ID_01_LEARNER_IDENTITY ||..o{ DI_03_ACCEPTED_INTAKE_PROCESSING_INTENT : R021_intake_owner
    DI_01_MATERIAL_LIBRARY_ENTRY |o..o{ DI_03_ACCEPTED_INTAKE_PROCESSING_INTENT : R022_accepted_material
    DI_03_ACCEPTED_INTAKE_PROCESSING_INTENT ||..o| DI_02_SOURCE_MATERIAL_REVISION : R023_accepted_revision
    INF_01_PRIVATE_OBJECT_REFERENCE_VERSION |o..o{ DI_03_ACCEPTED_INTAKE_PROCESSING_INTENT : R024_staged_candidate
    INF_03_DURABLE_LOGICAL_OPERATION ||..o| DI_03_ACCEPTED_INTAKE_PROCESSING_INTENT : R025_intake_operation
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R018 | ID-01 | DI-01 | 1 | 0..* | Live reference (candidate FK) | Each material belongs to one learner. |
| R019 | DI-01 | DI-02 | 1 | 1..* | Live reference (candidate FK) | Accepted material has at least one source revision, each revision belongs to one material. Pending intake kept separately. |
| R020 | INF-01 | DI-02 | 1 | 0..* | Live reference (candidate FK) | Accepted revision binds exact durable private original version with matching owner. |
| R021 | ID-01 | DI-03 | 1 | 0..* | Live reference (candidate FK) | Permission and intake action scoped to verified learner before material exists. |
| R022 | DI-01 | DI-03 | 0..1 | 0..* | Conditional typed reference | Intake may have no committed material until durable acceptance. Retries recover same entry. |
| R023 | DI-03 | DI-02 | 1 | 0..1 | Live reference (candidate FK) | One accepted source revision for this logical intake after durable bytes and intent. Unaccepted has none. |
| R024 | INF-01 | DI-03 | 0..1 | 0..* | Conditional typed reference | Private candidate may be staged before acceptance. Exact authorized ref, not readiness. |
| R025 | INF-03 | DI-03 | 1 | 0..1 | Live reference (candidate FK) | Stable logical acceptance identity prevents duplicate material creation. |

### 4.3 Extraction, quality and retrieval

```mermaid
erDiagram
    DI_02_SOURCE_MATERIAL_REVISION ||--o{ DI_04_EXTRACTION_REVISION : R026_extraction_revisions
    INF_03_DURABLE_LOGICAL_OPERATION ||..o{ DI_04_EXTRACTION_REVISION : R027_extraction_operation
    DI_04_EXTRACTION_REVISION ||--o{ DI_05_ORDERED_SOURCE_SPAN : R028_ordered_spans
    DI_02_SOURCE_MATERIAL_REVISION ||--o{ DI_06_ORIGINAL_SOURCE_LOCATOR : R029_original_locators
    DI_06_ORIGINAL_SOURCE_LOCATOR }|..o{ DI_05_ORDERED_SOURCE_SPAN : R030_span_locator_links
    DI_04_EXTRACTION_REVISION ||--o{ DI_07_EXTRACTED_INTERPRETATION : R031_interpretations
    DI_05_ORDERED_SOURCE_SPAN }|..o{ DI_07_EXTRACTED_INTERPRETATION : R032_interpretation_spans
    DI_04_EXTRACTION_REVISION ||--o{ DI_08_CANDIDATE_HEADING_TOPIC_CONCEPT_PREREQUISITE : R033_candidate_topics
    DI_05_ORDERED_SOURCE_SPAN }|..o{ DI_08_CANDIDATE_HEADING_TOPIC_CONCEPT_PREREQUISITE : R034_candidate_evidence
    DI_04_EXTRACTION_REVISION ||..o{ DI_09_SOURCE_QUALITY_FINDING_WITHDRAWAL : R035_quality_findings
    DI_05_ORDERED_SOURCE_SPAN }o..o{ DI_09_SOURCE_QUALITY_FINDING_WITHDRAWAL : R036_affected_spans
    DI_07_EXTRACTED_INTERPRETATION }o..o{ DI_09_SOURCE_QUALITY_FINDING_WITHDRAWAL : R037_affected_interpretations
    DI_06_ORIGINAL_SOURCE_LOCATOR }o..o{ DI_09_SOURCE_QUALITY_FINDING_WITHDRAWAL : R038_quality_locations
    ID_09_PRIVACY_SECURITY_OR_DISCREPANCY_REPORT |o..o{ DI_09_SOURCE_QUALITY_FINDING_WITHDRAWAL : R233_source_review_report
    DI_05_ORDERED_SOURCE_SPAN ||..o{ DI_10_SCOPED_RETRIEVAL_REPRESENTATION : R039_eligible_retrieval_span
    DI_09_SOURCE_QUALITY_FINDING_WITHDRAWAL }o..o{ DI_10_SCOPED_RETRIEVAL_REPRESENTATION : R040_quality_basis
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R026 | DI-02 | DI-04 | 1 | 0..* | Live reference (candidate FK) | One exact source per extraction revision. Retries/new extraction separate from source content. |
| R027 | INF-03 | DI-04 | 1 | 0..* | Live reference (candidate FK) | Owner extraction publication binds to authorized logical generation. |
| R028 | DI-04 | DI-05 | 1 | 0..* | Live reference (candidate FK) | Each span belongs to exact extraction. Candidates may have no valid spans. |
| R029 | DI-02 | DI-06 | 1 | 0..* | Live reference (candidate FK) | Locators identify one source version independently of conversion output. |
| R030 | DI-06 | DI-05 | 1..* | 0..* | Association / bridge | Each usable span has at least one original locator, reusable across spans. Typed association in DI-05/06. Same source revision. |
| R031 | DI-04 | DI-07 | 1 | 0..* | Live reference (candidate FK) | Table or visual or notation interpretation belongs to one extraction revision. |
| R032 | DI-05 | DI-07 | 1..* | 0..* | Association / bridge | Interpretation references one or more relevant source spans when published. Keep ordered associations and validation. |
| R033 | DI-04 | DI-08 | 1 | 0..* | Live reference (candidate FK) | Candidates originate in one extraction, not canonical topic identity. |
| R034 | DI-05 | DI-08 | 1..* | 0..* | Association / bridge | Every retained candidate has traceable source evidence, via candidate-span bridge within DI-08. |
| R035 | DI-04 | DI-09 | 1 | 0..* | Live reference (candidate FK) | Quality finding belongs to exact extraction context. |
| R036 | DI-05 | DI-09 | 0..* | 0..* | Association / bridge | Finding may cover whole extraction or specific spans. Association retains exact affected scope. |
| R037 | DI-07 | DI-09 | 0..* | 0..* | Association / bridge | Quality finding can target table/visual/notation interpretations. No claim of readiness from extraction alone. |
| R038 | DI-06 | DI-09 | 0..* | 0..* | Association / bridge | Associate original locations when identifiable. Missing location is limitation, not fabricated locator. |
| R233 | ID-09 | DI-09 | 0..1 | 0..* | Conditional typed reference | When an approved scoped report triggers source-quality review, reference the permitted report identity through application coordination. Source owner retains the quality decision. |
| R039 | DI-05 | DI-10 | 1 | 0..* | Live reference (candidate FK) | Scoped representation derived from exact eligible span, strategy/version and current quality gate. |
| R040 | DI-09 | DI-10 | 0..* | 0..* | Derived / validation link | Current quality basis/current withdrawal consulted, rebuild or suppress affected representations. |

### 4.4 Canonical learning objects and blueprint

```mermaid
erDiagram
    DI_01_MATERIAL_LIBRARY_ENTRY ||..o{ CLO_01_CANONICAL_TOPIC : R041_material_topics
    CLO_01_CANONICAL_TOPIC ||--o{ CLO_02_CLO_CONTENT_REVISION : R042_content_revisions
    CLO_02_CLO_CONTENT_REVISION }o..o{ CLO_03_CANONICAL_CONCEPT_AND_RELATIONSHIP : R043_scoped_concepts
    CLO_03_CANONICAL_CONCEPT_AND_RELATIONSHIP }o..o{ CLO_03_CANONICAL_CONCEPT_AND_RELATIONSHIP : R044_concept_prerequisite_links
    CLO_02_CLO_CONTENT_REVISION ||..o{ CLO_04_LEARNING_OBJECTIVE_REVISION : R045_objective_revisions
    CLO_03_CANONICAL_CONCEPT_AND_RELATIONSHIP }|..o{ CLO_04_LEARNING_OBJECTIVE_REVISION : R046_objective_concepts
    CLO_02_CLO_CONTENT_REVISION ||..o{ CLO_05_CANONICAL_DEPENDENCY_LINK : R047_canonical_dependencies
    CLO_04_LEARNING_OBJECTIVE_REVISION |o..o{ CLO_05_CANONICAL_DEPENDENCY_LINK : R048_objective_dependency
    DI_05_ORDERED_SOURCE_SPAN |o..o{ CLO_05_CANONICAL_DEPENDENCY_LINK : R049_evidence_span
    DI_09_SOURCE_QUALITY_FINDING_WITHDRAWAL }o..o{ CLO_05_CANONICAL_DEPENDENCY_LINK : R050_dependency_quality
    CLO_02_CLO_CONTENT_REVISION ||..o{ CLO_06_ASSOCIATED_BLUEPRINT_REVISION : R051_blueprint_revisions
    CLO_04_LEARNING_OBJECTIVE_REVISION }|..o{ CLO_06_ASSOCIATED_BLUEPRINT_REVISION : R052_blueprint_objectives
    CLO_03_CANONICAL_CONCEPT_AND_RELATIONSHIP }o..o{ CLO_06_ASSOCIATED_BLUEPRINT_REVISION : R053_blueprint_concepts
    CLO_02_CLO_CONTENT_REVISION }|..o{ CLO_07_COMPATIBILITY_READINESS_FINDING : R054_compared_content
    CLO_04_LEARNING_OBJECTIVE_REVISION }o..o{ CLO_07_COMPATIBILITY_READINESS_FINDING : R055_compared_objectives
    CLO_06_ASSOCIATED_BLUEPRINT_REVISION }o..o{ CLO_07_COMPATIBILITY_READINESS_FINDING : R056_compared_blueprints
    A_01_BLUEPRINT_ITEM_SUITABILITY_RESULT }o..o{ CLO_07_COMPATIBILITY_READINESS_FINDING : R057_suitability_basis
    AC_02_EQUIVALENCE_ACCESS_FINDING }o..o{ CLO_07_COMPATIBILITY_READINESS_FINDING : R058_equivalence_basis
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R041 | DI-01 | CLO-01 | 1 | 0..* | Live reference (candidate FK) | Canonical topic belongs to authorized material root and consistent learner scope. |
| R042 | CLO-01 | CLO-02 | 1 | 0..* | Live reference (candidate FK) | Content revision has one topic. Ready topic requires at least one ready revision. |
| R043 | CLO-02 | CLO-03 | 0..* | 0..* | Association / bridge | Revision-to-concept association belongs to CLO-03. Stable scoped concept identity and version context, avoid global concept profile. |
| R044 | CLO-03 | CLO-03 | 0..* | 0..* | Association / bridge | Typed relationship components within CLO-03. Direction and source basis, reject invalid prerequisite cycles. |
| R045 | CLO-02 | CLO-04 | 1 | 0..* | Live reference (candidate FK) | Exact CLO version owns objective revision. Ready CLO includes at least one verified usable objective. |
| R046 | CLO-03 | CLO-04 | 1..* | 0..* | Association / bridge | Each usable objective maps one or more scoped compatible concepts via CLO-03/04 association. |
| R047 | CLO-02 | CLO-05 | 1 | 0..* | Live reference (candidate FK) | Dependency link anchored to exact content revision, can additionally refine objective. |
| R048 | CLO-04 | CLO-05 | 0..1 | 0..* | Conditional typed reference | Optional for content-level link. Mandatory for essential objective-specific dependencies. |
| R049 | DI-05 | CLO-05 | 0..1 | 0..* | Association / bridge | Each source-supported dependency link identifies specific span. Generated additions may carry no source claim. Many spans via multiple links. |
| R050 | DI-09 | CLO-05 | 0..* | 0..* | Association / bridge | Link depends on current validated quality evidence where applicable. Exact extraction/source/locator via span. |
| R051 | CLO-02 | CLO-06 | 1 | 0..* | Live reference (candidate FK) | Blueprint guidance associated to exact CLO version. Published ready CLO needs applicable matching blueprint. |
| R052 | CLO-04 | CLO-06 | 1..* | 0..* | Association / bridge | Mapping component within CLO-06 records one or more eligible objectives. Concept mappings consistent with objective links. |
| R053 | CLO-03 | CLO-06 | 0..* | 0..* | Association / bridge | Optional explicit guidance mappings must agree with objective-to-concept context, no independent semantics. |
| R054 | CLO-02 | CLO-07 | 1..* | 0..* | Association / bridge | Readiness can review one revision. Compatibility requires compared exact revisions with role. |
| R055 | CLO-04 | CLO-07 | 0..* | 0..* | Association / bridge | Findings identify affected objective equivalence context, preserve version and withdrawal scope. |
| R056 | CLO-06 | CLO-07 | 0..* | 0..* | Association / bridge | Blueprint readiness or comparative guidance reviewed against exact version(s). |
| R057 | A-01 | CLO-07 | 0..* | 0..* | Derived / validation link | Use matching Assessment return through application as readiness evidence. No reciprocal mandatory publication dependency. |
| R058 | AC-02 | CLO-07 | 0..* | 0..* | Derived / validation link | Use matching accessibility result as evidence. Owner verifies meaning and current applicability. |

### 4.5 Teaching, lesson revisions and dialogue

```mermaid
erDiagram
    ID_01_LEARNER_IDENTITY ||..o{ T_01_LEARNER_LESSON_INSTANCE : R059_lesson_owner
    CLO_02_CLO_CONTENT_REVISION ||..o{ T_01_LEARNER_LESSON_INSTANCE : R060_initial_clo_context
    CLO_04_LEARNING_OBJECTIVE_REVISION }|..o{ T_01_LEARNER_LESSON_INSTANCE : R061_selected_objectives
    INF_03_DURABLE_LOGICAL_OPERATION ||..o| T_01_LEARNER_LESSON_INSTANCE : R062_lesson_operation
    T_01_LEARNER_LESSON_INSTANCE ||--o{ T_02_VERIFIED_LESSON_REVISION_CONTENT_SEQUENCE : R063_lesson_revisions
    CLO_02_CLO_CONTENT_REVISION ||..o{ T_02_VERIFIED_LESSON_REVISION_CONTENT_SEQUENCE : R064_lesson_clo_revision
    CLO_04_LEARNING_OBJECTIVE_REVISION }|..o{ T_02_VERIFIED_LESSON_REVISION_CONTENT_SEQUENCE : R065_lesson_objectives
    T_02_VERIFIED_LESSON_REVISION_CONTENT_SEQUENCE ||..o{ T_03_LESSON_POSITION_AND_LESSON_END_FACT : R066_position_end_context
    T_01_LEARNER_LESSON_INSTANCE ||--o{ T_04_IN_LESSON_PRESENTATION_OVERRIDE : R067_presentation_overrides
    ID_06_LEARNER_PREFERENCE |o..o{ T_04_IN_LESSON_PRESENTATION_OVERRIDE : R068_default_basis
    T_01_LEARNER_LESSON_INSTANCE ||..o{ T_05_CONTEXTUAL_CONVERSATION_TURN : R069_conversation_turns
    T_02_VERIFIED_LESSON_REVISION_CONTENT_SEQUENCE |o..o{ T_05_CONTEXTUAL_CONVERSATION_TURN : R070_reply_context
    INF_03_DURABLE_LOGICAL_OPERATION ||..o| T_05_CONTEXTUAL_CONVERSATION_TURN : R071_question_operation
    T_02_VERIFIED_LESSON_REVISION_CONTENT_SEQUENCE |o..o{ T_06_INSTRUCTIONAL_CLAIM_CITATION_DEPENDENCY : R072_lesson_claim
    T_05_CONTEXTUAL_CONVERSATION_TURN |o..o{ T_06_INSTRUCTIONAL_CLAIM_CITATION_DEPENDENCY : R073_reply_claim
    DI_05_ORDERED_SOURCE_SPAN |o..o{ T_06_INSTRUCTIONAL_CLAIM_CITATION_DEPENDENCY : R074_claim_source_span
    CLO_04_LEARNING_OBJECTIVE_REVISION ||..o{ T_06_INSTRUCTIONAL_CLAIM_CITATION_DEPENDENCY : R075_claim_objective
    T_01_LEARNER_LESSON_INSTANCE ||..o{ T_07_TEACHING_CORRECTION_REVISION_ACTIVITY : R076_teaching_activities
    T_02_VERIFIED_LESSON_REVISION_CONTENT_SEQUENCE |o..o{ T_07_TEACHING_CORRECTION_REVISION_ACTIVITY : R077_activity_revision
    LE_05_LEARNER_REVISION_CHOICE |o..o{ T_07_TEACHING_CORRECTION_REVISION_ACTIVITY : R078_learner_choice_context
    ID_09_PRIVACY_SECURITY_OR_DISCREPANCY_REPORT |o..o{ T_07_TEACHING_CORRECTION_REVISION_ACTIVITY : R234_teaching_correction_report
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R059 | ID-01 | T-01 | 1 | 0..* | Live reference (candidate FK) | Lesson activity belongs to one learner independent of authentication session. |
| R060 | CLO-02 | T-01 | 1 | 0..* | Live reference (candidate FK) | Selected compatible exact CLO revision at inception. Later compatible lesson revisions pin their own context. |
| R061 | CLO-04 | T-01 | 1..* | 0..* | Association / bridge | Select one or more validated compatible objectives. Same owned topic scope. |
| R062 | INF-03 | T-01 | 1 | 0..1 | Live reference (candidate FK) | One lesson-start result per durable originating action. |
| R063 | T-01 | T-02 | 1 | 0..* | Live reference (candidate FK) | Exact lesson root, one or more verified revisions when available. |
| R064 | CLO-02 | T-02 | 1 | 0..* | Live reference (candidate FK) | Each lesson revision uses exact compatible CLO version, not an automatic latest lookup. |
| R065 | CLO-04 | T-02 | 1..* | 0..* | Association / bridge | Ready lesson covers one or more compatible authorized objectives, validated sequence. |
| R066 | T-02 | T-03 | 1 | 0..* | Live reference (candidate FK) | Position/end references exact lesson revision. Current projection may resolve compatible revision. |
| R067 | T-01 | T-04 | 1 | 0..* | Live reference (candidate FK) | Effective lesson override versions scoped to learner's lesson. Preferences do not reset progress. |
| R068 | ID-06 | T-04 | 0..1 | 0..* | Derived / validation link | Optional current/default preference basis for rendering, no copy of Identity authority. |
| R069 | T-01 | T-05 | 1 | 0..* | Live reference (candidate FK) | Owned lesson/topic conversation and ordered questions, distinct action identities. |
| R070 | T-02 | T-05 | 0..1 | 0..* | Conditional typed reference | Pending question may precede verified lesson reply context. Published reply pins compatible content. |
| R071 | INF-03 | T-05 | 1 | 0..1 | Live reference (candidate FK) | One logical turn per durable question identity, distinct follow-ups remain distinct. |
| R072 | T-02 | T-06 | 0..1 | 0..* | Conditional typed reference | Citation applies to exact lesson revision OR exact reply revision, one typed content target per link. |
| R073 | T-05 | T-06 | 0..1 | 0..* | Conditional typed reference | Typed turn/reply revision target when citation belongs to response, exclusive from lesson-level target. |
| R074 | DI-05 | T-06 | 0..1 | 0..* | Association / bridge | Source claim must reference actual validated span, multiple citations through multiple links. Generated claim may omit source reference if labeled. |
| R075 | CLO-04 | T-06 | 1 | 0..* | Live reference (candidate FK) | Claim belongs to authorized objective context matching lesson/reply version. |
| R076 | T-01 | T-07 | 1 | 0..* | Live reference (candidate FK) | Authorized correction/revision activity belongs to owned lesson. |
| R077 | T-02 | T-07 | 0..1 | 0..* | Conditional typed reference | Correction or revision pins exact lesson revision when available. |
| R078 | LE-05 | T-07 | 0..1 | 0..* | Conditional typed reference | Recommendation-directed work follows current learner choice. Independent chosen correction/activity allowed. |
| R234 | ID-09 | T-07 | 0..1 | 0..* | Conditional typed reference | When a learner discrepancy report triggers an approved teaching correction, reference the scoped report without duplicating sensitive payload. Teaching remains authoritative for correction. |

### 4.6 Assessment item design and suitability

```mermaid
erDiagram
    CLO_06_ASSOCIATED_BLUEPRINT_REVISION ||..o{ A_01_BLUEPRINT_ITEM_SUITABILITY_RESULT : R079_blueprint_suitability
    CLO_04_LEARNING_OBJECTIVE_REVISION }|..o{ A_01_BLUEPRINT_ITEM_SUITABILITY_RESULT : R080_suitability_objectives
    A_02_ASSESSMENT_ITEM_AND_ITEM_REVISION }o..o{ A_01_BLUEPRINT_ITEM_SUITABILITY_RESULT : R081_reviewed_item_versions
    A_03_EVALUATION_KEY_RUBRIC_REVISION }o..o{ A_01_BLUEPRINT_ITEM_SUITABILITY_RESULT : R082_reviewed_scoring_versions
    AC_02_EQUIVALENCE_ACCESS_FINDING }o..o{ A_01_BLUEPRINT_ITEM_SUITABILITY_RESULT : R083_access_suitability
    CLO_06_ASSOCIATED_BLUEPRINT_REVISION }|..o{ A_02_ASSESSMENT_ITEM_AND_ITEM_REVISION : R084_item_blueprint_contexts
    CLO_04_LEARNING_OBJECTIVE_REVISION }|..o{ A_02_ASSESSMENT_ITEM_AND_ITEM_REVISION : R085_item_objectives
    DI_05_ORDERED_SOURCE_SPAN }|..o{ A_02_ASSESSMENT_ITEM_AND_ITEM_REVISION : R086_item_source_dependencies
    A_02_ASSESSMENT_ITEM_AND_ITEM_REVISION ||--o{ A_03_EVALUATION_KEY_RUBRIC_REVISION : R087_key_rubric_versions
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R079 | CLO-06 | A-01 | 1 | 0..* | Live reference (candidate FK) | Assessment evaluates exact authorized draft/blueprint context without requiring publication first. |
| R080 | CLO-04 | A-01 | 1..* | 0..* | Association / bridge | Finding retains one or more exact objective contexts and validated dependencies. |
| R081 | A-02 | A-01 | 0..* | 0..* | Association / bridge | Finding may name compatible item versions, blocked finding may lack usable item. No keys exposed to CLO. |
| R082 | A-03 | A-01 | 0..* | 0..* | Association / bridge | Matching scoring contract evidence when available. Readiness references protected context by authorized contract. |
| R083 | AC-02 | A-01 | 0..* | 0..* | Derived / validation link | Use matched access findings through application, Assessment decides executable suitability. |
| R084 | CLO-06 | A-02 | 1..* | 0..* | Association / bridge | Each usable item version maps compatible blueprint context(s), including draft suitability before issuance. |
| R085 | CLO-04 | A-02 | 1..* | 0..* | Association / bridge | Each usable item version maps one or more validated objectives/concepts. Measured pair selects approved explicit objective. |
| R086 | DI-05 | A-02 | 1..* | 0..* | Association / bridge | Usable item has validated source span dependencies, multiple association links for affected sources. |
| R087 | A-02 | A-03 | 1 | 0..* | Live reference (candidate FK) | Each executable item scoring version belongs to exact item revision. Issuance eligibility requires valid scoring contract. |

### 4.7 Assessment issuance, attempts, facts and history

```mermaid
erDiagram
    ID_01_LEARNER_IDENTITY ||..o{ A_05_ASSESSMENT_ATTEMPT : R088_attempt_owner
    CLO_06_ASSOCIATED_BLUEPRINT_REVISION ||..o{ A_05_ASSESSMENT_ATTEMPT : R089_attempt_blueprint
    T_01_LEARNER_LESSON_INSTANCE |o..o{ A_05_ASSESSMENT_ATTEMPT : R090_lesson_association
    INF_03_DURABLE_LOGICAL_OPERATION ||..o| A_05_ASSESSMENT_ATTEMPT : R091_attempt_operation
    A_05_ASSESSMENT_ATTEMPT ||--o{ A_04_ITEM_ISSUANCE_AND_EXPOSURE_FACT : R092_issued_occurrences
    A_02_ASSESSMENT_ITEM_AND_ITEM_REVISION ||..o{ A_04_ITEM_ISSUANCE_AND_EXPOSURE_FACT : R093_issued_item_version
    A_03_EVALUATION_KEY_RUBRIC_REVISION ||..o{ A_04_ITEM_ISSUANCE_AND_EXPOSURE_FACT : R094_issued_scoring_context
    A_04_ITEM_ISSUANCE_AND_EXPOSURE_FACT ||--o{ A_06_ATTEMPT_ITEM_RESPONSE_FACT : R095_response_revisions
    A_05_ASSESSMENT_ATTEMPT ||--o| A_07_ATTEMPT_SUBMISSION_OR_EXPLICIT_FINISH_FACT : R096_finish_fact
    A_06_ATTEMPT_ITEM_RESPONSE_FACT }o..o| A_07_ATTEMPT_SUBMISSION_OR_EXPLICIT_FINISH_FACT : R097_finished_response_snapshot
    A_06_ATTEMPT_ITEM_RESPONSE_FACT ||..o{ A_08_EVALUATION_REVISION_SCORING_OUTCOME : R098_evaluation_revisions
    A_07_ATTEMPT_SUBMISSION_OR_EXPLICIT_FINISH_FACT ||..o{ A_08_EVALUATION_REVISION_SCORING_OUTCOME : R231_confirmed_finish_basis
    A_03_EVALUATION_KEY_RUBRIC_REVISION |o..o{ A_08_EVALUATION_REVISION_SCORING_OUTCOME : R099_evaluation_scoring_basis
    INF_03_DURABLE_LOGICAL_OPERATION ||..o{ A_08_EVALUATION_REVISION_SCORING_OUTCOME : R100_evaluation_operation
    A_08_EVALUATION_REVISION_SCORING_OUTCOME ||..o{ A_09_FEEDBACK_REVISION : R101_feedback_revisions
    A_02_ASSESSMENT_ITEM_AND_ITEM_REVISION }o..o{ A_10_ASSESSMENT_CORRECTION_DISPUTE_INVALIDATION : R102_affected_items
    A_03_EVALUATION_KEY_RUBRIC_REVISION }o..o{ A_10_ASSESSMENT_CORRECTION_DISPUTE_INVALIDATION : R103_affected_rubrics
    A_05_ASSESSMENT_ATTEMPT }o..o{ A_10_ASSESSMENT_CORRECTION_DISPUTE_INVALIDATION : R104_affected_attempts
    A_08_EVALUATION_REVISION_SCORING_OUTCOME }o..o{ A_10_ASSESSMENT_CORRECTION_DISPUTE_INVALIDATION : R105_prior_or_replacement_eval
    ID_09_PRIVACY_SECURITY_OR_DISCREPANCY_REPORT |o..o{ A_10_ASSESSMENT_CORRECTION_DISPUTE_INVALIDATION : R106_discrepancy_report
    ID_01_LEARNER_IDENTITY ||..o{ A_11_OPTIONAL_INACTIVE_RETIRED_ATTEMPT_SUMMARY : R107_summary_owner
    ID_10_DELETION_DECISION_AND_HISTORY_CHOICE ||..o{ A_11_OPTIONAL_INACTIVE_RETIRED_ATTEMPT_SUMMARY : R108_explicit_retention_decision
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R088 | ID-01 | A-05 | 1 | 0..* | Live reference (candidate FK) | Assessment attempt belongs to one learner. |
| R089 | CLO-06 | A-05 | 1 | 0..* | Live reference (candidate FK) | Attempt snapshots exact compatible blueprint published context. |
| R090 | T-01 | A-05 | 0..1 | 0..* | Conditional typed reference | Following-lesson assessment must link correct lesson. Diagnostic or separate practice may precede/omit lesson. |
| R091 | INF-03 | A-05 | 1 | 0..1 | Live reference (candidate FK) | Stable authorized attempt-creation identity with distinct learner attempts. |
| R092 | A-05 | A-04 | 1 | 0..* | Live reference (candidate FK) | Each issued occurrence belongs to one attempt. Record order and exposure. |
| R093 | A-02 | A-04 | 1 | 0..* | Live reference (candidate FK) | Each issued occurrence snapshots one exact authorized item version. |
| R094 | A-03 | A-04 | 1 | 0..* | Live reference (candidate FK) | Issued valid item has exact compatible key/rubric version, hidden from learner. |
| R095 | A-04 | A-06 | 1 | 0..* | Live reference (candidate FK) | Each response state belongs to one issued occurrence, unanswered/skip/unsure explicit. |
| R096 | A-05 | A-07 | 1 | 0..1 | Live reference (candidate FK) | At most one logical confirmed submission or explicit finish for attempt, may occur before evaluation. |
| R097 | A-06 | A-07 | 0..* | 0..1 | Association / bridge | Finish binds accepted response revisions from the same attempt, possibly empty or all skipped. Each response revision can belong to at most one confirmed finish snapshot. No later silent response change. |
| R098 | A-06 | A-08 | 1 | 0..* | Live reference (candidate FK) | Assessment evaluation refers exact accepted response context, may record unscorable outcome. |
| R231 | A-07 | A-08 | 1 | 0..* | Live reference (candidate FK) | A published evaluation of a submitted item must bind the durable confirmed submission or explicit finish of the same attempt and response snapshot. Pending evaluation intent precedes a verified result. |
| R099 | A-03 | A-08 | 0..1 | 0..* | Conditional typed reference | Scorable evaluation requires exact compatible key/rubric context. Unscorable/withdrawal can lack applicable scoring contract. |
| R100 | INF-03 | A-08 | 1 | 0..* | Live reference (candidate FK) | Stable owner scoring/correction result context, no duplicate from retry. |
| R101 | A-08 | A-09 | 1 | 0..* | Live reference (candidate FK) | Feedback links exact evaluation and release/validity context. |
| R102 | A-02 | A-10 | 0..* | 0..* | Association / bridge | Scoped correction target link or review context, at least one affected target across supported types. |
| R103 | A-03 | A-10 | 0..* | 0..* | Association / bridge | Correction may withdraw scoring context. Exact affected rubric versions. |
| R104 | A-05 | A-10 | 0..* | 0..* | Association / bridge | Attempt review may invalidate affected records. Owner and exact context required. |
| R105 | A-08 | A-10 | 0..* | 0..* | Association / bridge | Typed links distinguish prior evaluation and authorized replacement, replacement optional. Versioned withdrawal cannot mutate old score silently. |
| R106 | ID-09 | A-10 | 0..1 | 0..* | Conditional typed reference | Approved review can originate from scoped report. Not required if source invalidation. |
| R107 | ID-01 | A-11 | 1 | 0..* | Live reference (candidate FK) | Retired summary belongs only to current authorized learner while retained. |
| R108 | ID-10 | A-11 | 1 | 0..* | Opaque / external reference | Identity confirmed material choice authorizes only permitted summaries, no live attempt/material FK, separate summary/account deletion. |

### 4.8 Learning Evidence progress, concepts and revision

```mermaid
erDiagram
    ID_01_LEARNER_IDENTITY ||..o{ LE_01_EVIDENCE_OBSERVATION : R109_observation_owner
    A_08_EVALUATION_REVISION_SCORING_OUTCOME ||..o{ LE_01_EVIDENCE_OBSERVATION : R110_authoritative_evaluation
    CLO_04_LEARNING_OBJECTIVE_REVISION ||..o{ LE_01_EVIDENCE_OBSERVATION : R111_observed_objective
    CLO_03_CANONICAL_CONCEPT_AND_RELATIONSHIP }|..o{ LE_01_EVIDENCE_OBSERVATION : R112_observed_concepts
    ID_01_LEARNER_IDENTITY ||..o{ LE_02_TOPIC_PROGRESS_AND_COMPLETION : R113_progress_owner
    CLO_01_CANONICAL_TOPIC ||..o{ LE_02_TOPIC_PROGRESS_AND_COMPLETION : R114_progress_topic
    T_03_LESSON_POSITION_AND_LESSON_END_FACT }o..o{ LE_02_TOPIC_PROGRESS_AND_COMPLETION : R115_lesson_end_basis
    A_07_ATTEMPT_SUBMISSION_OR_EXPLICIT_FINISH_FACT }o..o{ LE_02_TOPIC_PROGRESS_AND_COMPLETION : R116_following_assessment_finish
    ID_01_LEARNER_IDENTITY ||..o{ LE_03_CONCEPT_EVIDENCE_STATE : R117_concept_state_owner
    CLO_03_CANONICAL_CONCEPT_AND_RELATIONSHIP ||..o{ LE_03_CONCEPT_EVIDENCE_STATE : R118_concept_context
    LE_01_EVIDENCE_OBSERVATION }o..o{ LE_03_CONCEPT_EVIDENCE_STATE : R119_support_observations
    ID_01_LEARNER_IDENTITY ||..o{ LE_04_POTENTIAL_GAP_AND_REVISION_RECOMMENDATION : R120_recommendation_owner
    CLO_04_LEARNING_OBJECTIVE_REVISION }o..o{ LE_04_POTENTIAL_GAP_AND_REVISION_RECOMMENDATION : R121_recommended_objectives
    CLO_03_CANONICAL_CONCEPT_AND_RELATIONSHIP }o..o{ LE_04_POTENTIAL_GAP_AND_REVISION_RECOMMENDATION : R122_recommended_concepts
    LE_01_EVIDENCE_OBSERVATION }o..o{ LE_04_POTENTIAL_GAP_AND_REVISION_RECOMMENDATION : R123_gap_support
    ID_01_LEARNER_IDENTITY ||..o{ LE_05_LEARNER_REVISION_CHOICE : R124_choice_owner
    LE_04_POTENTIAL_GAP_AND_REVISION_RECOMMENDATION |o..o{ LE_05_LEARNER_REVISION_CHOICE : R125_recommendation_choice
    A_05_ASSESSMENT_ATTEMPT }o..o{ LE_05_LEARNER_REVISION_CHOICE : R126_later_reassessment
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R109 | ID-01 | LE-01 | 1 | 0..* | Live reference (candidate FK) | Scoped derived observation belongs to learner matching Assessment and objective. |
| R110 | A-08 | LE-01 | 1 | 0..* | Live reference (candidate FK) | Each observation derives from exact Assessment outcome revision, eligible only if current valid. |
| R111 | CLO-04 | LE-01 | 1 | 0..* | Live reference (candidate FK) | Exact compatible objective context of source fact, same learner and source. |
| R112 | CLO-03 | LE-01 | 1..* | 0..* | Association / bridge | One or more aligned concept contexts through typed support association, not new scores. |
| R113 | ID-01 | LE-02 | 1 | 0..* | Live reference (candidate FK) | Progress belongs to individual learner. |
| R114 | CLO-01 | LE-02 | 1 | 0..* | Live reference (candidate FK) | Current scoped topic progress. Remove on material deletion. |
| R115 | T-03 | LE-02 | 0..* | 0..* | Derived / validation link | Not-started/started may lack end. Completed projection requires confirmed compatible end fact. |
| R116 | A-07 | LE-02 | 0..* | 0..* | Derived / validation link | Completed projection requires matching following-lesson assessment submit/explicit finish, not evaluation score. |
| R117 | ID-01 | LE-03 | 1 | 0..* | Live reference (candidate FK) | Current concept evidence scoped to learner. |
| R118 | CLO-03 | LE-03 | 1 | 0..* | Live reference (candidate FK) | Compatible authorized concept context for projection. |
| R119 | LE-01 | LE-03 | 0..* | 0..* | Association / bridge | M:N support link components. Unknown can have no eligible observations, current valid support only. |
| R120 | ID-01 | LE-04 | 1 | 0..* | Live reference (candidate FK) | Recommendation is scoped individual and learner-controlled. |
| R121 | CLO-04 | LE-04 | 0..* | 0..* | Association / bridge | Target compatible objective(s) if relevant, at least identifiable permitted concept/objective context. |
| R122 | CLO-03 | LE-04 | 0..* | 0..* | Association / bridge | Target same-owner compatible concepts where relevant, no cross-learner longitudinal profile. |
| R123 | LE-01 | LE-04 | 0..* | 0..* | Association / bridge | Potential gap rationale requires mapped eligible support. Continuation/insufficiency may have no gap evidence. |
| R124 | ID-01 | LE-05 | 1 | 0..* | Live reference (candidate FK) | Learner owns actual revision choice, independent of suggestion. |
| R125 | LE-04 | LE-05 | 0..1 | 0..* | Conditional typed reference | Choice may accept/dismiss suggestion or choose alternate path. If attached must match current recommendation. |
| R126 | A-05 | LE-05 | 0..* | 0..* | Association / bridge | Optional later owned reassessment association, not a prerequisite to learner choice. |

### 4.9 Measurement pairs and recalculation

```mermaid
erDiagram
    ID_01_LEARNER_IDENTITY ||..o{ LE_06_ELIGIBLE_MEASUREMENT_PAIR : R127_measured_learner
    CLO_04_LEARNING_OBJECTIVE_REVISION ||..o{ LE_06_ELIGIBLE_MEASUREMENT_PAIR : R128_measured_objective
    A_08_EVALUATION_REVISION_SCORING_OUTCOME }o..o{ LE_06_ELIGIBLE_MEASUREMENT_PAIR : R129_pre_post_evaluation_links
    LE_01_EVIDENCE_OBSERVATION }o..o{ LE_06_ELIGIBLE_MEASUREMENT_PAIR : R130_eligible_observation_context
    ID_07_CONSENT_AND_PRIVACY_DECISION |o..o{ LE_06_ELIGIBLE_MEASUREMENT_PAIR : R131_measurement_consent
    INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT ||..o{ LE_07_RECALCULATION_WITHDRAWAL_CONTEXT : R132_trigger_fact
    LE_02_TOPIC_PROGRESS_AND_COMPLETION }o..o{ LE_07_RECALCULATION_WITHDRAWAL_CONTEXT : R133_affected_progress
    LE_03_CONCEPT_EVIDENCE_STATE }o..o{ LE_07_RECALCULATION_WITHDRAWAL_CONTEXT : R134_affected_evidence
    LE_04_POTENTIAL_GAP_AND_REVISION_RECOMMENDATION }o..o{ LE_07_RECALCULATION_WITHDRAWAL_CONTEXT : R135_affected_recommendation
    LE_06_ELIGIBLE_MEASUREMENT_PAIR }o..o{ LE_07_RECALCULATION_WITHDRAWAL_CONTEXT : R136_affected_pairs
    LE_01_EVIDENCE_OBSERVATION }o..o{ LE_07_RECALCULATION_WITHDRAWAL_CONTEXT : R218_affected_observations
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R127 | ID-01 | LE-06 | 1 | 0..* | Live reference (candidate FK) | Pair context for one learner and permitted objective, no cross-learner pairing. |
| R128 | CLO-04 | LE-06 | 1 | 0..* | Live reference (candidate FK) | Explicit approved comparable objective context. Other versions require verified equivalence. |
| R129 | A-08 | LE-06 | 0..* | 0..* | Association / bridge | Pair item-match components with explicit pre/post sides. Eligible complete pair requires both independent comparable exact facts, exclusions can be incomplete. |
| R130 | LE-01 | LE-06 | 0..* | 0..* | Derived / validation link | Use current eligibility and withdrawal checks, no independent new grading or inactive summary links. |
| R131 | ID-07 | LE-06 | 0..1 | 0..* | Conditional typed reference | Where research use requires consent, verify current approved purpose and effective consent context. No research required for study. |
| R132 | INF-08 | LE-07 | 1 | 0..* | Live reference (candidate FK) | Recalculation references authoritative committed change/withdrawal, dedup by target scope/version. |
| R133 | LE-02 | LE-07 | 0..* | 0..* | Association / bridge | Affected projection links when relevant, deletion may suppress/remove rather than recompute. Completion policy independent. |
| R134 | LE-03 | LE-07 | 0..* | 0..* | Association / bridge | Affected concept/evidence scope dirty before current eligible rebuild. |
| R135 | LE-04 | LE-07 | 0..* | 0..* | Association / bridge | Dependent rationale suppressed/withdrawn and rebuilt from survivors. |
| R136 | LE-06 | LE-07 | 0..* | 0..* | Association / bridge | Pair eligibility or consent/deletion change triggers report recalculation. |
| R218 | LE-01 | LE-07 | 0..* | 0..* | Association / bridge | Identify affected observations from withdrawal/correction, suppress stale observations and recalculate. |

### 4.10 Approved pilot and cost reporting

```mermaid
erDiagram
    LE_06_ELIGIBLE_MEASUREMENT_PAIR }o..o{ LE_08_PILOT_MEASUREMENT_AND_COMPLETION_AGGREGATE_CONTEXT : R137_approved_pair_membership
    LE_02_TOPIC_PROGRESS_AND_COMPLETION }o..o{ LE_08_PILOT_MEASUREMENT_AND_COMPLETION_AGGREGATE_CONTEXT : R138_topic_progress_context
    LE_09_LEARNING_CYCLE_AND_COST_REPORTING_ASSOCIATION }o..o{ LE_08_PILOT_MEASUREMENT_AND_COMPLETION_AGGREGATE_CONTEXT : R139_cycle_cost_reporting_basis
    T_01_LEARNER_LESSON_INSTANCE }o..o{ LE_09_LEARNING_CYCLE_AND_COST_REPORTING_ASSOCIATION : R140_cycle_start_context
    A_07_ATTEMPT_SUBMISSION_OR_EXPLICIT_FINISH_FACT }o..o{ LE_09_LEARNING_CYCLE_AND_COST_REPORTING_ASSOCIATION : R141_cycle_assessment_context
    A_09_FEEDBACK_REVISION }o..o{ LE_09_LEARNING_CYCLE_AND_COST_REPORTING_ASSOCIATION : R142_feedback_review_context
    LE_04_POTENTIAL_GAP_AND_REVISION_RECOMMENDATION }o..o{ LE_09_LEARNING_CYCLE_AND_COST_REPORTING_ASSOCIATION : R143_recommendation_view_context
    LE_05_LEARNER_REVISION_CHOICE }o..o{ LE_09_LEARNING_CYCLE_AND_COST_REPORTING_ASSOCIATION : R144_recommendation_action_context
    LE_06_ELIGIBLE_MEASUREMENT_PAIR }o..o{ LE_09_LEARNING_CYCLE_AND_COST_REPORTING_ASSOCIATION : R145_valid_pair_denominator
    AI_08_COST_ATTRIBUTION_AND_APPROVED_REPORTING_LINK }o..o{ LE_09_LEARNING_CYCLE_AND_COST_REPORTING_ASSOCIATION : R146_cost_attribution_basis
    ID_07_CONSENT_AND_PRIVACY_DECISION }o..o{ LE_08_PILOT_MEASUREMENT_AND_COMPLETION_AGGREGATE_CONTEXT : R227_consenting_population_basis
    T_01_LEARNER_LESSON_INSTANCE }o..o{ LE_08_PILOT_MEASUREMENT_AND_COMPLETION_AGGREGATE_CONTEXT : R228_starting_population_basis
    A_05_ASSESSMENT_ATTEMPT }o..o{ LE_08_PILOT_MEASUREMENT_AND_COMPLETION_AGGREGATE_CONTEXT : R229_assessed_population_basis
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R137 | LE-06 | LE-08 | 0..* | 0..* | Derived / validation link | Report aggregates valid pairs under approved cohort/time and consent. Eligible contributors may be recomputed. |
| R138 | LE-02 | LE-08 | 0..* | 0..* | Derived / validation link | Report progress metric separately from learning-cycle/gain, approved authorized scope only. |
| R139 | LE-09 | LE-08 | 0..* | 0..* | Derived / validation link | Aggregate references approved denominator/attribution basis. No mandatory reverse reference to report for each association. |
| R140 | T-01 | LE-09 | 0..* | 0..* | Derived / validation link | Authorized started topic/lesson and approved cohort/time denominator. Not authentication session. |
| R141 | A-07 | LE-09 | 0..* | 0..* | Derived / validation link | Approved engagement cycle assessment milestone from authoritative event, independent of valid pair. |
| R142 | A-09 | LE-09 | 0..* | 0..* | Derived / validation link | Minimal approved feedback-review milestone, not inference merely from feedback record existence. |
| R143 | LE-04 | LE-09 | 0..* | 0..* | Derived / validation link | Approved minimal view/action milestone for engagement, distinct from evidence or completion. |
| R144 | LE-05 | LE-09 | 0..* | 0..* | Derived / validation link | Authorized action may satisfy next-step engagement milestone. No forced acceptance. |
| R145 | LE-06 | LE-09 | 0..* | 0..* | Derived / validation link | Separate approved valid-pair denominator, not cycle or topic-completion count. |
| R146 | AI-08 | LE-09 | 0..* | 0..* | Derived / validation link | Approved accounting association used via app, economic expenditure counted once, no new charge authoring. |
| R227 | ID-07 | LE-08 | 0..* | 0..* | Derived / validation link | Approved current consent and cohort/window determine eligible report population. Avoid identifiable retention beyond policy. |
| R228 | T-01 | LE-08 | 0..* | 0..* | Derived / validation link | Approved starts from learner-owned lesson context, separate from consent or FR-041 completion. |
| R229 | A-05 | LE-08 | 0..* | 0..* | Derived / validation link | Approved assessed counts from authoritative attempt status, no raw response or definitive score duplication. |

### 4.11 Accessibility representations and exports

```mermaid
erDiagram
    DI_05_ORDERED_SOURCE_SPAN |o..o{ AC_01_ACCESSIBLE_REPRESENTATION_REVISION : R147_source_span_representation
    DI_07_EXTRACTED_INTERPRETATION |o..o{ AC_01_ACCESSIBLE_REPRESENTATION_REVISION : R148_interpretation_representation
    CLO_02_CLO_CONTENT_REVISION |o..o{ AC_01_ACCESSIBLE_REPRESENTATION_REVISION : R149_canonical_representation
    T_02_VERIFIED_LESSON_REVISION_CONTENT_SEQUENCE |o..o{ AC_01_ACCESSIBLE_REPRESENTATION_REVISION : R150_lesson_representation
    T_05_CONTEXTUAL_CONVERSATION_TURN |o..o{ AC_01_ACCESSIBLE_REPRESENTATION_REVISION : R151_reply_representation
    A_02_ASSESSMENT_ITEM_AND_ITEM_REVISION |o..o{ AC_01_ACCESSIBLE_REPRESENTATION_REVISION : R152_item_representation
    A_09_FEEDBACK_REVISION |o..o{ AC_01_ACCESSIBLE_REPRESENTATION_REVISION : R153_feedback_representation
    AC_01_ACCESSIBLE_REPRESENTATION_REVISION |o..o{ AC_02_EQUIVALENCE_ACCESS_FINDING : R154_representation_review
    A_02_ASSESSMENT_ITEM_AND_ITEM_REVISION |o..o{ AC_02_EQUIVALENCE_ACCESS_FINDING : R155_item_access_review
    CLO_04_LEARNING_OBJECTIVE_REVISION |o..o{ AC_02_EQUIVALENCE_ACCESS_FINDING : R156_objective_access_review
    AC_01_ACCESSIBLE_REPRESENTATION_REVISION ||..o{ AC_03_TRANSLATION_AND_NOTATION_REPRESENTATION : R157_translation_versions
    AC_01_ACCESSIBLE_REPRESENTATION_REVISION ||..o{ AC_04_NARRATION_ARTIFACT_REVISION : R158_narration_versions
    INF_01_PRIVATE_OBJECT_REFERENCE_VERSION |o..o{ AC_04_NARRATION_ARTIFACT_REVISION : R159_audio_object_version
    AC_04_NARRATION_ARTIFACT_REVISION ||..o{ AC_05_CAPTION_SEGMENT_AND_TRANSCRIPT : R160_captions_transcript
    T_02_VERIFIED_LESSON_REVISION_CONTENT_SEQUENCE ||..o{ AC_06_STATIC_LESSON_TEXT_EXPORT : R161_export_lesson_version
    AC_01_ACCESSIBLE_REPRESENTATION_REVISION ||..o{ AC_06_STATIC_LESSON_TEXT_EXPORT : R162_export_representation
    INF_01_PRIVATE_OBJECT_REFERENCE_VERSION |o..o{ AC_06_STATIC_LESSON_TEXT_EXPORT : R163_export_object_version
    INF_03_DURABLE_LOGICAL_OPERATION ||..o| AC_06_STATIC_LESSON_TEXT_EXPORT : R164_export_operation
    T_02_VERIFIED_LESSON_REVISION_CONTENT_SEQUENCE }o..o{ AC_02_EQUIVALENCE_ACCESS_FINDING : R219_lesson_access_review
    DI_07_EXTRACTED_INTERPRETATION }o..o{ AC_02_EQUIVALENCE_ACCESS_FINDING : R220_source_access_review
    A_04_ITEM_ISSUANCE_AND_EXPOSURE_FACT |o..o{ AC_01_ACCESSIBLE_REPRESENTATION_REVISION : R230_issued_item_exposure_context
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R147 | DI-05 | AC-01 | 0..1 | 0..* | Conditional typed reference | Typed owner content target can be DI span/revision, exact authorized source context. |
| R148 | DI-07 | AC-01 | 0..1 | 0..* | Conditional typed reference | Typed owner target for validated table/visual/notation equivalent where applicable. |
| R149 | CLO-02 | AC-01 | 0..1 | 0..* | Conditional typed reference | Representation bound to exact authorized CLO context when target is canonical. |
| R150 | T-02 | AC-01 | 0..1 | 0..* | Conditional typed reference | Typed owner content target exact lesson revision when representation is lesson. |
| R151 | T-05 | AC-01 | 0..1 | 0..* | Conditional typed reference | Typed turn/reply revision target when representation is dialogue. |
| R152 | A-02 | AC-01 | 0..1 | 0..* | Conditional typed reference | Assessment-owned permitted item fields only. Current issuance/exposure gate at delivery. |
| R153 | A-09 | AC-01 | 0..1 | 0..* | Conditional typed reference | Exact allowed feedback revision, no premature hidden solution exposure. |
| R154 | AC-01 | AC-02 | 0..1 | 0..* | Conditional typed reference | Finding may reference exact representation, or evaluate owner candidate before derivation. |
| R155 | A-02 | AC-02 | 0..1 | 0..* | Conditional typed reference | Alternate or additional typed target for accessibility finding on item content, Assessment owns validity. |
| R156 | CLO-04 | AC-02 | 0..1 | 0..* | Conditional typed reference | Finding scoped to objective dependency when essential meaning requires equivalent access. |
| R157 | AC-01 | AC-03 | 1 | 0..* | Live reference (candidate FK) | Translation/notation version bound to exact authorized representation, owner equivalence gate. |
| R158 | AC-01 | AC-04 | 1 | 0..* | Live reference (candidate FK) | Optional narration derived from verified approved text representation. |
| R159 | INF-01 | AC-04 | 0..1 | 0..* | Conditional typed reference | Private exact audio object only after candidate produced. Ready requires valid object and text. |
| R160 | AC-04 | AC-05 | 1 | 0..* | Live reference (candidate FK) | Each segment or independent transcript ties to exact narration/text version. |
| R161 | T-02 | AC-06 | 1 | 0..* | Live reference (candidate FK) | Static text export pins exact authorized lesson content version. |
| R162 | AC-01 | AC-06 | 1 | 0..* | Live reference (candidate FK) | Export includes validated accessible representation and exact source context. |
| R163 | INF-01 | AC-06 | 0..1 | 0..* | Conditional typed reference | Private exact server object only once produced. Current authorization enforced on read. |
| R164 | INF-03 | AC-06 | 1 | 0..1 | Live reference (candidate FK) | One intended export per accepted request, safe retry/revoke. |
| R219 | T-02 | AC-02 | 0..* | 0..* | Association / bridge | Typed owner review links exact content/revision when evaluating access before/with derivative generation. |
| R220 | DI-07 | AC-02 | 0..* | 0..* | Association / bridge | Typed owner review links exact content/revision when evaluating access before/with derivative generation. |
| R230 | A-04 | AC-01 | 0..1 | 0..* | Conditional typed reference | Item representation delivery for a learner must honor exact issued occurrence and current exposure. Draft validation does not require issuance. |

### 4.12 Private object staging and reconciliation

```mermaid
erDiagram
    ID_01_LEARNER_IDENTITY |o..o{ INF_01_PRIVATE_OBJECT_REFERENCE_VERSION : R165_private_object_owner
    INF_03_DURABLE_LOGICAL_OPERATION |o..o{ INF_01_PRIVATE_OBJECT_REFERENCE_VERSION : R166_object_origin
    INF_01_PRIVATE_OBJECT_REFERENCE_VERSION ||..o{ INF_02_STAGING_PROMOTION_CLEANUP_COORDINATION : R167_exact_object_effect
    INF_03_DURABLE_LOGICAL_OPERATION |o..o{ INF_02_STAGING_PROMOTION_CLEANUP_COORDINATION : R168_artifact_operation
    INF_05_WORKER_CLAIM_AND_LEASE_GENERATION |o..o{ INF_02_STAGING_PROMOTION_CLEANUP_COORDINATION : R169_artifact_claim
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R165 | ID-01 | INF-01 | 0..1 | 0..* | Conditional typed reference | Learner-owned object must have verified owner path. Scoped nonlearner operational objects require distinct approved purpose, no bypass. |
| R166 | INF-03 | INF-01 | 0..1 | 0..* | Conditional typed reference | Originating operation when applicable. Protected backup/operational refs not necessarily a learner action. |
| R167 | INF-01 | INF-02 | 1 | 0..* | Live reference (candidate FK) | Each staged/promotion/cleanup coordination effect targets exact object version, guarded against current attachment. |
| R168 | INF-03 | INF-02 | 0..1 | 0..* | Conditional typed reference | Ordinary work relates to current operation. Independent removal reconciliation has scoped obligation instead. |
| R169 | INF-05 | INF-02 | 0..1 | 0..* | Conditional typed reference | If worker-led, link exact current technical claim. Cleanup may use independent removal claim authority. |

### 4.13 Durable operations, jobs, claims and effects

```mermaid
erDiagram
    ID_01_LEARNER_IDENTITY |o..o{ INF_03_DURABLE_LOGICAL_OPERATION : R170_operation_learner
    INF_03_DURABLE_LOGICAL_OPERATION |o..o{ INF_04_DURABLE_JOB_STAGE_INTENT : R171_operation_jobs
    INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT |o..o{ INF_04_DURABLE_JOB_STAGE_INTENT : R172_fact_jobs
    INF_04_DURABLE_JOB_STAGE_INTENT ||--o{ INF_05_WORKER_CLAIM_AND_LEASE_GENERATION : R173_claim_generations
    INF_04_DURABLE_JOB_STAGE_INTENT ||..o{ INF_06_ATTEMPT_RETRY_REPLAY_DISPOSITION : R174_retry_dispositions
    INF_05_WORKER_CLAIM_AND_LEASE_GENERATION |o..o{ INF_06_ATTEMPT_RETRY_REPLAY_DISPOSITION : R175_failed_claim
    INF_03_DURABLE_LOGICAL_OPERATION ||..o{ INF_07_OWNER_PUBLICATION_RESULT_GUARD : R176_result_guards
    INF_05_WORKER_CLAIM_AND_LEASE_GENERATION |o..o{ INF_07_OWNER_PUBLICATION_RESULT_GUARD : R177_publishing_claim
    INF_03_DURABLE_LOGICAL_OPERATION |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R178_fact_operation
    INF_07_OWNER_PUBLICATION_RESULT_GUARD |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R179_published_effect_fact
    INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT ||..o{ INF_09_CONSUMER_EFFECT_DEDUPLICATION_RECORD : R187_consumer_effects
    INF_04_DURABLE_JOB_STAGE_INTENT |o..o{ INF_09_CONSUMER_EFFECT_DEDUPLICATION_RECORD : R188_consumer_job
    INF_10_WORKLOAD_ADMISSION_CLASS_ACCOUNTING }o..o{ INF_04_DURABLE_JOB_STAGE_INTENT : R189_capacity_admission_links
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R170 | ID-01 | INF-03 | 0..1 | 0..* | Conditional typed reference | Learner operations require verified owner. System/cohort/removal purpose can be independently authorized with no learner FK. |
| R171 | INF-03 | INF-04 | 0..1 | 0..* | Conditional typed reference | Job originated from accepted logical operation or committed owner fact. At least one valid origin, never only volatile callback. |
| R172 | INF-08 | INF-04 | 0..1 | 0..* | Conditional typed reference | Dependent job can originate from committed fact. At least one authorized origin across operation/fact. |
| R173 | INF-04 | INF-05 | 1 | 0..* | Live reference (candidate FK) | Each claim belongs to one job, generation monotonic and current lease unique. |
| R174 | INF-04 | INF-06 | 1 | 0..* | Live reference (candidate FK) | Retry/replay/failure records belong to exact job, state persisted. |
| R175 | INF-05 | INF-06 | 0..1 | 0..* | Conditional typed reference | Claim-specific events pin actual generation. Queued or approved review may lack claim. |
| R176 | INF-03 | INF-07 | 1 | 0..* | Live reference (candidate FK) | Operation may publish one logical result per intended target kind/revision with stable guard. |
| R177 | INF-05 | INF-07 | 0..1 | 0..* | Conditional typed reference | Worker result requires live claim generation when committed. Bounded web result has no worker lease. |
| R178 | INF-03 | INF-08 | 0..1 | 0..* | Conditional typed reference | Originating operation reference where relevant. Authoritative committed owner fact can originate from synchronous owner decision. |
| R179 | INF-07 | INF-08 | 0..1 | 0..* | Conditional typed reference | Fact can be created with result guard or other authoritative owner mutation. Atomic owner/fact commit. |
| R187 | INF-08 | INF-09 | 1 | 0..* | Live reference (candidate FK) | One or more eligible consumer effects per fact, each deduplicated by intended consumer/revision. |
| R188 | INF-04 | INF-09 | 0..1 | 0..* | Conditional typed reference | Asynchronous consumer may have durable job, synchronous owner effect can still deduplicate through contract. |
| R189 | INF-10 | INF-04 | 0..* | 0..* | Derived / validation link | Applicable class and per-learner/global resource accounting reflected consistently. No duplicate counter increments on retry. |

### 4.14 Owner facts and downstream dispatch

```mermaid
erDiagram
    T_03_LESSON_POSITION_AND_LESSON_END_FACT |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R180_lesson_fact_origin
    A_07_ATTEMPT_SUBMISSION_OR_EXPLICIT_FINISH_FACT |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R181_submission_fact_origin
    A_08_EVALUATION_REVISION_SCORING_OUTCOME |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R182_evaluation_fact_origin
    A_10_ASSESSMENT_CORRECTION_DISPUTE_INVALIDATION |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R183_invalidation_fact_origin
    DI_09_SOURCE_QUALITY_FINDING_WITHDRAWAL |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R184_source_quality_fact_origin
    CLO_07_COMPATIBILITY_READINESS_FINDING |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R185_compatibility_fact_origin
    ID_10_DELETION_DECISION_AND_HISTORY_CHOICE |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R186_revocation_fact_origin
    ID_04_APPLICATION_SESSION |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R221_session_revocation_origin
    ID_07_CONSENT_AND_PRIVACY_DECISION |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R222_consent_change_origin
    DI_04_EXTRACTION_REVISION |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R223_extraction_publish_origin
    CLO_02_CLO_CONTENT_REVISION |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R224_clo_publication_origin
    CLO_06_ASSOCIATED_BLUEPRINT_REVISION |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R225_blueprint_publication_origin
    AC_02_EQUIVALENCE_ACCESS_FINDING |o..o{ INF_08_DURABLE_DOWNSTREAM_FACT_DISPATCH_INTENT : R226_access_finding_origin
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R180 | T-03 | INF-08 | 0..1 | 0..* | Conditional typed reference | Typed teaching position/end fact is an owner origin when relevant, other fact types allowed by owner contract. |
| R181 | A-07 | INF-08 | 0..1 | 0..* | Conditional typed reference | Typed Assessment finish fact triggers durable dependent handling, no score authority in queue. |
| R182 | A-08 | INF-08 | 0..1 | 0..* | Conditional typed reference | Typed authoritative evaluation revision fact is delivered to LE by app. |
| R183 | A-10 | INF-08 | 0..1 | 0..* | Conditional typed reference | Typed Assessment withdrawal/correction fact overrides stale predecessor. |
| R184 | DI-09 | INF-08 | 0..1 | 0..* | Conditional typed reference | Typed source quality change fact supports affected downstream withdrawal. |
| R185 | CLO-07 | INF-08 | 0..1 | 0..* | Conditional typed reference | Typed compatibility/withdrawal result, no nested reciprocal call. |
| R186 | ID-10 | INF-08 | 0..1 | 0..* | Opaque / external reference | Typed protected decision identity/scope for purge. No resurrection if live decision record later removed. |
| R221 | ID-04 | INF-08 | 0..1 | 0..* | Conditional typed reference | Identity session fact may trigger authorized scoped effects. No token or private credential in event. |
| R222 | ID-07 | INF-08 | 0..1 | 0..* | Conditional typed reference | Use committed consent choice/withdrawal context for permitted research re-evaluation. |
| R223 | DI-04 | INF-08 | 0..1 | 0..* | Conditional typed reference | Committed owner extraction revision fact coordinates validated CLO preparation. |
| R224 | CLO-02 | INF-08 | 0..1 | 0..* | Conditional typed reference | Current published canonical revision event coordinates downstream teaching and assessment context. |
| R225 | CLO-06 | INF-08 | 0..1 | 0..* | Conditional typed reference | Blueprint readiness or withdrawal communicated through owner fact, no executable keys. |
| R226 | AC-02 | INF-08 | 0..1 | 0..* | Conditional typed reference | Shared validation finding routed to owning domain, not an authoritative score or canon. |

### 4.15 Deletion, protected evidence and restoration

```mermaid
erDiagram
    ID_10_DELETION_DECISION_AND_HISTORY_CHOICE ||..o| INF_11_PROTECTED_INDEPENDENT_REVOCATION_EVIDENCE : R190_protected_revocation
    INF_11_PROTECTED_INDEPENDENT_REVOCATION_EVIDENCE ||..o{ INF_12_OWNER_PURGE_RECONCILIATION_OBLIGATION : R191_owner_purge_obligations
    INF_01_PRIVATE_OBJECT_REFERENCE_VERSION |o..o{ INF_12_OWNER_PURGE_RECONCILIATION_OBLIGATION : R192_purge_object_version
    INF_12_OWNER_PURGE_RECONCILIATION_OBLIGATION |o..o{ INF_02_STAGING_PROMOTION_CLEANUP_COORDINATION : R193_cleanup_obligation
    INF_03_DURABLE_LOGICAL_OPERATION |o..o{ INF_13_PROCESSOR_COPY_DELETION_OBLIGATION : R194_processor_operation
    AI_03_INTERNAL_BILLING_ATTEMPT |o..o{ INF_13_PROCESSOR_COPY_DELETION_OBLIGATION : R195_processor_attempt
    INF_12_OWNER_PURGE_RECONCILIATION_OBLIGATION |o..o{ INF_13_PROCESSOR_COPY_DELETION_OBLIGATION : R196_processor_removal_obligation
    INF_11_PROTECTED_INDEPENDENT_REVOCATION_EVIDENCE }o..o{ INF_14_RESTRICTED_BACKUP_RECOVERY_EVIDENCE : R197_verified_revocation_coverage
    INF_12_OWNER_PURGE_RECONCILIATION_OBLIGATION }o..o{ INF_14_RESTRICTED_BACKUP_RECOVERY_EVIDENCE : R198_backup_expiry_evidence
    INF_14_RESTRICTED_BACKUP_RECOVERY_EVIDENCE |o..o{ INF_15_MINIMAL_OPERATIONAL_SECURITY_REVIEW_EVIDENCE : R199_recovery_review_signal
    INF_03_DURABLE_LOGICAL_OPERATION |o..o{ INF_15_MINIMAL_OPERATIONAL_SECURITY_REVIEW_EVIDENCE : R200_operation_signal
    AI_03_INTERNAL_BILLING_ATTEMPT |o..o{ INF_15_MINIMAL_OPERATIONAL_SECURITY_REVIEW_EVIDENCE : R201_billing_signal
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R190 | ID-10 | INF-11 | 1 | 0..1 | Opaque / external reference | One minimal protected decision record per confirmed decision/sequence. Independent of application backup and live-record presence. |
| R191 | INF-11 | INF-12 | 1 | 0..* | Opaque / external reference | Each scoped removal obligation refers protected decision identity and exact owner scope. Independent evidence required. |
| R192 | INF-01 | INF-12 | 0..1 | 0..* | Opaque / external reference | When obligation removes bytes, target exact opaque version even after object ref purged. Recheck current authorized references. |
| R193 | INF-12 | INF-02 | 0..1 | 0..* | Conditional typed reference | Scoped removal coordination can be traced to applicable obligation. Orphan cleanup may be independent. |
| R194 | INF-03 | INF-13 | 0..1 | 0..* | Opaque / external reference | Processor copy obligation can refer authorized originating operation minimally even after educational payload purged. |
| R195 | AI-03 | INF-13 | 0..1 | 0..* | Opaque / external reference | Processor operation/charge correlation when applicable. Removal independent of actual charge resolution. |
| R196 | INF-12 | INF-13 | 0..1 | 0..* | Conditional typed reference | Processor copy may exist before revocation. Coordinate scoped removal through corresponding purge obligation. |
| R197 | INF-11 | INF-14 | 0..* | 0..* | Opaque / external reference | Recovery evidence proves coverage/latest sequence from independent history. Not a FK inside restored DB alone. |
| R198 | INF-12 | INF-14 | 0..* | 0..* | Derived / validation link | Restricted backup expiry or restore verification supplies applicable deletion evidence, does not substitute for actual owner purge. |
| R199 | INF-14 | INF-15 | 0..1 | 0..* | Opaque / external reference | Minimized scoped optional operational correlation after authorized recovery. |
| R200 | INF-03 | INF-15 | 0..1 | 0..* | Opaque / external reference | Optional opaque operation correlation, not mandatory persistent FK after minimization/deletion. |
| R201 | AI-03 | INF-15 | 0..1 | 0..* | Opaque / external reference | Optional minimized accounting/incident correlation, charge ledger remains authoritative. |

### 4.16 AI spending, dispatch and reconciliation

```mermaid
erDiagram
    AI_01_QUALIFIED_TASK_REQUEST_PRICING_BASIS ||..o{ AI_03_INTERNAL_BILLING_ATTEMPT : R202_qualified_basis
    INF_03_DURABLE_LOGICAL_OPERATION ||..o{ AI_03_INTERNAL_BILLING_ATTEMPT : R203_logical_operation_attempts
    ID_01_LEARNER_IDENTITY |o..o{ AI_02_SPENDING_CAP_AND_BUDGET_SCOPE : R204_learner_cap_scope
    INF_03_DURABLE_LOGICAL_OPERATION |o..o{ AI_02_SPENDING_CAP_AND_BUDGET_SCOPE : R205_operation_cap_scope
    AI_03_INTERNAL_BILLING_ATTEMPT ||..o| AI_04_ATOMIC_RESERVATION_AND_CAP_ALLOCATION : R206_attempt_reservation
    AI_02_SPENDING_CAP_AND_BUDGET_SCOPE }|..o{ AI_04_ATOMIC_RESERVATION_AND_CAP_ALLOCATION : R207_cap_allocations
    AI_04_ATOMIC_RESERVATION_AND_CAP_ALLOCATION ||..o| AI_05_ONE_TIME_EXTERNAL_DISPATCH_AUTHORIZATION_INTENT : R208_one_time_dispatch
    INF_05_WORKER_CLAIM_AND_LEASE_GENERATION |o..o{ AI_05_ONE_TIME_EXTERNAL_DISPATCH_AUTHORIZATION_INTENT : R209_dispatch_worker_claim
    AI_03_INTERNAL_BILLING_ATTEMPT ||..o{ AI_06_PROVIDER_OUTCOME_STATUS_AND_USAGE_EVIDENCE : R210_provider_evidence
    AI_05_ONE_TIME_EXTERNAL_DISPATCH_AUTHORIZATION_INTENT |o..o{ AI_06_PROVIDER_OUTCOME_STATUS_AND_USAGE_EVIDENCE : R211_dispatch_evidence
    AI_04_ATOMIC_RESERVATION_AND_CAP_ALLOCATION ||..o{ AI_07_CHARGE_SETTLEMENT_ADJUSTMENT_RECORD : R212_reservation_settlement_effects
    AI_06_PROVIDER_OUTCOME_STATUS_AND_USAGE_EVIDENCE }o..o{ AI_07_CHARGE_SETTLEMENT_ADJUSTMENT_RECORD : R213_verified_provider_evidence
    AI_03_INTERNAL_BILLING_ATTEMPT ||..o{ AI_08_COST_ATTRIBUTION_AND_APPROVED_REPORTING_LINK : R214_attempt_attribution
    AI_07_CHARGE_SETTLEMENT_ADJUSTMENT_RECORD }o..o{ AI_08_COST_ATTRIBUTION_AND_APPROVED_REPORTING_LINK : R215_economic_effect_attribution
    DI_01_MATERIAL_LIBRARY_ENTRY |o..o{ AI_08_COST_ATTRIBUTION_AND_APPROVED_REPORTING_LINK : R216_material_cost_context
    A_05_ASSESSMENT_ATTEMPT |o..o{ AI_08_COST_ATTRIBUTION_AND_APPROVED_REPORTING_LINK : R217_assessment_cost_context
```

| Relation | Parent / source | Child / dependent | Parents per child | Children per parent | Link kind | Meaning and integrity |
| --- | --- | --- | --- | --- | --- | --- |
| R202 | AI-01 | AI-03 | 1 | 0..* | Live reference (candidate FK) | Each attempt pins one qualified immutable request/pricing basis. |
| R203 | INF-03 | AI-03 | 1 | 0..* | Live reference (candidate FK) | One operation may produce separately authorized billable attempts. Each attempt scoped to one originating action. |
| R204 | ID-01 | AI-02 | 0..1 | 0..* | Conditional typed reference | Learner-specific cap has learner context. Operation/cohort or other approved scope uses typed alternatives, no learner FK for system scope. |
| R205 | INF-03 | AI-02 | 0..1 | 0..* | Conditional typed reference | Operation-specific cap has operation context, otherwise approved scope. Enforce type-specific scope. |
| R206 | AI-03 | AI-04 | 1 | 0..1 | Live reference (candidate FK) | At most one atomic reservation per immutable billing attempt, unique retry key. |
| R207 | AI-02 | AI-04 | 1..* | 0..* | Association / bridge | Each committed reservation covers at least one and every applicable cap via reservation-cap allocations, all atomic. |
| R208 | AI-04 | AI-05 | 1 | 0..1 | Live reference (candidate FK) | One confirmed active covering reservation can authorize at most one initial dispatch claim. Current revocation serialized. |
| R209 | INF-05 | AI-05 | 0..1 | 0..* | Conditional typed reference | Worker call requires current live scope and claim at authorization, web bounded call still needs equivalent authorization and reservation. |
| R210 | AI-03 | AI-06 | 1 | 0..* | Live reference (candidate FK) | Provider references/status/usage evidence correlate to internal billing attempt. IDs may be absent until returned. |
| R211 | AI-05 | AI-06 | 0..1 | 0..* | Conditional typed reference | Evidence may confirm possible send or unused exposure. Report actual initiation if known, absence ambiguous. |
| R212 | AI-04 | AI-07 | 1 | 0..* | Live reference (candidate FK) | Atomic charge/settlement/adjustments apply to originating reservation and same applicable cap set. |
| R213 | AI-06 | AI-07 | 0..* | 0..* | Association / bridge | Use qualified actual charge/status evidence where available, unique reconciliation effects. Verified unused exposure allowed based on documented pre-send proof. |
| R214 | AI-03 | AI-08 | 1 | 0..* | Live reference (candidate FK) | One internal billing attempt under allowed operation context, including unsettled exposure. |
| R215 | AI-07 | AI-08 | 0..* | 0..* | Derived / validation link | Verified charge/adjustment attribution per approved window, do not duplicate across cap allocations or bundles. |
| R216 | DI-01 | AI-08 | 0..1 | 0..* | Opaque / external reference | Optional permitted opaque attribution scope, relinquish private backlinks on deletion, not live evidence. |
| R217 | A-05 | AI-08 | 0..1 | 0..* | Opaque / external reference | Optional permitted assessment attribution, no detailed answers or source payload. Minimize on deletion. |

## 5. Association and ownership integrity review

### 5.1 Many-to-many relationship components

| Association carrier or inventory group | Explicit endpoint roles and constraints |
| --- | --- |
| DI-05/DI-06, DI-07–DI-09 | Span-to-original-locator, interpretation/candidate-to-span and quality finding-to-affected-domain associations carry exact extraction/source and order/role. Multiple locations or findings per span are permitted, never across unrelated learner/source versions. |
| CLO-03/04 and CLO-05 | Topic/content-to-concept and objective-to-concept links, typed concept/prerequisite edges and canonical-to-source dependency bridges. Keys bind exact compatible endpoint revisions and relation role. Canonical dependency link distinguishes source claim from generated addition. |
| CLO-06/07 and A-01/A-02 | Blueprint/objective/concept and comparative version/suitability/item/source bridges stay typed to exact version(s). CLO owns guidance and readiness, Assessment owns executable items, scoring keys/rubrics and suitability facts. Use candidate draft context before publication rather than mutual mandatory published references. |
| T-01/02 and T-06 | Selected objective associations and lesson/reply citation bridges. One typed dependent target per link, source-supported claims require exact authorized evidence, generated additions explicitly labeled. |
| A-07/A-10 | Finished response-snapshot memberships and typed correction target/replacement links. Preserve exact accepted response revision set and explicit prior/replacement roles. |
| LE-01/03/04/05/06/07 | Concept/objective and eligible support bridges, learner choice-to-later activity/reassessment, pair/group and matched pre/post item components, affected projection targets. Match same learner/objective and approved versions. Exclude ineligible/withdrawn/retired data. |
| LE-08/09 and AI-08 | Approved reporting membership and cost attribution components/queries. Count qualified facts/charges once, use only approved scope/consent and denominators. No parallel cost ledger. |
| INF-10/12/14 | Admission scope/usage and purge/backup evidence relationships. All applicable limits consistent. Protected revocation coverage independently verified. External references do not grant access or assume a live deleted parent. |
| AI-04 and AI-07 | Reservation header plus one allocation per applicable cap. Verified accounting events and affected allocation effects. All-cap reserve or rollback and settlement/release transactionally consistent, one economic exposure counted once in reporting. |

Associative components have candidate keys of endpoint stable identities and exact revision identities plus role/order/effective context where necessary. Uniqueness prevents duplicate links and effects. Required source provenance cannot be removed by setting a nullable link to empty while leaving artifact ready.

### 5.2 Ownership and dependency integrity

- Verify every live protected dependency belongs to the same authorized internal learner (directly or through its owner path), matches exact source/representation/item revision and satisfies current revocation, scope and exposure. Where a record's owner is derivable, a redundant scope value used for safeguards must be consistent with the owner path.
- Domain interactions use application orchestration and typed references. Each durable downstream intent identifies exactly one committed typed owner fact and its authorized scope. The catalog illustrates major fact-origin types, with other owner facts permitted only under defined owner contracts. Supporting references cannot grant additional ownership. The logical diagram can contain semantic cycles (concept relationships, version comparison, suitability feedback, revision-after-reassessment, durable fact dispatch), but none establishes a circular mandatory live-FK creation dependency or circular domain import/write. Prerequisite cycles that contradict verified instructional ordering must be blocked by CLO validation. Optional pointers to a current or prior revision are derivative or later-applicable references, not mutually required insert prerequisites.
- Assessment owns A-01–A-11. A-07 and Teaching T-03 drive LE-02 completion independently of A-08 scoring and LE-01 eligibility. LE-06 stores matched eligible context, never authoritative awarded points. A-11 has no live source/material or attempt reference and no link to active evidence, teaching or pair inputs.
- Revocation choice is ID-10, protected history is INF-11, owner-specific coordination is INF-12–INF-14. Application orchestrates immediate denial before confirmation. Historical scope links are opaque X references so verified removal cannot be blocked or reversed by a FK to deleted payload. Restore coverage is verified independently before reopening.
- AI-03 internal billing identity differs from INF-03 business operation, INF-04 job and INF-05 lease. AI-04 covers every applicable AI-02 cap atomically, AI-05 one-time authorization serializes with revocation, AI-06 provider ID/status can be absent or uncertain, AI-07 settles verified charge/adjustment once. Unknown exposure is retained. Actual network initiation is not atomically tied to PostgreSQL. Revocation-first blocks dispatch. Authorization-first is treated in flight, recheck current authority before transport and suppress uninitiated sends on detecting revocation, stop further transfer where possible, reject publication and reconcile charges.
- Current references and derived states are not durable authority grants. Avoid mandatory reverse FK cycles. Later compatible replacement, exposure findings, reviewed suitability and consumer outcome associations are resolved through owner contracts and scoped transactions. Database design must prove referential and lifecycle constraints without forcing a cyclic write.

### 5.3 Coverage and review limits

The detailed diagram set accounts for 83 unique logical inventory IDs and 234 distinct typed relationship roles. Conceptual view repeats selected roles. Diagram cardinalities describe logical requirements, not a count of physical FK constraints. The companion model identifies candidate storage sharing and association components. Structural Mermaid checks, Markdown and identifier validation do not establish rendered layout, database feasibility or implementation acceptance. ER visual review and physical schema selection remain subsequent work.
