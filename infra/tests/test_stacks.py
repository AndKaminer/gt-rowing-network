from pathlib import Path

import aws_cdk as cdk
import pytest
from aws_cdk.assertions import Match, Template

from gtrn_infra.app_stack import AppStack
from gtrn_infra.web_stack import WebStack


@pytest.fixture(scope="module")
def templates(tmp_path_factory: pytest.TempPathFactory) -> tuple[Template, Template]:
    package: Path = tmp_path_factory.mktemp("lambda")
    (package / "placeholder.py").touch()
    app = cdk.App()
    env = cdk.Environment(region="us-east-1")
    app_stack = AppStack(app, "app", env=env, lambda_package=str(package))
    web_stack = WebStack(app, "web", env=env, http_api=app_stack.http_api)
    return Template.from_stack(app_stack), Template.from_stack(web_stack)


def test_lambda_matches_the_packaged_build(templates: tuple[Template, Template]) -> None:
    templates[0].has_resource_properties(
        "AWS::Lambda::Function",
        {
            "Handler": "gtrn.api.lambda_handler.handler",
            "Runtime": "python3.13",
            "Architectures": ["arm64"],
        },
    )


def test_api_is_throttled_and_only_routes_api_paths(templates: tuple[Template, Template]) -> None:
    templates[0].resource_count_is("AWS::ApiGatewayV2::Route", 1)
    templates[0].has_resource_properties(
        "AWS::ApiGatewayV2::Route", {"RouteKey": "ANY /api/{proxy+}"}
    )
    templates[0].has_resource_properties(
        "AWS::ApiGatewayV2::Stage",
        {"DefaultRouteSettings": {"ThrottlingRateLimit": 50, "ThrottlingBurstLimit": 100}},
    )


def test_site_bucket_is_private(templates: tuple[Template, Template]) -> None:
    templates[1].has_resource_properties(
        "AWS::S3::Bucket",
        {
            "PublicAccessBlockConfiguration": {
                "BlockPublicAcls": True,
                "BlockPublicPolicy": True,
                "IgnorePublicAcls": True,
                "RestrictPublicBuckets": True,
            }
        },
    )


def test_cloudfront_never_caches_api_responses(templates: tuple[Template, Template]) -> None:
    caching_disabled = "4135ea2d-6df8-44a3-9df3-4b5a84be39ad"  # AWS-managed policy id
    templates[1].has_resource_properties(
        "AWS::CloudFront::Distribution",
        {
            "DistributionConfig": {
                "CacheBehaviors": [
                    Match.object_like({"PathPattern": "/api/*", "CachePolicyId": caching_disabled})
                ]
            }
        },
    )
