# GT Rowing Network — Design Doc

**Status:** Draft (in discussion)
**Author:** Andrew Kaminer
**Last updated:** 2026-12-17

---

## 1. Overview

A private, invite-only network for the Georgia Tech rowing community (current and former rowers, coaches, and parents) to connect around careers. Members who can help (by posting jobs, offering referrals, or offering coffee chats) are matched with members who are looking.

## 2. Goals and Non-Goals

### Goals
- Make it easy for people who can help to post an opportunity with very little effort, so that they actually do it.
- Make it easy for people who are looking to find opportunities and people (e.g. "alumni at Delta in Atlanta").
- Let job seekers search discreetly: a seeker's resume and goals are shared only with posters they choose to approach.
- Keep membership limited to the GT rowing community through invite-based signup that scales with the community.
- Keep hosting cheap and operations minimal while a solo developer runs it.
- Keep code and CI good enough that a larger team could pick the project up later.

### Out of Scope
- Open to all of GT or the general public.
- Replacing LinkedIn: no feed, posts, or endorsements.
- Real-time chat.

## 3. Scale and Constraints

| Dimension | Estimate |
|---|---|
| Total users (max) | ~10,000 |
| Concurrent users (peak) | ~200 |
| Cloud provider | AWS |

- **Team:** solo developer for now; the codebase and CI should be ready for a larger team.
- **Budget:** cheap; target is low tens of dollars per month at expected load.

## 4. Users and Access

### Who can join
Anyone associated with GT rowing: current rowers, alumni, coaches, and parents. Each member has an **affiliation** (one or more of: current athlete, alumnus/alumna, coach, parent) and the relevant years.

### How people join: invite-only
- No public signup. The only way to create an account is through an invite link.
- **Bootstrap:** an admin creates initial invite links and gives them to trusted founding members.
- **Referral:** any member can create invite links to bring in people they know.
- Every account records **who invited it**. The result is an invite tree that gives accountability, and it lets an admin review or deactivate a bad actor and, if needed, the people that member invited.
- Invite link mechanics are in §9.2.

## 5. Core Features

### 5.1 Accounts and invites
- Sign up only through an invite link (see §4).
- Members can create invite links for people they know. Admins can create bootstrap links.

### 5.2 Profiles (filled in as needed)
There is one account type. The profile grows only when a member does something that needs more information.

| Tier | When it's required | Fields |
|---|---|---|
| **Base profile** | At signup (about 1 minute) | Name, affiliation(s) and years. Optional: current employer, title, city, LinkedIn URL, photo |
| **Seeker profile** | The first time a member expresses interest in an opportunity; reused after that | Resume (PDF), major/degree, grad year, target roles, industries, and locations, short bio |

Posting an opportunity needs only the base profile, which keeps the effort low for the people we most need to participate.

### 5.3 Member directory
- Every member is listed by default.
- Search and filter by name, affiliation, years, employer, industry, and city.
- **Privacy controls:** a member can hide themselves from showing up in the directory.
- Email addresses are **not** shown in the directory.

### 5.4 Opportunities board
Three opportunity types share one lightweight posting form:

| Type | Example | Type-specific fields |
|---|---|---|
| **Job posting** | "Analyst opening at Delta, Atlanta" | Title, company, location, remote/hybrid/on-site, external link, "I can refer you" flag |
| **Referral offer** | "I can refer people at Google" | Company, kinds of roles |
| **Coffee chat offer** | "Happy to talk consulting careers" | Topics |

- Common fields: description, optional expiry date, open/closed status.
- Browse and filter by type, company, location, and industry.
- Posters can edit, close, or delete their own posts.

### 5.5 Expressing interest (the "poster decides" flow)
1. A seeker clicks **"I'm interested"** and writes a short note. If they don't have a seeker profile yet, they're asked to complete it first.
2. The poster receives an **email** with the note, a link to the seeker's profile, and the seeker's email address.
3. The poster replies by ordinary email **if they choose to**. The seeker never sees the poster's email address unless the poster writes back.
4. In the app, the poster sees the list of interested members for each post, and the seeker sees what they've expressed interest in.
5. Limits (e.g. one interest per seeker per post, plus a daily cap) protect posters from spam.

### 5.6 Admin
- Create bootstrap invite links.
- View the invite tree, and deactivate a member (optionally along with the members they invited).
- Remove opportunities.

### 5.7 Email (transactional only)
- Interest notifications to posters (5.5), plus account emails (verification, sign-in, password reset as applicable).

## 7. Architecture

### 7.1 Overview
A serverless web app on AWS: a React single-page app served from S3 through CloudFront, and a Python (FastAPI) API on Lambda behind API Gateway, backed by RDS PostgreSQL.

```mermaid
flowchart LR
    U[Browser] --> CF[CloudFront]
    CF -->|static assets| S3W[(S3: web app)]
    CF -->|/api/*| APIGW[API Gateway HTTP API]
    U -->|sign-in| COG[Cognito User Pool]
    APIGW -->|JWT authorizer| COG
    APIGW --> L[Lambda: FastAPI app]
    COG -->|sign-up triggers| LT[Lambda: auth triggers]
    subgraph VPC [VPC - private isolated subnets, no NAT]
        L --> RDS[(RDS PostgreSQL)]
        LT --> RDS
        L --> VPCE[SES VPC endpoint]
    end
    VPCE --> SES[Amazon SES]
    U -->|presigned upload/download| S3R[(S3: resumes and photos)]
```

### 7.2 Components

| Component | Choice | Notes |
|---|---|---|
| Frontend | React + TypeScript (Vite), static SPA | Hosted on S3 behind CloudFront. Typed API client generated from the backend's OpenAPI schema. |
| API | Python 3.13, FastAPI, as a single Lambda ("Lambdalith") | Uses an ASGI-to-Lambda adapter (e.g. Mangum). Runs locally with `uvicorn` with no AWS needed. |
| API front door | API Gateway HTTP API | Cheap; built-in JWT authorizer validates Cognito tokens before Lambda runs. CloudFront routes `/api/*` here, so the app uses a single domain and needs no CORS. |
| Database | RDS PostgreSQL, `db.t4g.micro`, single-AZ | Relational fit for members, invites, opportunities, and interests. Postgres full-text search plus indexes handles directory search at 10k users with no separate search service. |
| ORM / migrations | SQLAlchemy 2.x + Alembic | Migrations run as a deploy step. |
| Auth | Amazon Cognito | Details in §9. |
| File storage | S3 (private bucket) | Resumes and photos. Browser uploads and downloads directly with short-lived presigned URLs; the API only signs and authorizes. |
| Email | Amazon SES | Transactional only in the MVP. |
| Infrastructure as code | AWS CDK (Python) | All infrastructure in the repo and deployed from CI. |
| DNS / TLS | Route 53 + ACM | Domain to be registered through Route 53 (name TBD; `<domain>` below). |

### 7.3 Networking (avoiding the NAT gateway)
A NAT gateway costs about $32/mo, more than the rest of the stack combined, so the design avoids needing one:
- Lambdas run in **private isolated subnets** with RDS. They have no general internet access.
- **DB credentials:** RDS IAM authentication. The Lambda signs an auth token locally with its role, so there's no Secrets Manager call at runtime. An admin/migration secret still lives in Secrets Manager and is used only by the migration job.
- **S3:** presigned URLs are generated locally. A free S3 gateway endpoint covers any direct calls.
- **Cognito:** API Gateway validates JWTs, so the API never calls Cognito. Member deactivation is enforced by the app database (see §9), not by Cognito API calls.
- **SES:** the one outbound dependency, through a single **SES interface VPC endpoint** in one AZ (about $7/mo).
- If more outbound needs appear later, the fallback is a NAT instance (e.g. fck-nat on `t4g.nano`, about $3/mo) or more endpoints.

### 7.4 Request flow (example: express interest)
1. The SPA calls `POST /api/opportunities/{id}/interest` with a Cognito access token.
2. API Gateway validates the JWT and invokes the Lambda.
3. FastAPI resolves the member from the token's `sub`, checks the member is active, has a seeker profile, and is within rate limits, then inserts an `interest` row.
4. The API sends the notification email to the poster through SES. _(Revisit: an outbox table plus retry if delivery reliability becomes a concern.)_

### 7.5 Estimated monthly cost

| Item | Est. $/mo |
|---|---|
| RDS `db.t4g.micro` + 20 GB gp3 + backups | ~$14–16 |
| SES interface VPC endpoint (1 AZ) | ~$7–8 |
| Lambda, API Gateway, CloudFront, S3 | ~$1–3 (mostly within free tiers) |
| Cognito | ~$0 (within the free MAU tier at this scale) |
| Route 53 hosted zone + domain | ~$1–2 |
| SES sending | <$1 |
| **Total** | **~$25–30** |

## 8. Data Model

PostgreSQL. All primary keys are UUIDs, and all tables have `created_at` / `updated_at`. Enums are Postgres enums or check constraints.

```mermaid
erDiagram
    member ||--|| profile : has
    member ||--o| seeker_profile : "may have"
    member ||--o{ member_affiliation : has
    member ||--o{ invite : creates
    invite ||--o{ member : "redeemed by"
    member ||--o{ opportunity : posts
    opportunity ||--o{ interest : receives
    member ||--o{ interest : expresses
```

| Table | Key columns | Notes |
|---|---|---|
| `member` | `id`, `cognito_sub` (unique), `email` (unique), `first_name`, `last_name`, `role` (member/admin), `status` (active/deactivated), `invited_by` → member, `invite_id` → invite | One row per account. `invited_by` forms the invite tree. |
| `member_affiliation` | `member_id`, `type` (athlete/alumni/coach/parent), `start_year`, `end_year` | One member can have several (e.g. alum and now a coach). |
| `profile` | `member_id` (PK), `employer`, `title`, `city`, `industry_id`, `linkedin_url`, `photo_key`, `directory_visible` (bool), `hidden_fields` (text[]), `search_vector` (generated tsvector) | Base profile. GIN index on `search_vector`; B-tree indexes on filter columns. |
| `seeker_profile` | `member_id` (PK), `resume_key`, `major`, `degree`, `grad_year`, `target_roles` (text[]), `target_industry_ids` (uuid[]), `target_locations` (text[]), `bio` | Created the first time a member expresses interest. Visibility rules in §10.2. |
| `industry` | `id`, `name` | Controlled list, for consistent filtering. Company and city stay free text in the MVP. |
| `invite` | `id`, `code_hash` (unique), `created_by` → member, `label`, `max_uses`, `use_count`, `expires_at`, `revoked_at` | Stores only a SHA-256 hash of the code; the raw code exists only in the link. |
| `pending_signup` | `cognito_sub` (PK), `email`, `invite_id` | Bridges the pre-sign-up and post-confirmation triggers (§9.2). |
| `opportunity` | `id`, `poster_id` → member, `type` (job/referral/coffee_chat), `title`, `company`, `location`, `work_mode`, `external_url`, `can_refer`, `topics` (text[]), `description`, `industry_id`, `status` (open/closed), `expires_at` | Type-specific columns are nullable, with check constraints per type. |
| `interest` | `id`, `opportunity_id`, `seeker_id` → member, `note`, `withdrawn_at` | Unique on (`opportunity_id`, `seeker_id`). |
| `audit_log` | `id`, `actor_id`, `action`, `target_type`, `target_id`, `metadata` (jsonb) | Admin actions, deactivations, invite revocations, admin views of sensitive data. |

Files (resume, photo) live in S3 under `resumes/<member_id>/<uuid>.pdf` and `photos/<member_id>/<uuid>.<ext>`. The database stores only the keys.

## 9. Authentication and Authorization

### 9.1 Authentication (Cognito)
- **Cognito user pool** (Essentials tier, for choice-based sign-in). Self-service sign-up is enabled in Cognito but gated by a **pre-sign-up Lambda trigger** that requires a valid invite code (§9.2), so in practice nobody can sign up without an invite.
- **Sign-up:** invite link → enter email, name, and **password** → confirm email with a code → set up base profile.
- **Sign-in options** (the user picks each time):
  - **Email + password**, or
  - **Email one-time code**, for members who forgot their password or prefer not to use it.
- **Password reset** through Cognito's standard forgot-password flow (an email code).
- **UI:** a custom React sign-in and sign-up UI using the Amplify Auth library (frontend auth client only; we're not using the rest of Amplify), so invite codes and the UX are under our control.
- **Email delivery:** Cognito is configured to send through **SES** with our domain, instead of Cognito's default sender, which has a low daily cap.
- **Tokens:** short-lived access/ID tokens and a refresh token held by the Amplify library. API Gateway's JWT authorizer validates the access token on every API call.

### 9.2 Invite links
- An invite is a row with a random, unguessable code (≥128 bits). The link looks like `https://<domain>/join/<code>`.
- Attributes: `created_by`, `max_uses`, `use_count`, `expires_at`, `revoked_at`.
- **Defaults:**
  - Member links: up to 10 uses, expire in 30 days.
  - Admin links: configurable (e.g. 60 uses for a coach onboarding a freshman class).
- **Per-member limits:** a cap on active links per member (e.g. 5) so one account can't produce links without limit.
- **Redemption:**
  1. The SPA passes the code to Cognito sign-up as client metadata.
  2. The **pre-sign-up trigger** (Lambda, in the VPC) atomically claims a use with `UPDATE invites SET use_count = use_count + 1 WHERE code = $1 AND use_count < max_uses AND expires_at > now() AND revoked_at IS NULL RETURNING id`. If no row comes back, sign-up is rejected. On success it records a `pending_signup` (Cognito `sub`/email → invite id).
  3. The **post-confirmation trigger** creates the `member` row with `invited_by` / `invite_id` from the pending signup. This step is idempotent.
  - A sign-up that never confirms its email uses up a slot. That's acceptable; the creator can make another link.
- Members can see who joined through each of their links, and can revoke a link at any time.
- No post-signup approval: sign-up is immediate (decision 15). Trust comes from attribution in the invite tree.

### 9.3 Authorization
- The **app database is the source of truth** for roles and status. Cognito handles authentication only.
- `member.role`: `member` | `admin`. `member.status`: `active` | `deactivated`.
- On every request the API looks up the member by the token's `sub` and rejects deactivated members (403). Deactivation therefore works immediately, without calling Cognito or waiting for tokens to expire.
- Resource rules (enforced in the API layer, with tests):
  - Members edit only their own profile, opportunities, and invites.
  - Only the poster sees the list of people interested in their opportunity.
  - Admin routes require `role = admin`.
  - Seeker-profile visibility follows §10.
- The first admin is bootstrapped through a one-off CLI or migration script run against the production database.

## 10. Security and Privacy

### 10.1 Data handled
Personal information: name, email, affiliation, employer, city, LinkedIn, photo, and (most sensitive) **resumes and job-search intent**. No payment data and no official GT education records.

### 10.2 Visibility rules
| Data | Visible to |
|---|---|
| Base profile | All active members, minus fields the member hid. Not visible at all if `directory_visible = false`. |
| Email address | Never shown in the UI. Sent to a poster only in an interest notification. |
| Seeker profile and resume | **Only** the member themselves, and the posters of opportunities they have an active (non-withdrawn) interest in. If the seeker withdraws, that poster loses access. Admins can view only for moderation, and each view is recorded in `audit_log`. |
| Interest list for an opportunity | Only that opportunity's poster (and admins). |
| Invite tree | A member sees who joined through their own links; admins see the full tree. |

### 10.3 Controls
- **Transport and storage:** HTTPS only (CloudFront and ACM); RDS and S3 encrypted at rest; TLS required for DB connections.
- **S3:** all buckets private with Block Public Access. Resume and photo access only through **presigned URLs** (about 5-minute expiry), issued after an authorization check.
  - Uploads use presigned POST with content-type and size limits: PDF ≤ 5 MB for resumes; JPEG/PNG/WebP ≤ 2 MB for photos.
- **Input handling:** Pydantic validation on every endpoint. SQLAlchemy parameterized queries. React's default escaping, with no raw HTML rendering of user content.
- **Headers:** a CloudFront response-headers policy with a strict CSP, HSTS, `X-Content-Type-Options`, and `frame-ancestors 'none'`.
- **Abuse limits:**
  - API Gateway throttling (account and route level).
  - App-level limits: e.g. ≤ 10 interests per seeker per day, ≤ 5 active invite links per member.
- **Least privilege:** each Lambda gets its own IAM role with only the permissions it needs. No long-lived AWS keys anywhere: CI uses GitHub OIDC, and humans use IAM Identity Center.
- **Dependencies:** Dependabot, plus `pip-audit` / `npm audit` in CI.

### 10.4 Account deletion
Members can delete their own account. Deletion:
- hard-deletes `profile`, `seeker_profile`, affiliations, interests, and opportunities;
- deletes their S3 objects and their Cognito user;
- marks their invites as revoked;
- keeps rows for members they invited, with `invited_by` set to NULL.

`audit_log` keeps only the opaque member id. S3 noncurrent versions expire within 30 days, so deleted resumes don't linger in versions.

### 10.5 Legal and branding
- A simple privacy policy and terms page is required before launch.
- "Georgia Tech" names and logos are trademarks. Confirm with the club or GT what branding is allowed (§12).

## 11. Operations (Deployment, Monitoring, Backups, Cost)

### 11.1 AWS accounts
- **AWS Organization** with three accounts:
  - **management**: billing and Identity Center only; no workloads.
  - **dev**
  - **prod**
- Human access through **IAM Identity Center** (SSO), not IAM users.
- The CDK app deploys the same stacks to dev and prod with per-environment config (sizes, retention, deletion protection).

### 11.2 Repository layout (monorepo)
```
backend/     FastAPI app, SQLAlchemy models, Alembic migrations, tests
frontend/    React + Vite app, generated API client, tests
infra/       Python CDK app (stacks: network, data, auth, api, web, monitoring)
docs/        Design doc, ADRs, runbooks
.github/     CI/CD workflows
```

### 11.3 CI (GitHub Actions, on every PR)
- **Backend:**
  - `ruff` (lint and format), `mypy --strict`.
  - `pytest` against a real Postgres service container.
  - A migration check: `alembic upgrade head` on an empty database, then verify that autogenerate finds no diff.
- **Frontend:** `eslint`, `prettier --check`, `tsc`, `vitest`, production build.
- **Contract:** regenerate the TypeScript client from the OpenAPI schema and fail if it differs from what's committed.
- **Infrastructure:** `cdk synth` with **cdk-nag** security checks.
- **Security:** `pip-audit`, `npm audit`.
- `main` is protected: PRs require green CI. Required review is added once there's more than one developer.

### 11.4 CD
- **Merge to `main` → dev:**
  1. Build the Lambda artifact and the SPA.
  2. `cdk deploy` to dev.
  3. Run migrations.
  4. Upload the SPA to S3 and invalidate CloudFront.
- **Version tag `v*` → prod:**
  - The release workflow builds from the tag and then pauses on a GitHub **`production` environment with required reviewers**, so it needs an explicit approval before deploying.
  - It then runs the same steps against prod.
- **Migrations** run as a dedicated migration Lambda (in the VPC, using the admin DB secret), invoked by the pipeline **before** the new API code goes live. Migrations must stay backward compatible with the running code (the expand/contract pattern).
- **Rollback:** redeploy the previous tag. Because migrations are expand/contract, the previous code still works against the new schema.

### 11.5 Monitoring and alerting
- Structured JSON logs to CloudWatch (30-day retention in prod), each carrying a request id.
- CloudWatch alarms → SNS → email, for:
  - Lambda errors or throttles;
  - API 5xx rate;
  - RDS CPU, free storage, and connection count;
  - SES bounce and complaint rates.
- **AWS Budgets** alerts in each account (e.g. alert above $40/mo in prod).
- Optional: an external error tracker (e.g. Sentry's free tier) for frontend and backend exceptions.

### 11.6 Database operations
- Prod: automated backups with 7-day point-in-time recovery, deletion protection on, snapshot on stack deletion.
- **Connection limits:** the API Lambda's reserved concurrency is capped (e.g. 40), and each container holds a pool of size 1, so connections stay within `db.t4g.micro`'s limit. RDS Proxy is the upgrade path if that becomes a constraint.

### 11.7 Email (SES)
- Domain identity with DKIM, SPF, and DMARC set up through Route 53.
- Requesting SES **production access** (leaving the sandbox) is a pre-launch task; it needs a short justification and can take about a day.
- Bounce and complaint notifications → SNS. Addresses that bounce get suppressed.

### 11.8 Cost
| Environment | Est. $/mo |
|---|---|
| prod | ~$25–30 (see §7.5) |
| dev | ~$20–25 if always on; ~$10 if the dev database is stopped when idle |
| **Total** | **~$35–55** |

## 12. Open Questions

- **Domain name:** to choose and register through Route 53.
- **Branding:** may we use "Georgia Tech" / GT Rowing names and logos? Who at the club or GT should sign off?
- **Dev cost:** keep dev always on, or stop its database when idle (§11.8)?
- **Orphaned alumni:** how does an alum who doesn't know any current member get in? Option: a "request to join" form that admins review (post-MVP).

## 13. Decision Log

| # | Decision | Rationale | Date |
|---|---|---|---|
| 1 | Audience is the GT rowing community (athletes, alumni, coaches, parents) | High-trust niche community; matches the project's purpose | 2026-12-17 |
| 2 | Invite-only signup, bootstrapped with admin-issued links | Scalable trust: every member is vouched for by someone; no manual review queue | 2026-12-17 |
| 3 | MVP = profiles + directory and opportunities board; no in-app messaging | Messaging is the biggest complexity driver and email is enough to start | 2026-12-17 |
| 4 | Solo, low budget, team-grade code and CI | Current reality, plus a path to grow | 2026-12-17 |
| 5 | Base profile at signup; seeker profile built the first time a member expresses interest | Keeps posting effort low for helpers while seekers still give posters enough context | 2026-12-17 |
| 6 | MVP opportunity types: job posting, referral offer, coffee chat offer | Covers the main ways alumni help; seeker posts deferred | 2026-12-17 |
| 7 | "Poster decides" contact flow over email | No messaging system needed; protects busy posters | 2026-12-17 |
| 8 | Directory lists everyone, with per-field and full opt-out privacy controls | A useful directory from day one while respecting privacy (e.g. parents) | 2026-12-17 |
| 9 | AWS serverless: CloudFront/S3 SPA, API Gateway + Lambda, RDS Postgres | SQL fits the relational data and directory search; little to operate; ~$25–30/mo | 2026-12-17 |
| 10 | Python (FastAPI) backend as a single Lambda; React + TypeScript frontend | Developer's preference; one deployable that runs locally; typed client from OpenAPI | 2026-12-17 |
| 11 | AWS CDK in Python for infrastructure | Same language as the backend; native AWS support | 2026-12-17 |
| 12 | No NAT gateway: isolated subnets, RDS IAM auth, a single SES VPC endpoint | Saves ~$32/mo with no loss of function | 2026-12-17 |
| 13 | Cognito with password plus optional email one-time code at sign-in | Password as the main credential; the code covers forgotten passwords for infrequent users | 2026-12-17 |
| 14 | Invite links are reusable, capped, and expiring; admins can make larger links | Works in group chats and for onboarding a whole class; caps and expiry limit leak damage | 2026-12-17 |
| 15 | No post-signup approval | Least friction; accountability comes from the invite tree, link revocation, and deactivation | 2026-12-17 |
| 16 | App DB (not Cognito) holds roles and status; checked on every request | Immediate deactivation; Cognito stays a pure identity provider | 2026-12-17 |
| 17 | Seeker profiles visible only to the posters a seeker expressed interest in | Discreet job searching; hiring happens through posting, not by browsing candidates | 2026-12-17 |
| 18 | Separate dev and prod AWS accounts in an AWS Organization | Isolation between environments at no extra account cost | 2026-12-17 |
| 19 | Merge to main deploys to dev; prod deploys on a version tag plus manual approval in GitHub Actions | Deliberate, auditable prod releases | 2026-12-17 |
| 20 | Register the domain through Route 53 | Keeps DNS, certificates, and SES verification in one place | 2026-12-17 |
