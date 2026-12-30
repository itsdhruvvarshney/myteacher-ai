# Repository Architecture

## Ownership boundaries

- `apps/web`: Frontend application, UI and browser-side logic.
- `apps/api`: Backend application, HTTP endpoints and server-side logic.
- `packages/api-client`: Shared TypeScript API contracts and client utilities.
- `infra/docker`: Docker and container infrastructure.
- `infra/scripts`: Development and infrastructure scripts.
- `.github/workflows`: CI and repository automation.

Frontend and backend dependencies are managed independently:

- pnpm manages JavaScript and TypeScript dependencies.
- uv manages Python dependencies and environments.

Do not place application-specific backend code in the frontend workspace
or frontend UI code in the backend workspace.
