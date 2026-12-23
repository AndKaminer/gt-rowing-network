# Task runner. CI calls these same recipes, so `just check` locally == CI.
# Run `just` with no arguments to list recipes.

set shell := ["bash", "-euo", "pipefail", "-c"]

default:
    @just --list

# Install all dependencies (Python workspace + frontend) and git hooks
setup:
    uv sync --all-packages --locked
    cd frontend && pnpm install --frozen-lockfile
    uv run pre-commit install

# Run every check CI runs
check: backend-lint backend-test frontend-lint frontend-test frontend-build infra-synth audit

# ---------------------------------------------------------------- backend

# Run the API locally with reload on :8000
backend-dev:
    uv run uvicorn gtrn.api.app:app --reload --port 8000

backend-lint:
    uv run ruff check .
    uv run ruff format --check .
    uv run mypy

backend-test *args:
    uv run pytest --cov --cov-report=term-missing {{args}}

# Auto-fix lint and formatting
backend-fix:
    uv run ruff check --fix .
    uv run ruff format .

# ---------------------------------------------------------------- frontend

frontend-dev:
    cd frontend && pnpm dev

frontend-lint:
    cd frontend && pnpm lint
    cd frontend && pnpm format:check
    cd frontend && pnpm typecheck

frontend-test:
    cd frontend && pnpm test

frontend-build:
    cd frontend && pnpm build

frontend-fix:
    cd frontend && pnpm lint --fix
    cd frontend && pnpm format

# ---------------------------------------------------------------- infra

# Build the Lambda package (Linux ARM64) into backend/dist/lambda
lambda-package:
    rm -rf backend/dist/lambda
    uv export --package gtrn --no-dev --no-emit-workspace --frozen --quiet \
        | uv pip install --quiet --target backend/dist/lambda --only-binary :all: \
            --python-platform aarch64-manylinux2014 --python-version 3.13 -r /dev/stdin
    cp -r backend/src/gtrn backend/dist/lambda/
    find backend/dist/lambda -name __pycache__ -prune -exec rm -rf {} +

# Synthesize the CloudFormation templates and run cdk-nag; needs no AWS credentials
infra-synth env="dev": lambda-package
    cd infra && cdk synth --quiet -c env={{env}}

# ---------------------------------------------------------------- PR standards

# Added non-test lines vs BASE (limit < 1000, target < 500); CI runs this on every PR
pr-size base="origin/main":
    uv run --no-project python scripts/pr_size.py {{base}}

# ---------------------------------------------------------------- security

audit:
    uv export --all-packages --no-dev --no-emit-workspace --frozen --quiet \
        | uv run pip-audit --strict --disable-pip -r /dev/stdin
    cd frontend && pnpm audit --prod --audit-level high
