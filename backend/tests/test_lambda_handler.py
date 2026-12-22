import json
from types import SimpleNamespace
from typing import Any

from gtrn.api.lambda_handler import handler


def http_api_event(path: str) -> dict[str, Any]:
    """A minimal API Gateway HTTP API (payload format 2.0) GET event."""
    return {
        "version": "2.0",
        "routeKey": "$default",
        "rawPath": path,
        "rawQueryString": "",
        "headers": {"host": "example.com"},
        "requestContext": {
            "http": {
                "method": "GET",
                "path": path,
                "protocol": "HTTP/1.1",
                "sourceIp": "127.0.0.1",
            },
            "stage": "$default",
        },
        "isBase64Encoded": False,
    }


def test_handler_serves_health_through_api_gateway_event() -> None:
    response = handler(http_api_event("/api/health"), SimpleNamespace())

    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {"status": "ok"}
