# MyTeacher AI

MyTeacher AI is an AI-powered learning platform designed to provide personalized and accessible education for learners with diverse needs.

## Project status

Module A provides adult student registration, sign-in, optional onboarding and a private profile dashboard. The React client uses a FastAPI modular monolith, PostgreSQL and a separate PostgreSQL-backed worker. Module B adds **My Learning Library** at `/library`. Upload permitted PDF, PPT, PPTX or UTF-8 TXT files, then open a document to check processing, source evidence and suggested learning topics. See the [Module B verification record](docs/implementation/MODULE_B.md).

## Run locally

Install Docker with Compose v2 or newer and Linux containers. Run the following from the repository root. The Python helper creates a private local `.env` or appends only missing keys, including the separate API and worker database passwords for existing installations. Keep all five values between restarts. If configuring manually, use independent random 64-character lowercase hex values for the five secrets in `.env.example`. The helper preserves existing values, including blanks.

```sh
python infrastructure/dev_env.py
docker compose config -q
docker compose up --build -d --wait
docker compose ps
```

Open [the app](http://localhost:5173) using localhost consistently. Select **Create an account**, confirm eligibility, then choose **Register** on Keycloak and use a development email and a password of at least 12 characters. Save preferences or skip to the dashboard. Sign out invalidates the application session. The next sign-in prompts for credentials again.

The local stack binds ports 5173, 8000, 8080 and 55432 to loopback. PostgreSQL, private MinIO storage and the development identity realm use separate persistent volumes. `docker compose down` keeps all three. Rebuild after source changes. The migration service runs before the API and worker. To apply pending revisions manually, run `docker compose run --rm migrate`. Inspect the API at [Swagger UI](http://localhost:8000/docs), [OpenAPI](http://localhost:8000/openapi.json), [health](http://localhost:8000/health) or [readiness](http://localhost:8000/ready).

## Library limits and storage

The document viewer pairs each source page or slide with its extracted text. Use **Generate visual previews** on older library entries to add visuals without replacing existing text or source references. Review marked positions for missing text, unsupported visual elements or rendering failures. A visual preview does not interpret a diagram.

Use a current Linux Docker engine with Landlock ABI 6 or later and seccomp. The compiler image includes LibreOffice Impress and substitute fonts. The API image excludes Office. A private temporary profile converts PPTX or legacy PPT directly to PDF, including hidden slides. A separate forced PowerPoint 97 import converts legacy PPT to PPTX for structured extraction. The parser rechecks that package. PDFium rasterizes both formats at 2,000 pixels on the long edge. Each stage runs in a separate process with a 32-second wall timeout, a 25-second CPU limit per process and no IP sockets. The converter has a 1,400 MiB address space limit and the renderer has 700 MiB. The worker uses two CPUs, 1,500 MiB of memory and 384 MiB of temporary storage. Unsupported kernel restrictions cause visual processing to stop. Extracted text remains available.

The authenticated API returns one checksum-verified JPEG at a time from a private range-readable object. Rendered frames are limited to 4 MiB each and 60 MiB total. The intermediate PDF is discarded. Zoom ranges from 50% to 300% of the available width. Static rendering may differ from the authoring application, particularly with missing fonts, animation, multimedia or complex layouts. A slide count mismatch prevents publication of incorrectly aligned visuals.

The default upload limit is 20 MiB (`UPLOAD_MAX_BYTES`, up to 100 MiB). The API streams spooled multipart files into private storage. Parsing runs in a Linux child process with a 23-second timeout, 16 CPU seconds, 640 MiB address space, a 300-page or slide limit (3,000 paragraphs for TXT) and a 1.5 million character limit. Reading order, headings and tables are best effort. Review the original when a page is flagged. Image interpretation and OCR are outside the MVP. Upload a text-based export if there is no usable text.

A matching active file in the same library is a duplicate. Retry is for transient failures. Delete revokes access, removes all extracted revisions and queues removal of the original and preview. Attempt aggregates are removed by default. Optional retired summaries are detached from the material and can be deleted separately. The worker also reconciles unreferenced objects older than one hour. Use a **dedicated** private `teacher-materials` bucket for each database and keep database and object backups together. The local service has no published S3 port. Outside Compose, configure `OBJECT_ENDPOINT`, `OBJECT_ACCESS_KEY` and `OBJECT_SECRET` for HTTPS and separate least-privilege service accounts. Do not deploy the shared local MinIO administrator credentials.

## Verification

Run against the development stack only. Backend tests migrate a temporary database, remove it after testing and create random synthetic accounts that remain in the local Keycloak realm. Frontend checks use Node 22.12 or newer.

```sh
docker compose run --rm --no-deps migrate alembic current
docker compose run --rm --no-deps migrate alembic check
docker compose exec -T api ruff check --no-cache .
docker compose run --rm --no-deps migrate python -m pytest -q
cd frontend
npm ci
npm run lint
npm test
npm run build
npx playwright install chromium
npm run e2e
```

For an isolated acceptance run, use a unique Compose project name, a separate environment file and unused ports. In PowerShell, from the root, run the following. Use the same project and environment flags for the verification commands above. Port overrides must stay fixed for a given realm volume because Keycloak imports the allowed callback only once.

```powershell
python infrastructure/dev_env.py .env.acceptance
$env:WEB_PORT="15173"
$env:API_PORT="18000"
$env:IDP_PORT="18080"
$env:DB_PORT="55442"
$env:COMPOSE_PROJECT_NAME="teacher-acceptance"
$env:COMPOSE_ENV_FILES=(Resolve-Path .env.acceptance).Path
docker compose up --build -d --wait
cd frontend
npm ci
npx playwright install chromium
npm run e2e
```

The browser test creates a synthetic adult identity and verifies registration, returning sign-in and the library upload, preview and deletion journey. It uses Docker Compose to generate small PDF, PPT and PPTX fixtures in the compiler image. Set `CHROME_CHANNEL=chrome` to use an installed Chrome instead of downloading Chromium. For frontend hot reload, stop the web container and run `npm run dev` in frontend. The default `VITE_API_URL` is `http://localhost:8000/api/v1`. Keep the browser origin aligned with `FRONTEND_ORIGIN`.

## Deployment boundaries

Compose is for local development. Keycloak handles passwords using Argon2. The app stores an issuer and subject binding and revocable session digests. The development stack uses HTTP cookies and a public PKCE client. Only the migration and temporary test setup uses the database administrator. Runtime roles have separate grants. Profile and preference row policies rely on a transaction-local learner ID set by the server. For deployment configure `ENVIRONMENT=production`, `SECURE_COOKIES=true`, a least-privilege PostgreSQL `DATABASE_URL` using the postgresql+psycopg scheme, a separate migration role, HTTPS endpoints and a confidential OIDC client. See [configuration](backend/app/config.py) for the exact environment fields. Use same-site origins and suppress query strings in proxy logs. The provider must support authorization code with S256 PKCE, RS256 and the registered callback. Account recovery and verification depend on provider configuration. The local realm has no email delivery.

## Documentation

- [Architecture decisions](docs/architecture/ARCHITECTURE_DECISIONS.md)
- [API contracts](docs/api/API_CONTRACTS.md)
- [Contributing guidelines](CONTRIBUTING.md)
