# MyTeacher AI — Product Scope

**Status** — Draft for product-owner review. All capabilities described here are planned.

The [PRD](PRD.md) is the authoritative catalogue of functional requirements and non-functional requirements. This document defines release boundaries and prioritization. The [personas](PERSONAS.md) and [user journeys](USER_JOURNEYS.md) supply validation scenarios.

## 1. MVP scope

### Release objective

Validate that an adult higher-education STEM learner in India can transform a supported course material into a useful, accessible learning experience, demonstrate understanding and receive evidence-based reteaching. The MVP includes FR-001–FR-045 and NFR-001–NFR-016 in the PRD.

The minimum learning loop is an operational dependency. Creating an upload tool, chat interface or quiz without a connected path through diagnosis, teaching, assessment and revision is insufficient for the MVP.

```mermaid
flowchart TD
    A["Private adult learner account"] --> B["Upload and validate material"]
    B --> C["Extract, structure and quality-check content"]
    C --> D["Select usable topic and validated, accessible objectives"]
    D --> E["Optional diagnostic"]
    E --> F["Accessible lesson and questions"]
    F --> G["Validated objective-aligned assessment"]
    G --> H["Feedback and evidence"]
    H --> I{"Evidence indicates a gap?"}
    I -->|Yes| J["Explain and offer targeted revision"]
    I -->|No or insufficient evidence| K["Offer continuation or additional evidence"]
    J -->|Accept| L["Targeted teaching and fresh reassessment"]
    J -->|Decline or choose another topic| K
    L --> H
    K --> M["Progress and learner-chosen next topic"]
```

### Included product boundaries

| Capability | Included MVP experience |
| --- | --- |
| Audience | Individual learners aged 18+, starting with higher-education STEM in India. Private accounts and optional self-described profile. |
| Material intake | Text-bearing PDF, genuine legacy .ppt and .pptx, and UTF-8 TXT. Supported limits and separate presentation feasibility results required before release. Private material management, status, retry and removal. |
| Content understanding | Ordered text, headings, teachable topics and concepts, validated simple text tables/visuals and digital or printed notation, quality flags and precise references. Complex STEM diagrams and handwritten or ambiguous notation remain outside reliable extraction scope. |
| CLO | Versioned standardized topic content with learning objectives, prerequisites, concepts, explanations, examples, glossary, references and assessment blueprint. |
| AI Tutor | Optional diagnosis, topic-based structured teaching, examples, questions and follow-ups, respectful correction, source traceability and uncertainty handling. |
| Language | English, Hindi and Hinglish learning routes on supported materials, with preserved notation and accessible text. |
| Assessment | Formative MCQ, short-answer and conceptual questions with validated accessible dependencies, rubric/key-based evaluation, uncertainty, explanatory feedback and tentative concept gaps. Fresh comparable reassessment items support paired learning measurement. |
| Adaptive teaching | A bounded recommendation based on recent objective-aligned evidence, learner-selected reteaching and fresh assessment. |
| Accessibility | Screen-reader, keyboard-only and magnification support on essential journeys, accessible typography and motion preferences, text-to-speech, synchronized caption segments for generated narration, independent transcripts and equivalent validated STEM content. Real-user acceptance is required under PRD Section 15. |
| Progress | Topic completion, available attempt history, evidence of understanding, revision recommendations and ability to resume confirmed online progress. Material deletion removes active learning state and detailed history. A minimal retired attempt summary is retained only on explicit learner selection. |
| Connectivity | Text-first online experience, interruption recovery and standalone read-only lesson text download for offline review. |
| Trust | Privacy notice and controls, ownership and security checks, source quality gates, responsible AI evaluation, and operational/cost controls. |

### Operating boundaries

- Direct learner-facing web experience on the pilot-supported device/browser/assistive-technology combinations, to be approved in Q-07.
- Lessons and assessments use accepted material and relevant, explicitly identified supplementary explanations. Apply the [PRD visual/notation quality boundary](PRD.md#visual-and-notation-quality-boundary). Supported and validated simple diagrams, tables and notation can be used. Uncertain and unsupported details are flagged with the source location and reason, and every dependent objective/item is withheld. A partial topic must remain independently teachable.
- Diagnosis can be skipped. Skips and uncertain answers produce insufficient evidence. Completed topics and evidence of understanding are distinct. Only valid independent diagnostic/fresh reassessment pairs enter improvement measurement.
- Static downloads are learner-controlled files and contain no interactive offline tutor, offline scoring or progress synchronization.
- AI and accessibility behaviour apply across the same core learning objectives. A visual or audible dependency lacking a validated equivalent must be excluded from assessment. A remaining essential task must be independently completable through the tested access modes.
- The [PRD deletion policy](PRD.md#data-lifecycle-and-deletion-policy) is authoritative: revoke original files, extracted content, all CLO versions, generated lessons/dialogue, detailed assessments and active learning evidence immediately at confirmation. Recompute progress and recommendations from surviving evidence. Default to deleting the material's history. Only explicit selection retains the private inactive attempt summary, which can be deleted later and cannot influence learning or measurement. Account deletion removes all summaries and sessions. Apply proposed active-copy/backup purge limits (30/90 calendar days, subject to Q-06), including restoration safeguards. Existing local files remain learner-controlled.
- Demonstrating the measurement protocol and approving thresholds are readiness gates. Engagement and actual learning outcomes are evaluated separately during the pilot, as defined in [PRD Section 19](PRD.md#19-product-success-metrics). Any effectiveness claim awaits appropriate evidence.
- P0 and P1 features designated MVP are both required to release. Pilot size, supported content and other quantitative constraints must be confirmed rather than silently assumed.

## 2. Post-MVP scope

Post-MVP includes FR-046–FR-049. Each candidate depends on evidence from the MVP and a separately approved release definition.

| Feature | Intended outcome | Entry condition |
| --- | --- | --- |
| Expanded document support | OCR for scanned PDFs, DOCX and richer table/visual extraction with quality gates. | Evidence of unsupported input demand, extraction evaluation and feasible cost. |
| Learning Genome | Longitudinal, inspectable learning representation with correction and deletion controls. | Sufficient trustworthy evidence events, privacy review and concept evidence consistency. |
| Adaptive Teaching Engine | Evidence-based sequence, difficulty and modality changes with explanations and learner override. | Validated Learning Genome inputs, learning outcomes baseline and cost review. |
| Explain-back mechanism | Formative explanation in the learner's own words with conservative rubric-based feedback. | Expert-reviewed rubric agreement and accessibility evaluation. |

These capabilities extend the MVP's simple evidence-based revision. They require additional validation of whether complexity measurably improves learning outcomes.

## 3. Advanced product scope

FR-050–FR-056 are advanced product candidates. They require new discovery, feasibility and acceptance evidence.

- **Virtual AI teacher (FR-050):** optional richer conversational audio/visual presence, equivalent text route and clear identity.
- **Interactive diagrams (FR-051):** manipulable model with accessible state explanations and equivalent nonvisual access.
- **Simulations (FR-052):** subject-validated STEM models with understandable assumptions, controls and results.
- **Multi-agent workflows (FR-053):** specialized AI task coordination where demonstrated educational quality or efficiency justifies it.
- **Advanced offline learning (FR-054):** selected local learning activities, queued outcomes and explicit synchronization and conflict handling.
- **Regional language expansion (FR-055):** additional Indian languages, prioritized with users and validated for teaching, notation, narration and assessment.
- **Advanced sign-language support (FR-056):** co-designed and validated sign-language teaching and interaction, initially exploring Indian Sign Language.

## 4. Explicitly excluded functionality

| Exclusion | Boundary or rationale |
| --- | --- |
| Children/minors in pilot | Initial audience is self-declared 18+. Broader age groups require eligibility, safety and privacy design. |
| Institutional LMS, classroom administration and multi-tenant school dashboards | The pilot validates individual learning first. |
| Formal examination, proctoring, certification or course accreditation | Assessments are formative study aids. Formal assessment validity and authorization are out of scope. |
| Medical, psychological or disability diagnosis | Product preferences and educational evidence are learner-controlled. Clinical or sensitive condition inference is excluded. |
| Public material distribution, shared workspaces, peer messaging or marketplace | Private individual materials and progress are the only pilot collaboration boundary. |
| Arbitrary web research and automatic external curriculum generation | The initial learning scope is the uploaded source and clearly identified supplemental explanations. |
| Fully autonomous learning decisions or enforced study paths | Users retain control of topic choice and recommendations. |
| Scanned/handwritten-only sources, handwritten or image-only equations, complex STEM diagrams, ambiguous figures, rich document formats beyond TXT, unprocessable embedded media and complex visual extraction | Unvalidated details, dependent objectives and items are flagged and withheld. Broader extraction is FR-046. Independently validated surrounding text and simple visuals remain in scope. |
| Native mobile applications, live video classes, human tutor matching and real-time sign-language translation | No commitment in the current release plan. Related future capabilities have their own narrower definitions. |
| Payments, subscriptions and advertising | Business model validation is separate from the pilot. |
| Interactive offline AI, offline assessment scoring and progress synchronization | Static downloaded lesson only in the MVP. Advanced offline is FR-054. |

## 5. Feature dependencies

The dependencies below are product prerequisites rather than implementation architecture. Accessibility, privacy/security, language quality, reliability, correctness and cost controls are cross-cutting release dependencies throughout.

| Dependent capability | Required preceding product capability |
| --- | --- |
| Material intake and management | Private account, ownership, permission confirmation and validation |
| Usable content | Accepted file, extraction, source locations and supported/validated quality gate, including the separate .ppt/.pptx feasibility spike |
| CLO and assessment blueprint | Usable topics/concepts, source traceability and validation. Versioned representation |
| Topic teaching and contextual dialogue | Usable CLO, accessible navigation, diagnostic or explicit unknown state and language selection |
| Assessment and feedback | Mapped objectives/concepts, key/rubric, validated dependencies and accessible equivalents, fresh comparable items for reassessment |
| Knowledge-gap detection | Evaluated objective-aligned evidence, with uncertainty and version context |
| Reteaching and revision | Tentative gap with rationale, topic content and learner controls |
| Learning history | Confirmed lesson/assessment events and current content/version authorization. Explicitly retained retired summaries are separate from active evidence. |
| Learning effectiveness evaluation | Approved objective-aligned diagnostic/fresh reassessment pairs, reviewed rubrics, real-user accessibility evidence, valid data lifecycle and cohort cost |
| Static lesson download | Usable lesson, accessible text and source locations while connected |
| Learning Genome and Adaptive Teaching Engine | Reliable longitudinal evidence, consent and controls, plus measured baseline outcomes |
| Expanded input, modalities and languages | Representative fixtures, expert review, accessibility and cost validation |
| Advanced offline | Reliable learning evidence, lifecycle rules, state compatibility, and explicit reconciliation |

## 6. Feature prioritization matrix

Priorities mirror the PRD. **P0** is essential to the pilot, **P1** is committed support for MVP or high-value Post-MVP work, and **P2** is an advanced candidate. User value describes the anticipated benefit, not validated satisfaction. Technical complexity is a relative hypothesis (Low, Medium, High, Very high), subject to feasibility investigation. Requirement IDs in Dependencies identify primary prerequisites, not an exhaustive system design. Cross-cutting NFRs apply to all releases as appropriate.

| Feature / requirement | Priority | User value | Technical complexity | Dependencies | Target release | Reason for inclusion or postponement |
| --- | --- | --- | --- | --- | --- | --- |
| FR-001 Account access | P0 | High — private continuation | Medium | NFR-005, NFR-006 | MVP | Needed for controlled pilot and private progress. |
| FR-002 Learner profile | P1 | Medium — relevant context | Low | FR-001 | MVP | Simple optional context for teaching. |
| FR-003 Language preference | P0 | High — accessible language choice | Medium | FR-001, NFR-011 | MVP | Core market and learning access. |
| FR-004 Learning preferences | P1 | Medium — pacing and depth | Low | FR-001 | MVP | Supports learner control with small scope. |
| FR-005 Accessibility preferences | P0 | High — individual access | Medium | FR-001, NFR-001 | MVP | Foundational access route. |
| FR-006 Privacy controls | P0 | High — trust and control | Medium | FR-001, NFR-006, NFR-007 | MVP | Enables informed participation, summary/account deletion and data access. |
| FR-007 PDF upload | P0 | High — existing material | Medium | FR-001, FR-010 | MVP | Primary source type to validate. |
| FR-008 PPT/PPTX upload | P0 | High — lecture material | High | FR-001, FR-010 | MVP | Both genuine formats are required. Separate Section 22 spike outcomes gate acceptance. |
| FR-009 TXT upload | P1 | Medium — simple notes | Low | FR-001, FR-010 | MVP | Narrow low-complexity text input. |
| FR-010 File validation | P0 | High — safe usable intake | Medium | FR-001, NFR-005, NFR-009 | MVP | Blocks unsupported and unsafe content. |
| FR-011 Processing status | P0 | High — predictable preparation | Medium | FR-010 | MVP | Required for recovery and clear next actions. |
| FR-012 Material library | P0 | High — ownership and organization | Medium | FR-001, FR-006, FR-011, NFR-007, NFR-010 | MVP | Supports continued study, explicit history choice and complete access revocation. |
| FR-013 Error recovery | P0 | High — continuity | Medium | FR-010, FR-011, NFR-004 | MVP | Avoids loss and duplicated files on retry. |
| FR-014 Ordered text extraction | P0 | High — source comprehension | High | FR-007–FR-010 | MVP | Starting point for teachable content. |
| FR-015 Heading/topic identification | P0 | High — structured learning | Medium | FR-014, FR-019 | MVP | Enables navigable topic selection. |
| FR-016 Concept identification | P0 | High — meaningful objectives | High | FR-014, FR-015, FR-019 | MVP | Connects teaching to assessment evidence. |
| FR-017 Simple tables | P1 | High — supported STEM data | Medium | FR-014, FR-019 | MVP | Restricts table scope while preserving instructional meaning. |
| FR-018 Diagram/image handling | P0 | High — transparent visual limits | High | FR-014, FR-019 | MVP | Supports only reliably validated simple visual content and flags excluded dependencies. |
| FR-019 Source references | P0 | High — educational traceability | Medium | FR-014 | MVP | Basis for verifiable teaching. |
| FR-020 Quality validation | P0 | High — reliable usable topics | High | FR-014–FR-019 | MVP | Gates objectives and dependent items on validated accessible content. |
| FR-021 Standard CLO | P0 | High — coherent teaching | High | FR-015, FR-016, FR-019, FR-020 | MVP | Shared product representation for the loop. |
| FR-022 Assessment blueprint | P0 | High — aligned evaluation | High | FR-020, FR-021 | MVP | Connects validated objectives, comparable diagnostic/fresh items and feedback. |
| FR-023 CLO versioning | P0 | High — trustworthy evidence history | Medium | FR-021 | MVP | Avoids mixing incompatible content and attempts. |
| FR-024 Topic selection/diagnosis | P0 | High — appropriate starting point | Medium | FR-020–FR-023, FR-032 | MVP | Establishes initial evidence or unknown status. |
| FR-025 Structured lesson | P0 | High — concept understanding | High | FR-021, FR-024 | MVP | Central teaching capability. |
| FR-026 Examples/analogies | P1 | High — explanation clarity | Medium | FR-021, FR-029 | MVP | Supports alternate explanations and reteaching. |
| FR-027 In-lesson conversation | P0 | High — resolve doubts | High | FR-025, FR-029 | MVP | Provides active learning interaction. |
| FR-028 Multilingual teaching | P0 | High — language access | High | FR-003, FR-021, NFR-011 | MVP | Core learner and market requirement. |
| FR-029 Grounding/uncertainty | P0 | High — trustworthy responses | High | FR-019, FR-021, NFR-008 | MVP | Reduces unsupported confidence. |
| FR-030 Misconception correction | P0 | High — repair understanding | High | FR-027, FR-029 | MVP | Supports reliable dialogue and correction. |
| FR-031 Formative assessment | P0 | High — demonstrate understanding | High | FR-022, FR-023, FR-040 | MVP | Required learning-loop evaluation. |
| FR-032 Answer evaluation | P0 | High — consistent evidence | High | FR-022, NFR-008 | MVP | Enables diagnosis, feedback and knowledge gaps. |
| FR-033 Explanatory feedback | P0 | High — understand mistakes | Medium | FR-029, FR-032 | MVP | Turns outcomes into instructional feedback. |
| FR-034 Knowledge gaps | P0 | High — identify review needs | Medium | FR-022, FR-032, FR-043 | MVP | Enables evidence-focused revision. |
| FR-035 Adaptive teaching step | P0 | High — targeted reteaching | High | FR-025, FR-026, FR-031–FR-034 | MVP | Closes the complete learning loop. |
| FR-036 Assistive navigation | P0 | High — independent task access | High | NFR-001, NFR-015 | MVP | Accessibility foundation for each journey. |
| FR-037 Text-to-speech | P0 | High — optional audio study | Medium | FR-005, FR-025, FR-028, FR-038 | MVP | Supports audio-first learning. |
| FR-038 Text/captions/transcripts | P0 | High — equivalent access | Medium | FR-025, FR-028, NFR-001 | MVP | Provides learning without sound. |
| FR-039 Readability/motion controls | P0 | High — adaptable presentation | Medium | FR-005, NFR-001 | MVP | Supports reading, magnification and motion preference. |
| FR-040 Visual/notation alternatives | P0 | High — equitable concept access | High | FR-017–FR-020, NFR-001 | MVP | Essential to equivalent validated STEM material and real-user acceptance. |
| FR-041 Topic progress | P0 | High — resumable learning | Medium | FR-023–FR-025, FR-031 | MVP | Supports continuation and completion tracking. |
| FR-042 Assessment history | P0 | High — inspect prior outcomes | Medium | FR-023, FR-032, FR-033, NFR-007 | MVP | Separates available detail from explicitly retained inactive summaries. |
| FR-043 Concept mastery evidence | P0 | High — understand evidence | Medium | FR-022, FR-023, FR-032, NFR-010 | MVP | Enables conservative gap identification and recalculation after invalidation or deletion. |
| FR-044 Revision recommendations | P0 | High — actionable next steps | Medium | FR-034, FR-035, FR-043, NFR-010 | MVP | Maintains learner-controlled revision based on surviving valid evidence. |
| FR-045 Downloaded lesson text | P1 | High — study through outages | Low | FR-021, FR-025, FR-040, NFR-003 | MVP | Useful offline reading with minimal interactive scope. |
| FR-046 Expanded document support | P1 | High — more course sources | High | FR-010, FR-014–FR-020 | Post-MVP | OCR and complex layouts require separate quality validation. |
| FR-047 Learning Genome | P1 | High — longitudinal insights | High | FR-006, FR-023, FR-042, FR-043 | Post-MVP | Needs repeated reliable evidence and privacy review. |
| FR-048 Adaptive Teaching Engine | P1 | High — deeper personalization | Very high | FR-035, FR-047 | Post-MVP | Requires baseline comparison and longitudinal evidence. |
| FR-049 Explain-back | P1 | High — richer conceptual evidence | High | FR-022, FR-032, FR-033 | Post-MVP | Rubric quality and accessible modalities need validation. |
| FR-050 Virtual AI teacher | P2 | Medium — richer instructional presence | Very high | FR-025, FR-029, FR-037, FR-038 | Advanced | Higher interaction complexity and cost. Value must be proven. |
| FR-051 Interactive diagrams | P2 | High — exploratory understanding | Very high | FR-018, FR-040, FR-046 | Advanced | Requires subject-specific accessible interactivity. |
| FR-052 Simulations | P2 | High — applied STEM learning | Very high | FR-021, FR-040, FR-051 | Advanced | Requires validated models and equivalent access. |
| FR-053 Multi-agent workflows | P2 | Uncertain — potential quality/efficiency | Very high | FR-021, FR-029, NFR-008, NFR-013 | Advanced | Only justified by measurable improvement over simpler delivery. |
| FR-054 Advanced offline learning | P2 | High — continuity without network | Very high | FR-023, FR-031, FR-041–FR-045, NFR-010 | Advanced | Complex synchronization, integrity and offline limitations. |
| FR-055 Regional languages | P2 | High — broader linguistic inclusion | High | FR-028, FR-037, NFR-011 | Advanced | Each language requires terminology and accessibility validation. |
| FR-056 Advanced sign-language support | P2 | High — access for sign-language users | Very high | FR-038, FR-040, NFR-001 | Advanced | Co-design, linguistic validation and quality/safety evidence needed. |

## 7. Release acceptance criteria

### MVP pilot readiness

The product owner reviews a traceability record mapping all scope rows and NFRs to test evidence, with outcomes, known limitations, responsible reviewer and approved changes. The [PRD's MVP acceptance criteria](PRD.md#20-mvp-acceptance-criteria) are the formal product gates.

- FR-001–FR-045 and NFR-001–NFR-016 pass, or a change is explicitly approved through Section 8 before release. P1 requirements are part of the agreed scope.
- Representative supported PDF, genuine .ppt, .pptx and TXT yield validated CLOs and traceable lessons. Complete the [presentation feasibility spike](PRD.md#legacy-ppt-and-pptx-feasibility-spike) separately for each presentation format. A failure blocks FR-008 until remediation and retest or formal approved scope change. Unsupported and uncertain source details fail safely with no dependent assessment items.
- The complete learning loop works including a diagnosed or unknown initial state, interactive teaching, assessment, tentative gaps, targeted revision and fresh, comparable reassessment.
- All core journeys and actual user sessions pass the [real-user accessibility release gate](PRD.md#real-user-accessibility-release-gate), including approved keyboard-only, screen-reader, magnification, text/caption, audio-first and mathematical notation tests. Resolve all applicable WCAG failures and essential-task blockers.
- Recovery, ownership, upload validation, uncertain evaluation and data integrity tests pass. Demonstrate both material deletion choices, independent/history and account deletion, immediate revocation, derived-evidence recalculation, purge, backup restore and expiry under PRD Section 17. The static offline download remains readable after disconnecting, with local-copy limits disclosed.
- Approve pilot limits, reviewer corpus, privacy/retention, recruitment/device matrix and AI cost budget. Demonstrate the [paired learning-effectiveness protocol](PRD.md#learning-effectiveness-measurement-protocol) on reviewed fixtures and approve its thresholds before collecting data. Report engagement, learning gains, correctness, accessibility, exclusions and cost separately. Real learning improvement must be evaluated during the pilot before any outcome claim.
- Unresolved critical educational errors and privacy, security, accessibility or learning-data integrity defects prevent pilot release.

### Post-MVP and Advanced release gates

Each release needs a specific approved subset of its PRD requirements, a hypothesis measurable against the MVP baseline, revised user journey and persona evidence, updated corresponding NFR targets, and a regression pass of the supported MVP experience. Each modality, language and offline state capability must have accessible alternatives and reviewed privacy/correctness behaviour. A future acceptance criterion in the PRD is an initial specification to refine before commitment.

## 8. Scope-change management

1. Record the proposed change, requester, affected learner problem, evidence, proposed release and rationale.
2. Identify impacted FR/NFR IDs, dependency chain, personas, journeys, non-goals and acceptance tests. Preserve traceable stable IDs and mark retired requirements explicitly.
3. Evaluate learning value, accessibility impact, educational correctness, privacy/security, bandwidth, cost, effort and release risk.
4. Compare the change with the MVP learning-loop objective. A proposal that increases scope must justify the cost or identify a suitable trade-off.
5. Obtain explicit product-owner approval for additions, removals, changed release assignment, or threshold changes. Record decision and rationale.
6. Update the PRD, scope matrix, personas/journeys where affected, and validation evidence together before implementation is authorized.

## 9. Known limitations

| Limitation in MVP | User-facing treatment |
| --- | --- |
| Text-bearing materials only | Flag scanned, encrypted, corrupted or otherwise unsupported files and give replacement guidance. |
| Complex tables, STEM diagrams, handwritten/image-only equations, ambiguous figures and mixed encodings | Preserve available source location and readable context. Flag uncertain or unsupported details, teach only independently validated objectives and exclude dependent assessment items. |
| Legacy presentation feasibility | Both .ppt and .pptx remain required. Show file-specific issues and offer supported replacement/export guidance. A format-level failure blocks release until remediation or approved scope change. |
| Limited language and narration validation | Publish supported English, Hindi and Hinglish experience. Flag uncertain translations or unavailable pronunciation and retain text. |
| AI-generated explanations and scoring can err | Cite source, expose uncertainty, permit correction/retry and provide reporting route. |
| Evidence from a small number of questions | Show tentative, concept-specific evidence with uncertainty and history. No mastery certification. |
| Online AI and processing | Indicate connection state and preserve confirmed work. Offline download is read-only. |
| Device/assistive-technology variability | Publish agreed supported combinations after real-user and applicable WCAG testing. Missing evidence or blockers prevent release. |
| Deleted material and learning history | Default removes all associated history. Optional minimal retired summary contains no source text or live links and cannot influence new teaching. Recompute remaining active evidence and recommendations. |
| Downloaded personal copies | Warn about storage and shared devices. Deletion from the product does not erase a learner's local copies. |
| Unfinalized thresholds and operational limits | Resolve Q-01–Q-09 before pilot release, including measurement and deletion deadlines. Q-10 is the remaining post-MVP prioritization question. All ten are listed in [PRD Section 23](PRD.md#23-open-product-questions). |
