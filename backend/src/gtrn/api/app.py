"""FastAPI application factory."""

from fastapi import APIRouter, FastAPI
from pydantic import BaseModel

# CloudFront forwards /api/* to API Gateway unchanged, so routes carry the prefix.
API_PREFIX = "/api"


class HealthResponse(BaseModel):
    status: str


router = APIRouter()


@router.get("/health")
def health() -> HealthResponse:
    return HealthResponse(status="ok")


def create_app() -> FastAPI:
    app = FastAPI(
        title="GT Rowing Network API",
        openapi_url=f"{API_PREFIX}/openapi.json",
        docs_url=f"{API_PREFIX}/docs",
        redoc_url=None,
    )
    app.include_router(router, prefix=API_PREFIX)
    return app


app = create_app()
