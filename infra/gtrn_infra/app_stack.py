"""The API: FastAPI on Lambda behind an API Gateway HTTP API (design doc §7.2)."""

import json
from typing import Any

import aws_cdk as cdk
import jsii
from aws_cdk import aws_apigateway as apigw_v1
from aws_cdk import aws_apigatewayv2 as apigw
from aws_cdk import aws_iam as iam
from aws_cdk import aws_lambda as lambda_
from aws_cdk import aws_logs as logs
from aws_cdk.aws_apigatewayv2_integrations import HttpLambdaIntegration
from constructs import Construct

from gtrn_infra.nag import acknowledge

ACCESS_LOG_FORMAT = json.dumps(
    {
        "requestId": "$context.requestId",
        "time": "$context.requestTime",
        "ip": "$context.identity.sourceIp",
        "method": "$context.httpMethod",
        "path": "$context.path",
        "status": "$context.status",
        "latencyMs": "$context.responseLatency",
        "integrationError": "$context.integrationErrorMessage",
    }
)


@jsii.implements(apigw.IAccessLogSettings)
class JsonAccessLogs:
    """API Gateway access logs as JSON lines (CDK has no ready-made class for this)."""

    def __init__(self, log_group: logs.ILogGroup) -> None:
        self._destination = apigw.LogGroupLogDestination(log_group)
        self._format = apigw_v1.AccessLogFormat.custom(ACCESS_LOG_FORMAT)

    @property
    def destination(self) -> apigw.IAccessLogDestination:
        return self._destination

    @property
    def format(self) -> apigw_v1.AccessLogFormat:
        return self._format


class AppStack(cdk.Stack):
    def __init__(self, scope: Construct, id: str, *, lambda_package: str, **kwargs: Any) -> None:
        super().__init__(scope, id, **kwargs)

        function_logs = self._log_group("ApiFunctionLogs")
        # Own role instead of the AWS-managed one: it may write to its own log group only.
        role = iam.Role(
            self,
            "ApiFunctionRole",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com"),
        )
        function_logs.grant_write(role)

        function = lambda_.Function(
            self,
            "ApiFunction",
            runtime=lambda_.Runtime.PYTHON_3_13,
            architecture=lambda_.Architecture.ARM_64,  # must match `just lambda-package`
            handler="gtrn.api.lambda_handler.handler",
            code=lambda_.Code.from_asset(lambda_package),
            role=role,
            log_group=function_logs,
            logging_format=lambda_.LoggingFormat.JSON,
            memory_size=512,
            timeout=cdk.Duration.seconds(10),
        )

        self.http_api = apigw.HttpApi(self, "HttpApi", create_default_stage=False)
        self.http_api.add_routes(
            path="/api/{proxy+}",
            methods=[apigw.HttpMethod.ANY],
            integration=HttpLambdaIntegration("ApiIntegration", function),
        )
        apigw.HttpStage(
            self,
            "DefaultStage",
            http_api=self.http_api,
            auto_deploy=True,
            throttle=apigw.ThrottleSettings(rate_limit=50, burst_limit=100),
            access_log_settings=JsonAccessLogs(self._log_group("ApiAccessLogs")),
        )

        acknowledge(
            function,
            {"L1": "Python 3.13 is the project's pinned version (mise.toml); upgraded on purpose."},
        )
        acknowledge(
            self.http_api,
            {
                "APIG4": "Only the public health check exists. The Cognito JWT authorizer comes "
                "with the auth stack and must be in place before any member data is served."
            },
        )

    def _log_group(self, id: str) -> logs.LogGroup:
        return logs.LogGroup(
            self,
            id,
            retention=logs.RetentionDays.ONE_MONTH,
            removal_policy=cdk.RemovalPolicy.DESTROY,
        )
