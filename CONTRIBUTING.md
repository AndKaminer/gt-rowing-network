# Contributing

## Setup

1. Install [mise](https://mise.jdx.dev). It pins Python, Node, uv, pnpm and just (`mise.toml`).
2. In the repo root:
   ```sh
   mise install
   just setup      # Python + frontend deps, pre-commit hooks
   just check      # everything CI runs
   ```

Run `just` with no arguments to list all tasks.

## Workflow

- `main` is protected. All changes land through a pull request with green CI (`ci-ok` and `pr-title` checks).
- Branch from `main`; name branches `<type>/<short-description>`, e.g. `feat/invite-links`.
- PRs are **squash-merged**, and the **PR title becomes the commit message**, so it must follow
  [Conventional Commits](https://www.conventionalcommits.org): `type(scope): subject`.
  - Types: `feat`, `fix`, `perf`, `refactor`, `test`, `docs`, `build`, `ci`, `chore`, `revert`.
  - Optional scopes: `api`, `web`, `infra`, `db`, `auth`, `deps`, `docs`, `ci`.
  - Subject starts lowercase: `feat(api): add invite link redemption`.
- Commits inside a PR can be messy; only the title matters.

### PR size

- A PR **must add fewer than 1,000 lines of non-test code**. CI fails the `PR size` job (and so `ci-ok`) at 1,000 or more.
- **Aim for fewer than 500.** CI posts a warning above that, but doesn't fail.
- Only *added* lines count. Tests, docs (`docs/`, `*.md`), lockfiles and generated code don't count; the exact rules are in [`scripts/pr_size.py`](scripts/pr_size.py).
- Check before pushing with `just pr-size`. A PR that's too big gets split, e.g. models and migrations first, then the API, then the UI.

### Dependency changes

- **Every dependency change gets its own PR**: adding, updating or removing one is never mixed with features, fixes or refactors. Since PRs are squash-merged, each one is also its own commit on `main`, so it's easy to review and revert.
- This covers Python and npm packages (including lockfile-only changes), tools in `mise.toml`, GitHub Actions and pre-commit hooks.
- When a feature needs a new dependency, merge the PR that adds it first, then use it in the feature PR. When removing one, merge the PR that stops using it first.
- The only other changes allowed in the PR are those needed to keep CI passing with the dependency change, e.g. adapting to a breaking API change.
- Title them `chore(deps): ...`, as Dependabot does.

## Standards enforced in CI

| Area | Checks |
|---|---|
| Backend | `ruff check`, `ruff format --check`, `mypy --strict`, `pytest` with coverage |
| Frontend | `eslint` (strict type-checked, zero warnings), `prettier --check`, `tsc`, `vitest`, production build |
| Infrastructure | `cdk synth` with cdk-nag, for dev and prod |
| Security | `pip-audit`, `pnpm audit --prod` (also weekly), gitleaks, Dependabot |
| Repo | pre-commit hygiene hooks, `actionlint` for workflows, PR size (< 1,000 added non-test lines) |

Fix most lint and format issues automatically with `just backend-fix` / `just frontend-fix`.

## Design changes

Architecture lives in [`docs/design.md`](docs/design.md). Changes to behaviour or architecture update it (and its decision log) in the same PR. Larger standalone decisions can get an ADR in [`docs/adr/`](docs/adr/).

## Repository settings

The `main` branch ruleset is kept as code in [`.github/rulesets/main.json`](.github/rulesets/main.json). It and the other repo settings are applied by hand in the GitHub UI, following [`docs/runbooks/github-repo-settings.md`](docs/runbooks/github-repo-settings.md).
