<!-- Title: Conventional Commits, e.g. "feat(api): add invite links". It becomes the squash commit message. -->

## What and why

<!-- What does this change, and why? Link issues or design doc sections (e.g. §9.2). -->

## How it was tested

<!-- Tests added/updated, manual steps, screenshots for UI changes. -->

## Checklist

- [ ] Adds fewer than 1,000 lines of non-test code, ideally fewer than 500 (`just pr-size`)
- [ ] Doesn't mix dependency changes (adding, updating or removing) with other changes
- [ ] Tests cover the change (authorization changes include tests in the authz suite, §11.3)
- [ ] Migrations, if any, are backward compatible with the running code (expand/contract, §11.4)
- [ ] No new path exposes seeker profiles, resumes or interest lists to non-owners or admins (§10.2)
- [ ] Design doc / ADRs / runbooks updated if behaviour or architecture changed
