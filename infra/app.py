"""CDK app. Run through `just infra-synth`, which builds the Lambda package first."""

from pathlib import Path

import aws_cdk as cdk
from cdk_nag import AwsSolutionsChecks

from gtrn_infra.app_stack import AppStack
from gtrn_infra.web_stack import WebStack

REGION = "us-east-1"
LAMBDA_PACKAGE = Path(__file__).parent.parent / "backend" / "dist" / "lambda"

app = cdk.App()
env_name = app.node.try_get_context("env") or "dev"
if env_name not in ("dev", "prod"):
    raise ValueError(f"Unknown env {env_name!r}: use -c env=dev or -c env=prod")

env = cdk.Environment(region=REGION)
app_stack = AppStack(app, f"gtrn-{env_name}-app", env=env, lambda_package=str(LAMBDA_PACKAGE))
WebStack(app, f"gtrn-{env_name}-web", env=env, http_api=app_stack.http_api)

cdk.Tags.of(app).add("project", "gtrn")
cdk.Tags.of(app).add("env", env_name)
cdk.Validations.of(app).add_plugins(AwsSolutionsChecks(app))
app.synth()
