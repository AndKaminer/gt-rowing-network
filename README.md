# GT Rowing Network

A private, invite-only career network for the Georgia Tech rowing community. See the [design doc](docs/design.md).

## Layout

```
backend/     FastAPI app, Lambda handlers, models, migrations, tests (Python, uv)
frontend/    React + TypeScript SPA (Vite, pnpm)
infra/       AWS CDK app (Python), not scaffolded yet
docs/        Design doc, ADRs, runbooks
.github/     CI workflows, PR template, Dependabot, branch ruleset
```

## Quick start

```sh
mise install && just setup && just check
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow and standards.
