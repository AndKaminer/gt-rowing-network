# GitHub repository settings

Repository settings applied by hand in the GitHub web UI. The `main` branch ruleset is kept as code in [`.github/rulesets/main.json`](../../.github/rulesets/main.json); after changing that file, re-import it (step 3).

## 1. Merge settings

**Settings → General → Pull Requests**

- [ ] Allow merge commits: **off**
- [x] Allow squash merging: **on**, default commit message **"Pull request title and description"**
- [ ] Allow rebase merging: **off**
- [x] Always suggest updating pull request branches
- [x] Allow auto-merge
- [x] Automatically delete head branches

## 2. Security

**Settings → Advanced Security** (called "Code security" on some accounts)

- Dependabot alerts: **Enable**
- Dependabot security updates: **Enable**
- Secret Protection / Secret scanning: **Enable**, and **Push protection: Enable**

(Dependabot *version* updates are configured by `.github/dependabot.yml` and need no setting.)

## 3. Branch ruleset for `main`

**Settings → Rules → Rulesets → New ruleset ▾ → Import a ruleset**, then choose `.github/rulesets/main.json`, check the form, and click **Create**. To update an existing one, delete the old `main` ruleset first, or edit it by hand to match the file.

After importing, check that it shows:

- Enforcement status: **Active**, no bypass list
- Target branches: **Default branch**
- Restrict deletions; Block force pushes; Require linear history
- Require a pull request before merging: 0 approvals, dismiss stale approvals, require conversation resolution, allowed merge method **Squash**
- Require status checks to pass: **require branches to be up to date**, checks **`ci-ok`** and **`pr-title`** (source: GitHub Actions)

If import isn't available, create the ruleset by hand with the settings above. The status-check picker only offers checks that have run at least once, so open a PR first so `ci-ok` and `pr-title` appear.

## 4. Actions

**Settings → Actions → General**

- Fork pull request workflows from outside collaborators: **Require approval for all outside collaborators**
- Workflow permissions: **Read repository contents and packages permissions**
- [ ] Allow GitHub Actions to create and approve pull requests: **off**
