"""Enforce the PR size standard: fewer than 1000 added lines of non-test code (target < 500).

Counts lines *added* (not deleted) between the merge base with BASE and the working tree,
ignoring tests, docs, lockfiles and generated code. See CONTRIBUTING.md.

Usage: python scripts/pr_size.py [BASE]   (default BASE: origin/main)
"""

from __future__ import annotations

import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import PurePosixPath

LIMIT = 1000  # PRs must add fewer than this many lines of non-test code
TARGET = 500  # ...and ideally fewer than this

# Paths that don't count toward the limit (PurePosixPath.full_match patterns).
EXCLUDED_PATTERNS: dict[str, tuple[str, ...]] = {
    "test": (
        "**/tests/**",
        "**/test_*.py",
        "**/conftest.py",
        "**/*.test.ts",
        "**/*.test.tsx",
        "**/test-setup.ts",
    ),
    "docs": ("docs/**", "**/*.md"),
    "lockfile": ("uv.lock", "**/pnpm-lock.yaml"),
    "generated": ("frontend/src/api/generated/**",),
}


@dataclass(frozen=True)
class FileChange:
    path: str
    added: int


def exclusion_reason(path: str) -> str | None:
    """Return why a path is excluded from the count, or None if it counts."""
    p = PurePosixPath(path)
    for reason, patterns in EXCLUDED_PATTERNS.items():
        if any(p.full_match(pattern) for pattern in patterns):
            return reason
    return None


def parse_numstat(output: str) -> list[FileChange]:
    """Parse `git diff --numstat -z` output. Binary files (shown as '-') are skipped."""
    changes: list[FileChange] = []
    fields = output.split("\0")
    i = 0
    while i < len(fields) and fields[i]:
        added, _deleted, path = fields[i].split("\t", 2)
        i += 1
        if not path:  # rename/copy: the next two fields are the old and new paths
            path = fields[i + 1]
            i += 2
        if added != "-":
            changes.append(FileChange(path=path, added=int(added)))
    return changes


def git(*args: str) -> str:
    return subprocess.run(  # noqa: S603 - fixed git invocation, no shell
        ["git", *args],  # noqa: S607
        check=True,
        capture_output=True,
        text=True,
    ).stdout


def main(argv: list[str]) -> int:
    base = argv[1] if len(argv) > 1 else "origin/main"
    merge_base = git("merge-base", base, "HEAD").strip()
    changes = parse_numstat(git("diff", "--numstat", "-z", "--find-renames", merge_base))

    counted = [c for c in changes if exclusion_reason(c.path) is None]
    excluded = [c for c in changes if exclusion_reason(c.path) is not None]
    total = sum(c.added for c in counted)

    lines = [f"## PR size: {total} added lines of non-test code\n"]
    lines.append(f"Limit: fewer than {LIMIT}. Target: fewer than {TARGET}.\n")
    if counted:
        lines += ["| Counted file | Added |", "|---|---:|"]
        lines += [f"| `{c.path}` | {c.added} |" for c in sorted(counted, key=lambda c: -c.added)]
    if excluded:
        skipped = sum(c.added for c in excluded)
        lines.append(f"\nNot counted: {skipped} lines in {len(excluded)} excluded files.")
    report = "\n".join(lines)

    print(report)  # noqa: T201
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as f:
            f.write(report + "\n")

    if total >= LIMIT:
        print(  # noqa: T201
            f"::error::This PR adds {total} lines of non-test code; the limit is fewer than "
            f"{LIMIT}. Split it into smaller PRs."
        )
        return 1
    if total >= TARGET:
        print(  # noqa: T201
            f"::warning::This PR adds {total} lines of non-test code; the target is fewer than "
            f"{TARGET}. Consider splitting it."
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
