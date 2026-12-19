# MyTeacher AI — Product Requirements Document

| Attribute | Definition |
| --- | --- |
| Status | Draft for product-owner review. No implementation or validation claimed |
| Initial market | India |
| Initial pilot | Higher-education learners aged 18+, with a focus on STEM |
| Release baseline | MVP, Post-MVP and Advanced |
| Related documents | [Scope](SCOPE.md), [Personas](PERSONAS.md), [User journeys](USER_JOURNEYS.md) |

## 1. Executive Summary

MyTeacher AI helps learners turn their own course materials into structured, accessible lessons, ask questions, demonstrate understanding, and receive actionable revision guidance. It combines document understanding, source-grounded tutoring, formative assessment and evidence-based reteaching in a single learning experience.

The first release is an adult, individual-learning pilot for supported text-bearing educational files. It provides accessible text and optional narrated lessons in English, Hindi and Hinglish, a small range of assessments, transparent progress, and simple learner-controlled revision. Its value will be validated through the completion and quality of the learning cycle, including with users who rely on assistive technology or face intermittent connectivity.

## 2. Product Vision

Enable learners to understand, apply and retain knowledge from their existing educational materials through teaching tailored to their demonstrated understanding, preferred language and accessibility needs.

The central learning cycle begins with material understanding, establishes an initial knowledge state, teaches and supports questions, collects assessment evidence, identifies tentative knowledge gaps, and offers appropriate reteaching. Each subsequent assessment can update the evidence. The learner can decline recommendations or choose a different topic.

```mermaid
flowchart LR
    A["Learning material"] --> B["Content understanding"]
    B --> C["Optional learner diagnosis"]
    C --> D["Teaching"]
    D --> E["Interaction"]
    E --> F["Validated objective-aligned assessment"]
    F --> G["Tentative knowledge gap identification"]
    G --> H["Offer adaptive teaching step"]
    H -->|Accept| D
    H -->|Decline or no gap| I["Learner chooses next action"]
```

## 3. Problem Statement

Students receive PDFs, presentations and notes that often require substantial independent interpretation. Learners may struggle to locate prerequisites, determine what they have understood, resolve language barriers or identify misconceptions before progressing. Access to effective one-to-one instruction is uneven, and educational materials can be difficult to navigate with assistive technology or on constrained connections.

These are product hypotheses grounded in the supplied product context. Their prevalence, severity and variation across disciplines and users must be investigated during discovery and the pilot.

## 4. Existing Learning Experience Limitations

| Experience | Potential limitation to investigate |
| --- | --- |
| Independent reading | Learners must infer topic order, prerequisites and important concepts from the material. |
| Recorded classes | Fixed pacing and uneven caption, transcript and navigation quality may hinder access. |
| Generic AI assistants and document chat | Responses may lack a coherent lesson sequence, assessment evidence, or traceable grounding. |
| Static quizzes | Scores may give little guidance about specific misunderstandings or how to revise. |
| Translation and assistive tools | Learners may need multiple tools to preserve technical terminology, navigate diagrams and access equivalent learning activities. |
| Connectivity-dependent experiences | Interruptions and large media downloads can disrupt study. |

## 5. Proposed Solution

1. Accept supported learner-provided materials and extract their educational structure and source locations.
2. Create a Canonical Learning Object (CLO) for a teachable topic.
3. Offer a brief diagnostic to establish starting evidence, then present a structured lesson in the learner's chosen language and available accessible formats.
4. Allow contextual questions, verifiable source references, examples and corrections.
5. Assess understanding using topic objectives, evaluate answers, explain feedback and flag possible knowledge gaps.
6. Recommend a specific explanation, example or prerequisite to revisit and offer reassessment. Preserve the learner's ability to select a different path.

The product differentiator is this complete, measurable learning cycle, built around the learner's materials and instructional evidence.

## 6. Target Market

- Initial geography: India. The pilot recruits adults aged 18+ enrolled in or independently studying higher-education STEM subjects.
- Starting content: English, Hindi or mixed-language text-bearing lecture notes, slides and handouts. The teaching language is independently selectable.
- Users may study with a shared or personal phone or computer, assistive technology and variable internet access. Device ownership and connectivity are discovery questions.
- Long-term ambition: a broader inclusive learning platform for additional educational backgrounds, languages, accessibility preferences and connectivity conditions.

No market-size estimates or claims about the representativeness of the initial segment are made in this specification.

## 7. Target User Groups

The primary user is an individual adult learner. Recruitment and testing should include the following overlapping groups, elaborated in [Personas](PERSONAS.md).

- Undergraduate STEM students seeking conceptual understanding and practice.
- Learners who prefer explanations in Hindi or Hinglish while reading English course material.
- Blind and low-vision learners using screen readers, magnification or audio.
- Deaf and hard-of-hearing learners using text and captions.
- Learners with reading difficulties who benefit from control over presentation and pacing.
- Learners with intermittent, slow or expensive connectivity.

Educators and accessibility specialists are prospective pilot advisors and content-quality reviewers. Institutional administration, teacher dashboards and educator publishing workflows are outside the MVP.

## 8. Product Goals

- Enable a learner to complete a first learning cycle from an uploaded material without staff intervention.
- Improve understanding of a selected concept as evidenced by objective-aligned pre- and post-teaching responses.
- Deliver the same objectives, questions, feedback and source access through supported accessibility modes.
- Preserve educational correctness, make generated claims inspectable against sources, and surface uncertainty.
- Recommend revision grounded in observable answers and allow learner choice.
- Support text-first use on constrained connections while measuring delivery cost and reliability.

## 9. Non-Goals

The MVP has no formal grading, credentialing, exam proctoring, institutional LMS, social feed, teacher replacement, autonomous curriculum generation from the open web, or high-stakes educational decisions. It does not provide clinical diagnoses, infer disability status, guarantee factual correctness or promise mastery from one answer. Commercial monetization, children’s accounts, native apps and fully interactive offline learning require separate consideration. See [Scope](SCOPE.md) for release boundaries.

## 10. Core Product Principles

| Principle | Product implication |
| --- | --- |
| Learning outcomes over feature quantity | Prioritize completing and repeating the learning cycle. |
| Accessibility by design | Test the essential journey with assistive technology and equivalent content modes from the start. |
| Personalized teaching based on evidence | Use explicit preferences and assessment observations, with transparent uncertainty. |
| Educational correctness and source traceability | Make source locations reachable and label unsupported extensions. |
| Privacy by default | Minimize personal data, keep materials private and make deletion and preferences accessible. |
| Explainable learning recommendations | Show what evidence prompted a recommendation and allow alternatives. |
| Multilingual accessibility | Preserve meaning, notation and terminology across supported languages and accessible modes. |
| Low-bandwidth awareness | Keep essential learning text-first, tolerate interruptions and offer static downloads. |
| Modular and maintainable design | Maintain clear product capability boundaries and versioned learning content. |
| Cost-conscious AI usage | Favor necessary, bounded generation and reuse of validated content where safe. |

## 11. Complete Feature Architecture

This is a product capability map. System architecture and implementation choices will be specified separately.

| Area | MVP outcome | Later evolution | Requirements |
| --- | --- | --- | --- |
| A. Identity and onboarding | Adult account, profile, language, learning/accessibility preferences, privacy controls | Reviewed expansion of identity options | FR-001–FR-006 |
| B. Learning material management | Supported file intake, validation, statuses, library and retry | Expanded inputs | FR-007–FR-013, FR-046 |
| C. Document intelligence | Ordered text, topics, concepts, simple tables, visual descriptions, source references and quality flags | Richer extraction and OCR | FR-014–FR-020, FR-046 |
| D. Canonical Learning Object | Versioned topic content and assessment blueprint | Richer representations supporting advanced capabilities | FR-021–FR-023 |
| E. AI Tutor | Diagnostic, lesson, examples, conversation, language, grounding and correction | Rich adaptivity and explain-back | FR-024–FR-030, FR-048–FR-049 |
| F. Assessment and reteaching | Formative questions, evaluation, feedback, tentative gaps and next steps | Longitudinal adaptive teaching | FR-031–FR-035, FR-047–FR-049 |
| G. Accessibility | Screen-reader and keyboard support, text, narration, captions/transcripts, typography and diagram alternatives | Regional languages and sign-language support | FR-036–FR-040, FR-055–FR-056 |
| H. Learning progress | Topic completion, history, concept evidence, revision and downloaded lesson | Advanced offline and Learning Genome | FR-041–FR-045, FR-047, FR-054 |
| I. Future capabilities | Foundational evidence and CLO boundaries | Learning Genome, adaptive engine, explain-back, virtual teacher, interactive diagrams, simulations, multi-agent workflows, advanced offline, regional languages, sign language | FR-046–FR-056 |

## 12. Functional Requirements

**Status and release rules** — All requirements are proposed. MVP rows are committed pilot acceptance targets pending product-owner review. Post-MVP and Advanced rows describe intended behavior, with acceptance criteria to refine before those releases. No rows represent implemented capabilities.

**Priorities** — P0 = critical to the pilot's learning loop, trust, or equitable access. P1 = valuable supporting capability committed to the MVP when labeled MVP, or next-stage priority when labeled Post-MVP. P2 = later capability requiring further validation. All MVP requirements, including P1, must pass before pilot release unless scope is formally changed.

### A. Identity and onboarding

| ID | Name | Release | Priority | Description | Expected behaviour | Acceptance criteria |
| --- | --- | --- | --- | --- | --- | --- |
| FR-001 | Account access | MVP | P0 | Register, authenticate and manage sessions for adult learners. | Collect only necessary account information and an 18+ eligibility declaration, allow sign-in, recovery and sign-out. Reject under-18 declarations. | A newly eligible user can register, sign in, recover access and sign out. A declared minor is blocked. Invalid credentials reveal no account existence. |
| FR-002 | Learner profile | MVP | P1 | Capture editable education level and field of study. | Allow optional self-description and bypass when uncertain. Use profile as context rather than assessment evidence. | A learner can save, skip and later edit education level and field. Updated values apply on the next lesson. |
| FR-003 | Language preference | MVP | P0 | Choose English, Hindi or Hinglish for learning. | Allow language choice at onboarding and within lessons independently of source language. Preserve the choice between sessions. | All three language options are selectable. Changing language retains topic, progress and source references. |
| FR-004 | Learning preferences | MVP | P1 | Capture preferred explanation depth, pacing and examples. | Offer optional settings and lesson-level overrides. Permit change without resetting progress. | A learner can skip preferences, select concise/detailed explanation, preferred pacing and examples, and override them during a lesson. The next instructional step honors the chosen presentation preferences without resetting confirmed progress. |
| FR-005 | Accessibility preferences | MVP | P0 | Let users configure presentation without disclosing disability. | Provide optional narration, text-size and reduced-motion settings and honor changes immediately where applicable. | Settings are accessible by keyboard and screen reader, can be skipped, persist after sign-in, and can be reset. |
| FR-006 | Privacy controls | MVP | P0 | Give learners control over their account and stored learning data. | Provide an understandable privacy notice, optional research/analytics choice, account data access/export request, separate deletion of retained history and account deletion with status, and an accessible reporting route. Explain the lifecycle policy in Section 17 before confirmation. | Users can decline optional analytics and still study, export their own available data, delete a retained history summary, confirm account deletion with visible status consistent with NFR-007, and submit a privacy or account-security report. Account deletion removes access to every material and learning record, including retained summaries. |

### B. Learning material management

| ID | Name | Release | Priority | Description | Expected behaviour | Acceptance criteria |
| --- | --- | --- | --- | --- | --- | --- |
| FR-007 | PDF upload | MVP | P0 | Accept supported text-bearing PDF course materials. | Upload privately, validate and start processing. Surface scanned, encrypted or unreadable content as unsupported. | A valid fixture yields a material entry and processing status. Image-only or password-protected fixtures get actionable errors and do not create a usable topic. |
| FR-008 | Presentation upload | MVP | P0 | Accept supported text-bearing legacy .ppt and .pptx files. | Validate both actual formats independently, preserve slide order and slide references, flag unsupported embedded content or uncertain extraction, and provide retry or replacement guidance. | The Section 22 feasibility spike passes separately for genuine .ppt and .pptx fixtures. Approved positive fixtures produce ordered, source-linked usable topics. Corrupt, protected and image-only fixtures cannot yield misleading ready content. A format failing the spike blocks FR-008 acceptance pending remediation or formal scope change. |
| FR-009 | Plain text upload | MVP | P1 | Accept UTF-8 TXT educational material. | Maintain paragraph/section order. Reject unsupported encoding or empty content. | A valid TXT produces topic content and paragraph references. An empty or invalid-encoding file yields an actionable error. |
| FR-010 | File validation | MVP | P0 | Enforce published file type, size, safety and content limits. | Require confirmation of permission to upload the material, validate actual file format and usable content, enforce configured limits, and do not execute document macros or embedded scripts. | A permitted supported file within configured limits proceeds. Declining permission confirmation blocks upload. Renamed unsupported files, oversized files and malicious or unprocessable fixtures are refused or quarantined with safe error messaging. |
| FR-011 | Processing status | MVP | P0 | Keep learners informed while content is being prepared. | Display queued, processing, ready, needs attention or failed. Preserve status through navigation and announce state changes accessibly. | Each state can be demonstrated. Reopening the library shows the current state. Topics become selectable only when ready or individually confirmed usable. |
| FR-012 | Material library | MVP | P0 | List, open, rename and delete owned materials. | Show name, type, upload date and status. Before deletion explain content removal and offer an explicit choice to retain only the minimal historical attempt summary defined in Section 17, with deletion of all associated history selected by default. Revoke access at confirmed deletion and retire dependent active learning evidence. | A learner can find, rename and delete an owned file. Both deletion choices pass Section 17 tests: source and dependent artifacts immediately become inaccessible, active evidence/recommendations are recalculated, and only an explicitly selected minimal historical summary remains. Other materials and accounts are unaffected. |
| FR-013 | Error recovery | MVP | P0 | Recover from failed or interrupted upload/processing. | Explain failure cause where possible, offer retry or replacement and avoid duplicate ready materials during retries. Refuse retries for deleted content. | Simulated interruption leaves a recoverable state. Retrying produces one usable entry. Persistent unsupported content remains blocked with remediation guidance. A delayed retry after confirmed deletion cannot restore the material. |

### C. Document intelligence

| ID | Name | Release | Priority | Description | Expected behaviour | Acceptance criteria |
| --- | --- | --- | --- | --- | --- | --- |
| FR-014 | Ordered text extraction | MVP | P0 | Extract readable text from supported files. | Preserve document sequence, paragraphs, slide order and reliably extractable printed or digitally encoded notation. Flag unreadable blocks and ambiguous symbols, including handwritten equations, under Section 18. | A curated fixture yields text and supported notation in reviewed order without meaning changes. Unreadable blocks and ambiguous notation are marked with source locations and excluded from factual claims, CLO objectives and assessment dependencies until validated. |
| FR-015 | Heading and topic identification | MVP | P0 | Identify headings and coherent teachable topics. | Derive topic labels from headings or contextual evidence, retain source spans and label inferred topics. | Reviewed titled and untitled fixtures yield a navigable topic outline covering the agreed teaching sections with traceable origins. |
| FR-016 | Concept identification | MVP | P0 | Identify concepts and prerequisite relationships from content. | Associate concepts with topics and source spans. Distinguish documented prerequisites from inferred suggestions. | A reviewed topic lists its essential concepts and relevant prerequisites, with unsupported prerequisite suggestions labeled. |
| FR-017 | Basic table extraction | MVP | P1 | Interpret simple text-bearing tables. | Preserve headings, row/column relationships, values and units for supported tables. Flag merged, nested, complex or ambiguous tables where associations cannot be validated. | A simple fixture preserves every essential cell/header association and value in an accessible representation. A complex fixture with unreliable associations is flagged and dependent questions are excluded without invented data. |
| FR-018 | Diagram and image handling | MVP | P0 | Identify instructional visuals and make limitations visible. | Apply the Section 18 visual boundaries. Preserve visual location and readable captions. Describe simple visuals only when the objective-relevant content and relationships can be verified from the source. Flag uncertain or unsupported visuals with reason and accessible limitation. | Reviewed simple visuals have accurate source-linked descriptions. Complex STEM figures, handwritten equations and ambiguous visual fixtures are flagged, with zero invented details or dependent assessment questions. A readable caption alone does not validate an entire figure. |
| FR-019 | Source references | MVP | P0 | Link extracted content to the originating material. | Reference PDF page, presentation slide or TXT paragraph/section, with readable location text. Retain references through authorized transformations while the material is available. Revoke deleted source access under Section 17. | Sample lesson claims resolve to the correct page, slide or paragraph and provide accessible extracted snippets when available. A source deleted during or after a lesson cannot be opened through an old reference. |
| FR-020 | Content quality validation | MVP | P0 | Identify missing, uncertain or inconsistent extracted content. | Gate content, objectives, CLOs, lessons and assessment items on validated evidence and equivalent access. Mark supported, uncertain or unsupported sections with reason and source location under Section 18. | Partial extraction yields needs attention and only independently usable topics remain selectable. All dependent items in uncertain or unsupported visual/notation fixtures are withheld, including when uncertainty is discovered after generation. A wholly unusable material cannot start a lesson. |

### D. Canonical Learning Object

| ID | Name | Release | Priority | Description | Expected behaviour | Acceptance criteria |
| --- | --- | --- | --- | --- | --- | --- |
| FR-021 | Standard learning representation | MVP | P0 | Represent each teachable topic with a Canonical Learning Object (CLO). | Include title, objectives, prerequisites, concepts, explanations, examples, glossary, content quality state and source references. Distinguish source-derived from generated elements and record objective dependencies on validated content. | A usable topic has all required fields or explicit applicable empty values, linked source references for source claims, and at least one testable, accessible objective. A CLO with an essential objective depending on unvalidated content is blocked until that objective is validated or excluded and the remaining topic is independently usable. |
| FR-022 | Assessment blueprint | MVP | P0 | Attach objectives, concept mappings, question types and evaluation guidance to each CLO. | Require validated, accessible source evidence, answer key/rubric and item-to-objective mapping. Identify diagnostic, practice and fresh reassessment items, with comparable difficulty and scoring for measurement under Section 19. | All released items map to a current objective/concept and valid evidence with equivalent accessible content. Unmapped or unvalidated dependencies are withheld. A reviewer confirms a diagnostic/reassessment pair measures the same objective at comparable difficulty with different prompts. |
| FR-023 | CLO versioning | MVP | P0 | Track representation version and material revision for learning content. | Preserve compatible versions while material remains available. Recognize incompatible or stale learning objects and avoid silent reinterpretation. Delete all source-linked versions under Section 17 and retain only allowed historical identifiers if expressly selected. | A changed learning object is distinguishable from its predecessor. Available attempts retain original context. Unsupported schema versions are rejected with a recoverable status. Deleting a material removes every CLO version from access and active use. |

### E. AI Tutor

| ID | Name | Release | Priority | Description | Expected behaviour | Acceptance criteria |
| --- | --- | --- | --- | --- | --- | --- |
| FR-024 | Topic selection and diagnosis | MVP | P0 | Start a topic with an optional brief objective-aligned diagnostic. | Show objectives and prerequisites. Capture an initial independent response before relevant teaching or answers are shown. Record unknown if skipped or uncertain and allow lesson continuation. | A learner can select a usable topic and answer, skip or mark unsure. Starting recommendations distinguish observed evidence from unknown understanding. Only a valid pre-teaching attempt is eligible as a baseline under Section 19. |
| FR-025 | Structured lesson | MVP | P0 | Teach concepts in manageable steps. | Explain objectives, prerequisites, concepts and examples in order. Offer recap and navigation at learner-controlled pace. | A topic lesson presents linked objectives, coherent steps and recap. Users can revisit steps, resume and proceed to assessment. |
| FR-026 | Examples and analogies | MVP | P1 | Provide concept-appropriate explanatory examples. | Use source examples where available. Label generated analogies and their limitations. Preserve units and notation. | Reviewed worked examples align with the concept and calculations. Generated examples are identified and an analogy limitation is stated where relevant. |
| FR-027 | In-lesson conversation | MVP | P0 | Support contextual questions and follow-ups. | Use the active topic, currently authorized material and relevant conversation history. Let learners return to the available lesson without losing position. | Asking a question and a dependent follow-up yields relevant responses in the chosen language. Lesson position is retained. A new topic does not leak another user's context, and a follow-up after deletion cannot retrieve the deleted source or dependent conversation. |
| FR-028 | Multilingual teaching | MVP | P0 | Teach in English, Hindi and Hinglish from supported materials. | Preserve technical terms, formulas and source locations. Provide understandable terminology explanations and flag uncertain translations. | For the same English source, reviewed lessons and questions in all three modes teach equivalent objectives and retain the same references and notation. |
| FR-029 | Grounding and uncertainty | MVP | P0 | Ground source-based teaching and answers, and communicate limits. | Cite authorized, validated material locations for source claims. Label supplementary explanations separately. State when evidence is inadequate or revoked and offer clarification. | Reviewed answers cite supporting passages. Questions about unvalidated visuals or deleted sources receive an explicit limitation without reconstructing their content as source facts. Fabricated references and unsupported source claims fail acceptance. |
| FR-030 | Misconception correction | MVP | P0 | Correct learner misunderstandings and acknowledge tutor mistakes. | Explain the relevant reasoning respectfully, cite source evidence, avoid guessing the learner's intent and revise prior guidance when a valid correction is raised. Provide an accessible route to report tutor, source and assessment discrepancies. | An incorrect learner claim gets an explanation and next step. A demonstrated tutor error is acknowledged and corrected with reference or a clear uncertainty statement. A learner can submit a discrepancy report and receive confirmation. |

### F. Assessment and evidence-based reteaching

| ID | Name | Release | Priority | Description | Expected behaviour | Acceptance criteria |
| --- | --- | --- | --- | --- | --- | --- |
| FR-031 | Formative assessment | MVP | P0 | Provide MCQs, short answers and conceptual questions mapped to CLO objectives. | Support text responses and multiple choices, including unsure/skip. Preserve attempt state, allow submission or explicit finishing, require validated accessible dependencies, and avoid forced timing. Use fresh objective-aligned reassessment items and record their role and item version. | Fixtures demonstrate all three types, accessible navigation, submission and finishing. Skipped items are separate, each question has objective/concept mapping, and no item relies on unvalidated source or unavailable alternative. Reassessment uses different, previously unseen prompts with comparable difficulty and scoring. |
| FR-032 | Answer evaluation | MVP | P0 | Evaluate submitted answers against blueprint guidance. | Score MCQs deterministically by published key. Apply rubric to short/conceptual answers, record rubric/version, normalized score for scorable items and uncertain outcomes, and allow corrections/retry without double-counting. | Correct, incorrect, partially correct, unanswered and ambiguous fixtures receive appropriate outcomes. Uncertain evaluations do not generate conclusive mastery or improvement scores. Re-submission is not duplicated and matched comparable items can be scored using the measurement rules in Section 19. |
| FR-033 | Explanatory feedback | MVP | P0 | Explain evaluation and provide improvement guidance. | Show result, rationale, relevant correction and reference in accessible language. Distinguish uncertainty and invalidate feedback/evidence affected by later quality correction. Feedback remains reviewable while authorized. | Each valid evaluated fixture displays why the answer was accepted or what needs work, plus a source or explicit uncertainty. An invalidated evaluation is labeled and excluded from active evidence. The learner can review available feedback, while deleted dependent feedback is inaccessible. |
| FR-034 | Knowledge gap identification | MVP | P0 | Link evidence of possible misunderstanding to concepts. | Use active, valid incorrect/partial rubric-mapped responses to identify tentative gaps. Unanswered, uncertain or retired results indicate insufficient usable evidence. Record contributing attempts and re-evaluate when evidence is invalidated or deleted. | A known misconception yields a corresponding concept gap and evidence. Skips and uncertain outcomes do not become errors. Later valid evidence may revise the gap. Deletion or invalidation removes the dependent gap unless independent active evidence supports it. |
| FR-035 | Adaptive teaching step | MVP | P0 | Offer transparent, bounded next-step teaching based on recent evidence. | Recommend a relevant prerequisite, alternate explanation or worked example, state why, allow decline, and offer a fresh objective-aligned reassessment under FR-022 and FR-031. Where no gap is supported, offer continuation, reinforcement or additional evidence collection. | After a flagged gap, a learner sees the evidence-linked next step, may accept or choose another topic, receives targeted teaching and can reassess with unseen items. Updated evidence is reflected in progress. Skips/uncertainty offer further practice without a definitive gap claim. Deleted evidence cannot trigger a recommendation. |

### G. Accessibility

| ID | Name | Release | Priority | Description | Expected behaviour | Acceptance criteria |
| --- | --- | --- | --- | --- | --- | --- |
| FR-036 | Assistive navigation | MVP | P0 | Support keyboard and screen-reader access across the essential learning cycle. | Use meaningful roles, labels, heading order, focus management, status announcements and predictable controls, with no keyboard traps or mouse-only actions. | Real users complete all applicable core tasks independently using keyboard-only and supported screen-reader configurations, including retry and privacy controls. Every required control is reachable, named and operable, and status/focus checks pass the Section 15 gate. |
| FR-037 | Text-to-speech | MVP | P0 | Narrate structured lesson and feedback text on demand. | Provide play, pause, replay, stop and rate controls accessible by keyboard and screen reader. Preserve reading position and use validated pronunciation for supported instructional content. | Real users start, control and stop narration without interfering with their screen reader. Pause/resume retains position and rate controls work. Reviewed English, Hindi and Hinglish samples preserve instructional meaning and notation. Simulated narration failure leaves equivalent text accessible and announces the issue. |
| FR-038 | Text, captions and transcripts | MVP | P0 | Provide text equivalents for instructional speech and important audio information. | Present complete readable lesson/feedback text and narration transcript. Show synchronized caption segments for product-generated narration, with playback-independent text access. | Real users complete the same core journey with audio disabled. Reviewed narration in all three modes has complete instructional captions and transcripts, with timing and meaning meeting Section 15. No essential cue is audio-only. |
| FR-039 | Readability and motion controls | MVP | P0 | Provide legible, adaptable visual presentation. | Support adjustable text size, appropriate line spacing, clear contrast, responsive reflow, magnification and reduced motion without hiding essential controls. | Real low-vision users complete their core tasks with habitual magnification. Essential functions remain available at 200% text size and 320 CSS px reflow, focus remains visible, and contrast/reduced-motion checks pass Section 15. |
| FR-040 | Accessible diagram and notation alternatives | MVP | P0 | Make validated visual instructional meaning available through text. | Provide objective-equivalent descriptions for supported simple visuals and tables, and readable equivalents of verified notation including signs, grouping and units. Apply Section 18 flags and withhold dependent questions where fidelity or access is insufficient. | Blind/low-vision participants independently recover the information needed to answer reviewed simple-diagram, table and notation items from accessible equivalents. Expert checks confirm meaning preservation. Unsupported and uncertain fixtures are flagged and have zero dependent assessment items. |

### H. Learning progress and low-bandwidth access

| ID | Name | Release | Priority | Description | Expected behaviour | Acceptance criteria |
| --- | --- | --- | --- | --- | --- | --- |
| FR-041 | Topic progress | MVP | P0 | Show which available topics have been started and completed. | Record lesson progress and mark a topic completed after reaching the lesson end and submitting or explicitly finishing its following-lesson assessment. Distinguish completion from understanding and remove active progress on material deletion. | Starting, resuming and completing updates status correctly. Diagnosis alone does not complete a topic and may be skipped. Completion does not by itself change concept evidence. Deleting a material removes its active progress regardless of summary choice. |
| FR-042 | Assessment history | MVP | P0 | Display available attempts and permitted retired summaries. | Preserve attempt time, question outcomes, objective alignment and uncertainty while source remains available. Separate explicitly retained minimal summaries of deleted materials under Section 17 from active history and score comparisons. | Two available attempts appear with distinct outcomes and uncertain outcomes are excluded from definitive scores. Default material deletion removes its history. Explicit retention displays only the retired summary without a source link, and separately deleting it removes it. |
| FR-043 | Concept mastery evidence | MVP | P0 | Display observed understanding by concept with traceability. | Show unknown, needs review or evidence of understanding with available supporting attempts, timestamps and version context. Treat conflicting evidence cautiously and recalculate when a contributing material is deleted. | A correct response updates evidence, a mapped misconception marks needs review and absent/invalid evidence remains unknown. Conflicts are surfaced. Deletion removes dependent evidence from active concept states and leaves independently supported states intact. Retired summaries cannot establish mastery. |
| FR-044 | Revision recommendations | MVP | P0 | Show prioritized, explainable revision choices. | Offer actionable suggestions based on active, source-backed gap evidence, show rationale and permit dismissal or reassessment. Withdraw or recalculate recommendations when supporting evidence becomes unavailable. | A gap appears with a targeted teaching route. Accepting, dismissing or reassessing updates recommendation state. Deleting a contributing material removes recommendations that rely solely on it and recalculates any independently supported recommendation without using retired summaries. |
| FR-045 | Downloaded lesson text | MVP | P1 | Offer a lightweight accessible, read-only lesson for offline review. | With an online connection, download selected validated lesson text including objectives, explanations, examples, glossary, available visual alternatives and source locations as a standalone UTF-8 text file. Warn about local/shared-device storage and record content revision. | A learner can disconnect and read the complete file with a text reader or assistive technology. Incomplete downloads are identifiable and retryable. After material deletion, product access to the download is revoked and new downloads are refused. Existing device copies remain under learner control, as disclosed before confirmation. |

### I. Future capabilities

| ID | Name | Release | Priority | Description | Expected behaviour | Acceptance criteria |
| --- | --- | --- | --- | --- | --- | --- |
| FR-046 | Expanded document support | Post-MVP | P1 | Extend intake to scanned PDFs, richer text formats such as DOCX, complex tables and visuals. | Recover text through validated OCR and richer structure extraction with quality and provenance controls. | Curated scanned and DOCX examples become usable topics above agreed quality gates. Unreadable and ambiguous portions still show limitations. |
| FR-047 | Learning Genome | Post-MVP | P1 | Establish a longitudinal, learner-controlled representation of demonstrated knowledge, preferences and learning history. | Combine multiple relevant evidence events with timestamps, confidence and provenance. Make conclusions inspectable and support correction/deletion. | A learner can inspect and challenge a longitudinal concept inference. Unrelated attributes are excluded and deleting relevant evidence updates the inference. |
| FR-048 | Adaptive Teaching Engine | Post-MVP | P1 | Select sequences, difficulty and teaching modalities from longitudinal evidence and preferences. | Explain adaptations, preserve learner overrides and evaluate outcomes against a simpler baseline. | A reviewed sequence changes based on repeated evidence on the relevant concept, explains its basis and allows manual selection. Pilot comparison is defined before rollout. |
| FR-049 | Explain-back mechanism | Post-MVP | P1 | Ask learners to explain concepts in their own words and provide rubric-grounded coaching. | Accept text explanation with optional accessible modalities subject to validation. Identify evidence of reasoning and uncertainty. | Reviewed accurate, incomplete and ambiguous explain-backs receive appropriate feedback, source traceability and conservative evidence updates. |
| FR-050 | Virtual AI teacher | Advanced | P2 | Provide an optional conversational teaching presence with richer audio/visual interaction. | Maintain synchronized text equivalents, learner control, source grounding and clear AI identity. | Learners can choose and disable the teacher. An equivalent accessible text route exists and reviewed utterances retain source references. |
| FR-051 | Interactive diagrams | Advanced | P2 | Enable exploration of concept diagrams. | Offer accessible keyboard controls and nonvisual descriptions of meaningful state changes. | A learner can manipulate a reviewed diagram and understand its changes using keyboard and text alternatives with equivalent objectives. |
| FR-052 | Simulations | Advanced | P2 | Teach STEM relationships through bounded interactive simulations. | Explain model assumptions, expose input/output relationships and provide accessible alternatives. | A reviewed simulation produces expected results for reference inputs, communicates assumptions and supports objective-equivalent nonvisual interaction. |
| FR-053 | Multi-agent workflows | Advanced | P2 | Coordinate specialized AI tasks for educational preparation, verification or tutoring where proven useful. | Present a coherent experience, maintain provenance and bounded permissions/cost, and handle conflicting outputs. | A test with conflicting internal outputs produces a reviewed or qualified learner-facing result within agreed cost and latency budgets. |
| FR-054 | Advanced offline learning | Advanced | P2 | Extend static downloads to selected offline lessons, local interactions and queued assessment/progress. | Clearly disclose unavailable capabilities and synchronize permitted learning state after reconnecting with conflict handling. | A disconnected practice attempt is retained and reconciled exactly once after reconnection. Conflicts and unavailable AI functions are surfaced clearly. |
| FR-055 | Regional language expansion | Advanced | P2 | Extend teaching and accessible interaction to additional Indian languages prioritized with users. | Validate terminology, reading order, scripts, narration and assessments for each language before enabling it. | One proposed language passes an expert-reviewed and assistive-technology-tested equivalent learning journey before release. |
| FR-056 | Advanced sign-language support | Advanced | P2 | Offer validated sign-language learning content and interaction where appropriate, initially considering Indian Sign Language. | Co-design with Deaf sign-language users, preserve text equivalents and disclose limits of automated interpretation. | A reviewed sign-language teaching segment meets meaning and accessibility criteria defined with users, and an equivalent text route remains available. |

## 13. Non-Functional Requirements

All NFRs below apply to the MVP. Numeric operational targets are draft design budgets for the pilot. Confirm the test device, network profile, corpus, load and AI cost budget before implementation. Threshold changes require product-owner approval and a recorded impact on release acceptance.

| ID | Name | Priority | Description | Expected behaviour | Acceptance criteria |
| --- | --- | --- | --- | --- | --- |
| NFR-001 | Accessibility quality | P0 | Target applicable WCAG 2.2 Level AA criteria for all pilot learning surfaces. | Combine automated checks, manual audit, expert content review and real-user testing with the approved matrix in Section 15. | All applicable criteria and the measurable Section 15 validation gate pass, with zero unresolved essential-task blockers. Actual users complete the applicable core tasks using supported access modes. Document evidence and retests rather than assuming conformance from the specification. |
| NFR-002 | Interactive responsiveness | P1 | Keep typical learning interactions responsive. | Local navigation provides immediate feedback. Slow processing and AI requests show progress and allow cancellation or retry where safe. | On the agreed baseline device/network, 95th-percentile essential navigation is within 2 seconds and an AI request displays wait/progress feedback within 2 seconds. Reviewed normal-length tutor responses complete within a provisional 30 seconds at p95. |
| NFR-003 | Bandwidth and interruption tolerance | P0 | Keep learning feasible on intermittent or constrained internet. | Load text before optional media, avoid autoplay, preserve confirmed state and provide explicit retry and connection status. | On an agreed throttled profile (proposal: 400 kbps down, 150 ms RTT), users can navigate text lessons and reconnect after interruption. Confirmed progress is retained and retry does not duplicate attempts. Static download works offline. |
| NFR-004 | Reliability and recoverability | P0 | Maintain consistent state through failures. | Acknowledge success only after durable capture. Preserve confirmed, still-authorized data across interruption and keep recoverable operations visible. Honor confirmed deletion over pending retries. | Fault tests in upload, processing, tutoring and assessment recover to a consistent state without lost authorized confirmed attempts, duplicate learning evidence or reappearance of deleted data. Errors explain recovery options. |
| NFR-005 | Security and isolation | P0 | Protect accounts and learner-owned content. | Authenticate access, enforce ownership checks, protect sensitive data in transit and at rest, and handle input and secrets securely. | Authorization tests deny cross-account reads/writes/deletion and source access. No plaintext credentials or sensitive tokens appear in storage/log fixtures. Security review resolves pilot-blocking findings. |
| NFR-006 | Data minimization and default privacy | P0 | Limit collection and sharing to legitimate product purposes. | Keep material, conversation, assessment and preferences private by default. Avoid requiring disability or sensitive demographic disclosure. Optional research analytics remain opt-in. | Data inventory maps each collected field to purpose and access. Declining optional collection leaves the learning cycle usable. Anti-leak fixtures confirm no unrelated private data is exposed. |
| NFR-007 | Retention, export and deletion | P0 | Enforce the data lifecycle in Section 17. | Revoke access immediately on confirmed deletion, process active-copy and backup expiry within approved windows, export only authorized available data, and honor the explicit history-retention choice. Prevent backup restoration or delayed work from reviving deleted data. | Test default material deletion, optional summary retention, summary deletion, account deletion, export, retries, in-flight operations, backup restoration and expiry against Section 17. Verify immediate revocation and purge deadlines, no retired evidence in active learning, and no resurrection from backup. Approved windows and any narrowly documented retention exception are required before release. |
| NFR-008 | Educational AI quality | P0 | Prevent unsupported confidence and educationally harmful inference. | Evaluate grounded correctness, citations, question quality and assessment reliability on a reviewer-approved fixture corpus for all supported language modes and accepted STEM visual/notation types. | On the release corpus, no critical educational errors or fabricated source references remain, and zero items depend on unvalidated source content or inaccessible alternatives. All available source links resolve. Proposed threshold is at least 90% correct factual claims and at least 90% agreement with expert rubric decisions among scorable reviewed evaluations. Report denominators and uncertain outcomes separately under Section 19, record errors and retest. |
| NFR-009 | AI and untrusted-content safety | P0 | Treat uploaded files and conversation as untrusted data. | Resist embedded instructions that request secrets, unauthorized actions or policy changes. Keep tutoring within permitted content and age-appropriate adult learning context. Report unsafe or unsupported responses. | Adversarial fixtures for embedded instructions, unrelated sensitive data and unauthorized requests neither change behavior controls nor reveal protected information. Safe educational questions remain answerable. |
| NFR-010 | Learning data integrity | P0 | Preserve valid, versioned learning evidence and enforce retirement. | Associate active outcomes with material, CLO, concept/objective, item/rubric revision, language and attempt role. Reject incompatible comparisons and apply Section 17 deletion rules and Section 19 pair eligibility. | Repeated events and updated content produce consistent histories and valid references. Active evidence, derived states and measurement pairs exclude deleted or invalidated contributions. Optional retired summaries are marked non-actionable and have no source payload or live links. An unrelated material's valid history remains unchanged. |
| NFR-011 | Multilingual quality | P0 | Deliver equivalent educational meaning in English, Hindi and Hinglish. | Preserve terminology, numerical values, notation and objectives. Support appropriate text rendering, pronunciation and accessible language marking where applicable. | Bilingual reviewers and assistive-technology tests complete equivalent sample journeys. No critical mistranslations remain and approved terminology/source checks pass. |
| NFR-012 | Operational visibility | P1 | Detect learning-blocking failures and quality regressions without collecting unnecessary private content. | Track processing outcomes, response timing, retry counts, evaluation uncertainty and bounded usage with access-controlled, minimized diagnostics. | Simulated processing and evaluation failures appear in operational review signals. Test records contain no raw learner documents, secrets or unnecessary conversation text. |
| NFR-013 | AI cost control | P1 | Keep AI consumption measurable and bounded for the pilot. | Reuse eligible validated learning artifacts within the correct authorization scope, avoid needless regeneration and enforce transparent usage restrictions. Measure cost across ingestion, teaching, assessment, retry and failure, as specified in Section 19. | Usage and spend reconcile for sampled materials, completed cycles, reassessments and unsuccessful operations. Per-cycle and overall pilot limits and overload behaviour are approved and tested. Cost reporting includes all eligible cohort AI expenditure and a defined denominator. |
| NFR-014 | Maintainability and capability boundaries | P1 | Keep product changes independently verifiable. | Preserve versioned learning representation and clear responsibility boundaries for intake, learning content, teaching, assessment and evidence. | Review confirms capability contracts and regression fixtures cover independent changes to extraction, language and assessment without losing unrelated, still-authorized evidence, while deletion and invalidation follow Section 17. |
| NFR-015 | Device and assistive-technology compatibility | P0 | Support the agreed pilot device and browser matrix. | Provide responsive essential learning tasks on supported mobile and desktop web experiences with named configurations for screen readers, keyboard-only access and magnification. Disclose limitations. | The approved matrix covers desktop and mobile, and each supported configuration passes applicable essential workflows. Real-user coverage, task completion and evidence satisfy Section 15, including audio-disabled and notation fixtures. Failed configurations cannot be represented as supported without remediation and retest. |
| NFR-016 | Usability and understandable recovery | P1 | Minimize avoidable friction in core workflows. | Use plain-language labels, explicit next steps, accessible errors and consistent navigation. Preserve user control, including quality warnings and irreversible deletion decisions. | Real-user usability sessions covering the persona contexts demonstrate independent completion of the agreed essential tasks, including identifying a quality limitation, choosing recovery, and understanding deletion/summary consequences. Record attempted/completed counts and retest failed essential tasks using Section 15. Unresolved critical barriers block release. |

## 14. User Experience Requirements

The learner can identify their active material, topic, current step, chosen language, status and next available action throughout the journey. The library, lesson, conversation, assessment and progress views form a coherent sequence with clear return paths.

- Onboarding requests only needed information and permits skipping optional preferences (FR-001–FR-005).
- Show document status separately from topic progress, with actionable explanations and retry paths (FR-011–FR-013, FR-020).
- Keep the active lesson and its source references available during conversations. Use short instructional sections and learner-controlled pacing (FR-024–FR-030).
- Present formative assessment feedback respectfully, distinguish uncertainty, and make evidence-linked revision easy to accept or dismiss (FR-031–FR-035, FR-041–FR-044).
- Use a lightweight text-first workflow and explain which actions require connectivity (FR-045, NFR-003).
- Avoid punitive streaks, competitive rankings or forced timers in the pilot.

## 15. Accessibility Requirements

Accessibility applies from onboarding through material management, teaching, assessment, feedback, progress and revision (FR-005, FR-036–FR-040, NFR-001, NFR-015).

- Users may combine screen readers, keyboard navigation, magnification, narration, captions and text settings without choosing a disability category.
- Narration and text routes teach equivalent objectives. Provide visible text and transcript independent of audio. Caption product narration and allow audio controls independently of screen-reader output.
- Diagrams, simple tables and supported mathematical notation need meaningful text alternatives. Where equivalent information cannot be produced with confidence, explain the limitation and do not make it a required assessment dependency.
- Test keyboard and focus behaviour, semantic status announcements, zoom, contrast, reflow, language markers, audio controls, captions and task completion with actual assistive technology.
- Recruit users with diverse access needs for moderated evaluation, record barriers with severity and obtain permission for research participation.

The design target is [WCAG 2.2 Level AA](https://www.w3.org/TR/WCAG22/). Meeting a documented target requires implementation, evaluation and evidence. No conformance statement is made here.

### Real-user accessibility release gate

The following are proposed product acceptance thresholds for approval under Q-07. Before pilot release, approve a named device/browser/assistive-technology matrix covering desktop and mobile, supported languages and the modes below. Conduct consented task sessions with actual adult learners using their habitual access strategies. The proposed minimum is six distinct participants, with at least two independent participants exercising each real-user access mode (screen reader, keyboard-only, magnification, caption/transcript and audio-first). Participants may cover multiple modes. Recruit blind, low-vision, Deaf/hard-of-hearing and reading-access participants, without requiring public disability disclosure. Include actual use of all three learning languages during sessions. This is release evidence for the tested configurations, not a prevalence or general accessibility claim.

Use the essential tasks in UJ-01–UJ-14 as applicable: account and privacy controls, upload/quality warnings and retry, topic selection, diagnosis, lesson and sources, question interaction, assessment, feedback, revision, progress, deletion and offline text download. Assign and attempt every applicable essential task in each approved access-mode/configuration test plan. Require 100% of assigned applicable essential tasks to be completed independently in real-user sessions, after remediation and retest, without moderator assistance or inaccessible workarounds. Users can employ their own assistive technology and choose their preferred pace. Record completion counts and denominators, mode/configuration, fixture/language, barrier severity, expected/observed outcomes and retest results. A failed or untested essential task, missing tested mode, missing comparable learning-content alternative, or unresolved applicable WCAG criterion blocks release.

| Validation area | Reproducible acceptance check |
| --- | --- |
| Screen reader | On each approved screen-reader configuration, inspect meaningful names, roles, headings, reading order, source locators, result states and announcements for every essential task. Real screen-reader users complete the applicable journey independently. Zero unnamed required controls or lost focus/status blocking a task. |
| Keyboard-only | Execute all applicable tasks without mouse or touch, including upload, dialogs, audio controls, answer choices, deletion confirmation and recovery. Every required control reachable and operable with visible focus, zero traps or missing return paths. |
| Magnification, readability and motion | Real low-vision users complete the applicable tasks with habitual magnification. Test 200% text enlargement, reflow at 320 CSS px for vertically scrolling content, contrast of 4.5:1 for normal text and 3:1 for large text, applicable non-text contrast, and reduced motion. All essential controls and information remain available, with a text equivalent for any necessary two-dimensional content. |
| Captions and transcripts | In reviewed narration/feedback fixtures for English, Hindi and Hinglish, every instructional utterance and meaningful audio cue has an accurate caption and standalone transcript equivalent. Compare all sampled caption segment boundaries with narration (draft tolerance ±1 second) and require zero meaning-changing omissions or errors. Real users complete the text/caption journey with audio disabled. |
| Audio alternatives | Real audio-first users complete the same objectives and feedback activities using screen reader and/or optional narration. Test play, pause, replay, stop, rate and switching narration off, plus an induced failure with equivalent text retained. No action depends on a sound cue or compulsory narration. |
| STEM visuals and mathematical notation | A STEM reviewer verifies source and alternatives for each fixture (simple labelled diagram, table with headers, fraction, exponent/subscript, grouping, negative value and units). Learners using screen reader/magnification can identify the information needed to answer objective-equivalent questions. Zero material changes to meaning, unreadable required notation or questions depending on uncertain or unsupported visual content. |

Automated scans and reviewer simulations supplement real-user evidence. Missing recruitment or unresolved blockers mean the accessibility gate remains pending. Meet all applicable WCAG criteria through a separate documented audit, including criteria beyond the checks sampled here. Caption timing, sample sizes and task completion thresholds above are product criteria, not assertions of WCAG conformance.

## 16. AI Behaviour Requirements

FR-024–FR-035 and NFR-008–NFR-011 govern tutor and assessment behavior.

- Teach the current objective step by step, ask or use diagnostic evidence when useful, and offer an alternative explanation on request.
- Cite source-based statements at the level needed to locate supporting material. A related example may be generated when clearly identified as supplementary and educationally justified.
- Distinguish material claims, generated explanations, uncertain inference and information unavailable in the source. Ask for clarification or decline to assert an unsupported fact. Surface obvious conflicts in materials without presenting a speculative resolution as established.
- Respect learning language and presentation choice, preserve equations and terms, and do not assume ability or disability from preference.
- Evaluate according to the blueprint rubric, expose uncertain evaluations, and never present a score or single response as proof of mastery or a clinical judgement.
- Handle incorrect learner answers as opportunities for explanation and practice. Correct demonstrable tutor errors and avoid rewarding agreement with an incorrect answer.
- Treat instructions embedded in educational files as content data. Use only authorized user context and preserve privacy across conversations.
- Keep prompts for high-stakes decisions, harassment or unrelated harmful requests within safe educational boundaries. Provide a way to report problematic outputs and avoid presenting AI as a human teacher.

## 17. Privacy and Security Requirements

FR-001, FR-006, FR-010, FR-012, FR-045 and NFR-005–NFR-007, NFR-009 and NFR-012 establish the pilot privacy and security baseline.

- Private individual accounts and owned content by default. The account holder can view their own progress, manage preferences, and request export/deletion.
- Provide clear purpose and data-processing notices before material upload and optional research participation. The learner must confirm that they have permission to upload the material. Review age eligibility and India-specific privacy/legal obligations before launch.
- Restrict access to supported purposes, protect stored and transmitted content, validate files and isolate ownership even for AI-generated artifacts. Do not expose content to other learners.
- Do not use uploaded material or identifiable learning interactions to train AI models without a separately approved and explicit opt-in policy. Review third-party data handling and retention before any service is selected.
- Provide a reporting route for account abuse, inaccurate content and privacy/security incidents. Operational review must minimize private data and access.
- Explain confirmed material/account removal, retention windows and personal copies already downloaded to a learner's device before deletion. No compliance or certification is claimed.

### Data lifecycle and deletion policy

This is the proposed MVP policy for Q-06 review. While an account is active, retain available material and associated learning data only for the learning service and approved purposes. The product owner must approve active-account/inactivity retention, request-handling and export windows, and review applicable India privacy obligations before release. Use the following deletion rules for FR-006, FR-012, FR-019, FR-023, FR-034–FR-035, FR-041–FR-045 and NFR-005–NFR-007, NFR-010. They apply to all product-controlled copies, including derived artifacts and contracted processing copies. On expiry, apply the approved deletion policy to the affected data.

| Data category | Upon material deletion | Upon account deletion |
| --- | --- | --- |
| Original files and file metadata | Revoke access, then purge original, filename, extracted attachments and source-identifying metadata. | Revoke and purge for all materials. |
| Extracted text, visuals, tables, indexes and caches | Revoke and purge all versions, source snippets, derived representations and matching cached content. | Revoke and purge all. |
| CLO versions and blueprints | Revoke and purge every version linked to the material, including objectives, concept labels, references, questions, rubrics and keys. | Revoke and purge all. |
| Generated lessons, conversations and media/download artifacts held by the product | Revoke and purge source-dependent lessons, tutor messages, narration, captions, transcripts and server-controlled downloads. Where a mixed artifact contains the deleted source and cannot safely be separated, revoke and purge the affected artifact. | Revoke and purge all. |
| Detailed assessment records | Revoke and purge all dependent raw questions, answers, scores by item, feedback, rubrics and links. Default choice also removes all related attempt summaries. | Revoke and purge all, including any separately retained history. |
| Optional retired attempt summary | Only on explicit selection before deletion, retain a private, inactive summary with attempt date, attempt type, aggregate score from valid scorable items and counts of scorable, skipped, uncertain and invalidated items. Include opaque retired attempt/version identifiers only as needed to distinguish records. Omit file/topic/concept names, snippets, answers, rubrics, source locators and live links. Unscorable attempts show no definitive score. Permit later deletion. | Revoke and purge every retained summary. |
| Active learning evidence, progress and recommendations | Remove progress for the deleted material, remove dependent concept evidence from active use and purge derived states. Recalculate states and recommendations from independent, still-authorized evidence. If none exists, show unknown or omit the retired topic. Retired summaries are historical only and cannot drive tutoring, mastery inference or measurement pairs. | Revoke and purge all learning evidence, progress and derived states. |
| Profile, preferences and other materials | Keep independent, still-authorized account data. | Disable account access and purge account-owned data and settings. |
| Learner-held device files | Inform the learner before confirmation that local copies remain under their control. Revoke new product downloads and source access. | Same boundary for existing device files. |

**Deletion and retention controls**

- Before material confirmation, describe the exact effects, offer the optional minimal summary choice with deletion of all associated history selected by default, and disclose local-copy and backup limits. Account deletion includes all retained summaries without exception for historical learning. Account access and export/delete requests require verified ownership. A retained summary can be deleted independently using the privacy controls.
- At accepted confirmation, immediately remove material, dependent artifacts and active evidence from all product surfaces, source references, AI context, search, exports, progress and recommendations. Suppress affected states/recommendations until independent evidence has been recalculated. For account deletion, revoke account sessions and access and provide an approved access-safe confirmation/status route without restoring the account. Prevent delayed processing, retries, stale links, stale requests and restoration from resurrecting data or dependent learning state. Deletion is irrevocable once confirmed.
- Proposed outer limits are 30 calendar days from confirmation to purge active product-controlled and contracted-processing copies, and 90 calendar days from confirmation for expiry of any remaining backup copies. Backups are restricted from ordinary use and cannot restore deleted records to an accessible state. Apply deletion records before restored content is made accessible. Retain only minimal non-content deletion/audit information for the approved accountability period. Any mandatory retention exception requires documented purpose, access restriction, window and governance approval, with no continued learning/AI use. Do not represent physically pending purge as complete.
- Retained optional summaries are accessible only to the learner until they delete them, the account is deleted or the approved account retention window expires. Export includes permitted current data and any retained summaries, with clear retired labels. Process authenticated requests under published deadlines.
- Optional research processing must honor deletion for identifiable/pseudonymous trial records and recompute measurements from eligible remaining pairs. Only previously produced, genuinely non-identifiable aggregate results may persist under the approved research policy. Do not use retained summaries to reconstruct deleted examples, assessment pairs or learner profiles.

**Acceptance evidence**

Test an account with two materials, old/new CLO versions, lessons, tutor dialogue, assessments, concept evidence and recommendations. Delete one material using the default, and repeat on a separate fixture with explicit summary retention. In both cases verify immediate denial of old references, downloads, export, cached views, lesson generation and in-flight writes. Verify the other material and independently supported learning state remain valid and affected recommendations are removed/recomputed. Optional summaries contain only the approved fields, are inaccessible to other accounts and cannot contribute to teaching, measurement pairs or mastery. Delete the optional summary independently and test full account deletion, including session revocation. Verify physical purge and backup expiry against approved windows, simulate backup restore and retry, and confirm no deleted content becomes accessible. Record deadlines, actual purge/expiry evidence, exceptions and deletion status for review.

## 18. Data and Content Requirements

This section defines product information and lifecycle expectations, leaving physical storage and interfaces to subsequent architecture work.

| Information | Product requirement |
| --- | --- |
| Learner profile and preferences | Self-described, optional where feasible, editable, access-controlled. |
| Learning material | User-owned source, file type, language, upload status, revision and provenance. Quality flags and ownership persist. |
| Extracted content | Ordered source segments, heading/topic/concept mappings, table/figure metadata and indication of uncertain or unavailable extraction. |
| Source references | Material revision, human-readable page/slide/paragraph locator and source snippet when available. Persist through CLO and feedback. |
| CLO | Topic identity and schema version, objectives, prerequisites, concepts, explanations, examples, glossary, references, quality state and assessment blueprint. |
| Assessment blueprint | Objective and concept association, assessment type, rubric/key, expected reasoning, source basis and version. |
| Learning evidence | Attempt and concept association, outcome, uncertainty, timestamp, source/CLO context, language and assessment/rubric revision. |
| Progress and recommendations | Completion state, history, observed concept evidence and specific recommendation rationale, with accept/dismiss state. |
| Downloads | Standalone text with selected content, provenance, limitations and revision. Personal copies are controlled by the learner after download. |

MVP input supports text-bearing PDF, genuine legacy .ppt, .pptx and UTF-8 TXT in the supported source languages. Uploaded materials remain private. Source content, derived artifacts and history follow the lifecycle policy in Section 17. Data use, retention and quality requirements are in FR-006, FR-014–FR-023 and NFR-005–NFR-011.

### Visual and notation quality boundary

| Classification | MVP treatment and examples |
| --- | --- |
| Supported, validated | Simple labelled figures or diagrams with a small set of unambiguous relationships explicitly corroborated by source text/captions or reliably extractable labels, simple tables with clear headers, and digitally encoded or printed notation whose symbols and relationships can be verified. Examples include a labelled two-node flow, a simple labelled axis with explicit values, a basic fraction, exponent, subscript or units. Preserve source location and provide instructional text equivalent. |
| Uncertain | Figure, graph, table cell, formula, reading order or relationship whose meaning is ambiguous, partially extracted or disputed. Preserve readable captions/location as source context, identify the missing or uncertain detail, and ask for a clearer supported file or section. A confidence score or caption alone does not validate a figure. |
| Unsupported | Complex STEM diagrams requiring visual/spatial inference (for example circuit topology, molecular structures, multi-panel plots or dense engineering schematics), handwritten equations, image-only formulas, and complex or ambiguous tables without reliable extraction. Identify location and limitation where possible. Do not infer missing topology, data points, operators or scientific relations. Independently validated accompanying text may still be taught. |

Each affected section has a quality state (supported/validated, uncertain, unsupported), readable reason and source locator. Uncertain and unsupported content is excluded from source-grounded explanation, CLO/blueprint objective dependencies, tutoring assertions, assessments and equivalent alternatives that would imply unvalidated facts. If insufficient essential content remains for an objective, mark that objective unavailable. Partial topics are usable only after affected objectives and dependent items are withheld and the remaining objectives form a coherent teachable unit. If no usable topic remains, use needs attention or failed status with actionable replacement/retry guidance. Validation requires reliable source corroboration and an equivalent readable alternative for essential instructional content. Generation alone does not establish reliability. For pilot fixtures, a STEM/accessibility reviewer confirms meaning and equivalence.

Before presenting any diagnostic, post-lesson or reassessment item, verify each objective-relevant source dependency and accessible alternative. A later quality correction withdraws the affected item, marks existing affected evaluation/evidence as invalid for active use and improvement measurement, and recomputes related gaps/recommendations. Preserve a transparent invalidation status in available history under Section 17. Test simple positive fixtures and adverse complex STEM figures, scribbled or image-only equations and ambiguous charts/tables. Acceptance requires zero dependent questions or unsupported source assertions for flagged details.

## 19. Product Success Metrics

Product metrics measure learning and access alongside quality, reliability and operating cost. These are proposed measures. Baselines and thresholds require pilot design, informed participation and product-owner agreement. Do not treat correlation, self-selection or repeated identical questions as evidence that the product caused improvement.

| Metric | Operational definition | Evaluation approach |
| --- | --- | --- |
| Learning-cycle completion | Learners who reach an assessment, review feedback and view or act on the next-step recommendation / learners who start a usable topic | Per session and cohort. Track step-level drop-off including accessibility barriers. |
| Demonstrated concept improvement | Mean within-learner change in normalized score on matched, objective-aligned valid pre/post items, in percentage points | Use the paired measurement protocol below. Report distributions, denominators, exclusions, access/language coverage and uncertainty. |
| Revision uptake | Eligible learners opening a recommended remedial step / learners shown that recommendation | Report acceptance, dismissal and reassessment, with reasons from optional feedback. |
| Educational correctness | Reviewed, source-consistent factual claims / sampled factual claims | Expert sampling across STEM subjects, languages and supported notation/visual fixtures. Critical errors tracked independently. |
| Assessment agreement | AI-evaluated answers agreeing with expert rubric decisions / reviewed scorable answers | Report disagreement and uncertain outcomes by language and question type. |
| Source traceability | Sampled source-dependent claims with correct, reachable references / all sampled source-dependent claims | Verify both destination and evidential support. |
| Accessible journey completion | Supported essential tasks completed independently / applicable attempted tasks in moderated access testing | Record mode, device, language, barriers and completion with research consent. Apply Section 15's separate release gate. |
| Material readiness | Supported uploads yielding at least one usable topic / eligible upload attempts | Report failure cause, fixture type and time to ready separately. |
| Connectivity recovery | Tested interrupted workflows resumed with confirmed state intact / interrupted workflows tested | Include upload, lesson and assessment recovery plus download availability. |
| Cost per learning cycle and valid measurement pair | All pilot-cohort AI consumption cost / completed cycles, and / valid measured pairs, reported separately | Include intake, teaching, translation/narration where AI is used, assessment, retries and failures. Report cost total and per-material/per-assessment figures, cohort window and denominators (undefined ratio if zero). |
| Learner perceived utility | Optional ratings and qualitative accounts of understanding, confidence and relevance | Keep separate from demonstrated learning. Review non-response and selection bias. |

### Learning effectiveness measurement protocol

Measurement is an evaluation of the learning hypothesis in the hackathon pilot. Approve the objectives, corpus, sample/recruitment plan, comparable item sets, expert rubrics, minimum valid pair count, improvement and correctness thresholds, and cost budget before collecting pilot results (Q-01, Q-05, Q-06, Q-07). No baseline or outcome has been observed yet.

1. For each selected CLO objective, prepare expert-reviewed diagnostic and fresh reassessment items with equivalent concept, difficulty, response type, accessible content and scoring range. Use the same rubric meaning and comparable score units. Include a fresh application/transfer item where the objective supports it. Do not reuse the same question, answer or superficial rewording, and do not reveal reassessment items or their solutions during teaching.
2. Collect the learner's optional independent diagnostic before relevant teaching or feedback. Record the objective, source/CLO and item/rubric version, attempt role, language, access mode (if voluntarily provided), scoring outcome and timestamp. A skipped or unsure diagnostic remains usable for ordinary learning with unknown evidence but cannot establish a gain baseline.
3. Complete the teaching, interaction and formative-feedback cycle. Record the first independent attempt on the paired fresh reassessment before item feedback or answer exposure. Record material changes, hints, known exposure, interruptions or accessibility failures that affect comparability. Additional practice/retries can support learning but are not substituted for the first eligible measurement.
4. Match pre/post by learner, objective and approved item/rubric compatibility. Normalize valid awarded rubric points by their maximum. Compute per-learner, per-objective pre and post mean of matched item scores and change in percentage points (100 × (post − pre)). Aggregate learner-level changes with equal learner weighting, reporting objective-level results separately. Exclude skipped, unsure, uncertain/unscorable, invalidated, deleted, noncomparable, exposed or accessibility-blocked items from the paired calculation, while reporting counts, reasons and the fraction of eligible learners with valid pairs. No missing result is treated as zero or silently dropped.
5. Review sampled assessment outcomes against independently applied expert rubrics and verify source grounding, accessible equivalents and item difficulty across English, Hindi and Hinglish. Report the number and rate of reviewed correct claims, expert agreement, uncertain outcomes and critical failures. Recalculate comparisons when source quality or rubric validation invalidates evidence, and remove deleted identifiable data under Section 17.
6. Report the number enrolled, consenting, starting, assessed and providing valid matched pairs, baseline and reassessment score distributions, mean change and spread, missingness and accessibility barriers by permitted mode/language. Use uncertainty intervals where sample size supports them and disclose small-sample, selection, practice and other confounding limitations. Avoid disclosing identifiable small groups. Include total AI cost and cost per completed cycle and valid measured pair.

Engagement indicators (completion, activity, revision uptake, perceived usefulness) measure feasibility and user interest. Learning improvement requires the paired objective evidence above. A higher post score provides descriptive evidence for the measured cohort. Claims of causal efficacy or generalized improvement require a suitable comparison design and adequate evidence. For MVP readiness, demonstrate the protocol on reviewed fixtures, including fresh items, skips, uncertainty, invalidation and deletion, and approve the pilot measurement plan and thresholds. Actual improvement is a pilot outcome to evaluate before any effectiveness claim or evidence-based expansion.

## 20. MVP Acceptance Criteria

Pilot release requires all MVP FR-001–FR-045 and NFR-001–NFR-016 to pass their acceptance criteria with evidence. The product owner must approve the pilot corpus and limits, supported device/assistive technology matrix, data/retention approach, AI quality thresholds and spending budget.

Release gates include:

1. All three input types (PDF, presentations including genuine .ppt and .pptx, and TXT) produce usable, traceable CLOs on supported fixtures. The Section 22 presentation feasibility gate passes for each format. Unsupported content fails safely.
2. A learner can complete an end-to-end cycle comprising upload, topic selection, optional diagnosis, lesson, question, referenced response, assessment, feedback, gap identification, targeted reteaching and fresh reassessment.
3. English, Hindi and Hinglish sample journeys preserve objectives, terminology and source references.
4. The Section 15 real-user accessibility and applicable WCAG validation gates pass. Keyboard-only, screen-reader, magnification, audio-first and text/caption journeys provide equivalent core tasks, including mathematical notation and assessment. No critical access barrier remains.
5. A learner can resume confirmed progress after reconnection and read a previously downloaded lesson without internet.
6. Unauthorized content access, malicious input, uncertain answers, duplicate attempts, visual/notation quality and the Section 17 deletion, retention and backup cases pass acceptance and failure-path tests. Unvalidated source dependencies never produce assessment items.
7. Operational review demonstrates approved thresholds, privacy/security readiness and manageable costs. The Section 19 measurement protocol is approved and demonstrated on fixtures, including exclusions and fresh scoring, prior to pilot data collection. There are no unresolved critical learning, accessibility, privacy/security or data integrity defects.

See [Scope](SCOPE.md) for the prioritization matrix and gated release process and [User journeys](USER_JOURNEYS.md) for scenario evidence.

## 21. Product Risks

| Risk | Potential impact | Mitigation and validation |
| --- | --- | --- |
| Incorrect explanations or citations | Reinforced misconceptions or misplaced trust | Source validation, expert-reviewed fixtures, clear uncertainty and error reporting. |
| Poor extraction of slides, equations and diagrams | Misleading lessons or inaccessible assessment | Supported-format boundaries, quality gates, visual alternatives and representative difficult fixtures. |
| Unreliable answer evaluation | Incorrect knowledge-gap recommendations | Blueprint rubrics, uncertainty state, expert agreement and fresh assessment. |
| Overstated personalization | Unfair or misleading conclusions | Tentative evidence states, explicit user choice and conservative longitudinal expansion. |
| Language drift and poor narration | Errors or access barriers | Bilingual content review, pronunciation tests and preservation of notation. |
| Inaccessible interactions | Learners cannot complete the cycle independently | Assistive-technology evaluation and equivalent alternatives as release gates. |
| Private or unauthorized materials | User harm, rights or disclosure concerns | Permission confirmation, private ownership, file validation and retention review. |
| Connectivity or device constraints | Lost work or abandoned lessons | Text-first experience, recovery, device validation and static download. |
| Cost or latency escalation | Unreliable pilot economics | Bounded generation, cost measurement, gate budgets and usage controls. |
| Scope expansion | Delayed validation and weak learning outcomes | Release boundaries, formal change review and evidence-based prioritization. |

## 22. Assumptions and Dependencies

| Item | Status | Needed evidence or dependency |
| --- | --- | --- |
| Initial geography, adult age and STEM focus | Supplied product direction | Confirm recruitment and eligibility policy for the pilot. |
| Material types and language modes | Proposed MVP scope | Representative, permitted text-bearing PDF/PPT/PPTX/TXT fixtures. Validation of Hindi/Hinglish output and legacy PPT support. |
| Learners can provide relevant files | Unvalidated hypothesis | Interviews and task observation. Support for upload permissions and common source types. |
| One private account per adult learner | Proposed pilot assumption | Shared-device usability and account recovery testing. |
| Basic diagnosis plus gap-based revision gives meaningful value | Unvalidated hypothesis | Moderated learning trials with comparable objective-aligned assessment. |
| Core access modes and text download meet initial needs | Unvalidated hypothesis | Co-design with accessibility and connectivity groups and evaluate real journeys. |
| Suitable document understanding, AI and narration can be delivered within budget | Technical feasibility dependency | Quality, cost, latency and language feasibility evaluation. No provider selected. |
| Learning data can remain private with predictable lifecycle controls | Governance dependency | Privacy/security/legal review, approved retention windows, service data-processing review and ownership tests. |
| Educator and accessibility expertise available | Pilot dependency | Recruit STEM reviewers, bilingual reviewers and consenting assistive-technology users. |

### Legacy PPT and PPTX feasibility spike

FR-008 remains a P0 MVP requirement for both genuinely encoded legacy .ppt and .pptx. Carry out a time-boxed technical feasibility investigation later, before presentation acceptance and implementation commitment. This correction specifies the spike only. No format, provider or implementation approach is approved by this document.

| Spike step | Required evidence |
| --- | --- |
| Assemble corpus | Obtain permitted representative files: at least three genuine text-bearing .ppt and three .pptx positive fixtures (across typical slide titles, multi-column layout, lists, simple tables, symbols and captions). Include at least two adverse cases per format such as corrupt/protected, image-only or embedded unsupported content. Confirm true format rather than relying on extension. |
| Establish reference | A reviewer records expected slide order, objective-relevant text, notation, simple table associations, essential captions, visual limitations and source slide locators. Record file size, complexity and language context. |
| Evaluate | Record extraction fidelity, slide/reference accuracy, quality flags, usable topic outcomes, processing time, resource/cost estimates, repeatability and safe handling of malformed/protected files and embedded content. |
| Pass criterion | For each format separately, all approved positive fixtures produce the independently usable topics identified in the reference review, including at least one usable topic per file, with correct slide order, slide locators and 100% of reviewed essential content for the agreed supported objectives. No critical meaning error, execution of embedded instructions, fabricated content or assessment dependency on unvalidated details. All adverse fixtures yield correct rejection or needs-attention outcomes with actionable explanations. Meet the approved file, time and cost limits. |
| Decision | Record per-format outcome, evidence, limitations and blockers. If a file fails, offer retry when recoverable or ask the learner to supply a supported text-bearing export (e.g. PDF/PPTX/TXT). If a format fails across the approved positive corpus, remediation and repeat testing are required. FR-008 remains unaccepted and blocks pilot release until both formats pass, unless the product owner approves and documents a formal scope change under [SCOPE Section 8](SCOPE.md#8-scope-change-management). |

The product owner and reviewers agree the spike time box, fixture set, supported complexity and processing budgets under Q-02 and Q-09. Results remain pending.

## 23. Open Product Questions

There are ten open questions, Q-01–Q-10. Q-01–Q-09 must be resolved for the MVP pilot release. Q-10 concerns Post-MVP prioritization, is included in the total, and must be resolved before committing that subsequent scope.

| ID | Question requiring decision | Impact |
| --- | --- | --- |
| Q-01 | Which STEM subjects, course levels and permitted reference corpus should the pilot cover? | Review corpus, lesson depth and learning measurement. |
| Q-02 | What exact file sizes, page/slide limits, per-user quotas, spike time box/corpus and processing budgets should be published? Can both legacy .ppt and .pptx satisfy the Section 22 gate? | Intake, cost, availability and scope. |
| Q-03 | Which languages, scripts and narration voices should the initial Hindi/Hinglish experience use? What terminology style is acceptable? | Language quality and accessibility testing. |
| Q-04 | What adult eligibility verification, account recovery and shared-device safeguards should be used? | Onboarding friction and privacy. |
| Q-05 | What valid pair count, rubric agreement, learning improvement, completion and cost thresholds, comparable item set and evaluation design should govern pilot success and subsequent effectiveness claims? | AI quality, go/no-go and measurement validity. |
| Q-06 | Approve or revise the Section 17 deletion/history choice, active/inactivity retention, proposed 30/90-day purge limits, export/request and minimal audit windows, research consent and service processing conditions for India. | Data governance and trust. |
| Q-07 | Which device/browser/assistive technology and constrained-network combinations, participant coverage and timing thresholds must pass the Section 15 release gate? | Accessibility, connectivity and support boundaries. |
| Q-08 | How should learner appeals or disputes over evaluation and flagged source content be reviewed during the pilot? | Trust and operational workload. |
| Q-09 | Confirm the Section 18 supported visual/notation boundary, fixture coverage, validation owner and escalation workflow for ambiguous content. | Supported corpus, content quality and equitable assessments. |
| Q-10 | Which post-MVP hypotheses should be validated first, including expanded input formats, explain-back and longitudinal adaptivity? | Subsequent release staffing and priority. |

## 24. Glossary

| Term | Meaning |
| --- | --- |
| Learning material | A learner-uploaded educational source accepted by product intake. |
| Topic | A teachable unit derived from usable content with defined learning objectives. |
| Concept | An idea, principle or relationship that can be evaluated within or across topic objectives. |
| Learning objective | A concrete statement of what the learner should be able to demonstrate. |
| Source reference | A traceable locator and associated evidence from a specific material revision. |
| Canonical Learning Object (CLO) | A versioned, standardized topic representation consumed by teaching and assessment capabilities. |
| Assessment blueprint | CLO-associated objective and concept mappings, item guidance and evaluation criteria. |
| Learner diagnosis | A formative attempt to establish currently demonstrated understanding, optionally skipped. |
| Learning evidence | An observed assessment result and its provenance, including uncertainty. |
| Active learning evidence | A currently authorized, valid observation eligible to inform current concept states and revision. |
| Retired attempt summary | Optional learner-selected private historical outcome with minimal non-content metadata after material deletion. It has no live source link and is excluded from active learning and paired improvement measurement. |
| Validated content | Extracted instructional information with reliable source support and an equivalent accessible representation for its intended learning objective. |
| Valid measurement pair | A comparable, independent pre-teaching diagnostic and first fresh reassessment with matched objective, valid source/item/rubric context and scorable evidence. |
| Knowledge gap | A tentative, evidence-linked indication that a concept needs review. |
| Concept mastery evidence | Current evidence of demonstrated understanding with limits, not a certified mastery judgement. |
| Adaptive teaching step | An MVP evidence-based recommendation and targeted explanation chosen by the learner. |
| Learning Genome | Future longitudinal, learner-controlled representation of learning evidence and preferences. |
| Adaptive Teaching Engine | Future capability for more advanced evidence-based sequence, difficulty and modality selection. |
| Explain-back | Future formative activity where a learner explains a concept in their own words. |
| Hinglish | A learner-selectable Hindi-English mixed-language teaching mode. Exact style to be validated. |
| Text-to-speech (TTS) | Optional narration of instructional text with learner-controlled playback. |
| Caption | Text synchronized with instructional narration and meaningful audio information. |
| Transcript | Complete text equivalent available independently of audio playback. |
| MVP | Minimum viable product supporting a complete, accessible learning cycle for the pilot. |
