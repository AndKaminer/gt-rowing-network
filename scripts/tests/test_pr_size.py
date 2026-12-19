import pytest

from scripts.pr_size import FileChange, exclusion_reason, parse_numstat


@pytest.mark.parametrize(
    ("path", "reason"),
    [
        ("backend/src/gtrn/api/app.py", None),
        ("frontend/src/App.tsx", None),
        ("infra/stacks/network.py", None),
        (".github/workflows/ci.yml", None),
        ("backend/tests/test_health.py", "test"),
        ("backend/tests/authz/helpers.py", "test"),
        ("backend/conftest.py", "test"),
        ("frontend/src/App.test.tsx", "test"),
        ("frontend/src/test-setup.ts", "test"),
        ("docs/design.md", "docs"),
        ("CONTRIBUTING.md", "docs"),
        ("uv.lock", "lockfile"),
        ("frontend/pnpm-lock.yaml", "lockfile"),
        ("frontend/src/api/generated/client.ts", "generated"),
    ],
)
def test_exclusion_reason(path: str, reason: str | None) -> None:
    assert exclusion_reason(path) == reason


def test_parse_numstat_handles_plain_renamed_and_binary_files() -> None:
    output = "\0".join(
        [
            "10\t2\tbackend/src/a.py",
            "3\t3\t",  # rename: old and new paths follow
            "frontend/src/old.ts",
            "frontend/src/new.ts",
            "-\t-\tfrontend/public/logo.png",
            "",
        ]
    )

    assert parse_numstat(output) == [
        FileChange(path="backend/src/a.py", added=10),
        FileChange(path="frontend/src/new.ts", added=3),
    ]


def test_parse_numstat_empty_diff() -> None:
    assert parse_numstat("") == []
