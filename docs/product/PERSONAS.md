# MyTeacher AI — User Personas

**Status** — Draft design hypotheses for research and validation.

Related documents: [Product requirements](PRD.md) · [Scope](SCOPE.md) · [User journeys](USER_JOURNEYS.md)

## Purpose and evidence status

The six fictional personas represent distinct but overlapping learning contexts for the initial India-based adult higher-education STEM pilot. They are derived from the supplied product vision and target groups. No interviews, usage data or survey findings have been supplied. The scenarios, device access, preferences and learning behaviours below are hypotheses to validate through research. They do not describe representative or universal experiences.

Each persona emphasizes a learning job and testable design implications. A learner may belong to several groups, use several accommodation strategies, or change preferences over time. Recruit participants directly from relevant contexts, include variety within each group, and avoid inferring a disability or language proficiency from an observed preference. Participation and recording should be voluntary and accessible, with minimized personal data.

### Cross-persona validation needs

All learners need understandable control of private material and learning history (FR-006, FR-012, FR-041–FR-045, NFR-007, NFR-010). Validate that participants understand the [PRD deletion policy](PRD.md#data-lifecycle-and-deletion-policy): confirmed material deletion revokes source content and dependent records, removes its active evidence, and defaults to deleting its entire history. They may explicitly retain a minimal private retired attempt summary with no source content or live links, later delete it independently, or delete their account and all summaries. The retained summary does not support future personalization, mastery or learning gain measurement. Recompute independent surviving evidence. Explain product purge and backup windows and the local-copy boundary in accessible language.

All learners should also encounter clear limitations for complex STEM visuals, handwritten and uncertain notation, and receive only validated accessible objectives and assessments (FR-014, FR-017–FR-022, FR-031, FR-040). Test this boundary using supported and adverse fixtures rather than assuming all users will request visual alternatives.

## 1. Undergraduate STEM student — Aarav

| Attribute | Working hypothesis |
| --- | --- |
| Learning context | Adult undergraduate in an engineering or science course in India, studying primarily from lecture PDFs, slide decks and worked problems between classes. |
| Goals | Understand underlying concepts and prerequisite relationships. Apply a formula correctly. Identify weak topics before self-directed practice. |
| Current difficulties | Fragmented material, unfamiliar notation, insufficient explanatory examples and uncertainty about whether seemingly familiar content is understood. |
| Technology access | May use a personal smartphone and occasional laptop. Expects ordinary browser-based access with changing study locations. |
| Accessibility requirements | Clear headings, predictable navigation, readable equations and tables, adjustable pacing. May prefer audio at times. No disability assumption. |
| Language requirements | English teaching with optional Hindi/Hinglish explanation of difficult terms. |
| Typical learning behaviour | Skims lecture material, studies a concept, attempts a worked example, then asks a specific question or checks another source. Actual habits need observation. |
| Expected MyTeacher AI experience | Upload a permitted course file, see a grounded topic outline, choose a concept, take a brief diagnostic, learn through steps and examples, ask follow-ups, assess and revisit a specific gap. |

**Product requirements derived from this persona**

| Need | MVP requirement |
| --- | --- |
| Convert course sources into teachable topics | FR-007–FR-008, FR-014–FR-023 |
| Get structured, contextual explanations and source checks | FR-024–FR-030 |
| Practice and correct misconceptions | FR-031–FR-035 |
| Review progress and prioritize revision | FR-041–FR-044 |
| Understand limits of .ppt/.pptx processing and visual/notation quality | FR-008, FR-014, FR-018–FR-020, FR-040 |

**Validation hypothesis**

Given supported course material, including a reviewed .ppt or .pptx where relevant, the learner can find a topic, articulate its objective and complete the learning cycle without moderator intervention. A valid initial diagnostic and a fresh, comparable reassessment provide paired outcome evidence under PRD Section 19. Separately observe engagement and study satisfaction. The learner understands a flagged figure or equation and can replace a failed file if needed.

**Research prompts**

What happens between lectures and exams? Which kinds of STEM documents and mathematical notation are most challenging? How does the learner check whether an explanation or answer is trustworthy?

## 2. Hindi-preferring learner — Kavya

| Attribute | Working hypothesis |
| --- | --- |
| Learning context | Adult STEM learner studying English-language educational sources who sometimes understands conceptual explanations more easily in Hindi or mixed Hindi-English. |
| Goals | Understand technical ideas without losing discipline-specific English terminology. Connect revised concepts back to the original lecture material. |
| Current difficulties | Translation breaks across tools, ambiguous technical terms and explanations that alter a formula or definition. |
| Technology access | Smartphone with Hindi/English text input and optional headphones. Access to a desktop for longer study may vary. |
| Accessibility requirements | Appropriate language marking, readable Devanagari and Latin scripts, clear spacing, accessible narration pronunciation and text fallback if desired. |
| Language requirements | Self-selected Hindi, Hinglish or English. Hindi may use Devanagari. The preferred Hinglish script, register and terminology treatment need research. |
| Typical learning behaviour | Reads the English source, switches to the preferred teaching language when a concept is unclear, and checks original terminology before using it in class or an assessment. |
| Expected MyTeacher AI experience | Keep English material and source references intact, select Hindi or Hinglish teaching, see terminology and notation preserved, ask follow-ups and answer questions in a supported language. |

**Product requirements derived from this persona**

| Need | MVP requirement |
| --- | --- |
| Change language without losing learning state | FR-003, FR-028 |
| Keep technical content and original evidence accessible | FR-016, FR-019, FR-026, FR-029 |
| Complete feedback and assessment in a chosen supported language | FR-031–FR-035, NFR-011 |
| Use readable, accessible multilingual presentation | FR-037–FR-039, NFR-001 |

**Validation hypothesis**

An equivalent concept lesson is comprehensible in the preferred language and a bilingual reviewer confirms that objectives, quantities, terminology and source meaning remain equivalent. A comparable fresh assessment retains these properties. Record language/access-related barriers and exclusions from measured learning pairs rather than treating them as incorrect answers.

**Research prompts**

Which terms should remain in English? Which script is preferable for Hinglish? When does language switching help or hinder comprehension? How well does narration pronounce mixed-language technical content?

## 3. Blind or low-vision learner — Meera

| Attribute | Working hypothesis |
| --- | --- |
| Learning context | Adult STEM student who may rely on a screen reader and/or magnification for reading course content and navigating learning tools. |
| Goals | Study independently from original course materials, understand supported diagrams and notation, complete assessments and inspect progress. |
| Current difficulties | Inconsistent reading order in slides, unlabeled controls, images of formulas, visual-only tables and diagrams without meaningful alternatives. |
| Technology access | May use a keyboard, desktop or mobile screen reader, browser zoom, magnifier, headphones or a combination. Specific tools and proficiency vary. |
| Accessibility requirements | Semantic, keyboard-operable controls, reliable focus and announcements, adjustable text, contrast and reflow as relevant, complete diagram/table/notation text alternatives and optional controllable narration. |
| Language requirements | Any supported language chosen by the learner. Correct language marking and understandable pronunciation for mixed-language text. |
| Typical learning behaviour | Explores headings and controls, reads text linearly or navigates via assistive commands, revisits source locations and may use audio at a chosen pace. Some learners will prefer magnified text over audio. |
| Expected MyTeacher AI experience | Navigate onboarding, upload and topics without sight-dependent controls. Hear or read a structured explanation. Inspect references and visual alternatives. Answer and receive feedback independently. |

**Product requirements derived from this persona**

| Need | MVP requirement |
| --- | --- |
| Navigate all core learning actions independently | FR-005, FR-036, NFR-001, NFR-015 |
| Use reliable source references and objective-equivalent simple visual, table and notation descriptions | FR-014, FR-017–FR-022, FR-031, FR-040 |
| Choose audio or adaptable text | FR-037–FR-039 |
| Complete accessible assessment and inspect progress | FR-031–FR-035, FR-041–FR-044 |

**Validation hypothesis**

A participant completes the applicable core tasks independently using their habitual supported screen reader, keyboard or magnification, and retrieves objective-relevant information from reviewed simple diagrams, tables and notation. For an unsupported circuit, handwritten equation or ambiguous plot, the learner can identify the limitation and select an independently usable topic without being assessed on that detail. Apply the real-user and fixture thresholds in PRD Section 15. An inaccessible task is an access failure, not evidence of a knowledge gap.

**Research prompts**

Which screen-reader, magnification, language and device combinations are used? What makes a diagram or equation description instructionally sufficient? Does optional narration interfere with assistive technology, and how can users control it?

## 4. Deaf or hard-of-hearing learner — Rohan

| Attribute | Working hypothesis |
| --- | --- |
| Learning context | Adult higher-education learner who may rely on written explanations, captions, visual examples or sign language depending on context. |
| Goals | Access the same concepts, examples, corrections and feedback as someone listening to narration. Study in a mode that fits their language and access needs. |
| Current difficulties | Missing or inaccurate captions, important facts conveyed only in narration, and alerts that rely on sound. |
| Technology access | Smartphone or laptop, with optional headphones, hearing technology or preferred visual settings. Tool choices and hearing experience vary. |
| Accessibility requirements | Complete text and independent transcripts, synchronized readable narration captions, visible status/feedback, accessible diagrams, and no need to hear prompts for assessment. |
| Language requirements | Preferred written English, Hindi or Hinglish. Some learners may use Indian Sign Language. Advanced sign-language support is a separate future capability. |
| Typical learning behaviour | Reads explanations or captions, pauses at unfamiliar terms, revisits text and uses visual context. The learner may also choose narration with other support. |
| Expected MyTeacher AI experience | Select text-first learning, access identical teaching content with sound disabled, keep track of key terminology, answer via text and read all corrective feedback. |

**Product requirements derived from this persona**

| Need | Requirement and release |
| --- | --- |
| Access all instructional speech as text and synchronized captions | FR-038 (MVP), NFR-001 |
| Receive visible, understandable state changes | FR-011, FR-036, FR-039 (MVP) |
| Study and interact through written supported languages | FR-027, FR-028, FR-031–FR-035 (MVP) |
| Pursue optional sign-language experiences, if validated | FR-056 (Advanced) |

**Validation hypothesis**

With audio disabled, actual participants complete applicable core tasks independently and understand feedback. Reviewed narration fixtures demonstrate complete, accurate caption/transcript equivalents in the supported languages within the PRD Section 15 timing threshold. Missing or inaccurate essential content is a release-blocking access failure and invalidates an affected learning measurement item.

**Research prompts**

In which settings are captions, transcripts or sign language preferred? What caption segmentation and terminology are most usable? Which visual notifications are needed? Co-design future sign-language support with Deaf sign-language users.

## 5. Learner with reading difficulties — Ananya

| Attribute | Working hypothesis |
| --- | --- |
| Learning context | Adult undergraduate who may find dense, lengthy technical text tiring or challenging to track and benefits from flexible presentation. |
| Goals | Understand concepts at a chosen pace. Maintain orientation in a long explanation. Use practice to distinguish reading difficulty from conceptual uncertainty. |
| Current difficulties | Dense paragraphs, cramped typography, inconsistent terminology, distractions and losing place while switching between source and explanation. |
| Technology access | Smartphone or computer with adjustable text settings. May choose narration, a screen reader, or no assistive tool. |
| Accessibility requirements | Adjustable text size and spacing, clear headings, short sections, reduced motion, meaningful navigation, optional narration at adjustable speed, text recap and no forced timers. |
| Language requirements | English, Hindi or Hinglish as individually selected. Plain explanations with accurate technical vocabulary. |
| Typical learning behaviour | Alternates short reading episodes with examples, may listen while reading, takes breaks and returns to the last completed section. |
| Expected MyTeacher AI experience | Skip optional onboarding details, choose concise or detailed teaching, adjust presentation and optionally listen, revisit sections, answer without forced timing and continue from a specific misconception. |

**Product requirements derived from this persona**

| Need | MVP requirement |
| --- | --- |
| Control presentation and pace without disclosing health information | FR-004, FR-005, FR-039 |
| Follow structured, resumable learning steps | FR-025, FR-037, FR-041 |
| Clarify terms and use manageable examples | FR-026–FR-030 |
| Demonstrate understanding without unnecessary timing or sensory barriers | FR-031–FR-035, FR-036, FR-038 |

**Validation hypothesis**

A participant can adjust presentation and navigate lesson sections independently, resume after a break, and use optional narration independently of text. A fresh comparable assessment measures the same objective without forced timing or previously exposed solutions. Recording access barriers separately avoids attributing a presentation issue to conceptual understanding.

**Research prompts**

Which text properties, pacing controls and narration styles help in practice? Does concise text preserve sufficient educational detail? Which aspects of assessment presentation introduce avoidable barriers?

## 6. Learner with limited internet connectivity — Samir

| Attribute | Working hypothesis |
| --- | --- |
| Learning context | Adult STEM learner who studies across locations with variable network quality or limited data allowance. |
| Goals | Prepare material when connected, continue reviewing during connection loss, avoid wasted uploads and preserve completed learning actions. |
| Current difficulties | Interrupted uploads, media-heavy lessons, stale status, and uncertainty about whether answers or progress were saved. |
| Technology access | Possibly a lower-cost smartphone, occasional laptop access and intermittent or shared internet. Actual network routes, data plans and storage capacity vary. |
| Accessibility requirements | Text-first rendering, understandable connection/status alerts, retry controls, compact downloads and accessible file contents using available device tools. |
| Language requirements | Any supported teaching language. Downloaded lessons retain the selected language and technical/source references. |
| Typical learning behaviour | Uses connected periods to process material and ask questions, downloads a lesson to read later, and returns online to submit new answers and review progress. |
| Expected MyTeacher AI experience | Retry interrupted preparation, continue confirmed online progress after reconnection, download an accessible standalone lesson text file ahead of time and review it offline. |

**Product requirements derived from this persona**

| Need | Requirement and release |
| --- | --- |
| Recover from interrupted uploads and understand status | FR-010, FR-011, FR-013, NFR-003, NFR-004 (MVP) |
| Avoid unnecessary audio/media data consumption | FR-025, FR-037, FR-038, NFR-003 (MVP) |
| Resume confirmed learning state and assessment history | FR-031, FR-032, FR-041, FR-042, NFR-010 (MVP) |
| Read previously downloaded lessons independently | FR-045 (MVP) |
| Understand what local files survive deletion and how online learning evidence is revoked | FR-006, FR-012, FR-042–FR-045, NFR-007 (MVP) |
| Practice and synchronize richer learning activity offline once validated | FR-054 (Advanced) |

**Validation hypothesis**

Under an agreed constrained-network test, the learner can recover a failed upload and preserve valid confirmed progress. After disconnecting, the downloaded lesson remains readable in an available device text reader. If the learner later deletes that material, new product downloads and active evidence become unavailable, while the previously saved device copy remains under learner control.

**Research prompts**

When and where does connectivity fail? What are common device storage limitations? Which study activities are essential offline? What happens when an upload or answer submission fails?

## Research and validation plan

| Research activity | Intended evidence |
| --- | --- |
| Contextual interviews with adult learners across the six overlapping contexts | Typical materials, learning tasks, language choices, accessibility strategies, consent and constraints. |
| Observed learning sessions with permitted PDF, genuine .ppt/.pptx and TXT fixtures | Steps taken to find concepts, check evidence, interpret quality flags, identify misunderstandings and revise. Presentation feasibility is evaluated separately by the PRD Section 22 spike. |
| Moderated real-user assistive-technology and accessibility sessions | Independent essential-task completion, screen reader, keyboard-only, magnification, captions/transcripts, audio-first alternatives and mathematical notation. Record mode/configuration, attempted/completed counts, defect severity and retests under the [PRD release gate](PRD.md#real-user-accessibility-release-gate). |
| Bilingual STEM reviewer sessions | Terminology clarity, objective equivalence, source correctness and assessment agreement. |
| Controlled network interruption and offline review tasks | Recoverability, confirmed-state integrity, data resource concerns and downloaded text readability. |
| Deletion and retention comprehension tasks | Participants understand both material deletion choices, active-state retirement, separate summary/account deletion, retention/backup status and previously downloaded local copies. |
| Objective-aligned diagnostic to fresh reassessment | Use the [PRD measurement protocol](PRD.md#learning-effectiveness-measurement-protocol) with distinct, comparable items, expert correctness review, valid paired scores, exclusions, accessibility barriers and AI cost. Report engagement separately. |

Select participants with varied access modes and contexts, including overlapping personas, and meet the proposed minimum real-user coverage in PRD Section 15 once approved. Obtain voluntary permission, use participant-preferred formats and accommodations, and honor the deletion/retention policy for identifiable research records. Report qualitative patterns, accessibility completion and paired outcomes with limitations and sample context. Do not infer generalized learning improvement or persona validation from hypothetical scenarios. Update persona attributes and linked requirements based on observed evidence through the [scope-change process](SCOPE.md#8-scope-change-management).
