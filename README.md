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

To run the app locally, start each of these in its own terminal, then open http://localhost:5173:

```sh
just backend-dev     # API on :8000, docs at /api/docs
just frontend-dev    # web app, proxies /api to the backend
```

If `uv` or `pnpm` isn't found, [activate mise](https://mise.jdx.dev/getting-started.html) in your shell or prefix commands with `mise exec --`.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the workflow and standards.
