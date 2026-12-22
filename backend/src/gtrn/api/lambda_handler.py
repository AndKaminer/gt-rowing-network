"""AWS Lambda entry point: adapts API Gateway HTTP API events to the FastAPI app."""

from mangum import Mangum

from gtrn.api.app import app

handler = Mangum(app, lifespan="off")
