# MyTeacher AI

MyTeacher AI is an AI-powered learning platform designed to provide personalized and accessible education for learners with diverse needs.

## Project status

Module A provides adult student registration, sign-in, optional onboarding and a private profile dashboard. The React client uses a FastAPI modular monolith, PostgreSQL and a separate maintenance worker.

## Run locally

Install Docker with Compose v2 or newer and Linux containers. Run the following from the repository root. The Python helper creates a private local `.env` or appends only missing keys, including the separate API and worker database passwords for existing installations. Keep all four values between restarts. If configuring manually, use independent random 64-character lowercase hex values for the four keys in `.env.example`. The helper preserves existing values, including blanks.

```sh
python infrastructure/dev_env.py
docker compose config -q
docker compose up --build -d --wait
docker compose ps
```

Open [the app](http://localhost:5173) using localhost consistently. Select **Create an account**, confirm eligibility, then choose **Register** on Keycloak and use a development email and a password of at least 12 characters. Save preferences or skip to the dashboard. Sign out invalidates the application session. The next sign-in prompts for credentials again.

The local stack binds ports 5173, 8000, 8080 and 55432 to loopback. PostgreSQL and the development identity realm use separate persistent volumes. `docker compose down` keeps both. Rebuild after source changes. The migration service runs before the API and worker. To apply pending revisions manually, run `docker compose run --rm migrate`. Inspect the API at [Swagger UI](http://localhost:8000/docs), [OpenAPI](http://localhost:8000/openapi.json), [health](http://localhost:8000/health) or [readiness](http://localhost:8000/ready).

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
docker compose --env-file .env.acceptance -p teacher-acceptance up --build -d --wait
cd frontend
npm ci
npx playwright install chromium
npm run e2e
```

The browser test creates a synthetic adult identity and verifies both first registration and returning sign-in. Set `CHROME_CHANNEL=chrome` to use an installed Chrome instead of downloading Chromium. For frontend hot reload, stop the web container and run `npm run dev` in frontend. The default `VITE_API_URL` is `http://localhost:8000/api/v1`. Keep the browser origin aligned with `FRONTEND_ORIGIN`.

## Deployment boundaries

Compose is for local development. Keycloak handles passwords using Argon2. The app stores an issuer and subject binding and revocable session digests. The development stack uses HTTP cookies and a public PKCE client. Only the migration and temporary test setup uses the database administrator. Runtime roles have separate grants. Profile and preference row policies rely on a transaction-local learner ID set by the server. For deployment configure `ENVIRONMENT=production`, `SECURE_COOKIES=true`, a least-privilege PostgreSQL `DATABASE_URL` using the postgresql+psycopg scheme, a separate migration role, HTTPS endpoints and a confidential OIDC client. See [configuration](backend/app/config.py) for the exact environment fields. Use same-site origins and suppress query strings in proxy logs. The provider must support authorization code with S256 PKCE, RS256 and the registered callback. Account recovery and verification depend on provider configuration. The local realm has no email delivery.

## Documentation

- [Architecture decisions](docs/architecture/ARCHITECTURE_DECISIONS.md)
- [API contracts](docs/api/API_CONTRACTS.md)
- [Contributing guidelines](CONTRIBUTING.md)
