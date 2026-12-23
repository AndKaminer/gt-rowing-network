# GT Rowing Network — Design Doc

**Status:** Draft (in discussion)
**Author:** Andrew Kaminer
**Last updated:** 2026-12-18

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
| Cloud provider | AWS, `us-east-1` |

- **Team:** solo developer for now; the codebase and CI should be ready for a larger team.
- **Budget:** cheap; target is low tens of dollars per month at expected load.

## 4. Users and Access

### Who can join
Anyone associated with GT rowing: current rowers, alumni, coaches, and parents. Each member has an **affiliation** (one or more of: current athlete, alumnus/alumna, coach, parent) and the relevant years.

### How people join: invite-only
- No public signup. The only way to create an account is through an invite link.
- **Bootstrap:** an admin creates initial invite links and gives them to trusted founding members.
- **Referral:** any member can create invite links to bring in people they know.
- Every account records **who invited it**. The result is an invite tree that gives accountability, and it lets an admin review or deactivate a bad actor and, if needed, the people that member invited. Deactivation also revokes the member's invite links and closes their opportunities (§9.3).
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
- Every active member is listed by default. Deactivated and deleted members never appear in the directory or its search results, and their profile pages return "not found".
- Search and filter by name, affiliation, years, employer, industry, and city.
- **Privacy control:** a member can hide their whole profile from the directory. There are no per-field controls: every base-profile field except name and affiliation is optional, so a member who doesn't want to share something simply leaves it blank.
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
- Only open opportunities accept new interests.

### 5.5 Expressing interest (the "poster decides" flow)
1. A seeker clicks **"I'm interested"** and writes a short note. If they don't have a seeker profile yet, they're asked to complete it first.
2. The poster receives an **email** with the note, a link to the seeker's profile, and the seeker's email address.
3. The poster replies by ordinary email **if they choose to**. The seeker never sees the poster's email address unless the poster writes back.
4. In the app, the poster sees the list of interested members for each post, and the seeker sees what they've expressed interest in.
5. Limits (e.g. one interest per seeker per post, plus a daily cap) protect posters from spam.
6. A seeker can **withdraw** an interest. The poster then loses in-app access to the seeker profile and resume (§10.2), but withdrawal can't recall what the poster already has: the notification email (with the seeker's email address and note) and any resume they downloaded. The withdraw confirmation and the privacy policy say this plainly.

### 5.6 Reporting
- Any member can **report** a profile or an opportunity. A poster can also report an **interest note** they received.
- A report stores a snapshot of the reported content (e.g. the note's text), the reporter, and a reason. That way admins see exactly what was reported without browsing anyone's private data.
- Reporting an interest note discloses that one interest (seeker, opportunity, and note) to admins. That's the poster's choice, and the seeker's resume and seeker profile are **not** included.

### 5.7 Admin
Admins moderate **public content and reports only**. They have no access to seeker profiles, resumes, or interest lists (§10.2).
- Create bootstrap invite links.
- View the invite tree, and deactivate a member (optionally along with the members they invited). Deactivating a member also revokes their invite links and closes their opportunities (§9.3).
- Review reports. Remove opportunities. Deactivate members.

### 5.8 Email (transactional only)
- Interest notifications to posters (§5.5), plus account emails (verification, sign-in, password reset as applicable).

## 6. Success Metrics

A few simple numbers tell us whether the network is working. The most important is whether helpers post (the first goal in §2), because without opportunities nothing else matters.

| Area | Metric | Definition |
|---|---|---|
| Growth | Members | Accounts with `status = active` |
| Growth | Invite conversion | Sign-ups ÷ invite links created, per month |
| Engagement | Monthly active members | Members seen (any authenticated request) in the last 30 days |
| **Helpers** | **Posting rate** | % of members who have posted at least one opportunity |
| Helpers | New opportunities | Opportunities created per month, by type |
| Seekers | Interests | Interests expressed per month |
| Matching | Opportunity coverage | % of opportunities that get at least one interest within 30 days |
| Health | Moderation load | Reports opened per month, and deactivations |
| Health | Email delivery | Outbox emails that fail permanently (§7.4); SES bounce rate |

The targets are first guesses, to be revisited after the first few months.

**How it's measured, without breaking the privacy rules:**
- All metrics are **aggregate counts** computed in the app. A scheduled job emails a weekly summary to admins, and the same numbers appear on an admin-only stats page. Nobody needs database access (§10.4).
- Aggregates never identify a member. Interest metrics are totals only, so they're consistent with admins having no access to interest lists (§10.2).
- "Members seen" needs a `member.last_seen_at` column, updated at most once a day per member to avoid a write on every request.

**Not measured in the MVP:** whether posters reply, and whether anyone gets hired. Replies happen over ordinary email, outside the app. If we want this later, the cheapest option is a one-question follow-up email to the seeker ("Did you connect?") a couple of weeks after they express interest.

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
    EB[EventBridge Scheduler] -->|every minute| LO[Lambda: outbox sender]
    EB -->|every 5 minutes| LC[Lambda: Cognito cleanup, outside VPC]
    LC -->|AdminDeleteUser| COG
    LC -->|invoke| LI[Lambda: internal DB ops]
    subgraph VPC [VPC - private isolated subnets, no NAT]
        L --> RDS[(RDS PostgreSQL)]
        LT --> RDS
        LO --> RDS
        LI --> RDS
        LO --> VPCE[SES VPC endpoint]
    end
    VPCE --> SES[Amazon SES]
    U -->|presigned upload/download| S3R[(S3: resumes and photos)]
```

### 7.2 Components

| Component | Choice | Notes |
|---|---|---|
| Frontend | React + TypeScript (Vite), static SPA | Hosted on S3 behind CloudFront. Typed API client generated from the backend's OpenAPI schema. |
| API | Python 3.13 on ARM64, FastAPI, as a single Lambda ("Lambdalith") | Uses an ASGI-to-Lambda adapter (e.g. Mangum). Runs locally with `uvicorn` with no AWS needed. |
| API front door | API Gateway HTTP API | Cheap; built-in JWT authorizer validates Cognito tokens before Lambda runs. CloudFront routes `/api/*` here, so the app uses a single domain and needs no CORS. |
| Database | RDS PostgreSQL, `db.t4g.micro`, single-AZ | Relational fit for members, invites, opportunities, and interests. Postgres full-text search for keywords plus `pg_trgm` trigram indexes for partial and fuzzy name/company matching handles directory search at 10k users with no separate search service. |
| ORM / migrations | SQLAlchemy 2.x + Alembic | Migrations run as a deploy step. |
| Auth | Amazon Cognito | Details in §9. |
| File storage | S3 (private bucket) | Resumes and photos. Browser uploads and downloads directly with short-lived presigned URLs; the API only signs and authorizes. |
| Email | Amazon SES, sent through a transactional outbox | Transactional only in the MVP. The API never calls SES; it writes to an `outbox_email` table and a scheduled sender Lambda delivers (§7.4). |
| Infrastructure as code | AWS CDK (Python) | All infrastructure in the repo and deployed from CI. |
| DNS / TLS | Route 53 + ACM | Domain to be registered through Route 53 (name TBD; `<domain>` below). |

### 7.3 Networking (avoiding the NAT gateway)
A NAT gateway costs about $32/mo, more than the rest of the stack combined, so the design avoids needing one:
- All Lambdas except the Cognito cleanup Lambda (below) run in **private isolated subnets** with RDS. They have no general internet access.
- **DB credentials:** RDS IAM authentication for **every** Lambda, including the migration Lambda. Each Lambda signs an auth token locally with its role, so no Lambda ever calls Secrets Manager (which would need its own ~$7/mo endpoint). Each Lambda connects as its own Postgres role:
  - `app_migrator` owns the schema and is used only by the migration Lambda (§11.4).
  - `app_api`, used by the API, Cognito trigger, outbox sender, and internal DB ops Lambdas, has data read/write (DML) privileges only.
  - The RDS master password lives in Secrets Manager (RDS-managed), and no Lambda role has permission to read it. It's used once per environment, when the pipeline passes it to the migration Lambda to create those roles (§11.4), and after that only through break-glass (§10.4).
- **S3:** presigned URLs are generated locally. A free S3 gateway endpoint covers direct calls, e.g. deleting a member's files.
- **Cognito:** API Gateway validates JWTs, so the API never calls Cognito. Member deactivation is enforced by the app database (see §9), not by Cognito API calls. The one Cognito call the app needs, deleting the Cognito user when an account is deleted (§10.5), is made by a **Cognito cleanup Lambda that runs outside the VPC**. Every 5 minutes, EventBridge Scheduler runs it:
  1. It invokes the in-VPC **internal DB ops Lambda** to fetch deleted members whose `cognito_sub` is still set, and when each was deleted (for the alarm in §11.5). Invoking a Lambda goes through the Lambda service, so it needs no network path into the VPC.
  2. It calls `AdminDeleteUser` for each one. "User not found" counts as success, so the step is idempotent.
  3. It invokes the internal DB ops Lambda again to clear those `cognito_sub` values.
  - If a run fails, the next run picks the same members up again. The cleanup Lambda's role may only call `cognito-idp:AdminDeleteUser` on this user pool and invoke the internal DB ops Lambda. The internal DB ops Lambda has no API route and does only those two operations.
- **SES:** the one outbound dependency from inside the VPC, used only by the outbox sender Lambda (§7.4), through a single **SES API interface VPC endpoint** (`com.amazonaws.<region>.email`, not the SMTP endpoint) in one AZ (about $7/mo).
- **Metrics and logs:** Lambdas emit custom metrics with CloudWatch Embedded Metric Format, which means writing structured log lines. Lambda delivers logs through the Lambda service, so neither logs nor metrics need a CloudWatch endpoint.
- **Nothing else outbound:** backend code can't reach third-party services such as Sentry (§11.5).
- **Break-glass DB access** (§10.4) goes through an **EC2 Instance Connect Endpoint** in the VPC. It has no hourly charge (confirm on the pricing page) and needs no bastion host or NAT. Its security group allows outbound traffic only to RDS on port 5432, and the RDS security group allows inbound traffic from it. The endpoint lives in the `network` stack. Only the break-glass role may call `ec2-instance-connect:OpenTunnel`.
- If more outbound needs appear later, the fallback is a NAT instance (e.g. fck-nat on `t4g.nano`, about $3/mo) or more endpoints.

### 7.4 Request flow (example: express interest)
1. The SPA calls `POST /api/opportunities/{id}/interest` with a Cognito access token.
2. API Gateway validates the JWT and invokes the Lambda.
3. FastAPI resolves the member from the token's `sub`, checks the member is active, has a seeker profile, and is within rate limits, and that the opportunity is open (§5.4). Then, **in one transaction**, it inserts the `interest` row and an `outbox_email` row (`kind = interest_notification`, `ref_id` = the interest id). Either both are saved or neither is.
4. The API returns. It doesn't call SES, so an SES outage never fails the request or loses the notification.
5. **Outbox sender:** EventBridge Scheduler invokes the sender Lambda every minute. It claims due rows with `SELECT ... FOR UPDATE SKIP LOCKED`, so overlapping runs never send the same email twice, and then:
   - builds the email **at send time** from current data. If the interest was withdrawn or deleted in the meantime, or the poster is no longer active, it marks the row `skipped` and sends nothing;
   - sends through SES and marks the row `sent`;
   - on failure, increments `attempts` and sets `next_attempt_at` with exponential backoff. After 5 attempts the row is marked `failed`, which triggers an alarm (§11.5).
   - Sent and skipped rows are deleted after 30 days.

Notifications therefore arrive within about a minute, which is fine for email. Only the sender Lambda's role is allowed to call `ses:SendEmail`. Cognito's account emails don't go through the outbox: Cognito sends them through SES itself.

### 7.5 Estimated monthly cost

| Item | Est. $/mo |
|---|---|
| RDS `db.t4g.micro` + 20 GB gp3 + backups | ~$14–16 |
| SES interface VPC endpoint (1 AZ) | ~$7–8 |
| Lambda (including scheduled outbox and Cognito cleanup runs), API Gateway, CloudFront, S3 | ~$1–3 (mostly within free tiers) |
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
| `member` | `id`, `cognito_sub` (unique), `email` (unique, lowercased), `first_name`, `last_name`, `role` (member/admin), `status` (active/deactivated/deleted), `invited_by` → member, `invite_id` → invite, `last_seen_at` | One row per account. `invited_by` forms the invite tree. `cognito_sub`, `email`, and names are nullable so a deleted account can stay as a tombstone (§10.5). Partial index on `id` where `status = 'deleted' AND cognito_sub IS NOT NULL`, for the Cognito cleanup (§7.3). `last_seen_at` feeds the active-member metric (§6). Trigram (`pg_trgm`) GIN index on the full name. |
| `member_affiliation` | `member_id`, `type` (athlete/alumni/coach/parent), `start_year`, `end_year` | One member can have several (e.g. alum and now a coach). |
| `profile` | `member_id` (PK), `employer`, `title`, `city`, `industry_id`, `linkedin_url`, `photo_key`, `directory_visible` (bool), `search_vector` (tsvector) | Base profile. `search_vector` combines the member's name (from `member`), profile fields, and affiliations (from `member_affiliation`). Postgres generated columns can only read their own row, so it is kept up to date by triggers on those three tables. GIN index on `search_vector`, trigram GIN index on `employer`, B-tree indexes on filter columns. |
| `seeker_profile` | `member_id` (PK), `resume_key`, `major`, `degree`, `grad_year`, `target_roles` (text[]), `target_industry_ids` (uuid[]), `target_locations` (text[]), `bio` | Created the first time a member expresses interest. Visibility rules in §10.2. |
| `industry` | `id`, `name` | Controlled list, for consistent filtering. Company and city stay free text in the MVP. |
| `invite` | `id`, `code_hash` (unique), `created_by` → member, `label`, `max_uses`, `use_count`, `expires_at`, `revoked_at` | Stores only a SHA-256 hash of the code; the raw code exists only in the link. |
| `pending_signup` | `email` (PK, lowercased), `invite_id` | Bridges the pre-sign-up and post-confirmation triggers (§9.2). Keyed by email because the Cognito `sub` isn't relied on to exist yet when the pre-sign-up trigger runs. The post-confirmation trigger deletes the row once it creates the member. |
| `opportunity` | `id`, `poster_id` → member, `type` (job/referral/coffee_chat), `title`, `company`, `location`, `work_mode`, `external_url`, `can_refer`, `topics` (text[]), `description`, `industry_id`, `status` (open/closed), `expires_at` | Type-specific columns are nullable, with check constraints per type. |
| `interest` | `id`, `opportunity_id`, `seeker_id` → member, `note`, `withdrawn_at` | Unique on (`opportunity_id`, `seeker_id`). |
| `outbox_email` | `id`, `kind` (e.g. interest_notification), `ref_id`, `status` (pending/sent/skipped/failed), `attempts`, `next_attempt_at`, `last_error`, `sent_at` | Transactional outbox (§7.4). Stores a reference, not the email body, so the email is built from current data at send time. Partial index on (`next_attempt_at`) where `status = 'pending'`. |
| `report` | `id`, `reporter_id` → member, `target_type` (profile/opportunity/interest), `target_id`, `reason`, `content_snapshot` (jsonb), `status` (open/resolved/dismissed), `resolved_by`, `resolution_note` | Snapshot taken at report time, so admins never need to read the live private data. |
| `audit_log` | `id`, `actor_id`, `action`, `target_type`, `target_id`, `metadata` (jsonb) | Admin actions: deactivations (with the invite links revoked and opportunities closed as a result), invite revocations, opportunity removals, report resolutions. |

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
  1. The SPA passes the code to Cognito sign-up as client metadata. The user pool uses email as the username, case-insensitive. The triggers lowercase the email before using it.
  2. The **pre-sign-up trigger** (Lambda, in the VPC) hashes the code with SHA-256. Then, in **one transaction**, it:
     1. checks for a `pending_signup` row for this email. If there is one, it allows the sign-up without claiming another use. That makes the trigger **idempotent**: Cognito retries a trigger that times out, and a retry must not use up a second slot.
     2. otherwise claims a use atomically, but only on a link whose creator is still active:
        ```sql
        UPDATE invite i SET use_count = i.use_count + 1
        FROM member m
        WHERE i.code_hash = $1 AND m.id = i.created_by AND m.status = 'active'
          AND i.use_count < i.max_uses AND i.expires_at > now() AND i.revoked_at IS NULL
        RETURNING i.id
        ```
        If no row comes back, sign-up is rejected.
     3. inserts `pending_signup` (email → invite id). If that insert hits a unique violation, a concurrent attempt for the same email has already claimed a use. The trigger rolls back its own claim and allows the sign-up.
  3. The **post-confirmation trigger** acts only on sign-up confirmations (`triggerSource = PostConfirmation_ConfirmSignUp`). Cognito also fires it when a forgotten password is reset, and it ignores those. It reads the confirmed user's `sub` and email from the event. In one transaction, it creates the `member` row with `invited_by` / `invite_id` from the pending signup and deletes the `pending_signup` row. It is idempotent: `INSERT ... ON CONFLICT (cognito_sub) DO NOTHING`.
  - **Staying inside Cognito's 5-second trigger timeout:**
    - The trigger Lambdas are small: plain `psycopg`, without FastAPI or SQLAlchemy, and 1024 MB of memory for faster cold starts.
    - They connect during init.
    - They set `statement_timeout` to 2 s.
    - If a trigger still times out, the idempotency above makes Cognito's retry safe.
  - If an unconfirmed sign-up is retried, Cognito rejects it with `UsernameExistsException`. The UI then offers to resend the confirmation code and goes to the confirmation step. It never starts a new sign-up.
  - A sign-up that never confirms its email uses up a slot. That's acceptable; the creator can make another link.
- Members can see who joined through each of their links, and can revoke a link at any time.
- No post-signup approval: sign-up is immediate (decision 15). Trust comes from attribution in the invite tree.

### 9.3 Authorization
- The **app database is the source of truth** for roles and status. Cognito handles authentication only.
- `member.role`: `member` | `admin`. `member.status`: `active` | `deactivated` | `deleted`.
- On every request the API looks up the member by the token's `sub` and rejects members who aren't active (403). Deactivation therefore works immediately, without calling Cognito or waiting for tokens to expire.
- **Deactivating a member** is one transaction that:
  - sets `status = deactivated`;
  - revokes all of the member's invite links (`revoked_at = now()`);
  - closes all of their open opportunities (`status = closed`);
  - writes an audit log entry.
  When an admin also deactivates the members someone invited, each of them gets the same treatment. Four more checks back this up:
  - the invite-claim query refuses links whose creator isn't active (§9.2);
  - the outbox sender skips notifications to posters who aren't active (§7.4);
  - opportunity listings show only open opportunities from active posters;
  - the directory shows only active members (§10.2).
  Reactivation (if an admin reverses a deactivation) doesn't reopen links or opportunities; the member creates new ones.
- Resource rules (enforced in the API layer, with tests):
  - Members edit only their own profile, opportunities, and invites.
  - Only the poster sees the list of people interested in their opportunity.
  - Admin routes require `role = admin`.
  - **No admin override for seeker data.** Admin routes never return seeker profiles, resume URLs, or interest lists. The authorization check for those resources ignores `role` entirely, and tests enforce this.
  - Seeker-profile visibility follows §10.
- The first admin is bootstrapped by a one-off command run through the pipeline-invoked migration Lambda (§11.4), not through direct human database access (§10.4).

## 10. Security and Privacy

### 10.1 Data handled
Personal information: name, email, affiliation, employer, city, LinkedIn, photo, and (most sensitive) **resumes and job-search intent**. No payment data and no official GT education records.

### 10.2 Visibility rules
| Data | Visible to |
|---|---|
| Base profile | Visible to all active members, but only while its owner is active too. A member who sets `directory_visible = false` is hidden from the directory entirely. Deactivated members are hidden the same way; deleted members have no profile left (§10.5). Admins still see deactivated members in the invite tree and in admin tools. |
| Email address | Never shown in the UI. Sent to a poster only in an interest notification. |
| Seeker profile and resume | **Only** the member themselves, and the posters of opportunities they have an active (non-withdrawn) interest in. If the seeker withdraws, that poster loses in-app access, but keeps anything already sent or downloaded (§5.5). Admins **cannot** view them. |
| Interest list for an opportunity | Only that opportunity's poster. Not admins, except for a single interest the poster reports (§5.6). |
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
- **Dependencies:** Dependabot, plus `pip-audit` / `pnpm audit` in CI.

### 10.4 Operator access
Anyone who controls the AWS account can, in principle, reach the stored data. We can't prevent that technically, so the goal is to make operator access **deliberate, rare, and logged**:
- **No standing human access to prod data.** Humans have no database credentials for daily use. Schema changes go through the pipeline's migration Lambda.
- **Resume bucket policy** allows `s3:GetObject` only to the API Lambda's role (for issuing presigned URLs). Any other read requires changing the bucket policy first, and CloudTrail records that change.
- **CloudTrail** (management events in all accounts, plus **S3 data events on the resume bucket** in prod) goes to a log bucket in the management account. Workload-account admins can't quietly alter it.
- **Break-glass procedure** (documented in a runbook) for the rare cases that need direct data access, e.g. a production incident or a legal request:
  1. Assume a dedicated break-glass role through IAM Identity Center.
  2. That role triggers an alert email.
  3. Record why in an incident note.
  4. For database access, open a tunnel through the EC2 Instance Connect Endpoint (§7.3): `aws ec2-instance-connect open-tunnel` to the RDS instance's **private IP** on port 5432, because the CLI doesn't accept the RDS hostname. Connect with `psql` through the tunnel, using the master credential, which only the break-glass role and the `bootstrap-db` workflow may read (§11.4). CloudTrail records both the `OpenTunnel` call and the secret read.
  5. Close the tunnel when finished.
- **Honest privacy policy:** operators can technically access stored data, but don't, except to keep the service running or when legally required, and such access is logged.

### 10.5 Account deletion
Members can delete their own account. Deletion:
- hard-deletes `profile`, `seeker_profile`, affiliations, interests, and opportunities (with the interests other members expressed in them);
- deletes their S3 objects;
- marks their invites as revoked;
- turns the `member` row into a **tombstone** instead of deleting it: `email`, `first_name`, and `last_name` are set to NULL and `status` becomes `deleted`. The row keeps only its opaque `id`, `role`, `invited_by`, `invite_id`, and, briefly, `cognito_sub`;
- deletes their Cognito user **asynchronously**, within about 5 minutes, through the Cognito cleanup Lambda (§7.3), which then sets `cognito_sub` to NULL. Until then the API already rejects the account, because its status is `deleted`.

Keeping the tombstone matters for two reasons:
- **The invite tree stays intact.** Members they invited keep their `invited_by`, and the deleted member's own `invited_by` is kept too. A member who invited bad actors can't erase that trail by deleting their account. Admins see the tombstone as "Deleted member" in the tree.
- **References stay valid.** `invite.created_by`, `report.reporter_id`, `report.resolved_by`, and `audit_log.actor_id` keep pointing at a real row, and none of it identifies the person.

Because `email` is cleared and the Cognito user is deleted, the same person can later join again through a new invite. S3 noncurrent versions expire within 30 days, so deleted resumes don't linger in versions.

### 10.6 Legal and branding
- A simple privacy policy and terms page is required before launch. It must accurately describe the visibility rules (§10.2) and operator access (§10.4).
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
infra/       Python CDK app (stacks: network, data, auth, migrate, app, web, monitoring)
docs/        Design doc, ADRs, runbooks
.github/     CI/CD workflows, PR template, Dependabot, branch ruleset
```
- **Toolchain:** `mise.toml` pins Python, Node, uv, pnpm, and just, locally and in CI. Python is a **uv workspace** (one lockfile; members `backend` and `infra`); the frontend uses **pnpm**. A root `justfile` holds every task, and CI calls the same recipes, so `just check` locally matches CI.

### 11.3 CI (GitHub Actions, on every PR)
- **Backend:**
  - `ruff` (lint and format), `mypy --strict`.
  - `pytest` against a real Postgres service container.
  - A migration check: `alembic upgrade head` on an empty database, then verify that autogenerate finds no diff.
- **Frontend:** `eslint`, `prettier --check`, `tsc`, `vitest`, production build.
- **Contract:** regenerate the TypeScript client from the OpenAPI schema and fail if it differs from what's committed.
- **Infrastructure:** `cdk synth` with **cdk-nag** security checks.
- **Security:** `pip-audit`, `pnpm audit` (also on a weekly schedule), gitleaks, and pinned (by commit SHA) third-party actions.
- **Authorization tests:** a dedicated test suite asserts that seeker data (profiles, resume URLs, interest lists) is never returned to non-owners, including admins.
- Jobs are path-filtered, so a frontend-only PR skips backend jobs. A single always-running `ci-ok` job aggregates the results and is the required check, because a skipped required check would block merging.
- `main` is protected by a repository ruleset kept in the repo (`.github/rulesets/main.json`): PRs required, `ci-ok` and `pr-title` checks required, squash-merge only, linear history, no force pushes. Required review is added once there's more than one developer.
- PR titles must follow Conventional Commits (checked in CI), because the squash commit takes the PR title.
- **PR size:** a PR must add fewer than 1,000 lines of non-test code (CI fails otherwise); the target is fewer than 500 (CI warns). Tests, docs, lockfiles, and generated code don't count.

### 11.4 CD
- **Deploy steps.** The CDK app is split so that the schema changes before any code that uses it goes live:
  1. Build the Lambda artifacts and the SPA.
  2. **Foundation phase:** `cdk deploy` the `network`, `data`, and `migrate` stacks. The `migrate` stack holds only the migration Lambda, packaged with the new release's Alembic migrations. No code that serves traffic changes in this phase.
  3. **Migrate:** the pipeline invokes the migration Lambda (`alembic upgrade head`) and stops if it fails.
  4. **App phase:** `cdk deploy`, in this order:
     1. the `auth` stack: the user pool together with its Cognito trigger Lambdas. Keeping them in one stack avoids a dependency between stacks in both directions.
     2. the `app` stack: the API, the outbox sender, the internal DB ops Lambda, and the Cognito cleanup Lambda.
     3. the `monitoring` stack, whose alarms refer to those Lambdas.
     Every Lambda that uses the schema is deployed in this phase.
  5. Deploy the `web` stack, upload the SPA to S3, and invalidate CloudFront.
- **Merge to `main` → dev:** runs the deploy steps against dev.
- **Version tag `v*` → prod:**
  - The release workflow builds from the tag and then pauses on a GitHub **`production` environment with required reviewers**, so it needs an explicit approval before deploying.
  - It then runs the same deploy steps against prod.
- **Migrations** run in the dedicated migration Lambda, which is in the VPC and connects as `app_migrator` with RDS IAM authentication (§7.3). Migrations must stay backward compatible with the code that is still running (the expand/contract pattern): a migration that removes or renames something ships in a later release than the code change that stopped using it.
- **New environment bootstrap (once per environment):** the Postgres roles (`app_migrator`, `app_api`) and their `rds_iam` grants have to be created by the master user before IAM authentication works.
  - A manually triggered, approval-gated `bootstrap-db` workflow does this. It reads the RDS-managed master secret (the runner has internet access) and passes it in the invocation payload to the migration Lambda's bootstrap mode, which creates the roles. The Lambda never logs the payload.
  - Only this workflow's OIDC role and the break-glass role (§10.4) may read the master secret.
- **Rollback:** run the deploy steps for the previous tag **with step 3 skipped**. The database is already at a newer Alembic revision than the old code knows about, so `alembic upgrade head` from the old tag would fail. The migration Lambda also refuses to run when the database's revision isn't in its own migration history. Because migrations are expand/contract, the previous code still works against the new schema.

### 11.5 Monitoring and alerting
- Structured JSON logs to CloudWatch (30-day retention in prod), each carrying a request id.
- CloudWatch alarms → SNS → email, for:
  - Lambda errors or throttles;
  - outbox emails marked `failed`, or pending emails older than 15 minutes (custom metrics emitted by the sender Lambda in Embedded Metric Format, §7.3);
  - deleted members still waiting for Cognito cleanup after 1 hour (a custom metric from the Cognito cleanup Lambda);
  - API 5xx rate;
  - RDS CPU, free storage, and connection count;
  - SES bounce and complaint rates.
- **AWS Budgets** alerts in each account (e.g. alert above $40/mo in prod).
- Backend exceptions are logged as structured errors, with a CloudWatch metric filter and alarm. The in-VPC Lambdas can't reach an external error tracker (§7.3).
- Optional: an external error tracker (e.g. Sentry's free tier) for **frontend** exceptions only. The browser sends to it directly.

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
| 8 | Directory lists everyone; a member can hide their whole profile, with no per-field hiding | A useful directory from day one. Optional fields already cover partial sharing, so per-field controls add complexity for no benefit | 2026-12-17 |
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
| 21 | No "request to join" path for alumni without an existing contact | This is a career tool, not a social network; the invite-only model is enough | 2026-12-17 |
| 22 | Admins have no access to seeker profiles, resumes, or interest lists; moderation works through member reports with content snapshots | Job-search intent is the most sensitive data; moderation needs only public content and what reporters choose to share | 2026-12-17 |
| 23 | Operator access to prod data is deliberate and logged: no standing DB access, restrictive resume bucket policy, CloudTrail S3 data events, break-glass role with alerts | Operator access can't be technically prevented, so it's made visible and auditable instead | 2026-12-17 |
| 24 | Account deletion leaves an anonymized tombstone `member` row instead of deleting it | Keeps the invite tree and foreign keys intact without keeping personal data | 2026-12-18 |
| 25 | Email goes through a transactional outbox with a scheduled sender Lambda | Notifications are never lost when SES fails; retries come for free; only one Lambda can send email | 2026-12-18 |
| 26 | Success metrics are aggregate counts, delivered by a weekly admin email and an admin stats page | Measures whether helpers post and seekers engage without database access or per-member visibility into seeker activity | 2026-12-18 |
| 27 | Every Lambda, migrations included, uses RDS IAM auth with its own Postgres role; the master secret is used only for a one-time, approval-gated role bootstrap and break-glass | Nothing in the VPC can reach Secrets Manager without a ~$7/mo endpoint; IAM auth needs none and gives least-privilege DB roles | 2026-12-18 |
| 28 | Cognito users of deleted accounts are removed asynchronously by a scheduled Lambda outside the VPC, which invokes an in-VPC Lambda for the DB side | No Cognito endpoint needed (saves ~$7/mo per environment); idempotent and self-healing; the API already rejects deleted accounts in the meantime | 2026-12-18 |
| 29 | Deactivation revokes the member's invite links and closes their opportunities; invite claims and outbox sends also check the creator's or poster's status | A banned member must not keep bringing people in or keep collecting seekers' resumes and email addresses | 2026-12-18 |
| 30 | Invite redemption is idempotent and keyed by email, and the trigger Lambdas are kept small | Cognito retries trigger timeouts (5 s limit); the `sub` isn't relied on before confirmation | 2026-12-18 |
| 31 | Deploys run in two phases (network, data, and migrations first; then auth with its triggers, app, monitoring, and web); rollbacks skip migrations | The schema always changes before code that uses it; old code can't run a migration against a newer database | 2026-12-18 |
| 32 | The directory and profile pages show only active members | A deactivated bad actor shouldn't stay visible or contactable; consistent with hiding their opportunities | 2026-12-18 |
| 33 | Break-glass DB access goes through an EC2 Instance Connect Endpoint, which only the break-glass role can use | Gives the break-glass procedure a real path to the isolated database with no bastion, NAT, or extra endpoints to pay for; every tunnel is logged in CloudTrail | 2026-12-18 |
| 34 | AWS region `us-east-1` | CloudFront's ACM certificate must be there anyway; Cognito and SES fully available; no stacks spanning regions | 2026-12-18 |
| 35 | Toolchain: uv workspace, pnpm, mise for version pinning, just as task runner | Fast and reproducible; one pinned toolchain shared by local and CI | 2026-12-18 |
| 36 | Squash-merge only, Conventional Commit PR titles, `main` ruleset kept as code | Readable linear history; branch protection is reviewable and reproducible | 2026-12-18 |
| 37 | PRs add fewer than 1,000 lines of non-test code (target < 500), enforced in CI | Small PRs are easier to review and safer to deploy; tests are excluded so the limit never discourages testing | 2026-12-18 |
| 38 | Lambdas run on ARM64 (Graviton) | About 20% cheaper per GB-second than x86, with similar or better performance; dependencies need ARM wheels, and a missing one fails the package build in CI | 2026-12-22 |
