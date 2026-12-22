# Module B verification and continuation record

Branch `feature/module-b-universal-learning-compiler` builds on Module A at `667dcef`. Changes remain local. Preserve existing working files and persistent volumes. The product references are [PRD](../product/PRD.md), [scope](../product/SCOPE.md), [journeys](../product/USER_JOURNEYS.md), [personas](../product/PERSONAS.md) and [decisions](../architecture/ARCHITECTURE_DECISIONS.md). No separate blueprint was located.

## Implementation

The initial working tree included private storage, PDF and PPTX extraction, restricted rendering, worker integration, library management, visual navigation and tests. The continuation added genuine PPT and TXT ingestion, additional layout handling, quality controls, topic compilation, historical revisions, learner-facing objectives and evidence, search, batch upload, recent materials and retained summary choices.

- `backend/app/materials/` contains intake, storage, parser, rendering, compiler, worker integration, models and routes. `backend/app/runtime/{models,worker}.py` implements scoped durable work. `backend/app/{config,dev_roles,main}.py` handles configuration, grants and readiness.
- `backend/migrations/env.py` and `versions/{0003_materials.py,materials.sql,0004_topics.py,0005_outcomes.py,0006_fence_order.py}` create the document schema, revision-qualified source pages, CLO records and aggregate-only outcomes. Downgrade guards refuse destructive rollback when incompatible rows exist. Use a compatible isolated backup for recovery. Never downgrade the development database to run tests.
- `frontend/src/{App.tsx,api.ts,library/}` covers dashboard, client, upload, browsing, visual and topic views. Tests live in `backend/tests/{samples.py,test_materials.py}`, `frontend/src/library/Library.test.tsx` and `frontend/e2e/journey.mjs`. Other stack files include `.env.example`, `compose.yaml`, `backend/{Dockerfile,pyproject.toml}`, `infrastructure/dev_env.py` and `README.md`.

## HTTP and downstream contracts

All paths use `/api/v1`, the authenticated session and the existing response envelope except binary images and empty responses. Mutations require CSRF. Send a quoted UUID Idempotency-Key for uploads, retries, recompilation and deletion. Reuse the key only for the identical command.

| Method and path | Behavior |
|---|---|
| POST /materials/uploads | Multipart file plus metadata containing display_name, permission_confirmed and declared_format. Returns 202 and operation location. |
| GET /materials?q=&offset=0&limit=20 | Literal name search, newest first, maximum 50 records per request. |
| GET /materials/{id} or /materials/{id}/processing | Current state, limits on recovery and actionable warnings. |
| GET /operations/{operation} and POST /operations/{operation}/retry | Inspect or retry an eligible operation. Four total explicit material attempts including initial compile. |
| GET /materials/{id}/extracted-structures | Metadata, proposed sections, topics, per-position quality and unavailable previews. |
| GET /materials/{id}/pages/{position} | One-based page, slide or paragraph. Optional revision UUID selects historical blocks. |
| GET /materials/{id}/pages/{position}/preview | Private current JPEG for PDF and presentations. TXT uses source paragraphs. |
| GET /materials/{id}/topics and GET /materials/{id}/topics/{topic}/clo | Current outline and validated topic. Optional revision UUID on CLO selects a historical extraction. Check current before active use. |
| POST /materials/{id}/recompile | Re-extract immutable bytes and publish a new extraction and topic set atomically. A changed file is a separate upload. Rename does not rewrite evidence. |
| PATCH /materials/{id} | JSON display_name. |
| DELETE /materials/{id}?retain_summary=false | Immediately revoke access and delete source-linked records. True keeps only detached historical outcomes when present. |
| GET /retired-outcomes?offset=0 and DELETE /retired-outcomes/{id} | List or remove private aggregate history. No material or topic identifiers are returned. |

Use the schema in `compiler.CLO` as the consumption boundary. Pin material, source revision, extraction revision, topic, CLO and evidence identifiers. Resolve evidence by position and block reference within that extraction. Historical evidence is read-only. Unsupported schemas return a conflict. Definitions and glossary entries reference concepts. Explanations and examples reference source evidence. Each objective maps one concept and evidence block to three draft recall prompts with an answer key and rubric. Confidence values are heuristic weights. Pending review and inferred labels are not assertions of pedagogical correctness. Unknown prerequisites have no edges. This module generates no learner assessment results. FastAPI publishes the response models in OpenAPI. Summary and history responses exclude private object details.

## Local verification

Run in PowerShell from the repository root with an existing development environment. For a fresh default stack see [README](../../README.md). Use these values only with the existing b51 configuration.

```powershell
$env:COMPOSE_PROJECT_NAME = "teacher-b51"
$env:COMPOSE_ENV_FILES = ".env.b51"
$env:WEB_PORT = "15273"
$env:API_PORT = "18100"
$env:IDP_PORT = "18180"
$env:CHROME_CHANNEL = "chrome"
docker compose config -q
docker compose up -d --build --wait
docker compose ps
docker compose run --rm --no-deps migrate alembic current
docker compose run --rm --no-deps migrate alembic check
docker compose run --rm --no-deps migrate python -m pytest -q --tb=short --durations=5
ruff check backend
Set-Location frontend
npm.cmd run build
npm.cmd test
npm.cmd run lint
npm.cmd run e2e
```

The backend suite uses a temporary database and bucket. Browser and identity tests create synthetic identities in the development realm. The UI is at http://localhost:15273. The API is at http://localhost:18100. The default stack uses different ports.

## Corpus and limits

Generated English fixtures check ordered Motion and Botany sources, table cells, visual colors, captions, two-column placement, notation, profiles, retries and owner isolation. Both presentation formats include a titled classroom deck, two text boxes and a captioned image, plus visual-only and corrupt cases. Binary PPT fixtures are produced by Impress from synthetic slides. See tests for exact assertions. External reviewer approval of the Section 22 corpus, authoring-tool diversity, performance budgets, semantic equivalence of prompt pairs and manual assistive-technology review remain independent release checks.

Default maximum 20 MiB, 300 pages/slides or 3,000 TXT paragraphs, 1.5 million characters, 15,000 blocks. Up to ten files per sequential browser batch. The parser has 23 seconds wall time and 640 MiB address space. Conversion and rendering have 32 seconds per stage. See README for Linux kernel, temporary storage, font and deployment requirements. Image understanding, OCR, handwriting, DOCX and video are outside this release. Complex layout and notation require checking the original. No Module C implementation is included.



## Acceptance evidence

Paths below are relative to backend/app/materials or frontend/src/library. Test names refer to backend/tests/test_materials.py unless indicated. Automated evidence is limited to the listed cases.

| FR | Implementation | Evidence and boundary |
|---|---|---|
| 007 | routes, service, parser, visual | compile_and_delete, visual_order, extraction_limits and browser page colors. Text PDFs only. |
| 008 | pipeline, visual_child, parser | revision_contract, presentation_corpus and visual_order. Positive and adverse synthetic samples. Section 22 external reference sign-off remains open. |
| 009 | parser.plain, Upload | revision_contract, invalid_text and TXT browser navigation. UTF-8 with optional BOM. |
| 010 | service.validate, parser, visual_child | validation, converter_sandbox, extraction_limits, scanned_only_and_archive_safety. Restricted Linux runtime required. |
| 011 | service.view, runtime worker, Library | compile_and_delete, interruption_retry_and_fencing, Library.test and Chrome. Processing is stage-based. |
| 012 | routes, Library, models.Outcome | history_choice, isolation, compile_and_delete and Chrome rename/delete. Assessment results are synthetic test inserts only. |
| 013 | service.enqueue, routes.retry, pipeline | compiler_follows_identity_lock_order, interruption_retry_and_fencing, orphan_reconciliation, delete_during_processing, visual_failure_and_regeneration and frontend batch retry. |
| 014 | parser.pdf_page, ppt_page, plain | column_order_and_notation, visual_order and presentation_corpus. Irregular layouts and handwritten material lack reliable interpretation. |
| 015 | parser.normalize, compiler.compile_topics | compile_and_delete, partial_and_deleted_revisions, terminology_and_relationships. Heading and topic boundaries are suggestions. |
| 016 | compiler.Candidate, Concept | revision_contract and terminology_and_relationships. Textual cues only. No claim that the inferred edges form a complete prerequisite graph. |
| 017 | parser.table, Library.Content | compile_and_delete, merged_cells_and_notes and browser captions. Tables are visible but excluded from answer generation. |
| 018 | parser.ppt_page, Visual | image_only_slide_preserves_visual, presentation_corpus, merged_cells_and_notes. Alt text comes from the source. Explicit connector geometry conveys no causality. |
| 019 | models.Page, routes.page, Library.TopicPanel | revision_contract, visual_order and Chrome. Source storage keys stay private. |
| 020 | parser.normalize, pipeline.publish, compiler | partial_and_deleted_revisions, extraction_limits, image_only_slide_preserves_visual. Flagged blocks cannot supply answer keys. |
| 021 | compiler.CLO, models.Topic, routes.learning_object | revision_contract and partial_and_deleted_revisions. Version and dependency checks at generation and retrieval. |
| 022 | compiler.Item, Objective, CLO.coverage | revision_contract, partial_and_deleted_revisions. Short-answer recall templates with source keys. No human equivalence review yet. |
| 023 | 0004_topics, pipeline.current, routes.recompile | revision_contract, partial_and_deleted_revisions and interruption_retry_and_fencing. Versions are immutable until deletion. Historical blocks use the same original bytes and current preview. |


## Final local run and next acceptance actions

- The existing teacher-b51 development stack was upgraded in place to 0006_fence_order. Compose config validation and service health passed. Alembic current reported head, check reported no pending changes. The suite tested upgrade, guarded downgrade and upgrade in a temporary database.
- The final pytest command above also used -x. 63 passed in 376.25 seconds, with one Starlette TestClient deprecation warning about httpx. Ruff passed. The slowest integration case, visual_order[pptx], took 34.43 seconds under concurrent load. This is a test duration, not a processing SLA.
- TypeScript and Vite build passed. React Router emitted nonfatal module directive warnings. ESLint passed. Vitest passed 16 tests across two files.
- Chrome with Playwright passed registration, onboarding, profile, preferences, dashboard, logout, session and returning login plus PDF, PPTX, binary PPT and TXT. The browser checked rendered source colors, zoom, page/slide navigation, topic access, deletion, TXT evidence and revision 2. Automated axe and horizontal overflow checks passed for the tested screens at mobile and desktop sizes. They do not establish full WCAG conformance.
- A pre-fix browser run exposed a PostgreSQL deadlock between worker eligibility and authenticated status reads. The interrupted item was reclaimed. Migration 0006 now locks the fence before the learner. The contention test passed and Chrome completed twice after the change. Earlier failed browser runs may leave synthetic entries in their isolated development accounts.
- No known failing automated test remains. The generated corpus, rule-based candidates and automated accessibility checks do not replace independent review. For FR-008, record reviewer-approved references for representative original classroom PPT and PPTX files, then compare essential content and timing per PRD Section 22. For FR-015/016/018/020/021/022, review representative multilingual sources, topic boundaries, visual equivalence and diagnostic/reassessment scoring against the source. For accessibility, complete manual screen-reader and keyboard journeys. Confirm deployment resource and backup policies before pilot release. No production readiness or external sign-off is claimed.
