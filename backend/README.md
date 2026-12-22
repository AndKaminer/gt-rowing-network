# backend

FastAPI app, Lambda handlers, SQLAlchemy models and Alembic migrations (design doc §7, §11.2).

```
src/gtrn/
  api/        FastAPI app; `lambda_handler.handler` is the Lambda entry point
tests/
```

Run from the repo root: `just backend-test`, `just backend-lint`, `just backend-dev`.
