# infra

Python AWS CDK app (design doc §7.2, §11). Stacks: network, data, auth, migrate, app, web, monitoring.

Only the dependencies are set up so far (`pyproject.toml` here, CDK CLI in `mise.toml`). The stacks and a `cdk synth` + cdk-nag CI job come next.
