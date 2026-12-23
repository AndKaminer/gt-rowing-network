# infra

Python AWS CDK app (design doc §7.2, §11).

```
app.py            entry point; picks the environment with `-c env=dev|prod` (default dev)
gtrn_infra/
  app_stack.py    Lambda (FastAPI) + API Gateway HTTP API
  web_stack.py    CloudFront in front of the S3-hosted SPA and /api/*
  nag.py          helper for acknowledging cdk-nag findings
tests/
```

Still to come: network, data, auth, migrate and monitoring stacks, a custom domain, and deployment.

Run from the repo root: `just infra-synth` builds the Lambda package, synthesizes the templates and runs cdk-nag. It needs no AWS credentials and creates nothing.

If cdk-nag reports a finding, fix it. If it's a deliberate trade-off, call `acknowledge` on the specific construct with the reason.
