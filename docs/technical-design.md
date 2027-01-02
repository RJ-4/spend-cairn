# SpendCairn: Technical Design

*Version 2, 23 December 2026: Android app only, no website. Implements [spec.md](spec.md). IDs such as MON-5 refer to requirements there.*

> **Private, non-commercial hobby project** for up to 10 adult family members and friends. The design favours low cost and simplicity over high availability, and can be shut down cleanly at any time.

---

## 1. Concerns

| # | Concern | Response |
|---|---|---|
| T1 | **Removing the website does not lower the AWS cost.** The app still needs the server and database, and the website was almost free to host. With Amazon RDS and no yearly commitment, the total stays over budget. | Run PostgreSQL on our own server. This halves the cost. Agreed on 23 December 2026. See 1.1. |
| T2 | **With our own database, backups are our job.** A disk failure or mistake could lose up to one day of data. | Automatic nightly backup to separate storage, an alert if it fails, and a restore test in R1. |
| T3 | **Memory is tight on 2 GB**, because the database now shares it. | Measure without load in step 1.6, and under load before R1 is released (step 5.4). If it fails, move to 4 GB, which also fits the budget. See 1.2. |
| T4 | **App updates are manual.** People install each new APK themselves, so old versions stay in use. | The server keeps working with the previous app version and can require an update (APP-2). |
| T5 | **Losing the app's signing key** would force everyone to uninstall and reinstall. Their data is on the server and stays safe. | Keep two backups of the key, outside the repository. |
| T6 | **HTTPS without a domain is fairly new.** Certificates for a bare IP address last about 6 days, so renewal must work every time. | Set it up in the first week of R1, with an alert. The fallback is a free or cheap domain name. |
| T7 | **Chat may miss the 3-second target.** A question needs at least two AI calls. | Show the result card before the AI writes its text. Measure this at the start of R4. |
| T8 | **LangSmith can leak content through error messages.** Its documentation on hiding data does not mention errors. | Automatic tracing is off for real users. We send only approved fields (section 8.5). |
| T9 | **Redaction uses patterns, so it will miss some things** and will sometimes hide harmless numbers. | Accepted. Hidden values are restored before saving or display. |

### 1.1 Cost

Prices are from AWS's public price list for Mumbai, published 18 December 2026. They assume 730 hours per month, no commitment, ₹93 per US dollar and 18% GST.

| Item | 2 GB server | 4 GB server |
|---|---|---|
| EC2 (`t4g.small` or `t4g.medium`) | $8.18 | $16.35 |
| 20 GB disk | $1.82 | $1.82 |
| Public IPv4 address | $3.65 | $3.65 |
| **AWS with GST** | **about ₹1,500** | **about ₹2,400** |
| AI, backups and image storage | about ₹150 | about ₹150 |
| **Total per month** | **about ₹1,650** | **about ₹2,550** |

The same 2 GB setup with Amazon RDS would cost about ₹3,600.

| | PostgreSQL on our server (chosen) | Amazon RDS |
|---|---|---|
| Fits ₹3,500 without a commitment | Yes | No |
| Backups | Nightly, set up by us | Managed, to any point in time |
| Worst-case data loss | About a day | Minutes |
| Database updates | Ours, a few times a year | Mostly automatic |

It is the same PostgreSQL either way, so moving to RDS later means copying the data and changing the connection settings.

**AI:** about ₹115 per month, based on 1,500 categorizations and 600 chat messages. My token counts are estimates and will be measured. If 10 users reached their daily limits every day, AI alone would cost about ₹2,700, so the monthly cap (LIM-4) matters.

**Shutting down:** download a final backup to your PC, then delete the AWS resources by hand with the checklist in the setup guide. Everything we create has the tag `spend-cairn`, because a forgotten disk or address keeps costing money. Nothing is committed.

### 1.2 Memory

A 2 GB server has about 1.8 GB usable. The limits are estimates. The use without load was read on 26 December 2026 with version `0.1.2` of both services, an empty database and no traffic (step 1.6).

| Part | Limit | Use without load |
|---|---|---|
| Operating system, Docker and AWS agent | none, estimated at 350 MB | about 600 MB |
| Caddy (HTTPS) | 64 MB | 12 MB |
| Spring Boot (320 MB heap) | 700 MB | 171 MB |
| AI service (one process) | 400 MB | 127 MB |
| PostgreSQL | 256 MB | 55 MB |

About 860 MB was still available, and 17 MB of swap was in use. The first row is what remains of the used memory without the containers, so it is approximate.

**The four limits do not all fit at once.** They add up to 1,420 MB, and with the 600 MB outside the containers that is about 190 MB more than the server has. Without load this does not matter, because the containers use only about 365 MB. The load test shows whether it does under load.

**JPA needs more memory** ([decision 0011](decisions/0011-jpa-for-database-access.md)). This was measured on the owner's PC, **not on the server**, with the same 320 MB heap limit, after 400 requests and a garbage collection. The memory committed by Java rose from 261 MB to 319 MB, and the live objects in the heap from 23 MB to 33 MB. The table above is from before this change, and the load test of step 5.4 will show the memory use on the server with JPA.

A 1 GB swap file absorbs short peaks. The R1 test passes if no container is killed or restarted, swap use stays flat, and PERF-1 is met during a 30-minute load test. That test is step 5.4 of the plan, because it needs expenses in the database. If it fails, switch to 4 GB. That means stopping the server, changing its size and starting it again.

---

## 2. Architecture

A short overview is below. Larger diagrams are in [architecture/](architecture/): [components and services](architecture/components.md), and [build and deployment](architecture/build-and-deployment.md).

```
     Android app (Kotlin)
              |
              | HTTPS (443)
+-------------|-----------------------------------------------+
| EC2, Mumbai v                                               |
|   +-------------------+                                     |
|   | Caddy (HTTPS)     |                                     |
|   +---------+---------+                                     |
|             v                                               |
|   +-------------------------------+      +----------------+ |
|   | Spring Boot                   |----->| AI service     | |
|   | 8080: API for the app         |      | FastAPI +      | |
|   | 8081: internal AI tools       |<-----| LangGraph      | |
|   | rules, permissions, redaction |      | no DB access   | |
|   +---------+---------------------+      +-------+--------+ |
|             v                                    |          |
|   +-------------------+                          |          |
|   | PostgreSQL        |                          |          |
|   +---------+---------+                          |          |
+-------------|------------------------------------|----------+
              | nightly backup                     | HTTPS
              v                                    v
         Amazon S3                      Claude API, LangSmith
```

### 2.1 Main decisions

| Decision | Reason |
|---|---|
| **Native Android app in Kotlin** | Only Android is needed, and Kotlin is close to Java. React Native would add a layer without a second platform to justify it. Agreed on 23 December 2026. An iPhone version later would mean a separate app. |
| **All rules stay on the server** | The app shows data and sends requests. Old app versions therefore cannot calculate wrong totals. |
| **PostgreSQL runs on the same server** | Cost (section 1.1) |
| **Spring Boot is one application**, split into modules | One developer and one server |
| **Redaction happens in Spring Boot**, before anything reaches the AI service | One place to test. The AI service, the AI provider and LangSmith never receive the original values. |
| **"My expense" is calculated by the database**, in one generated column | The formula exists once, so screens cannot disagree (MON-10). |
| **One query service produces every total** | Home, list, analysis and chat all use it. |
| **Random session tokens stored on the server, not JWTs** | Blocking and "log out all" must work immediately. |
| **Money is stored as exact decimals** (`numeric`, `BigDecimal`) | Exact, and readable in the database ([decision 0008](decisions/0008-money-as-exact-decimals.md)) |

**Also considered:** storing everything only on the phone, with no server. It would cost almost nothing, but it loses data with the phone and removes the admin panel, a safe place for the AI key, and the Java and Python work you want to do.

### 2.2 Technology

| Layer | Choice |
|---|---|
| Android app | Kotlin, Jetpack Compose, Credential Manager (Google login), Retrofit and OkHttp |
| Backend | Java 25 (LTS), Spring Boot 4.2 (free support until 31 December 2027), Spring Security 7, Spring Data JPA (Hibernate 7.4) with SQL for reports, Lombok for the getters of entities and MapStruct for copies of many fields ([decision 0011](decisions/0011-jpa-for-database-access.md)), Flyway |
| AI service | Python 3.13, FastAPI, LangGraph, `langchain-anthropic` |
| AI model | `claude-haiku-5-5` at low effort, set by configuration |
| Database | PostgreSQL 19, the same major version on your PC, in the pipeline and on the server |
| Hosting | Docker Compose on EC2 (ARM) with Ubuntu 26.04 LTS. AWS resources are created by hand in the console. |
| Tests | JUnit, Spring Modulith 2.2, pytest, Compose UI tests, k6 |

Pin exact versions when each part is set up.

### 2.3 Repositories

There are four public GitHub repositories. `spend-cairn` holds everything shared, and the other three are cloned inside its folder:

```
spend-cairn/               shared repository
  docs/                    intent, spec, design, plan, decisions, architecture diagrams
  infra/                   Server scripts, Compose files, Caddy configuration
  .gitignore               ignores the three folders below
  spend-cairn-api/         own repository: Spring Boot backend
  spend-cairn-android/     own repository: Kotlin app
  spend-cairn-ai/          own repository: FastAPI and LangGraph
    evals/                 AI test sets (made-up data only)
```

**Where documents go:** anything that describes what the app does, or affects more than one repository, goes in `spend-cairn/docs/`. Each of the other repositories has a README with its purpose, how to run and test it, and a link to the shared documents. Notes that matter only to that code also stay there. The API reference is generated from the code in `spend-cairn-api`. Each repository also has an `AGENTS.md` with the rules for coding agents, which is updated together with the code.

**Because the repositories are public,** they must never contain passwords, keys, the app's signing key, the server's address, database backups, or real names, email addresses or expenses. Only the code and documents are public. The app itself is still shared only with family and friends.

Backend modules: `auth`, `user`, `expense`, `reporting`, `collection`, `ai` (redaction, limits, categorization), `chat`, `admin`, `common`. A module shows the others only its root package and the packages it marks for them. A Spring Modulith test checks this ([decision 0012](decisions/0012-packages-by-layer-and-module-check.md)).

**Layers:** each layer calls only the one below it.

| Repository | Layers |
|---|---|
| `spend-cairn-api` | Controller, service, repository, each a package inside its module, except in `common`. The data they pass is in `entity` (database), `dto/request` and `dto/response` (API), `enums` and `model` (between layers). MapStruct mappers are in the module's `mapper` package. |
| `spend-cairn-android` | Compose screen, ViewModel, repository, Retrofit API |
| `spend-cairn-ai` | Route, service or LangGraph graph, client for Claude or the backend |

### 2.4 What you need on your PC

| Tool | Status | Used for |
|---|---|---|
| Git, Java 25, uv (Python) | Installed | uv can also fetch Python 3.13 |
| Android Studio | Installed | Building and running the app. It includes the Android tools and an emulator. |
| PostgreSQL 19 for Windows | Installed | Running and testing the backend locally |
| Gradle | Not needed | The project includes a script that downloads it |
| Node | Not needed | There is no website |
| AWS CLI, Terraform | Not needed | AWS is set up in the console. Commands run in CloudShell, its terminal in the browser. |
| k6 | From step 5.4 | Load tests against the server |
| **Docker** | **Not needed** | Used only on the server. GitHub builds the server images. |

You run the backend and AI service directly from the IDE or terminal, so you can put breakpoints in them. On the server, Docker gives each part a fixed memory limit and makes a rollback simple.

---

## 3. Data model

```sql
CREATE TABLE app_user (
  id                 uuid PRIMARY KEY,
  display_name       varchar(50) NOT NULL,
  status             text NOT NULL DEFAULT 'ACTIVE',   -- ACTIVE, BLOCKED
  chat_enabled       boolean NOT NULL DEFAULT false,
  notice_version     int,
  notice_accepted_at timestamptz,
  created_at         timestamptz NOT NULL DEFAULT now(),
  last_active_at     timestamptz NOT NULL DEFAULT now()
);

-- A phone login later becomes another row for the same user (AUTH-2).
CREATE TABLE user_identity (
  provider  text NOT NULL,           -- GOOGLE
  subject   text NOT NULL,           -- Google's permanent user ID, not the email
  user_id   uuid NOT NULL REFERENCES app_user ON DELETE CASCADE,
  email     text,
  PRIMARY KEY (provider, subject)
);

CREATE TABLE login_session (
  token_hash   bytea PRIMARY KEY,    -- SHA-256 of the token. The token is never stored.
  user_id      uuid NOT NULL REFERENCES app_user ON DELETE CASCADE,
  created_at   timestamptz NOT NULL DEFAULT now(),
  last_used_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE expense (
  id                   uuid PRIMARY KEY,   -- created by the app (EXP-10)
  user_id              uuid NOT NULL REFERENCES app_user ON DELETE CASCADE,
  expense_date         date NOT NULL,
  description          varchar(200) NOT NULL,
  notes                varchar(1000),
  payment_mode         text NOT NULL,
  bill_amount          numeric NOT NULL,
  paid_amount          numeric NOT NULL,
  expected_back_amount numeric NOT NULL DEFAULT 0,
  repayment_status     text,               -- PENDING, RECEIVED, NOT_COMING_BACK
  category             text NOT NULL DEFAULT 'OTHER',
  category_source      text NOT NULL,      -- USER, AI, PENDING, DEFAULT
  ai_category          text,               -- what the AI chose, kept for CAT-9
  version              int NOT NULL DEFAULT 0,
  created_at           timestamptz NOT NULL DEFAULT now(),
  updated_at           timestamptz NOT NULL DEFAULT now(),

  my_expense_amount numeric NOT NULL GENERATED ALWAYS AS (
    CASE WHEN repayment_status = 'NOT_COMING_BACK' THEN paid_amount
         ELSE paid_amount - expected_back_amount END) STORED,
  pending_back_amount numeric NOT NULL GENERATED ALWAYS AS (
    CASE WHEN repayment_status = 'PENDING' THEN expected_back_amount
         ELSE 0 END) STORED,

  CHECK (bill_amount = round(bill_amount, 2) AND paid_amount = round(paid_amount, 2)
    AND expected_back_amount = round(expected_back_amount, 2)),
  CHECK (bill_amount > 0 AND bill_amount <= 100000000),
  CONSTRAINT expense_paid_range CHECK (paid_amount BETWEEN 0 AND 100000000),
  CHECK (expected_back_amount BETWEEN 0 AND paid_amount),
  CHECK ((expected_back_amount > 0) = (repayment_status IS NOT NULL))
);
CREATE INDEX ON expense (user_id, expense_date DESC, id DESC);
CREATE INDEX ON expense (created_at) WHERE category_source = 'PENDING';
```

Amounts are exact decimals in rupees, and the column names do not name a currency. The type is `numeric` without a fixed scale, because a scale would round a third decimal instead of refusing it ([decision 0008](decisions/0008-money-as-exact-decimals.md)).

`CHECK` constraints also limit every text code to its allowed values. They are left out here for brevity. So a new value, such as a new category, needs a new migration. For a category it changes two constraints, those of `category` and `ai_category`.

**Collections** (`V6__collections.sql`):

```sql
ALTER TABLE expense ADD CONSTRAINT expense_id_user UNIQUE (id, user_id);

CREATE TABLE collection (
  id         uuid PRIMARY KEY,              -- created by the app, so a retry creates one
  user_id    uuid NOT NULL REFERENCES app_user ON DELETE CASCADE,
  name       varchar(50) NOT NULL,
  created_at timestamptz NOT NULL DEFAULT now(),
  CONSTRAINT collection_id_user UNIQUE (id, user_id)
);
CREATE UNIQUE INDEX collection_user_name ON collection (user_id, lower(name));

CREATE TABLE collection_expense (
  collection_id uuid NOT NULL,
  expense_id    uuid NOT NULL,
  user_id       uuid NOT NULL REFERENCES app_user ON DELETE CASCADE,
  PRIMARY KEY (collection_id, expense_id),
  FOREIGN KEY (collection_id, user_id) REFERENCES collection (id, user_id) ON DELETE CASCADE,
  FOREIGN KEY (expense_id, user_id) REFERENCES expense (id, user_id) ON DELETE CASCADE
);
CREATE INDEX ON collection_expense (expense_id);
```

Both tables have row-level security like `expense`. The foreign keys include `user_id`, because PostgreSQL checks a foreign key without row security: without it, one user's expense could join another's collection. The previous backend does not know these tables and still runs, with one limit. Its insert of an expense says `ON CONFLICT (id)`, and the new unique `(id, user_id)` is another constraint. So a backend rolled back to that version can answer 500 to one of two identical expense adds that arrive at the same moment. One expense is stored, and a retry gets 200. We accept this.

| Other table | Purpose |
|---|---|
| `admin_action` | Who, what, whom and when. The application can only insert and read. Stores the target's ID, not their name. |
| `app_setting` | Maintenance mode |
| `ai_usage_daily` | Count per user, day and type, for LIM-2 and LIM-3 |
| `ai_spend_monthly` | AI cost per month, for LIM-4 |

### 3.1 Keeping users' data separate

There are two independent layers, so one mistake does not expose data:

1. **Application:** every expense query includes the user ID from the session.
2. **Database:** row-level security on `expense`, `collection`, `collection_expense` and `ai_usage_daily`. Each transaction sets the current user, and PostgreSQL hides all other rows. If no user is set, no rows are returned.

```sql
ALTER TABLE expense ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_rows ON expense
  USING      (user_id = nullif(current_setting('app.user_id', true), '')::uuid)
  WITH CHECK (user_id = nullif(current_setting('app.user_id', true), '')::uuid);
```

The value is set with `set_config('app.user_id', ?, true)`, which lasts for one transaction only. A reused connection therefore cannot carry over another user. In the backend, `UserTransaction` sets it, for queries through JPA too ([decision 0011](decisions/0011-jpa-for-database-access.md)).

**Database accounts:** `sc_owner` owns the tables and runs migrations. `sc_app` is used by the application and cannot bypass row security. Neither is a superuser. No migration creates `sc_app`, because `sc_owner` may not create accounts. On the server, `infra/start.sh` creates it, and sets its password, before it starts the backend. It does this as `postgres`, inside the database's container. On the server, `infra/db-init.sh` creates `sc_owner` with the database, and PostgreSQL's own superuser `postgres` has no password, so it works only from inside the database's container.

A few tasks need data across users. Each is a narrow database function owned by `sc_owner` that returns only what is listed:

| Function | Returns |
|---|---|
| `admin_expense_counts()` | Number of expenses per user |
| `pending_categorizations()` | Expense ID and user ID of unfinished AI work |
| `ai_correction_rate()` | One app-wide percentage |

---

## 4. API for the app

JSON over HTTPS under `/api/v1`. Amounts are rupees as text with at most 2 decimals, such as `"500.50"`, so that no JSON library reads them as floating-point numbers. Dates are `YYYY-MM-DD`. Errors use the standard problem format (RFC 9457, `application/problem+json`) with `title`, `status`, `detail`, a stable `code` and, for a refused form, a message per field. A request that cannot be read is `INVALID_REQUEST` (400). Other errors of the web framework use the name of their status, such as `NOT_FOUND`. An error that nothing else handles is `INTERNAL_SERVER_ERROR` (500), with a fixed text that says nothing about the cause.

| Method and path | Purpose |
|---|---|
| `POST /auth/nonce`, `POST /auth/google` | Log in |
| `POST /auth/logout` | Log out |
| `GET /me` | Profile, chat enabled, admin flag, notice status |
| `GET /notice` | The current privacy notice. Needs no login. |
| `PATCH /me`, `DELETE /me` | Change the display name, delete the account |
| `POST /me/notice-acceptance` | Accept the privacy notice |
| `GET /expenses` | List and totals. Filters: period, dates, `back`, categories, search, collection. Order: sort. Pages: cursor |
| `POST /expenses` | Add |
| `GET`, `PATCH`, `DELETE /expenses/{id}` | View, edit, delete |
| `GET`, `POST /collections` | List, add |
| `GET`, `PATCH`, `DELETE /collections/{id}` | View, rename, delete |
| `PUT`, `DELETE /collections/{id}/expenses/{expenseId}` | Put an expense in, take it out |
| `GET /reports/summary` | Home screen: totals and categories |
| `GET /reports/breakdown`, `/trend`, `/comparison` | Analysis screen |
| `POST /chat/messages` | Send a message. The reply is streamed. |
| `GET`, `DELETE /chat` | Show the open chat again, or end it |
| `POST /chat/drafts/{id}/confirm`, `/cancel` | Save or discard a draft |
| `GET /admin/stats`, `/admin/users` | Admin numbers and user list |
| `PATCH /admin/users/{id}` | Block, unblock, chat on or off |
| `PUT /admin/maintenance` | Maintenance mode |
| `POST /admin/logout-all` | Log out all users |

**Login**

| Request | Answer |
|---|---|
| `POST /auth/nonce`, no body | 200 `{"nonce": "…"}` |
| `POST /auth/google` `{"idToken": "…"}` | 200 `{"token": "…"}`, the session token |
| A token that fails any check of section 5.1 | 401 `LOGIN_FAILED` |
| An email that is not on the list | 403 `NOT_OPEN` |
| No token in the request | 400 `INVALID_REQUEST` |

**Session**

A logged-in request sends `Authorization: Bearer <token>`.

| Request | Answer |
|---|---|
| `GET /me` | 200 `{"displayName": "…", "email": "as***@example.com", "expenseCount": 12, "noticeVersion": 1, "acceptedNoticeVersion": null}`: the name, the masked address, the number of the user's expenses of all dates, the current version of the privacy notice, and the one the user accepted last or `null`. |
| `PATCH /me` `{"displayName": "…"}` | 200, the same as `GET /me`. It needs the accepted privacy notice. |
| A name that is not text of 1 to 50 characters without control characters, after spaces around it are removed | 400 `INVALID_REQUEST`, with `errors.displayName` |
| `DELETE /me`, no body | 204. The account and everything of it are deleted. It needs no accepted notice. |
| `POST /auth/logout`, no body | 204 |
| No token, or one that is unknown or has ended | 401 `UNAUTHENTICATED` |

**Every request** (section 5.3)

Every request under `/api/` sends `X-App-Version: <version>`, the app's version name, such as `0.1.0`. A suffix such as `-debug` is ignored.

| Request | Answer |
|---|---|
| No version, one that is not `x.y.z`, or one below the server's minimum | 426 `UPDATE_REQUIRED`, with `"minimumVersion": "x.y.z"` |
| More than 100 requests in a minute | 429 `RATE_LIMITED`, with the header `Retry-After` in seconds |
| A body over 64 KB | 413 `REQUEST_TOO_LARGE` |
| A body sent without its length (`Transfer-Encoding`) | 411 `LENGTH_REQUIRED` |
| A session of a blocked user | 403 `BLOCKED` |
| A session of a user who has not accepted the current privacy notice, on an endpoint that needs it | 403 `NOTICE_REQUIRED` |

**Privacy notice** (AUTH-5, PRIV-1, PRIV-2)

| Request | Answer |
|---|---|
| `GET /notice`, with or without a session | 200 `{"version": 1, "title": "…", "paragraphs": ["…"]}` |
| `POST /me/notice-acceptance` `{"version": 1, "adult": true}` | 204 |
| A version that is not the current one | 409 `NOTICE_OUTDATED` |
| No version, or `adult` is not `true` | 400 `INVALID_REQUEST` |

An acceptance stores the version and the time in `app_user`, for the user of the session. The server stores none without the confirmation to be 18 or older, so every stored acceptance includes it.

**How to publish a new notice.** The text and its version number are in `PrivacyNoticeConfig.java` in `spend-cairn-api`.

1. Change the text there.
2. If the meaning changes, raise the version by one, and everyone accepts it again. A spelling correction keeps the version. Never give a changed meaning an old number.
3. `PrivacyNoticeTest` now fails. Write the version and the new fingerprint of the text into it.
4. The owner approves the text in the pull request. It reaches users when the backend is released and deployed.

A rollback to an earlier backend also brings back its notice. Users who accepted a newer version are then asked to accept the earlier one.

**What the app does**

- **Start:** with a stored token it asks `GET /me`. A 401 deletes the token and shows the login screen.
- **Login screen:** it loads the notice for its link, and says that continuing confirms age 18 or older and accepts the notice.
- **Accepting:** only directly after **Continue with Google**, and only for an account that never accepted any version, the app sends the acceptance of the version it loaded. In every other case where the current version is not accepted, it shows the notice with a button that accepts and confirms the age, and one that logs out instead.
- **Refusals:** 426 shows the update screen, `NOT_OPEN` the not-open screen, and no connection its own screen with **Retry**. Other errors, the rate limit included, show a message.
- **Logout:** the app deletes its token first, then tells the server, and clears the Google account choice. So logout works without a connection. A session that the server ends clears the choice too.

**Profile** (PROF-1, PROF-2)

- The email address is sent only masked: the first two characters before the `@`, or only the first if there are two or fewer, then `***@` and the domain. It is `null` if none is stored.
- Characters of the name are counted as the database counts them, so an emoji is usually one.

**Account deletion** (PROF-3)

- The `app_user` row is deleted, and every table with a user's data references it with `ON DELETE CASCADE`, so one statement removes everything. A new table must do the same, and a test reads the tables from the database to check it.
- A transaction that adds or changes an expense first locks the account, so it either finishes before the deletion or answers 401. A login writes its new session before it removes ended ones, so that it cannot deadlock with a deletion.
- Every session of the account ends with it. The same person can log in again, as a new and empty account.
- Backups keep a copy for up to 7 days (PRIV-1).

**Add an expense** (EXP-1, EXP-10, MON-1 to MON-5, MON-8)

`POST /expenses` needs a session and the accepted privacy notice, like every new endpoint. The request is JSON:

| Field | Rule | If not sent |
|---|---|---|
| `id` | A UUID made by the app | Refused |
| `date` | `yyyy-MM-dd`, from 1900-01-01 to today in India (`Asia/Kolkata`, from a clock that tests can replace) | Refused |
| `description` | Trimmed, then 1 to 200 characters | Refused |
| `notes` | At most 1,000 characters. Blank notes are stored as none. | None |
| `paymentMode` | `UPI`, `CASH`, `NETBANKING`, `CREDIT_CARD`, `DEBIT_CARD`, `PREPAID_CARD` or `WALLET_GIFT_CARD` | Refused |
| `billAmount` | More than 0 and at most 100000000 | Refused |
| `paidAmount` | From 0 to 100000000. It may be more than `billAmount` (MON-2). | `billAmount` |
| `expectedBackAmount` | From 0 to `paidAmount` | 0 |
| `repaymentStatus` | `PENDING`, `RECEIVED` or `NOT_COMING_BACK`. Refused when expected back is 0. | `PENDING` if expected back is more than 0, otherwise none |
| `category` | `GROCERIES`, `DINING`, `BILLS_RECHARGES`, `FUEL_TRANSPORT`, `SHOPPING`, `ENTERTAINMENT`, `HEALTH`, `INSURANCE`, `EDUCATION`, `TRAVEL`, `OTHER_HOUSEHOLD`, `TAX_PAYMENTS` or `OTHER`. A sent one is stored with source `USER`. | `OTHER`, with source `DEFAULT` |

- **Amounts** are JSON strings only: digits with at most 2 decimals, such as `"500"` or `"500.50"`. A JSON number, a sign, an exponent or a third decimal is refused.
- **Characters** are counted as PostgreSQL counts them (code points). A NUL character or half of a surrogate pair is refused, because neither can be stored as sent. Notes are not trimmed.
- **Fields:** a field sent as `null` counts as not sent, and an unknown field is ignored. `id` has the usual 36-character form.

| Request | Answer |
|---|---|
| A new `id` | 201 with the expense |
| The `id` of an expense of this user, with the same values | 200 with the stored expense. Nothing changes. |
| The `id` of an expense of this user, with any other value | 409 `EXPENSE_ID_CONFLICT` |
| The `id` of an expense of another user | 409 `EXPENSE_ID_CONFLICT`, with the same body. It shows none of that expense. |
| A field that breaks a rule | 400 `INVALID_EXPENSE`, with `errors`: one short message for each refused field, named as in the request |
| A body that cannot be read at all | 400 `INVALID_REQUEST` |

The expense in a 201 or 200 has `id`, `date`, `description`, `notes` (or `null`), `paymentMode`, `billAmount`, `paidAmount`, `expectedBackAmount`, `repaymentStatus` (or `null`), `myExpenseAmount`, `pendingBackAmount`, `category` and `version`. Its amounts are strings with exactly 2 decimals. `myExpenseAmount` and `pendingBackAmount` are read from the database's generated columns, never calculated in Java (MON-5).

- **Retry (EXP-10):** the values are compared after defaults and trimming, and amounts by value, so `"500"` equals `"500.00"`. A `category` that is not sent matches any stored category whose source is not `USER`. A sent one must equal the stored category, with source `USER`. The reasons are in [decision 0013](decisions/0013-retry-with-changed-values.md).
- **At the same moment:** two identical requests create one expense, and both succeed: one gets 201 and the other 200.
- **Safe answers:** messages and details never repeat the sent values. Nothing that a caller sends gives a 500.

**View, edit and delete an expense** (EXP-6, EXP-7, EXP-8, MON-4, MON-7, CAT-1, SEC-1)

All three need a session and the accepted privacy notice.

| Request | Answer |
|---|---|
| `GET /expenses/{id}` | 200 with the expense, the same body as adding returns |
| `PATCH /expenses/{id}` with `version` and the changed fields | 200 with the expense after the edit |
| `DELETE /expenses/{id}`, no `version` needed | 204 with no body. The row is removed for good, so the app asks for confirmation first (EXP-8). |
| Any of the three, with an `id` that does not exist, was deleted, belongs to another user or is not a UUID of the usual 36-character form | 404 `NOT_FOUND`, with the same fixed `detail` in each case |

The body of a `PATCH` is JSON:

- **`version`:** required. A JSON integer: the version that the edit started from.
- **Changed fields only,** among `date`, `description`, `notes`, `paymentMode`, `billAmount`, `paidAmount`, `expectedBackAmount`, `repaymentStatus` and `category`. Their rules and formats are those of adding. As there, a field sent as `null` counts as not sent and an unknown field is ignored. The `id` cannot be changed. Blank notes, such as `""`, remove the notes.

A `PATCH` is checked in this order, and the first failure is the answer. A body that cannot be read at all is 400 `INVALID_REQUEST`, as when adding.

1. **The expense is looked up,** before anything in the body is checked. So an `id` with no expense of this user gives the 404 above, whatever fields the body holds.
2. **A `version` that is missing or not a JSON integer:** 400 `INVALID_EXPENSE`, with `errors.version`.
3. **A `version` that is not the stored one:** 409 `EXPENSE_CHANGED`, and nothing changes (EXP-7). The app then gets the latest with `GET`.
4. **The rules,** on the expense as it would be after the edit: sent values over stored ones. A refusal is 400 `INVALID_EXPENSE`, with `errors` named as the request's fields. For example, a `paidAmount` below the stored amount expected back gives `errors.expectedBackAmount`.

- **Amounts:** changing `billAmount` does not change `paidAmount`. `myExpenseAmount` and `pendingBackAmount` come from the database's generated columns, as when adding.
- **Repayment status (MON-4):** if expected back ends up 0, the status is removed, and a sent `repaymentStatus` is refused. If it ends up more than 0 and there is no status, the status becomes `PENDING`. Otherwise the stored status is kept, unless one is sent.
- **Date (MON-7):** only a sent `date` changes it. A later change of the repayment status never does.
- **Category (CAT-1):** a sent one is stored with source `USER`. Without one, the update writes neither `category` nor `category_source`, because from R3 the AI sets them without raising the version (section 7).
- **Version:** each accepted edit raises it by exactly 1 and sets `updated_at`.
- **At the same moment:** of two edits from the same version, exactly one succeeds and the other gets 409. An edit of an expense that was deleted meanwhile gets 404.
- **Lost reply:** an edit that was saved but whose reply was lost is refused with 409 when sent again, because the version has moved on.
- **Safe answers:** as for adding, also with an unusual `Accept` header.

**The expense list** (LIST-2 to LIST-7)

`GET /expenses` needs a session and the accepted privacy notice. It takes these query parameters:

| Parameter | Rule | If not sent |
|---|---|---|
| `period` | `CURRENT_MONTH`, `PREVIOUS_MONTH`, `CURRENT_YEAR`, `LAST_YEAR` (the app's "Previous year"), `ALL_TIME` (from 1900-01-01, the earliest date of an expense, to today), `CUSTOM`, or `WEEK` for Home, as in spec section 3.3 | `CURRENT_MONTH` |
| `from`, `to` | `yyyy-MM-dd`, both included, `from` not after `to`. Both are required with `CUSTOM` and refused otherwise. | |
| `back` | As in the home summary below: how many weeks, months or years before the current one | `0` |
| `collection` | The ID of a collection. Only its expenses match. One that is not the user's is 404 `NOT_FOUND`. | All expenses |
| `category` | A category code. It can be repeated, and then any of them matches. | All categories |
| `search` | Up to 200 characters. Every word must be in the description, in any order, ignoring capitals. `%` and `_` are ordinary characters. Text the database cannot store is refused. | No search, as when it is blank |
| `sort` | `NEWEST`, `OLDEST`, `AMOUNT_HIGH` or `AMOUNT_LOW` (LIST-7) | `NEWEST`, so that an older app gets the list as before |
| `cursor` | The `nextCursor` of the previous answer, asked for with the same `sort` | The first page |

The answer is 200:

- `from`, `to`: the dates of the period.
- **Matching:** an expense matches its period, categories, search and collection. The page, `totals` and `days` use the same condition ([decision 0023](decisions/0023-search-by-words.md)).
- `totals`: `myExpenseAmount`, `totalPaidAmount` and `pendingBackAmount` of **all** matching expenses, on every page, the same for every order. They are `"0.00"` when nothing matches.
- `expenses`: up to 30, each with the same fields as when adding.
- `days`: with `NEWEST` and `OLDEST`, for each expense date on this page, always the newest first, also with `OLDEST`, its `date` and `myExpenseAmount` (LIST-5). The amount covers all matching expenses of that date, also those on other pages. With `AMOUNT_HIGH` and `AMOUNT_LOW`, and when nothing matches, it is `[]`. The app finds each day's total by its date, shows it and adds nothing up. An older app ignores the field.
- `nextCursor`: text for the next page, or `null` when there is no more.

- **Order,** by `sort`. The amount is `myExpenseAmount`, compared as an exact decimal. The ID decides between expenses that are equal in everything before it.

  | `sort` | Order |
  |---|---|
  | `NEWEST` | The newest expense date first. On one date, the most recently added first. |
  | `OLDEST` | The exact reverse of `NEWEST` |
  | `AMOUNT_HIGH` | The highest amount first. Equal amounts as in `NEWEST`. |
  | `AMOUNT_LOW` | The lowest amount first. Equal amounts as in `NEWEST`. |

- **The cursor** is opaque to the app. One from an order by date used with an order by amount, or the other way round, gives 400 `INVALID_REQUEST`.
- **Pages** continue after the last expense of the page before, not after a count. So adding or deleting an expense while the user scrolls repeats or skips no other one. An expense whose date is edited meanwhile, or in the orders by amount its amount, can be seen twice or missed until the list is loaded again.
- **Later pages:** the period is worked out again for each request, so it moves on at midnight in India. The app therefore asks for later pages with `period=CUSTOM` and the `from` and `to` of the first answer.
- **Refusals:** a wrong value, a wrong combination, a parameter other than `category` sent twice, or an address that cannot be read gives 400 `INVALID_REQUEST`, with a fixed text. Unknown parameters are ignored.
- **One moment:** the totals, the page and the day totals are read in separate transactions, so a change made between them can show in only some of them, for that answer. A date whose expenses were all deleted in between has no entry in `days`.

The reasons for the pages and for the modules are in [decision 0014](decisions/0014-the-expense-list.md), and for the orders in [decision 0025](decisions/0025-sort-the-expense-list.md). The orders need no migration.

**The home summary** (HOME-1 to HOME-4, HOME-6, MON-10)

`GET /reports/summary` needs a session and the accepted privacy notice. It takes `period`, `from` and `to` as the list does, and one more:

| Parameter | Rule | If not sent |
|---|---|---|
| `back` | 0 to 9999: how many weeks, months or years before the current one. Allowed only with `WEEK`, `CURRENT_MONTH` and `CURRENT_YEAR`. A number that reaches before the year 0 is refused, because dates here have a year of four digits. | `0` |

With `back` 0 the dates are those of the list. Above 0 they are the whole week, month or year, so "previous month" is `CURRENT_MONTH` with `back=1`. The server works out the dates, and the app only shows them.

The answer is 200:

- `from`, `to`: the dates of the period.
- `hasExpenses`: whether any expense is in the period. An expense can count as zero in both views.
- `totals`: the same three totals as the list's, for the same dates.
- `myExpenseCategories` and `totalPaidCategories`: each `category` and its `amount`, largest first, equal amounts by category code. A category with nothing in that view is left out (HOME-4). The app switches between the two without a new request (HOME-3).

Refusals are as for the list, also for a `back` that is wrong or sent twice.

An app before 0.2.0 sends the list no `back`: to open it for a period that it cannot name, it asks with `period=CUSTOM` and the summary's `from` and `to`. "All time" it can name, so the app asks for `ALL_TIME`, also after midnight.

The reasons for one answer with both views, and for `back`, are in [decision 0019](decisions/0019-the-home-summary.md).

**The breakdown** (ANA-1, ANA-6)

`GET /reports/breakdown` needs a session and the accepted privacy notice. It takes `period`, `from` and `to` as the list does, with the same defaults and refusals. It has no `back`.

The answer is 200:

- `from`, `to`: the dates of the period.
- `hasExpenses`: whether any expense is in the period.
- `myExpenses` and `totalPaid`: one object for each view, so that the app switches without a new request. Each has the `total` of the period and `categories`, each with its `category`, `amount` and `percentage`, in the order of the home summary. A category with nothing in that view is left out, so a total of 0 has an empty list.

A `percentage` is the category's share of the view's total, as text with one decimal, rounded half up, such as `"37.3"` or `"100.0"`. Each is rounded on its own, so they may not add up to exactly 100. A very small share can be `"0.0"`.

**The trend** (ANA-2, ANA-6)

`GET /reports/trend` needs a session and the accepted privacy notice. It takes one parameter:

| Parameter | Rule | If not sent |
|---|---|---|
| `month` | `yyyy-MM`, from 1900-01 to the current month in India | The current month |

The answer is 200:

- `month`, `from`, `to`: the chosen month, its first day and its last one. The current month ends today.
- `days`: every day from `from` to `to`, each with its `date`, `myExpenseAmount` and `totalPaidAmount`.
- `dayTotals`: the two totals of those days.
- `months`: January to December of the chosen month's year, each with its `month`, `myExpenseAmount` and `totalPaidAmount`. The current year stops at the current month, which counts up to today.
- `yearTotals`: the two totals of those months.

A day or month without an expense has `"0.00"`, so the app fills no gaps. Each answer has both views, so that the app switches without a new request. A wrong `month`, also one after the current month or sent twice, gives 400 `INVALID_REQUEST`.

**The comparison** (ANA-3 to ANA-6)

`GET /reports/comparison` needs a session and the accepted privacy notice. It compares one month with another, and takes:

| Parameter | Rule | If not sent |
|---|---|---|
| `month` | `yyyy-MM`, from 1900-01 to the current month in India | The current month |
| `with` | `yyyy-MM`: the month before `month`, or the same month of an earlier year, not before 1900-01 | The month before `month`. For 1900-01 that is `1899-12`, which holds nothing. |

The server picks the days (ANA-4). For the current month, `month` counts from its first day to today, and `with` to the same day number, or its last day if it is shorter. So on 23 December, 1-23 December is compared with 1-23 November, and on 31 March, 1-31 March with all of February. A past month is compared in full with the other month in full.

The answer is 200:

- `month`, `with`, `from`, `to`, `withFrom`, `withTo`: the two months and the days of each that count.
- `hasEarlierData`: whether any expense is in `withFrom` to `withTo`. If not, the app says "No earlier data" (ANA-5). The totals and categories are still sent.
- `otherYears`: the same month of each earlier year with an expense on any day of it, newest first, for the app to offer. For the current month, such a year can have nothing in the days that are compared.
- `myExpenses` and `totalPaid` (ANA-6): each has `total`, `withTotal`, `change`, `percentage` and `categories`, whose entries have a `category`, `amount`, `withAmount`, `change` and `percentage`.

`change` is the amount less the other one, with a `-` if negative. `percentage` is the change as a share of the other amount, as text with one decimal, rounded half up, or `null` if that amount is 0 (ANA-5). A view lists the categories that are not 0 on one of its two sides: the largest amount first, then the largest other amount, then by code. A value that breaks a rule, or is sent twice, answers 400 `INVALID_REQUEST`.

**Collections** (COL-1 to COL-12)

All need a session and the accepted privacy notice. Only this user's collections exist for a request: another user's is 404 `NOT_FOUND`, as one that does not exist.

| Request | Answer |
|---|---|
| `POST /collections` `{"id": "<UUID>", "name": "…"}` | 201 with the collection |
| The `id` of a collection of this user, with the same name | 200 with it. Nothing changes. |
| An `id` that is taken otherwise, by this user or another | 409 `COLLECTION_ID_CONFLICT` |
| A name that another collection of this user has, ignoring capitals | 409 `COLLECTION_NAME_USED` |
| A name that breaks a rule of COL-1, or has a control character, NUL or half a surrogate pair. An `id` that is missing or no UUID. | 400 `INVALID_COLLECTION`, with `errors.name` or `errors.id` |
| A 201st collection | 409 `COLLECTION_LIMIT` |
| `PATCH /collections/{id}` `{"name": "…"}` | 200 with the collection. The same refusals of a name. Without a version: the last rename wins. |
| `DELETE /collections/{id}` | 204. Its expenses stay. |
| `PUT /collections/{id}/expenses/{expenseId}`, no body | 200 `{"expenseCount": 5, "myExpenseAmount": "4600.00"}` of the collection. Also when the expense is already in it. |
| `DELETE` of the same address | The same answer. Also when the expense is not in it. |
| Either, with a collection or expense that is not this user's | 404 `NOT_FOUND` |

These two do not change the expense or its `version`.

`GET /collections/{id}`, and the answers of `POST` and `PATCH`, are 200 or 201 with:

```json
{"id": "…", "name": "Mumbai trip", "expenseCount": 13, "firstDate": "2026-10-12", "lastDate": "2026-11-23",
 "totals": {"myExpenseAmount": "21015.00", "totalPaidAmount": "34930.00", "pendingBackAmount": "8175.00"},
 "categories": [{"category": "TRAVEL", "amount": "12490.00"}]}
```

`firstDate` and `lastDate` are `null` without expenses. `categories` is the My expenses view, ordered as in the home summary, without a category of 0. The app shows the expenses with `GET /expenses?collection={id}&period=ALL_TIME`.

`GET /collections` takes:

| Parameter | Rule | If not sent |
|---|---|---|
| `period` | `CURRENT_YEAR`, `CUSTOM` or `ALL_TIME` | `ALL_TIME` |
| `from`, `to`, `back` | As for the list and the summary | |
| `sort` | `NEWEST`, `OLDEST`, `AMOUNT_HIGH` or `AMOUNT_LOW` | `NEWEST` |
| `search` | As the search of the list, over the name (COL-9) | No search |

```json
{"from": "2026-01-01", "to": "2026-12-23", "count": 5, "sectioned": false, "expenseYears": [2026, 2025],
 "sections": [{"year": null, "collections": [
   {"id": "…", "name": "Kitchen repair", "expenseCount": 6, "firstDate": "2025-12-12",
    "lastDate": "2026-08-19", "myExpenseAmount": "27900.00", "periodMyExpenseAmount": "21400.00"}]}]}
```

- `count`: the collections in all sections. Without any, `sections` is `[]`.
- `sectioned` is true with `ALL_TIME` and an order by date. Then each section has the `year` of the `lastDate` of its collections, and a first section with `year` `null` holds the empty ones. Otherwise there is one section, with `year` `null`, and with `ALL_TIME` the empty ones come first in it.
- `periodMyExpenseAmount`: the total of the expenses in the period, if the collection has others outside it, otherwise `null`.
- **Order:** `NEWEST` by `lastDate`, the newest first, and `OLDEST` the other way round. The orders by amount use `myExpenseAmount`, and equal amounts are newest first. Empty and equal ones: the one created last first, then by ID.
- `expenseYears`: the years with an expense in any collection of the user, newest first, whatever the period and search, for the panel of periods.
- The list has no pages, because a user has at most 200.

**An expense's collections.** Adding and editing take an optional `collectionIds`, an array of the collections that the expense is in afterwards. Not sent or `null`: unchanged, and on adding, none. `[]`: none. One that is not this user's, or more than 200, is 400 `INVALID_EXPENSE` with `errors.collectionIds`. An edit that sends it raises `version`, also when nothing else changed (EXP-7). A retried add compares it only when it is sent, as a set. Every expense in an answer has `collections`, a list of `id` and `name`, by name.

**Behaviour to note**
- **Adding:** the app creates the expense ID, so a double tap or a retry creates one expense. A retry with other values is refused, so that a correction is not lost without a word.
- **App version:** an app below the server's minimum is told to update and can do nothing else (APP-2).
- **Compatibility:** fields can be added, but not renamed or removed while an older app version is allowed. The app ignores fields it does not know.
- **A new category:** an app from before `EDUCATION` cannot read an answer that names it, so every phone of a user who uses it needs the new app. Deploy the backend before installing that app, because an older backend refuses the value.
- **A renamed category:** `RENT_HOME` is now `OTHER_HOUSEHOLD`, and a migration moves the existing expenses. An older app cannot read an answer that names the new value, and the server refuses the old one. A rollback to the previous backend no longer handles this category. So deploy the backend and install the new app right after ([decision 0020](decisions/0020-rename-rent-and-home.md)).
- **Removed periods:** the server no longer accepts `TODAY`, `LAST_12_MONTHS`, `CURRENT_FINANCIAL_YEAR` or `LAST_FINANCIAL_YEAR`, so an older app that asks for one gets 400 `INVALID_REQUEST`. A backend from before `PREVIOUS_MONTH` refuses that value the same way. So deploy the backend and then install the new app.
- **All time:** a backend from before `ALL_TIME` refuses it with 400 `INVALID_REQUEST`. So deploy the backend and then install the new app.

---

## 5. Login, sessions and access

### 5.1 Google login without a website or domain

1. The app asks the server for a one-time value (nonce), valid for 5 minutes.
2. Android shows the Google accounts on the phone, and the user picks one.
3. Google gives the app a signed ID token, which the app sends to our server.
4. The server checks Google's signature, the issuer, that the token was made for our app, the expiry, the nonce, and that the email is verified.
5. The account is found by Google's permanent user ID. For a new user, the sign-up rules apply: approved list in R1, 10-account limit from R2.
6. The server returns a random 256-bit session token.

**How the server does it:**
- **Nonce:** 32 random bytes, kept in memory and used once. At most 10,000 wait at a time, and the oldest goes first, so that requests cannot fill the memory. A restart ends the logins that are under way.
- **Token:** checked with Spring Security's JWT support and Google's published keys. It must be signed with RS256, name `accounts.google.com` or `https://accounts.google.com` as issuer, have the Web client ID as its only audience, not be expired or early (a minute's difference between clocks is allowed), and say that the email is verified.
- **Account:** found by (`GOOGLE`, user ID), never by email. A changed email is stored with the same account. The display name starts as the Google name, cut to 50 characters, or "User" if Google sends none. Two first logins at the same moment create one account.
- **Settings:** `SPENDCAIRN_GOOGLE_CLIENT_ID` and `SPENDCAIRN_ALLOWED_EMAILS` (separated by commas, case ignored). Both are empty by default, and then nobody can log in. On the server they come from Parameter Store.
- **Google's keys out of reach:** the login fails as a server error (500 `INTERNAL_SERVER_ERROR`), not as a bad token.

This flow has no redirect to a web page, so **no domain is needed**. Setup in Google Cloud is free. We ask only for name, email and profile, for which Google does not require a list of test users. Without Google's brand check, the login screen may not show the app's name.

**Setup in Google Cloud:** one "Web" client ID, which the server uses to check tokens, and one "Android" client ID for each combination of app name and signing key. We therefore need two Android ones, for the test version and the real version.

**Why not email sign-up?** It needs more work, not less: storing passwords safely, confirming email addresses, resetting passwords, and a mail service that can write to anyone. That mail service would realistically need a domain.

### 5.2 Sessions

- The phone stores the token encrypted with a key from Android's Keystore, and it is excluded from phone backups. The server stores only its hash.
- The token is 256 random bits in base64url. The server stores the SHA-256 of that text.
- A session ends when `last_used_at` is more than 30 days ago (AUTH-6). That time is updated at most every 5 minutes, so a session can end up to 5 minutes less than 30 days after the last request. Ended sessions are removed at the next login of any user.
- Spring Security checks the session, with one filter of our own that reads the token ([decision 0009](decisions/0009-session-check.md)). Every path needs a session except `POST /auth/nonce`, `POST /auth/google`, `GET /notice` and `/actuator/health`, so a new endpoint is protected by itself. A path that does not exist therefore answers 401 without a session, and with one 404, or 403 until the privacy notice is accepted.
- There are no cookies and no server-side web sessions. CSRF protection is therefore off: it protects a login that a browser sends by itself, and here the app adds the header itself.
- If the session cannot be looked up, for example because the database is down, the answer is 500, never 401. On 401 the app deletes its token.
- Blocking, logout, "log out all" and account deletion remove rows from `login_session`, so they work immediately.
- The account limit is checked under a lock, so two people signing up together cannot exceed it.

### 5.3 Checks on every request, in order

1. App version
2. Rate limit: per user if the session is valid, otherwise per IP address
3. Size of the request body
4. Valid session, or 401. Login endpoints and the notice are exempt.
5. User not blocked
6. Maintenance mode off, or the user is an admin. Otherwise 503.
7. Privacy notice accepted, except for profile, notice, logout and deletion
8. Admin role, for `/admin`

Steps 1 to 5 and 7 are built. They apply to every path under `/api/`, and not to the health check.

- **App version:** compared number by number with the server's minimum, `SPENDCAIRN_MIN_APP_VERSION`, by default `0.1.0`. To raise it on the server, set it for the backend in `infra/compose.yaml` and deploy.
- **Rate limit (LIM-1):** 100 requests in any minute: each request counts for one minute from when it was made. A refused request does not count, so a caller who waits as long as `Retry-After` says gets in. The session is looked up first, so that a logged-in user is counted by account. Requests with a made-up token count for the address.
- **The store of the counts** is in the backend's memory, so a restart forgets them. It holds at most 10,000 users and addresses, about 30 MB at the worst. When it is full, the one that has been quiet for the longest is forgotten and starts again from 0. A new caller is never refused because the store is full.
- **IP address:** Caddy replaces any `X-Forwarded-For` of the caller with the address that it sees, and the backend reads the header only from a private address, which on the server means from a container. So a caller cannot choose the address. Caddy must not be given `trusted_proxies`, unless another proxy is ever put in front of it. No log holds the address (section 10.1).
- **Body:** at most 64 KB, and it must state its length, so that a caller without a session cannot make the server read and keep a large one. A later feature that needs more changes this.
- **Privacy notice:** every endpoint needs the current version accepted, also one that is added later, except `GET /me`, `DELETE /me`, `GET /notice`, `POST /me/notice-acceptance`, `POST /auth/logout`, and the two login endpoints for an app that still sends a session. They are named with their method, so `PATCH /me` needs the acceptance. A request without a session is left to step 4. If the acceptance cannot be looked up, the answer is 500.

**Admins** are listed by email in server configuration. The role is worked out on each request and never stored. In maintenance mode, a login is checked first, and then refused if the person is not an admin.

---

## 6. Expenses and reporting

- `PeriodResolver` turns a period name, and for the home summary, the expense list and the collections how far back, into two dates, following spec section 3.3. It uses a clock set to India time that tests can replace.
- `ReportingService` is the only code that adds up expenses. It takes a user, a date range, categories and the words of a search, and gives the three totals of the list, and for the dates of a page the My expenses total of each day (LIST-5). For the home screen it also gives the amount of each category, in both views: My expenses and Total paid. It also gives the breakdown: in both views the total, and each category's amount and percentage, from the same category totals as the home summary (MON-10). It also adds up the expenses of collections, for their list and for one collection.
- Both are in the `reporting` module, with its SQL. The `expense` module lists the expenses and asks `reporting` for the period and the totals. `reporting` uses nothing of `expense`, and takes categories as their codes. The `user` module asks it for the number of a user's expenses. `expense` uses `collection`, which uses `reporting`. `collection` reads the expense table by SQL and uses no code of `expense`.
- Results are not cached, so changes show immediately (EXP-9). The index should make this fast enough, and the PERF-1 test confirms it.
- **Comparison:** the current month keeps all its days so far, 1 to today's day number. Only the other month is limited, to the same day number or its length if that is shorter (ANA-4). So on 31 March, 1-31 March is compared with 1-28 February, or 1-29 in a leap year. Past months are compared in full. The API returns the actual dates for the label.
- **Trend:** `ReportingService` adds up each day of the chosen month's year in one query, so that the days, months and totals are of the same moment, and fills missing days and months with zero.

---

## 7. AI categorization (R3)

1. The user saves an expense without a category. It is stored as Other with source `PENDING`, and the response returns at once.
2. After the save is committed, a background task checks the daily limit and the monthly cap.
3. Spring redacts the description and sends only that to the AI service.
4. The AI service asks Claude for one of the 13 categories and whether it is sure. A fixed output schema prevents any other answer.
5. Spring saves the result only if nobody has chosen a category meanwhile (CAT-5):

```sql
UPDATE expense SET category = ?, category_source = 'AI', ai_category = ?
WHERE id = ? AND user_id = ? AND category_source = 'PENDING';
```

6. The app checks the expense after 1, 2, 3, 5 and 8 seconds until the source is no longer `PENDING`.

- **Failures:** each call has a 4-second limit and one retry. After that the category stays Other, with source `DEFAULT`.
- **Restarts:** the `PENDING` rows are the work list. At startup and every minute, rows older than one minute are tried once more, then set to `DEFAULT`.
- **Open edit forms:** the AI update does not change `version`, so it never causes a conflict for a user who is editing.

**Haiku 5.5 settings that matter**
- Use `effort: low` and leave room in `max_tokens` (1,024), because the model's thinking counts towards that limit.
- Do not send `temperature`. The model rejects non-default values.
- Check the stop reason before reading the answer. A refused or cut-off answer becomes Other.

---

## 8. Chat assistant (R4)

### 8.1 One message, step by step

1. The app sends the message. Spring checks chat access, the daily limit and the monthly cap.
2. Spring redacts the text and creates a random **turn token**. It is linked in memory to the user and chat, and stops working when the reply ends or after 60 seconds.
3. Spring calls the AI service with the redacted text, today's date, a random chat ID and the turn token.
4. LangGraph runs a loop: ask Claude, run the requested tool, repeat. The limit is 6 tool calls per message.
5. Tools call Spring on port 8081 with the turn token. Spring works out the user from the token, runs the query or creates a draft, and returns a redacted result.
6. When a tool returns totals or a draft, Spring immediately sends a card to the app, built from its own data.
7. Spring receives the AI's text and collects it one sentence at a time. It restores placeholders, checks amounts, and passes the sentence on.

The app receives the events `status`, `card`, `text`, `done` and `error`.

### 8.2 Tools

| Tool | Does |
|---|---|
| `search_expenses` | Finds up to 10 expenses by text, dates, category or amount |
| `get_totals` | Totals for a period and filters, optionally grouped by category, month or day |
| `compare_months` | The comparison from the analysis screen |
| `draft_new_expense` | Creates a draft |
| `draft_edit_expense` | Creates a draft of a change to one expense |
| `draft_delete_expense` | Creates a draft of a deletion |

- **No tool accepts a user ID, and no tool saves anything.** Confirm exists only in the app's API, which needs the user's session token. The AI service never has that token.
- Search results use short labels such as `e1`, valid only in that chat. Real IDs are not sent.
- **Dates:** the AI passes a full date, or only day and month if the user gave no year. Spring then chooses the year (CHAT-10), so this rule does not depend on the AI.
- Spring validates every tool input with the same rules as the expense form.

### 8.3 Correct numbers

- Cards are the official answer and contain only values from `ReportingService`.
- In the AI's text, every rupee amount must appear in this chat's tool results or in the user's messages. A sentence that fails is replaced with "See the figures in the card."
- The AI is told to refer to the card and not to calculate.

### 8.4 Chat memory

| Kept in | What | Removed |
|---|---|---|
| Spring, in memory | What the user sees, placeholder values, current draft, labels | At logout, block, chat switched off, new chat, or 30 minutes idle |
| AI service, in memory | Redacted conversation, in LangGraph's in-memory store | When Spring tells it to, and by its own 30-minute timer |

A deployment therefore ends open chats. That is accepted, because chats are not meant to be stored.

Three rules for the conversation sent to Haiku 5.5:
- **Only add to it, never edit it.** Changing earlier content can make the API reject the request.
- **Put today's date in each user message, not in the system prompt.** Otherwise the prompt changes at midnight and breaks the first rule.
- **Stay below 100,000 tokens.** Above that, the price is five times higher. At 80,000, the user is asked to start a new chat.

A draft stores the `version` of the expense it changes. If the version differs at Confirm, the draft is refused (CHAT-8). A confirmed draft remembers its result, so a second tap returns the same expense.

### 8.5 Redaction, tracing and limits

**Redaction** replaces each match with a numbered placeholder such as `[PHONE_1]`. Within a chat, the same value always gets the same placeholder.

| Type | Detection |
|---|---|
| Email, UPI ID | `name@domain` and `name@bank` patterns |
| Card | 13-19 digits with a valid check digit, with or without spaces |
| Aadhaar | 12 digits, with or without spaces |
| Phone | 10 digits starting with 6-9, with an optional +91 or 0 |
| PAN | 5 letters, 4 digits, 1 letter |
| Vehicle | Indian state format and BH series, with or without spaces |
| Account | Any other run of 9-18 digits |

If a draft contains a placeholder that Spring did not create, the draft is rejected.

**LangSmith**
- For real users, automatic tracing is switched off in code for each request. We then send a separate record made only of timings, token counts, tool names, error types, model and result status.
- The default is off. Full tracing needs both a test account named in server configuration and a server setting. That setting stays off in production.
- **Free plan:** 5,000 traces per month, kept for 14 days. Expected use is about 2,100, so it fits both features. This answers open question 4 in the intent. The AI service stops sending at 4,500. With no card on the account, LangSmith cannot charge for more.

**AI spending cap**
- Each reply reports its token use. Spring turns this into a cost using prices from configuration and adds it to the month.
- Before each call, Spring checks that the cap has not been reached. Calls already running can exceed it by a few rupees.
- As a backstop, a monthly spend limit is also set for the workspace in the Claude Console.

**Provider terms (PRIV-6):** Anthropic deletes API inputs and outputs within 30 days. Content flagged for policy violations can be kept for up to 2 years. Check the terms again before R3, including the one on training, and record the date here.

### 8.6 Prompt injection

Text in expenses could try to give the AI instructions. The protection does not depend on the AI noticing:
- It can reach only this user's data.
- It can only create drafts, which the user sees before saving.
- It has no tool for web access, email or other users.
- The app shows its replies as plain text, without links or images.

---

## 9. Android app

| Screen | Release |
|---|---|
| Login, privacy notice, home, expense list, expense form, profile, update required | R1 |
| Analysis, admin screens, maintenance message | R2 |
| Collections | R1 |
| Chat, until R4 only "Coming soon" | R1 |
| Chat | R4 |

**Structure:** each screen has a Compose UI and a ViewModel that holds its state. ViewModels get data from repositories, which call the API. There is no local database.

- Every save, edit or delete makes the home, list and analysis data reload. So does one whose outcome is unknown, such as after a lost answer. A started save, edit or delete is finished even if its screen closes.
- Home and the list also load again when the app comes back on another day in India. In both, a newer request cancels the older one, so a late answer never replaces a newer one. An expense that a later page sends again is shown once. After a change, the list starts again from the first page.
- **Order of the list** (LIST-7): the order is shown beside the categories, in the row below the period. It opens a panel of the four orders, with a tick on the current one, and TalkBack says the current order, such as "Sort: Newest first". Changing the order loads the first page again and shows it from the top. The order stays when the period, categories or search change, and also through "Clear filters", "Clear" on the filter screen and a tap on a stone on Home. It is kept in the saved state, unlike the filter, so it survives the end of the process, logout resets it, and it is not stored otherwise. The app sends it with every page.
- The orders by date have the day headings, the oldest day first with Oldest first, and a day split over two pages has one heading. The orders by amount have none: each row's second line starts with its date, with the year when it is not the current one, and TalkBack reads it.
- A backend without `sort` ignores it and answers newest first, so the backend is deployed before the app that sends it is installed.
- **Periods** (HOME-1, LIST-1, COL-5): Home, the list and Collections have the same bar and panel. A month or year is sent as `CURRENT_MONTH` or `CURRENT_YEAR` with `back`, so the server works out the days.
- **Collections:** the app adds nothing up. Totals, the parts in a period, the sections and the order come from the server. A change to a collection reloads what shows collections, as a change to an expense does.
- The account is deleted only after `DELETE` is typed, and the word is not saved. The app sends the request with the token of its own session, and does nothing if the phone holds another one. After a 204 or a 401 it forgets everything, as at logout, and the login screen says once that the account is deleted, or after a 401 that it may be and that logging in again makes a new, empty one. A refusal before anything was done (429, 426 or `NOTICE_REQUIRED`) deletes nothing: 429 says so, and the other two show their own screen. After any other failure the app asks `GET /me`, and says "not deleted" only when the server answered with its own error code and `GET /me` succeeds. If an earlier try is still unknown, a refusal does not change that. Otherwise it keeps the outcome as unknown, also over a restart, says that the account may be deleted, and offers Retry, which deletes.
- A tap on the avatar opens Profile over Home or the list, which keep their state. The name is changed on a screen of its own. After a save whose outcome is unknown, the profile is loaded again when that screen closes. Whether Profile is open, and the typed name, are in the saved state that logout empties.
- Home, the list and the expense form are switched by a plain state, without a navigation library. A tap on a stone on Home gives the list its filter.
- Home asks the server for one summary with both views, so that the switch needs no new request. The app sorts, adds up and dates nothing on Home. `back` is counted from today, so on a new day the app counts it again before it asks: a month or year chosen by name stays the same one, and the current one stays the current one. The list and Collections do the same. An arrow tapped on a new day only loads the shown choice again.
- What the signed-in screens hold is dropped when the user is no longer in. Typed text and the chosen tab, which must survive the end of the process, are in saved state that the session holds, which logout empties. What else those screens save for that case, such as the open form, is filed under a random ID of the session, kept in the same saved state, so that the next account gets none of it. The repository reports an ended session, a new privacy notice and a too old app, so those screens do nothing about them.
- The expense form makes one ID and keeps it with what was typed (EXP-10). If the server says the ID is stored with other values, the app saves the typed values as an edit ([decision 0013](decisions/0013-retry-with-changed-values.md)). The form cannot be closed while it saves. "My expense" in the form is a preview worked out on the phone, and the server's values are what is stored.
- A tap on a list row opens the same form. On a stored expense the amount paid does not follow the bill. A save sends the version and only the changed fields, and the category only when the user changed it. Deleting an expense that is already gone is no error.
- An edit whose answer was lost may be stored. On `EXPENSE_CHANGED` the app reads the expense. If it already has every value that the form would save, nothing is left to do and the form closes. If exactly one edit happened since the version of the form, and it holds the values of an earlier try, the later changes are saved on top of it. Otherwise the expense was changed elsewhere: the app says that the changes are not saved and shows the latest version (EXP-7).
- The phone keeps the last used payment mode until the session ends ([decision 0015](decisions/0015-the-last-payment-mode.md)).
- Amounts are converted between text and `BigDecimal`, never through floating-point numbers. The app repeats the server's checks for quick feedback, but the server decides.
- A typed or pasted amount may have spaces around it, a rupee sign in front, commas among the rupees and at most 2 decimals, up to ₹10,00,00,000. Anything else is refused with a reason, also a space after the sign. Commas are not checked for their place, so `12,50` is read as 1,250. Whether 0 is allowed is the form's rule. Patterns name digits as `[0-9]`, because Android's `\d` also matches digits of other scripts.
- The real version allows only HTTPS. The test version may also use plain HTTP, but only to your PC. The server address is fixed when the APK is built, so changing it needs a new APK. The address is reserved in AWS, so it survives a server rebuild. It is given to the build as a Gradle property that is kept on the PC, so it is not in Git.
- The real version is signed with the app's own key, which is on the owner's PC with two backups and never in Git. A build without it, as in CI, is unsigned ([decision 0024](decisions/0024-the-app-signing-key.md)).
- From Android 17, reaching your PC over the local network needs the "nearby devices" permission. Only the test version declares and asks for it.
- The APK contains no secrets, because anyone can open an APK and read it.
- A test version of the app uses the server on your PC and can be installed next to the real one.

**Releasing a new version**
1. Raise the version number and build a signed APK on your PC.
2. Test it on your own phone, installed over the previous version.
3. Share the file, for example through Google Drive.
4. Raise the server's minimum version only when old versions must stop.

**Google's developer registration (C2):** before R2, create a free limited distribution account in the Android Developer Console, and register the app's name and signing key. It needs a Google account with 2-step verification and a payments profile. Installing from your PC with Android's developer tools (ADB) stays exempt, so R1 is not affected.

---

## 10. Security

| Risk | Protection |
|---|---|
| Access to another user's data | Two layers in section 3.1, plus tests that try every endpoint with another user's IDs |
| SQL injection | Parameterized queries only |
| Stolen phone or session | Encrypted token, idle limit, log out all, no expenses stored on the phone |
| Forged Google login | All checks in section 5.1, step 4 |
| Someone calls the API without the app | Expected. The server never trusts the app, so all checks are on the server. |
| Strangers sign up | 10-account limit, sign-up email, blocking |
| AI service compromised | It has no database access, AWS permissions or session tokens, and can only act for the user whose turn is running |
| Direct call to internal tools | Port 8081 is not published. It needs a shared secret and a turn token. |
| Fake IP address to avoid limits | Only Caddy's forwarded address is trusted |
| Leaked secrets | AWS Parameter Store (encrypted). Each container gets only its own secrets. |
| Data in logs | Logs use an approved list of fields (section 10.1). Request bodies are never logged. Tests look for planted values. |
| Server access | No SSH. The owner uses AWS Session Manager with multi-factor login. The Deploy workflow uses Systems Manager Run Command (section 11). |

**Network**
- Only port 443 is open.
- Caddy passes on only `/actuator/health` and `/api/`. Everything else is not found.
- PostgreSQL is on a private container network that only Spring Boot can join. The AI service cannot reach it.
- Containers cannot use the server's AWS permissions. Spring Boot gets its own key, which can only send notification emails.
- The disk and backups are encrypted.

### 10.1 Logs

No log holds personal data, expenses or chats (SEC-6). Instead of looking for such data, each log is limited to what is known to be safe ([decision 0010](decisions/0010-logs-with-approved-fields.md)).

**Backend.** `logback.xml` sends everything, also what libraries log, through one class, `ApprovedFieldsLayout`. It writes these fields and nothing else:

| Field | Written |
|---|---|
| Time (UTC), level, thread and logger | On every line |
| Place in the code that logged: class, method and line | On a line that a library's code wrote, in place of its message |
| Message, without the values filled into it | On a line that our own code wrote |
| `method`, `route`, `status`, `durationMs` | On one line for each request under `/api/` |
| Exception class, SQLSTATE of a database error, places in the code, causes and suppressed exceptions | On an error |

- The **route** is the pattern of the endpoint, such as `/api/v1/me`, never the address that was sent. It is `none` for a request that was refused before an endpoint was looked for, such as an old app version or a missing session. The **method** is one of HTTP's, or `OTHER`.
- A line is our own only if both the logger and the code that logged are ours. A library can log under the name of our class, as a Spring class that ours extends does.
- Never written: a library's message, an exception's message, markers and the logging context. So no names, email addresses, tokens, one-time values, request or response bodies, query strings, header values, SQL values or expense data.
- Left out on purpose: the user's ID, which nothing needs yet, the caller's address, and requests for the health check, which come all the time.
- An error that nothing catches on a thread, and a failed start, are logged in the same way.
- Our own code puts a value into a log only under an approved name. A new one is added to the table above and to `APPROVED_KEYS`.

**PostgreSQL.** The message of an error often quotes a value, its details a whole row, and then comes the statement. `infra/compose.yaml` therefore starts it so that the sessions which run statements log only `LOG`, `FATAL` and `PANIC` lines, without statements, details or parameters. Errors and warnings of those sessions are not logged: the backend logs each error with its SQLSTATE. Its other processes log warnings and errors as usual. Slow statements are not logged, which is PostgreSQL's default.

**Caddy** logs no requests. When it logs an error of one, it leaves out the whole request, so also the caller's address, the path, the host and the headers.

**AI service.** It gets no user data before R3. What it logs is settled before then.

**In CloudWatch.** The same lines are sent there (section 11). The alarm on repeated errors counts those that have `Z ERROR [`: the end of the time, the level and the start of the thread's name. A change to the start of the backend's log line must change that pattern too, in the console, the setup guide and `infra/aws_check/rules.py`.

`SafeLogsTest` in `spend-cairn-api` plants values in everything a caller controls and in stored data, and looks for them in the output. `.github/scripts/test_server_logs.sh` does the same for PostgreSQL and Caddy in CI.

---

## 11. Deployment and operations

**Pipelines (GitHub Actions)**

Each repository has its own `.github/workflows/ci.yml`, which runs on every push.

In all four repositories, Gitleaks checks the full history for secrets. This runs after the push, when a secret would already be public, so it is only a safety net. A Git hook on your PC runs Gitleaks before each commit, and GitHub blocks pushes that contain secrets it recognises. A secret that still gets through must be replaced, not just deleted.

In `spend-cairn-api`, `spend-cairn-android` and `spend-cairn-ai`, each for its own code:
1. Build, run all tests and publish a test report. The Android UI tests run on an emulator that Gradle creates.
2. Scan: Semgrep (code), Trivy (dependencies and images). Critical or high findings stop the build. In a server image, only those that have a fix do, and the others are listed in the run ([decision 0007](decisions/0007-image-findings-without-a-fix.md)). For Semgrep, `ERROR` counts as high. Trivy checks the libraries that the programs and their tests run with, not those of the build tools.
3. For the backend and AI service only: build the ARM server image on an ARM machine, start it, call its health endpoint and scan it. It is not stored.

In `spend-cairn`, the pipeline runs ShellCheck on the server's scripts, checks that Compose can read the Compose files and Caddy the Caddyfile, that PostgreSQL and Caddy log no planted value, that the restore script restores a backup of made-up data, the tests of the Deploy workflow's scripts, the tests of the AWS check script with their coverage, Semgrep, Trivy on its Python packages, and the secret check. The AWS settings are not in files that Trivy could scan, and its standard checks do not cover Compose files. The script checks the AWS settings instead (see "AWS resources" below).

**Release and deployment**

The server keeps a copy of `spend-cairn` in `/opt/spend-cairn`. `infra/start.sh` reads the two database passwords and the two settings of the Google login from Parameter Store with AWS's command line tool, and the server's address and image storage from the server itself, so none of them is in Git. If a login setting cannot be read, it names the parameter and stops before anything changes. It checks that the log group can be written to, then starts the database, creates the backend's account `sc_app` in it, starts the other containers of `infra/compose.yaml`, with `infra/compose.logs.yaml`, and checks them.

Both are workflows that you start with GitHub's "Run workflow" button. Only people with write access to the repository can use it, and only the owner has that access. Anyone added as a collaborator could use both buttons, so first put them behind a GitHub environment that needs the owner's approval.

1. **Release,** in `spend-cairn-api` and `spend-cairn-ai`: the workflow takes the code from `main`, repeats the checks above, works out the next version number, stores the image in Amazon's registry (ECR) and tags the commit. Its summary shows the new version. If a check fails, nothing is stored and no number is used.
   - **Version number:** one higher than the latest Git tag, starting at `0.1.0`. After `1.2.3`, a patch (the default) gives `1.2.4`, a minor change `1.3.0` and a major change `2.0.0`. You choose the kind from a list. The backend and the AI service are numbered separately.
   - A version is used only once, so it always means the same image.
   - ECR keeps the newest 5 images of each service and deletes older ones, to limit the storage cost.
2. **Choose the versions:** a pull request in `spend-cairn` puts the new version into the Compose file.
3. **Deploy,** in `spend-cairn`: the server pulls the image versions named in the Compose file on `main`, runs database migrations and restarts. Expect a short interruption. Pressing the button is your approval, so there is no second approval step. When every check passes, the workflow tags the commit, starting at `v0.1.0` and raising the last number.

The Compose file names exact image versions, so a tag of `spend-cairn` records which backend, AI service and settings ran together. **To roll back,** run Deploy with an earlier tag, which restores all three, as long as ECR still has those images. If one is gone, the deployment stops before anything changes. The database is not rolled back. Each migration must therefore also work with the previous version of the backend. Other household is the accepted exception: an older backend does not handle expenses of that category ([decision 0020](decisions/0020-rename-rent-and-home.md)). Data can still be newer than an older backend. One from before the Education category leaves Education expenses out of the list without an error, and a day with only such expenses is missing, but the totals still count them. Opening or editing one fails, and filtering by Education gives 400. Home still works. Nothing is lost: the newer backend shows them again. A backend from before an amount paid could be above the bill refuses to edit such an expense, unless the bill is raised to the amount paid ([decision 0021](decisions/0021-paid-above-the-bill.md)).

`infra/deploy.sh` does the work on the server: it checks that the commit is on `main`, checks it out, runs `start.sh`, and measures how long the backend did not answer. A failed deployment gets no tag, and there is no automatic rollback.

- **AWS access:** both workflows use short-lived AWS access instead of stored keys, and only from `main`. Release can only store images. Deploy can only run our own Systems Manager document, `spend-cairn-deploy`, on our server, because there is no SSH. The document accepts only a commit's ID.
- **Downloading images:** the server signs in to ECR with Amazon's credential helper, which uses the server's role. No password is stored and there is no login step.
- **Public logs:** anyone can read the workflow logs. They must not contain secrets, the server's address or output from the containers. Deploy prints only the lines that the server's scripts mark as their own.

The reasons are in [decision 0003](decisions/0003-release-deployment-and-server.md).

| Topic | Approach |
|---|---|
| Server system | Ubuntu 26.04 LTS. It installs its own security updates automatically by default. Docker and Docker Compose come from Docker's packages. |
| AWS resources | Created by hand in the console, from a guide in `docs/` that gives every setting and its reason. The same guide is used for a rebuild. After every change, the owner runs a read-only script in CloudShell that checks the important settings, such as open ports, encryption and public access. The reasons are in [decision 0005](decisions/0005-aws-console-instead-of-terraform.md). |
| HTTPS | Caddy gets a free Let's Encrypt certificate for the reserved IP address and renews it. Apps do not name the server when connecting to a bare IP address, so Caddy's `default_sni` must be set to that address. A systemd timer on the server checks it every day, and sends an alert through SNS if fewer than 2 days remain or HTTPS does not answer. |
| Backups | Every night, `infra/backup.sh` runs `pg_dump` and adds the dump to a private S3 bucket, encrypted with S3's own keys (SSE-S3). The server can add files, but not read, replace or delete them. A lifecycle rule deletes them after 7 days. The script reports each stored backup to CloudWatch, whose alarm sends an email when none was reported for 26 hours, also when the server is down ([decision 0016](decisions/0016-backups.md)). |
| Restore | `infra/restore.sh` restores a backup into a second database on the server. It then compares row counts and totals with the live database, or makes the backup the live one and keeps the old one. It gets the file through a link that the owner makes, so the server still cannot read the bucket ([decision 0017](decisions/0017-restore.md)). [The steps](restore.md), also for a full rebuild, are written down. In R1, a backup is restored this way as a test. |
| Logs | Approved fields only (section 10.1). Docker's `awslogs` driver sends them to one CloudWatch log group, which keeps them 30 days. `infra/compose.logs.yaml` holds these settings, and only `start.sh` adds it, because only the server can write to the group ([decision 0018](decisions/0018-logs-and-server-alerts.md)). |
| Alerts and sign-up emails | Amazon SNS, which emails the admin and needs no domain. Alerts cover server failure, low disk space, repeated errors, and the AI cap at 80% and 100%. CloudWatch alarms send the first three, because a server that is down cannot report it. Every 5 minutes `infra/report-health.sh` reports the disk's use, and that the app answers, and silence for 15 minutes is a server failure. CloudWatch counts the backend's error lines. A small script was chosen over the CloudWatch agent, which would take memory ([decision 0018](decisions/0018-logs-and-server-alerts.md)). |
| Budget | AWS budget alerts at 50%, 80% and 100% of ₹3,500 minus the AI costs, which are billed separately |
| Updates | Ubuntu's security updates install automatically. Docker is not part of them and is updated by hand. Dependency updates are made by hand. PostgreSQL updates are done by hand after a backup. |

There is no permanent test server. Development and tests run on your PC and in the pipeline.

---

## 12. Testing

| What | How |
|---|---|
| Money rules (spec 3.2) | Tests against a real PostgreSQL, through the API |
| Matching totals (MON-10) | Random expenses, then compare home, list, analysis and chat tools with a separate simple calculation |
| Periods | Fixed dates: month ends, 29 February, the turn of the year, and midnight in India |
| Data separation | Two users and every endpoint. Row security is also tested with the application's filter removed. |
| Login | Wrong app, expired, reused and altered tokens. Two sign-ups at once for the tenth place. |
| Admin privacy (ADM-3) | Check admin responses against an approved list of fields |
| Redaction | A set of real-looking and tricky examples. A fake AI provider records what is sent, and the test fails if a planted value appears. |
| Tracing (PRIV-7) | A fake LangSmith records what is sent, including when errors occur |
| AI accuracy | At least 100 Indian descriptions, such as "Zepto milk bread" and "FASTag recharge". Run when the prompt or model changes, because each run costs money. |
| Chat | Scripted conversations covering spec section 4.8, including manipulation attempts. The key check is that the database never changes without Confirm. |
| App | Unit tests for ViewModels and amounts, UI tests for adding, editing and filtering, and a check on a real phone before each release |
| Logs (SEC-6) | Planted values in every field a caller controls and in stored data, also in requests that fail, and none may be in the output (section 10.1) |
| Load and memory | k6 with the PERF-1 load, on the real server before others use it |

**Coverage:** unit tests cover at least 80% of lines in each repository, and the pipeline fails below that. Backend tests that use the real PostgreSQL count. Composables do not, because UI tests check them. The reasons are in [decision 0002](decisions/0002-code-structure-and-coverage.md).

Locally, tests use a separate database in your PostgreSQL installation. In the pipeline, GitHub starts a temporary PostgreSQL.

---

## 13. How we work

You want to follow the code and architecture closely, so every change is made in small steps:

1. **Before coding:** a short explanation of what will change, why, and which files are involved.
2. **One idea per change,** small enough to read in one sitting.
3. **After coding:** a summary, how to run it yourself, and the test results.
4. **You review the diff. Nothing is committed, pushed or deployed until you say so.**
5. **Every change has a GitHub issue and reaches `main` through a pull request.** All issues are in `spend-cairn` ([decision 0006](decisions/0006-track-changes-as-github-issues.md)). The change is made on its own branch, and you merge it on GitHub once the checks pass. In all four repositories, a GitHub rule named "Protect main" blocks direct pushes, for the owner too.
6. Commit messages explain the reason, not just the change.
7. Important choices get a short note in `docs/decisions/`: the problem, the options and the decision.
8. This design is updated together with any change that affects it. The code and the design are in different repositories, so this takes two pull requests, reviewed together. Each one mentions the other.

---

## 14. Build order

The build order, with the proof each step needs, is in [plan.md](plan.md).

---

## 15. Sources

Checked on 23 December 2026.

- AWS prices: public price lists for EC2, RDS and VPC in `ap-south-1`, published 18 December 2026
- Android developer registration: [overview](https://developer.android.com/developer-verification), [limited distribution](https://developer.android.com/developer-verification/guides/limited-distribution), [questions](https://developer.android.com/developer-verification/guides/faq)
- Google login: [Android guide](https://developer.android.com/identity/sign-in/credential-manager-siwg-implementation), [checking the token](https://developers.google.com/identity/gsi/web/guides/verify-google-id-token), [test user rules](https://support.google.com/cloud/answer/15549945), [setup walkthrough](https://codelabs.developers.google.com/sign-in-with-google-android)
- HTTPS for IP addresses: [Let's Encrypt](https://letsencrypt.org/2026/01/15/6day-and-ip-general-availability), [Caddy issue](https://github.com/caddyserver/caddy/issues/7399)
- [Anthropic data retention](https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data)
- LangSmith: [pricing](https://www.langchain.com/pricing), [billing limits](https://docs.langchain.com/langsmith/billing), [hiding data](https://docs.langchain.com/langsmith/mask-inputs-outputs)
- [Spring Boot support dates](https://endoflife.date/spring-boot)
- Release and server, checked on 24 December 2026: [GitHub's "Run workflow" button](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/manually-run-a-workflow), [Ubuntu automatic updates](https://ubuntu.com/server/docs/how-to/software/automatic-updates/), [Docker on Ubuntu](https://docs.docker.com/engine/install/ubuntu/), [AWS agent on server images](https://docs.aws.amazon.com/systems-manager/latest/userguide/ami-preinstalled-agent.html), [Amazon Linux updates](https://docs.aws.amazon.com/linux/al2023/ug/deterministic-upgrades-usage.html)

**Flyway and PostgreSQL 19:** tested in step 0.1 on 24 December 2026. Flyway 12.11.0, the version Spring Boot 4.2.1 manages, runs migrations on PostgreSQL 19.0. On every start it warns that it has been verified only up to version 18. Newer Flyway releases say the same, so we keep the managed version. A test in `spend-cairn-api` runs the migrations on PostgreSQL 19.

**Not confirmed:** when Google's registration rule reaches India, which Caddy release first fully supports IP certificates, and whether AWS's agent is preinstalled on Ubuntu 26.04. We test the last two early in R1.
