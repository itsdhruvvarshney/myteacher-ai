# MyTeacher AI — User Journeys

**Status** — Draft scenarios for product design and pilot acceptance testing.

Related documents: [PRD](PRD.md) · [Scope](SCOPE.md) · [Personas](PERSONAS.md)

## Journey conventions

All journeys below describe intended MVP behavior and use the terminology and requirement IDs defined in the PRD. Learners are adults aged 18+ in the India-focused higher-education pilot. Account and material operations are private. The product is text-first, with optional accessible narration, captions and transcripts, and English, Hindi and Hinglish teaching modes.

Material preparation states are queued, processing, ready, needs attention and failed. A needs-attention material may have individually usable topics. Learning progress states distinguish not started, in progress and completed. Concept evidence states distinguish unknown, needs review and evidence of understanding. Completion alone does not establish understanding.

A quality warning, uncertain assessment or interruption must be communicated in an accessible manner with a recovery path where possible. Confirmed state is preserved across reconnection. The online tutor and assessment evaluation require connectivity, while a previously downloaded static text lesson can be opened locally.

The [PRD deletion policy](PRD.md#data-lifecycle-and-deletion-policy) governs all journeys. Confirmed material deletion immediately revokes the original and all dependent extracted/CLO/lesson/assessment content and active evidence. Default to deleting its history. Only an explicit choice retains an inactive minimal attempt summary (date, attempt type, aggregate score where scorable, item counts and opaque identifiers), which cannot link to deleted content or contribute to recommendations or improvement measurement. Account deletion revokes sessions and removes all summaries. Remaining independent evidence is recalculated. Product-controlled copies and backups follow approved purge limits (proposed 30/90 calendar days), and restored data must respect deletion. Existing local downloads remain learner-controlled.

Visual or notation states follow the [PRD quality boundary](PRD.md#visual-and-notation-quality-boundary): supported/validated, uncertain or unsupported. Only validated readable content and equivalent accessible alternatives may support objectives, source-grounded teaching and assessments. Flag uncertain/unsupported details with locator and reason, withhold their dependent objectives/items, and invalidate affected evidence if a quality problem is discovered later.

For pilot evaluation, use the [PRD real-user accessibility gate](PRD.md#real-user-accessibility-release-gate) and [paired learning measurement protocol](PRD.md#learning-effectiveness-measurement-protocol). The journeys describe tests to run with actual learners. They do not constitute observed accessibility or learning outcomes.

## Major journey map

```mermaid
flowchart TD
    A["Register and select preferences"] --> B["Upload permitted material"]
    B --> C{"Material validation and quality"}
    C -->|Unsupported or failed| D["Explain issue, retry or replace"]
    D --> B
    C -->|Validated usable topic| E["Open topic and accessible objectives"]
    E --> F{"Optional diagnosis"}
    F -->|Independent pre-teaching attempt| G["Record initial evidence"]
    F -->|Skip or uncertain| H["Understanding unknown"]
    G --> I["Structured lesson"]
    H --> I
    I --> J["Ask and review source-grounded answers"]
    J --> K["Validated objective-aligned assessment"]
    K --> L["Evaluation and feedback"]
    L --> M{"Tentative knowledge gap?"}
    M -->|Yes| N["Explain gap and offer revision"]
    M -->|No or insufficient evidence| O["Continue or gather evidence"]
    N -->|Accept| P["Targeted teaching"]
    P --> T["Fresh comparable reassessment"]
    T --> L
    N -->|Decline or choose another topic| O
    O --> Q["Review progress and choose next topic"]
    I --> R["Optional text lesson download"]
    R --> S["Read locally without internet"]
```

## UJ-01. New user registration and onboarding

**Actor**

New adult learner, including anyone represented by the [personas](PERSONAS.md).

**Preconditions**

The learner has online access to the product on a supported device and an account registration channel.

**Trigger**

The learner opens MyTeacher AI for the first time and chooses to create an account.

**Main flow**

1. Open registration and review the understandable account and privacy information.
2. Declare eligibility as aged 18+ and provide the necessary registration information and authentication credentials.
3. Complete any required account verification and sign in.
4. Review optional profile details such as education level and field of study.
5. Choose English, Hindi or Hinglish learning language, then optional explanation/pacing and accessibility preferences.
6. Choose whether to participate in optional research/analytics.
7. Reach the material library with a clear upload action. Confirm the ability to edit preferences and sign out.

**Alternative flows**

- An existing account holder signs in directly or recovers access through the account recovery route.
- The learner skips optional profile or accessibility questions and later changes preferences.
- A learner declining optional analytics receives the same essential learning experience.
- An existing learner may access/export permitted data, delete an explicitly retained summary or confirm account deletion after learning the consequences. Account deletion immediately revokes sessions and all owned learning data, including retained summaries, and initiates the approved purge process.

**Failure scenarios**

- An under-18 declaration prevents pilot registration and explains the eligibility boundary.
- Invalid credentials or expired verification produce safe recovery guidance.
- A connection interruption leaves only confirmed account/preference changes saved and allows retry.
- If account deletion is confirmed while a session or processing task remains open, revoke access and prevent subsequent writes or restored content from recreating learning data. Provide understandable confirmation/purge status without permitting account access again.

**Expected system behaviour**

Keep data collection minimal, protect account access, persist confirmed preferences and prevent duplicate registration or session confusion. Default settings must preserve a usable learning route when optional onboarding is skipped.

**Accessibility considerations**

Provide semantic labels, accessible validation messages, keyboard focus and clear reading order. Avoid asking learners to declare disability. Support enlarged text and assistive technology from the first screen.

**Success criteria**

An eligible learner can independently register, sign in, set or skip preferences, decline optional analytics, arrive at the private library and later recover access or sign out. Declared minors cannot join the pilot. Privacy controls including export, summary removal and account deletion can be completed with supported access methods. A confirmed account deletion ends all sessions, removes active access and schedules purge under PRD Section 17.

**Traceability** — FR-001–FR-006, FR-036, FR-039, NFR-001, NFR-005–NFR-007, NFR-015.

## UJ-02. Uploading a PDF and processing it

**Actor**

Authenticated learner with a permitted educational PDF.

**Preconditions**

The PDF is text-bearing, readable and within the published file limits. The account is eligible and has sufficient allowed material capacity.

**Trigger**

The learner selects Upload from the material library.

**Main flow**

1. Review supported formats, limits, ownership and processing notice. Confirm permission to upload.
2. Select the PDF through an accessible file input and start upload.
3. Receive validation feedback and observe queued or processing status.
4. The product extracts ordered text, headings, concepts, simple tables and reliably evidenced visual/notation details. Source references identify PDF pages and flag uncertain/unsupported sections with location and reason.
5. The product applies quality validation and creates versioned CLOs and blueprints for independently usable, accessible objectives. Exclude dependent objectives and assessment items for unvalidated details.
6. Reopen or remain in the library to see ready or needs-attention status, quality warnings and available topics.
7. Open a usable topic and verify its title and source page.

**Alternative flows**

- The learner leaves the library while processing and returns to the persisted status.
- A partly extractable PDF has independently usable topics and clearly identified unavailable visual details or handwritten/ambiguous equations.
- The learner renames the material, or deletes it using the default full-history removal or explicitly selected minimal historical summary choice (see UJ-10).

**Failure scenarios**

- A scanned-only, encrypted, corrupted, unsupported or oversized PDF receives a clear explanation and replacement guidance.
- Network interruption or processing failure produces recoverable status and retry without duplicate ready entries.
- Insufficient references, instructional content or accessible equivalents prevent dependent objectives from being taught and assessed. Complex diagrams, handwritten equations and ambiguous figures cannot be interpreted as validated facts.

**Expected system behaviour**

Validate the real format and ownership, avoid executing embedded instructions, keep source content private, show status and gate unavailable topics. Active references remain attached to material revision and CLO context until deletion, when access is revoked and dependent artifacts/evidence are retired.

**Accessibility considerations**

Use a keyboard- and screen-reader-operable upload control, accessible status and error announcements, understandable page references and text alternatives for supported visual content. Do not rely on color alone for status.

**Success criteria**

A valid fixture produces one material with a usable topic outline, correctly located page references and validated CLO. Unsupported or interrupted attempts lead to actionable, nonduplicating recovery. In uncertain/unsupported visual and notation fixtures, no dependent assessment items are released.

**Traceability** — FR-007, FR-010–FR-023, FR-036, FR-040, NFR-003–NFR-005, NFR-009–NFR-010.

```mermaid
flowchart TD
    A["Choose permitted PDF or presentation"] --> B["Validate file and limits"]
    B -->|Reject| C["Explain issue and allow replacement"]
    B -->|Accept| D["Queued and processing"]
    D --> E["Extract text, topics and source locations"]
    E --> F{"Validated content and accessible equivalents?"}
    F -->|All unusable| G["Failed or needs attention"]
    F -->|Some usable| H["Needs attention, flag and exclude affected objectives/items"]
    F -->|Usable| I["Ready"]
    G --> J["Retry or replace"]
    J --> B
    H --> K["Open usable CLO topic"]
    I --> K
```

## UJ-03. Uploading a PPT or PPTX and processing it

**Actor**

Authenticated learner with a permitted text-bearing lecture presentation.

**Preconditions**

A genuinely encoded .ppt or .pptx file is within the documented limits and contains sufficient extractable instructional text. Both formats require independent positive and adverse fixture acceptance under the PRD Section 22 spike before release.

**Trigger**

The learner chooses a lecture presentation from their device.

**Main flow**

1. Review the upload conditions and confirm permission to use the presentation.
2. Select the .ppt or .pptx file, submit and observe validation/status.
3. The product extracts supported slide text in presentation order, including headings, core concepts, simple tables and only objective-relevant visuals/notation that can be reliably validated.
4. The product validates usable content and records slide references. Unsupported embedded media, animations, complex diagrams, handwritten equations and unclear layouts are flagged with reasons. Dependent objectives and items are withheld.
5. Versioned CLOs and assessment blueprints are prepared for supported topics.
6. Open the presentation from the library, inspect the topic order and choose a ready topic.

**Alternative flows**

- The same learner-facing workflow accepts supported legacy .ppt and .pptx. Each format has its own representative corpus and feasibility result.
- A presentation with useful text and unsupported visuals is marked needs attention, with usable topics still accessible.
- The learner supplies a clearer text-bearing export (for example PDF, PPTX or TXT as supported at release) after a file-specific format or quality failure.

**Failure scenarios**

- Unreadable legacy presentation, corrupt file, unsupported embedded media or an image-only deck prevents affected topics from being used and surfaces remediation. Retry only if recoverable, otherwise request a clearer replacement. A failure across the approved corpus of either format blocks FR-008 until remediation and retest or approved scope change.
- Processing timeout or network disconnection allows safe retry or replacement.
- Missing slide references block dependent source claims or unusable topics.

**Expected system behaviour**

Preserve meaningful slide order and associated references. Never execute document macros and never invent information from an unreadable slide or inaccessible figure. The product maintains private material states through processing and retry.

**Accessibility considerations**

Provide textual slide references and a semantic topic list, meaningful visual descriptions where validated, and explicit limitations where only visual information is available. Upload and recovery must work without a pointer.

**Success criteria**

Each format passes the independent [feasibility spike](PRD.md#legacy-ppt-and-pptx-feasibility-spike), including all approved positive fixtures with accurate essential text/slide references and appropriate adverse outcomes. A failed file cannot produce misleading ready lessons or dependent assessments. Recovery guidance is independently usable with supported assistive technology.

**Traceability** — FR-008, FR-010–FR-023, FR-036, FR-040, NFR-003–NFR-005, NFR-008–NFR-010.

## UJ-04. Selecting a topic and starting a lesson

**Actor**

Learner with at least one usable CLO topic in their private library.

**Preconditions**

The material is ready or contains an individually usable topic, with accessible content and objectives.

**Trigger**

The learner chooses a topic to study.

**Main flow**

1. Open the material and review the accessible topic list, source location and quality warnings.
2. Select a usable topic and review objectives and prerequisites.
3. Optionally answer brief objective-aligned diagnostic questions independently, before the related teaching or answer is shown.
4. The product records valid initial evidence or insufficient/unknown state and offers a suitable starting explanation with rationale.
5. Review the lesson in the selected language through structured concepts, explanation steps, worked examples and recap.
6. Move between steps or pause. Open source references when needed.
7. Reach the assessment entry point or return to the topic later with confirmed progress preserved.

**Alternative flows**

- Skip diagnosis or choose unsure and start the lesson with unknown understanding.
- Choose a suggested prerequisite, change language or override explanation depth/pacing without losing progress.
- Return to a previously started lesson and resume its confirmed position.

**Failure scenarios**

- A topic marked unusable is blocked with an explicit quality reason and a choice of usable topics.
- Lesson generation or connection failure preserves the confirmed active topic/position, explains the issue and offers retry.
- An uncertain or unsupported source detail is flagged and withheld with dependent objectives and assessment items. Offer a coherent usable topic or replacement material.

**Expected system behaviour**

Render a coherent, objective-aligned lesson from the current CLO. Use assessment evidence and explicit preferences for starting instruction, and distinguish known evidence from assumptions. Persist lesson position and provide clear next actions while the source remains available. A valid independent diagnostic can serve as a measurement baseline. Record a skipped or uncertain diagnostic as insufficient baseline evidence.

**Accessibility considerations**

Use semantic headings, a readable objective list, accessible diagnostic controls, optional text-to-speech and adjustable text. Assessments must not require a visual without a sufficient alternative.

**Success criteria**

The learner independently selects a usable topic, understands the objective, completes or skips diagnosis, progresses through the structured lesson and can resume or move to assessment.

**Traceability** — FR-003–FR-005, FR-020–FR-026, FR-028–FR-029, FR-036–FR-041, NFR-003–NFR-004.

## UJ-05. Asking questions during a lesson

**Actor**

Learner studying an active topic.

**Preconditions**

A usable lesson is available and the learner is connected for tutor responses.

**Trigger**

A learner wants clarification, a worked example or an explanation of a misconception.

**Main flow**

1. Open the lesson's question interaction.
2. Enter a text question relating to the active concept.
3. The tutor uses the active CLO, authorized source content, chosen language and relevant conversation context.
4. Receive a structured answer with source references, generated example labels and uncertainty where needed.
5. Ask a dependent follow-up or request a concise/detailed explanation.
6. Return to the active lesson step and continue.

**Alternative flows**

- The learner asks to simplify, translate or explain a technical term.
- The question is ambiguous and the tutor asks a clarifying question.
- The learner challenges an incorrect explanation and receives a correction or clear acknowledgement of uncertainty.

**Failure scenarios**

- Missing source evidence produces an uncertainty statement rather than a fabricated source claim.
- Network interruption or slow response provides status and a safe retry route with the active lesson preserved.
- Unauthorized requests or malicious embedded document instructions are handled safely without revealing another user's information.

**Expected system behaviour**

Keep conversation scoped to permitted material and active topic, preserve lesson context and clearly distinguish supplementary explanations from source facts. Avoid overconfident correction or unexplained conclusions.

**Accessibility considerations**

Provide labeled input and submit controls, announce response readiness without disruptive focus changes, expose readable response structure and offer optional narration of text when available. Keyboard navigation retains the original lesson position.

**Success criteria**

A question and dependent follow-up yield relevant, understandable, appropriately grounded answers. The learner can revisit references and return to the same lesson step.

**Traceability** — FR-025–FR-030, FR-036–FR-039, FR-041, NFR-005, NFR-008–NFR-009.

## UJ-06. Receiving source-grounded explanations

**Actor**

Learner verifying a lesson explanation or tutor answer.

**Preconditions**

A usable material revision and its referenced CLO are available to the authenticated account.

**Trigger**

The learner reads a source-based claim and chooses to inspect supporting evidence.

**Main flow**

1. Read the explanation, including any labels for generated supplementary material.
2. Activate a source reference through accessible controls.
3. The product identifies the original material revision and PDF page, presentation slide, or TXT paragraph/section.
4. Review the relevant extracted text and available source content or visual alternative.
5. Return to the explanation, ask about the reference or report a discrepancy.
6. If a valid discrepancy is established, review a corrected or qualified explanation.

**Alternative flows**

- A worked example goes beyond the uploaded source and is explicitly marked supplementary.
- The source contains conflicting or ambiguous evidence. The tutor describes the conflict and states uncertainty.
- The learner reviews source references in the original language while receiving teaching in another supported language.

**Failure scenarios**

- A missing, broken or unsupported reference is surfaced instead of claiming verified provenance.
- A deleted or unauthorized source cannot be opened through any old reference. Dependent content and active teaching/evidence are unavailable even if an optional retired attempt summary remains.
- An unclear or unsupported visual is flagged with location and reason instead of an invented description. Any dependent objective or assessment item is withheld.

**Expected system behaviour**

Maintain traceable material, location and revision for validated source claims while the material is available. Do not present fabricated citations or facts from unvalidated visual/notation details. Clearly label supplementary explanations and uncertainty. Once deletion is confirmed, revoke links and do not reconstruct content from historical summaries, old conversations or caches.

**Accessibility considerations**

Use descriptive text for reference actions and readable page, slide and paragraph locators. Provide accessible extracted snippets where available, preserve focus on return and explain any unavailable visual content.

**Success criteria**

Reviewed source-dependent claims link to locations that support the claimed meaning. Learners can inspect evidence, identify supplementary explanations and recover from missing evidence without false assurance.

**Traceability** — FR-019–FR-021, FR-023, FR-026, FR-028–FR-030, FR-036, FR-040, NFR-008–NFR-011.

## UJ-07. Taking an assessment

**Actor**

Learner who has selected a CLO topic and wants formative practice or diagnosis.

**Preconditions**

A validated assessment blueprint maps supported questions to objectives, concepts and accessible source evidence. Every item dependency is verified. A proposed improvement-measurement pair has expert-reviewed comparable objectives, difficulty, difficulty-relevant access demands and scoring.

**Trigger**

The learner chooses the diagnostic, following-lesson assessment or targeted reassessment action.

**Main flow**

1. Review the purpose, question context and accessible guidance.
2. Navigate through objective-aligned MCQs, short-answer and conceptual questions whose source dependencies and equivalent accessible formats are validated.
3. Select answers or enter responses in the supported learning language, including unsure/skip.
4. Submit or explicitly finish the assessment and receive confirmation of the attempt's saved status.
5. The product evaluates MCQs using keys and other supported answers using the rubric, including partial or uncertain outcomes. Capture attempt role, item/rubric version and scorable outcomes required for the paired protocol.
6. Open feedback or continue when evaluation is available.

**Alternative flows**

- Revisit questions or pause without losing confirmed answers, where applicable.
- Skip an item or mark unsure. The skipped response is recorded separately from error.
- Complete a fresh reassessment with unseen prompts, comparable difficulty and scoring on the same objective after the targeted revision step. For measurement record the first independent fresh attempt before feedback, with exclusions if validity cannot be established.

**Failure scenarios**

- Interrupted submission has an explicit status and recovery action. Retrying cannot create duplicate confirmed attempts.
- An ambiguous, unsupported or inaccessible item is withheld. If discovered after a response, mark the affected evaluation and evidence invalid, explain it, and exclude it from gaps, scores used for comparison and improvement pairs.
- Evaluation delay is communicated and confirmed attempts remain visible.

**Expected system behaviour**

Preserve item, objective, concept, rubric, CLO version, attempt role and outcome context for available records. Keep assessment formative without enforced timers. Do not use uncertain, skipped, invalidated, deleted, inaccessible or incompatible evidence as a definitive scoring/learning improvement pair.

**Accessibility considerations**

Semantic question order, accessible choice controls, labeled text inputs, keyboard navigation and equivalent text for instructional diagrams/notation. Narration or screen reader use is optional. Assessment and completion do not rely on sound or visual-only cues.

**Success criteria**

The learner can submit all supported question types and an optional unsure/skip response, receive confirmed attempt status and proceed to accessible feedback. Attempt history contains a single record for each confirmed attempt while its source remains available. Reviewed fresh pairs meet the Section 19 comparison criteria, and flagged dependencies yield no released assessment items.

**Traceability** — FR-022–FR-024, FR-031–FR-033, FR-036–FR-040, FR-042, NFR-004, NFR-008, NFR-010–NFR-011.

## UJ-08. Receiving assessment feedback

**Actor**

Learner who submitted a formative assessment.

**Preconditions**

The attempt is confirmed, and relevant evaluations have completed or have an explicit uncertainty state.

**Trigger**

The learner opens the assessment result or history entry.

**Main flow**

1. View the attempt summary with outcomes and any uncertain or skipped items explicitly identified.
2. Open item-level feedback.
3. Review the accepted reasoning or specific misunderstanding, relevant correction and source reference or stated evidence limitation.
4. Ask a follow-up or inspect the material location.
5. Open any linked knowledge gap or revision action, or return to the lesson.

**Alternative flows**

- A partially correct answer receives specific feedback on correct reasoning and missing elements.
- An ambiguous answer is marked uncertain and can prompt further clarification or another assessment attempt.
- A learner raises an evaluation discrepancy through the reporting route and requests a retry or explanation.

**Failure scenarios**

- Evaluation is pending or temporarily unavailable. The learner sees explicit status and can return later without resubmitting.
- A rubric or source revision is incompatible with a later comparison. The original context remains visible.
- Feedback cannot be confidently supported. The limitation is stated and conclusive evidence updates are withheld.
- A later visual or notation quality check invalidates an item. Clearly label the available affected feedback and remove its evidence from active gap identification and paired measurement.
- The source material is deleted. Detailed feedback becomes inaccessible, regardless of the optional retired summary choice.

**Expected system behaviour**

Make feedback explanatory and respectful. Distinguish verified outcomes, partial understanding, skipped responses, invalidated outcomes and uncertainty. Preserve reviewable history while authorized and avoid definitive mastery judgments.

**Accessibility considerations**

Provide complete text and optional narration with transcript/caption equivalents. Avoid color-only result indicators. Associate item, answer, feedback and source reference semantically.

**Success criteria**

The learner understands the reason for each supported evaluation, can locate available evidence and identify a next useful instructional action. Uncertainty and invalidation remain visible in authorized history. Deleted feedback cannot be opened.

**Traceability** — FR-029–FR-033, FR-036–FR-040, FR-042, FR-043, NFR-008, NFR-010–NFR-011.

## UJ-09. Identifying knowledge gaps and reteaching

**Actor**

Learner with formative evidence indicating possible misunderstanding or insufficient evidence for a topic.

**Preconditions**

Assessment outcomes have objective and concept mappings and relevant provenance.

**Trigger**

The learner reviews feedback or a revision recommendation.

**Main flow**

1. The product evaluates mapped incorrect or partially correct evidence and identifies a tentative concept gap where warranted.
2. Open the gap and inspect the relevant attempt, objective and reason for the inference.
3. Review a recommendation for a prerequisite, alternate explanation or worked example.
4. Accept the recommendation or choose a different topic/approach.
5. Complete the targeted explanation, ask clarifying questions if desired and take an unseen objective-aligned reassessment with comparable difficulty and scoring.
6. Review updated evidence and the resulting revision recommendation or continuation options.

**Alternative flows**

- With correct evidence and no apparent gap, the learner may continue, seek reinforcement or practice further.
- Skipped, missing or uncertain evidence shows unknown/insufficient understanding and offers additional evidence collection without labeling failure.
- The learner dismisses a recommendation, selects a different revision topic or requests another explanation.

**Failure scenarios**

- A gap cannot be mapped reliably to a concept. The product marks the evidence uncertain and offers additional practice.
- Incompatible CLO/rubric versions or later-invalidated content are marked and excluded from definitive updates and valid paired measurement.
- A material or supporting evidence is deleted. Retire the dependent gap, recalculate from remaining active evidence and withhold recommendations based on retired summaries.
- A connection failure during targeted teaching or reassessment preserves confirmed history and allows recovery.

**Expected system behaviour**

Show tentative gaps grounded in valid, active responses. Recommendations give rationale and learner-controlled next steps. Later eligible evidence may revise a gap. History remains available subject to deletion and validation policy, and a retired summary never supplies active evidence. Record a valid diagnostic and fresh reassessment pair for pilot measurement where participation and comparability are established.

**Accessibility considerations**

Make evidence, recommendation reasoning and next-step controls available in equivalent text and narration where relevant. Avoid color-only mastery badges and punitive feedback.

**Success criteria**

A known misconception produces an evidence-backed gap and actionable revision, the learner independently completes targeted teaching and a fresh assessment, and the next evidence state reflects the valid reviewed outcome. Skips, invalidated or uncertain evaluations do not become confirmed gaps. Measurement records actual eligible pre/post change separately from revision uptake. Deletion removes dependent gaps and recommendations.

**Traceability** — FR-022–FR-023, FR-025–FR-026, FR-031–FR-035, FR-041–FR-044, NFR-008, NFR-010.

```mermaid
flowchart TD
    A["Confirmed, validated and active responses"] --> B["Key or rubric evaluation"]
    B --> C{"Evidence quality and result"}
    C -->|Incorrect or partial, supported| D["Tentative concept gap"]
    C -->|Correct evidence| E["Evidence of understanding"]
    C -->|Skipped, uncertain or invalidated| F["Unknown or insufficient evidence"]
    D --> G["Show evidence and offer revision"]
    G -->|Accept| H["Targeted teaching"]
    G -->|Decline or other topic| I["Learner chooses next action"]
    H --> J["Fresh comparable assessment"]
    J --> B
    E --> I
    F --> I
```

## UJ-10. Reviewing learning progress

**Actor**

Returning learner with a valid learning history or an explicitly retained historical attempt summary.

**Preconditions**

At least one lesson or assessment event has been confirmed.

**Trigger**

The learner opens the progress area to plan study.

**Main flow**

1. View material and topic progress with not started, in progress and completed states.
2. Select an available topic and review assessment history, including attempts, dates and outcomes. Separately review any retired attempt summaries retained after prior material deletion.
3. Review active concept evidence with state, contributing valid attempts and uncertainty. Retired summaries are identified as historical only.
4. Review prioritized revision recommendations and why each was offered.
5. Open a selected lesson, targeted revision or assessment and resume learning.

**Alternative flows**

- The learner has no assessment history and sees an explicit unknown evidence state plus an invitation to take an assessment.
- New or conflicting evidence changes the current recommendation while past attempts remain distinguishable.
- The learner dismisses a recommendation or manually selects a topic of interest.
- The learner deletes a material or an explicitly retained summary using the privacy controls.

**Failure scenarios**

- Confirmed material deletion removes its active progress, source content, dependent detailed history and concept evidence. Default history removal leaves no summary. If explicitly retained, a minimal retired summary remains visibly separate with no source link or active educational use.
- If a delayed evaluation or source request completes after deletion, deny access and discard the dependent result rather than resurrecting history.
- An incompatible content or assessment revision is shown with version context. Incompatible scores are not combined.
- A disconnected or failed data refresh shows its status and does not misrepresent stale information as current.

**Expected system behaviour**

Distinguish activity completion from observed understanding and support evidence inspection while authorized. A completed topic can still need review. After removal, recompute current states and recommendations from independent surviving evidence. In the absence of eligible evidence, show unknown or an unavailable topic. Retired history does not enter current concept assessment, recommendations or improvement measurement.

**Accessibility considerations**

Use meaningful text states, list or table semantics, labeled actions and accessible source links for available content. Provide textual summaries of performance presentation, controllable sizing and accessible deletion warning/choice/status. Retired summaries are identifiable without relying on color.

**Success criteria**

The learner can distinguish completion, available history, optional retired summaries and active concept evidence, inspect the reason for a recommendation and resume an available learning action. Both deletion choices below pass, other material history is preserved, and no retired or deleted evidence influences ongoing teaching.

### Material deletion and history control within UJ-10

1. The learner chooses deletion from the library or available material context. Show the consequences for the original file, extracted content, all CLO versions, generated lessons/conversations/media, detailed assessments, active learning state, and personal downloads.
2. Offer the explicit choice to retain only a minimal private retired attempt summary. The default is deletion of all material-linked history.
3. The learner confirms. Immediately revoke every affected product surface or source link and block stale/in-flight operations. Notify the learner that active copy and backup purge follows the approved PRD Section 17 deadlines (proposed 30/90 calendar days).
4. Remove related progress, active concept evidence and recommendations, then recalculate with independently valid evidence from other available material. Leave unaffected records accessible.
5. If summary retention was selected, display only the permitted date, type, aggregate score from valid scorable items, counts of scorable/skipped/uncertain/invalidated items and opaque retired identifiers with no source links. Otherwise there is no historical record visible. Learners can delete such a summary separately or delete the entire account and all summaries.
6. A deletion-pending status differentiates revoked access from completion of physical purge. Retry or backup restoration cannot recreate access. Existing local files remain under the learner's control.

```mermaid
flowchart TD
    A["Choose material deletion"] --> B["Explain affected content, history and local copies"]
    B --> C{"Confirm history choice"}
    C -->|Default: delete all| D["Record full deletion"]
    C -->|Explicitly retain minimal summary| E["Record summary-only retention"]
    D --> F["Immediately revoke content and detailed records"]
    E --> F
    F --> G["Retire evidence and recalculate active state"]
    G --> H{"Summary retained?"}
    H -->|No| I["No material-linked history"]
    H -->|Yes| J["Private inactive summary"]
    J -->|Delete summary or account| I
    F --> K["Purge active copies and expire backups"]
```

**Traceability** — FR-006, FR-012, FR-019, FR-023, FR-034–FR-036, FR-041–FR-045, NFR-001, NFR-004–NFR-007, NFR-010.

## UJ-11. Blind learner completing an audio-first learning journey

**Actor**

Blind or low-vision adult learner who chooses an audio-first experience using a supported screen reader and optional product narration.

**Preconditions**

The learner has a supported device/assistive technology, internet connection and a permitted eligible course material with accessible or replaceable visuals.

**Trigger**

The learner wants to study a topic independently without relying on visual controls.

**Main flow**

1. Register or sign in using the screen reader and keyboard or supported mobile accessibility controls.
2. Optionally configure narration, text size, motion and preferred language. Skip any unrelated profile fields.
3. Upload a supported material and receive accessible validation and processing announcements.
4. Navigate the topic list by semantic headings and choose a usable CLO with readable objectives.
5. Answer or skip the optional diagnostic. Start narration and use play, pause, replay, stop and rate controls as preferred.
6. Navigate explanations through headings and text, inspect accessible source references and listen to meaningful descriptions of supported visuals/notation.
7. Enter a question with the supported accessible text input, read or hear the source-grounded answer and return to the lesson.
8. Complete an accessible assessment and review feedback with screen reader, optional narration, or text.
9. Inspect the evidence-linked gap and revision recommendation, complete targeted teaching and reassess as appropriate.

**Alternative flows**

- A low-vision learner may use text magnification and adjustable display instead of narration, or combine both.
- The learner listens with a screen reader independently of product narration and switches narration off to avoid competing audio.
- A complex diagram, handwritten equation or unclear figure is flagged with reason/location. The learner studies an independently usable topic and receives an assessment without unvalidated or inaccessible dependencies.

**Failure scenarios**

- Narration is unavailable, paused unexpectedly or has pronunciation issues. Complete accessible text remains available and the error is announced.
- A screen-reader focus, keyboard, magnification or navigation blocker prevents an essential task. Record it as a pilot-blocking accessibility defect. Retest with actual users after remediation rather than accepting moderator assistance as completion.
- An unreadable source or unavailable figure prevents learning claims dependent on that content rather than producing unreliable audio.

**Expected system behaviour**

Present the same objectives, content meaning, assessment, feedback and next-step options through semantic text and optional narration. Status announcements should not interrupt unnecessarily, and the learner controls audio and navigation.

**Accessibility considerations**

Screen-reader labels and status, logical focus/order, keyboard or gesture-operable controls, audio independence, magnification and readable mathematical alternatives (signs, fractions, powers/subscripts, grouping and units), accessible source locators and quality warnings. Use the [PRD Section 15](PRD.md#15-accessibility-requirements) approved real-user matrix and fixture thresholds, including independently completed privacy and recovery tasks.

**Success criteria**

Real blind and low-vision participants independently complete all applicable core tasks in their tested screen-reader, keyboard-only, magnification or audio-first modes, with no visual-only dependencies. Reviewed supported notation and simple visual alternatives convey equivalent objective-relevant information. Required participants, completion counts, defect remediation and retest evidence meet the PRD Section 15 gate.

**Traceability** — FR-001–FR-005, FR-007–FR-023, FR-024–FR-044, NFR-001, NFR-011, NFR-015.

## UJ-12. Deaf learner using text and caption-based learning

**Actor**

Deaf or hard-of-hearing adult learner who chooses a text/caption-based study experience.

**Preconditions**

An eligible material and supported language are available. Essential content is available as accessible text.

**Trigger**

The learner opens a lesson and prefers to study without relying on sound.

**Main flow**

1. Select the preferred language and text-oriented presentation, keeping narration optional.
2. Select a usable topic and review the objectives and optional diagnostic.
3. Read the lesson text. If using narration playback, display the synchronized caption segments and access the complete transcript separately.
4. Inspect text descriptions of supported images and source references.
5. Enter a written question and receive the complete written explanation and any uncertainty labels.
6. Complete formative questions through accessible text and selection controls.
7. Read full feedback, result states and the evidence supporting any revision recommendation.
8. Complete the chosen targeted revision and reassessment with audio disabled if preferred.

**Alternative flows**

- Study exclusively from text without activating media.
- Use any combination of narration, captions and available personal hearing technology.
- Change supported teaching language or simplify a complex term while preserving the original source location.

**Failure scenarios**

- A missing, inaccurate or unsynchronized caption is an accessibility or educational defect. Full transcript and text remain independently available. Meaning-changing omissions or access blockers fail the PRD Section 15 release gate until fixed and retested.
- An important auditory cue lacks a textual/visual equivalent. The essential action cannot rely on that cue.
- Future sign-language functionality is unavailable in MVP. The learner can use the supported complete text route.

**Expected system behaviour**

Use text as a complete, primary instructional channel. Keep text, caption and narration equivalents consistent in supported languages. Make notification, assessment and feedback states visible or otherwise accessible without sound.

**Accessibility considerations**

Caption accuracy and synchronization, independent full transcript, readable technical terminology, visible state changes, no audio-only assessment and flexible presentation. Respect preferences and test actual Deaf/hard-of-hearing participants and caption/transcript users. Compare reviewed English, Hindi and Hinglish caption segment timing and meaning to the PRD Section 15 thresholds.

**Success criteria**

With audio disabled, actual participants independently complete applicable core tasks, identify learning objectives, important sources and feedback. All reviewed narration segments have complete, meaning-equivalent captions and transcripts, with timing within approved tolerances and no essential audio-only cue. Completion evidence and retests satisfy PRD Section 15.

**Traceability** — FR-003, FR-005, FR-024–FR-044, NFR-001, NFR-011, NFR-015.

## UJ-13. Hindi-preferring learner studying English educational material

**Actor**

Adult learner who chooses Hindi or Hinglish teaching while studying an English course source.

**Preconditions**

A supported text-bearing English material is processed into a usable CLO, and a supported language mode is available.

**Trigger**

The learner chooses to study a topic from the English source in Hindi.

**Main flow**

1. Select Hindi in onboarding or lesson settings and open the English material.
2. Review learning objectives, prerequisites and optional diagnostic in the selected supported teaching language.
3. Study the structured explanation in Hindi, with key technical terms, notation, quantities and formulas preserved and explained.
4. Open a source reference that identifies the English document location and accessible source snippet.
5. Ask a Hindi or Hinglish follow-up and receive an appropriately localized, grounded explanation.
6. Complete objective-aligned formative questions in a supported language and review explanations, uncertainty and gaps.
7. Receive targeted revision in the selected language and reassess with fresh, comparable prompts against the same objective.

**Alternative flows**

- Change to English or Hinglish within the topic. Previously confirmed topic progress and reference context remain available.
- Ask to display the English technical term beside its Hindi explanation.
- Use optional narration, caption/transcript or text, with language-appropriate accessibility settings.

**Failure scenarios**

- An ambiguous translation or unsupported technical notation is flagged and clarified using the original source terms.
- A language generation or narration failure provides status and retry. The learner may access equivalent source text or explicitly choose another language.
- A translation that changes factual meaning, validated notation or assessment objective fails educational-quality acceptance and requires review. Affected evidence is excluded from definitive scoring or learning comparison.

**Expected system behaviour**

Treat source language and teaching language independently, while preserving objective equivalence, version context and source references. Avoid inferring competence based on language choice.

**Accessibility considerations**

Support readable Devanagari and Latin scripts, correct language marking, understandable mixed-language pronunciation where available and independent transcripts. Preserve screen-reader navigation when switching languages.

**Success criteria**

A learner completes a concept lesson, contextual question, assessment and revision in Hindi or Hinglish from an English source. Bilingual and access review confirms that meaning, validated technical notation, objective and source references remain equivalent, including fresh measurement items. Record barriers and comparable-pair eligibility under PRD Section 19.

**Traceability** — FR-003, FR-019, FR-022–FR-030, FR-031–FR-044, NFR-008, NFR-011.

## UJ-14. Low-connectivity learner accessing previously downloaded learning material

**Actor**

Adult learner with intermittent or constrained connectivity, using a supported browser and device text reader.

**Preconditions**

For download creation, the learner is authenticated, connected and has a usable lesson. For offline access, the standalone lesson text file has already been successfully downloaded and remains available on the device.

**Trigger**

The learner anticipates a connection interruption or later loses network access and wants to review the saved lesson.

**Main flow**

1. While connected, select the usable topic and prepare its lightweight standalone text lesson in the chosen teaching language.
2. Review the shared-device/local-copy warning and download the file. Confirm that the file is complete and available.
3. Open the saved UTF-8 text file in the device's text reader, optionally using assistive technology.
4. With connectivity unavailable, study the objectives, explanations, examples included in the lesson, glossary, available visual alternatives, source locators and revision information.
5. When connectivity returns, reopen MyTeacher AI and resume confirmed online lesson/assessment progress for still-authorized material.
6. Ask additional questions, perform online assessment or continue targeted online revision if desired.

**Alternative flows**

- The learner chooses the text-first online lesson on a constrained connection and keeps narration off to limit optional data use.
- If a previously downloaded file is an older revision, its revision/time information remains identifiable and the learner can fetch current content when connected.
- A learner takes personal notes locally. Such activity remains external to the product's recorded learning evidence.
- The learner deletes that material on a connected device. Existing downloaded text remains on their device, but new downloads, product source links and dependent active evidence are revoked. Retired summaries, if explicitly selected, are historical only.

**Failure scenarios**

- Connection interruption leaves a download incomplete or unavailable. Clearly identify failure and retry when connected.
- A learner has not downloaded the material before loss of connectivity or the local file is missing. The product cannot supply unseen content while offline and explains how to obtain it when connected.
- Dynamic source navigation, tutor questions and scoring are unavailable offline. Source locators remain readable and the original source can be inspected offline only if the learner separately has it.
- On reconnection, an interrupted assessment for available material retains confirmed state and offers safe retry without duplicate attempts. A stale request against deleted material is refused and cannot reconstruct content or create learning evidence.

**Expected system behaviour**

Provide a private, lightweight text download with readable standalone validated content, provenance and revision. Preserve authorized confirmed online progress and explain that deletion inside the product cannot erase copies already stored by the learner. Product access and new export/download requests remain governed by deletion policy.

**Accessibility considerations**

Use readable text structure, language-appropriate encoding, descriptive source locators and available nonvisual content equivalents. The local file must be independently openable by ordinary text readers and supported assistive technology. Download status, limits and failure messages should be accessible while connected.

**Success criteria**

The learner downloads a valid standalone lesson, disconnects, opens and reviews it without service calls, and later returns to the correct confirmed authorized progress state. Offline reading does not fabricate assessment history. On a separate deletion fixture, the product denies a new request and prior source access while the device-held copy remains readable.

**Traceability** — FR-012–FR-013, FR-019, FR-025, FR-028, FR-036–FR-042, FR-045, NFR-003–NFR-004, NFR-007, NFR-010.

```mermaid
flowchart TD
    A["Connected learner opens usable topic"] --> B["Review download notice and download lesson"]
    B --> C{"Local file complete?"}
    C -->|No| D["Retry when connected"]
    D --> B
    C -->|Yes| E["Open local text file"]
    E --> F["Disconnect and review lesson offline"]
    F --> G["Reconnect"]
    G --> H{"Material still authorized?"}
    H -->|Yes| I["Resume confirmed online progress"]
    I --> J["Online questions, assessment or revision"]
    H -->|No| K["No new access. Local file remains learner-controlled"]
```

Future extension: FR-054 covers richer interactive offline learning, retained practice attempts and synchronization with conflict handling. That future workflow requires separate acceptance and is excluded from the journey above.

## Journey coverage and validation

| Journey group | Primary persona contexts | Release test emphasis |
| --- | --- | --- |
| UJ-01–UJ-03 | All personas | Eligibility, optional preferences, PDF and separately validated .ppt/.pptx intake, private ownership, deletion controls, recovery and accessible quality states. |
| UJ-04–UJ-06 | STEM, Hindi-preferring, reading difficulties, accessibility users | Usable CLO, optional independent diagnosis, coherent teaching, contextual Q&A, traceable sources and unsupported visual/notation limitations. |
| UJ-07–UJ-10 | All personas | Validated objective alignment, fresh matched assessment evidence, rubric feedback, tentative gaps, revision, deletion and retired history, versioned active evidence and paired measurement eligibility. |
| UJ-11 | Blind and low-vision users. Learners choosing audio | Independent audio-first and assistive-technology access to the complete learning cycle. |
| UJ-12 | Deaf/hard-of-hearing users. Learners choosing text | Full equivalent text/caption journey without sound. |
| UJ-13 | Hindi-preferring learners and multilingual contexts | Educational and source equivalence across supported language modes. |
| UJ-14 | Constrained-connectivity learners. Accessibility users | Static download, independent offline reading, clear boundaries and online recovery. |

Adapt these scenarios with actual users and the approved pilot corpus. Include additional fixtures for FR-009 plain text upload, privacy controls, independent deletion/retired history, immediate access revocation, purge/backup restore and expiry, unsupported visual/notation dependencies, later invalidation, harmful/untrusted instructions and cross-account access. Execute per-format presentation acceptance fixtures and the fresh-pair learning evaluation cases, including skipped/uncertain items, exposure, incompatible versions, access blockers, deletion and cost attribution. Use the product-owner-approved release gates in [Scope](SCOPE.md#7-release-acceptance-criteria). Record the approved real-user access matrix and independent task outcomes for accessibility acceptance. Report engagement separately from actual learning gain, and keep these outcomes pending until measured.
