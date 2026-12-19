# Contributing to MyTeacher AI

## Branches

`main` is the primary, stable branch. Do not develop or commit changes directly on `main`. Create a dedicated working branch from `main` for each task using a short, descriptive, lowercase, kebab-case name.

| Prefix | Purpose |
| --- | --- |
| `feat/` | New product functionality |
| `fix/` | Bug fixes |
| `docs/` | Documentation changes |
| `refactor/` | Code restructuring |
| `test/` | Test changes |
| `chore/` | Repository maintenance and tooling |

For example, `docs/architecture-foundation` identifies work on the architecture documentation.

## Commits

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification using the format `type(scope): description`. The scope is optional. Use a concise, imperative description and keep each commit focused on a related set of changes.

Examples:

- `feat: add learner preferences`
- `fix: handle invalid input`
- `docs(architecture): describe system boundaries`
- `chore: update repository configuration`

## Local development

- Work on a dedicated branch and keep unrelated changes separate.
- Follow the documented setup instructions, project conventions, and tooling as they become available.
- Run the applicable formatting, linting, and test checks before committing changes.
- Update relevant documentation when behavior or development workflows change.
- Keep dependencies necessary, reproducible, and appropriate to the task.
- Store credentials and machine-specific configuration locally. Never commit secrets, API keys, or populated environment files.
- Review changes with `git status` and `git diff` before staging and committing.
