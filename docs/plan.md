# SpendCairn: Build Plan

*Last updated: 2 January 2027.*

**Current position:** Phase 0 is complete. Step 1.1 is done: the server is set up as the [setup guide](aws-setup.md) describes. The owner has a separate admin user with MFA, and no free tier. AWS's agent came with Ubuntu 26.04 ([decision 0003](decisions/0003-release-deployment-and-server.md)). Step 1.2 is done: both services are released as version `0.1.1`, and both images start on the server. **Step 1.3** runs on the server since 26 December 2026 ([shared#81](https://github.com/RJ-4/spend-cairn/pull/81), [shared#82](https://github.com/RJ-4/spend-cairn/pull/82)): the start script passed, a scan found only port 443, the AI service cannot reach the database, the test alert arrived and the check script was as expected. It is done: the certificate check passed on 31 December, so the certificate had renewed by itself. Step 1.4 is done: the **Deploy** button puts `main` on the server, and `v0.1.1`, with version `0.1.2` of both services, ran there from 26 December 2026. Step 1.5 is done: the real version of the app, installed from the owner's PC, reached the server from their phone over mobile data on 26 December 2026. Step 1.6 is done: without load, every container uses less than a third of its memory limit, but the system outside them uses more than estimated ([design 1.2](technical-design.md#12-memory)). **Phase 2** is complete. It started on 27 December at the owner's request, while step 1.3 was still open. **Step 2.1** is done: `v0.1.2`, with version `0.1.3` of the backend and `0.1.2` of the AI service, ran on the server from 27 December 2026. Its start script created `sc_app` and every check passed ([#92](https://github.com/RJ-4/spend-cairn/issues/92), [#93](https://github.com/RJ-4/spend-cairn/issues/93)). **Steps 2.2 to 2.7** are done: Google login, sessions that end after 30 days without use, the checks on every request, safe logs, the privacy notice and the login in the app. Version `0.1.4` of the backend runs on the server since 28 December 2026, and the owner did the Phase 2 check on their phone and approved the phase the same day. Two checks on the server moved to step 5.4: each caller's own rate limit, and no values in the database's log. **Phase 3** started on 28 December 2026 at the owner's request, with issues [115](https://github.com/RJ-4/spend-cairn/issues/115) to [121](https://github.com/RJ-4/spend-cairn/issues/121). **Steps 3.1 to 3.4, 3.6 and 3.7** are done and in `main` since 28 December 2026: the backend and the app add, show, edit, delete and list expenses, with totals and filters. **Step 3.5** is done: the owner timed five additions on their phone, each under 15 seconds (EXP-11). **Step 3.8**, added at the owner's request, is done: each day of the list shows its total ([140](https://github.com/RJ-4/spend-cairn/issues/140)). Also merged: a fix for app tests that failed now and then ([139](https://github.com/RJ-4/spend-cairn/issues/139)) and the label "Net banking" ([141](https://github.com/RJ-4/spend-cairn/issues/141)). Version `0.1.5` of the backend is released, and `infra/compose.yaml` names it ([145](https://github.com/RJ-4/spend-cairn/issues/145)). The owner deployed it, installed the new app and did the Phase 3 check on 29 December 2026. **Phase 3** is complete. **Step 3.9**, the Education category ([154](https://github.com/RJ-4/spend-cairn/issues/154)), and **step 3.10**, fewer periods on the expense list ([155](https://github.com/RJ-4/spend-cairn/issues/155)), both added at the owner's request before step 4.3, are done: deployed in version `0.1.7` of the backend ([158](https://github.com/RJ-4/spend-cairn/issues/158)) and tested on the owner's phone. **Step 3.11**, the category "Rent & home" renamed "Other household" ([160](https://github.com/RJ-4/spend-cairn/issues/160)), and **step 3.12**, an amount paid above the bill ([161](https://github.com/RJ-4/spend-cairn/issues/161)), are also done: deployed in version `0.1.8` of the backend ([165](https://github.com/RJ-4/spend-cairn/issues/165)) and tested on the owner's phone. **Phase 4** started the same day, at the owner's request. **Steps 4.1 and 4.2** are done and in `main`: the server gives the home summary ([147](https://github.com/RJ-4/spend-cairn/issues/147)) and the app opens on the home screen ([148](https://github.com/RJ-4/spend-cairn/issues/148)). Version `0.1.6` of the backend was released and named in `infra/compose.yaml` ([152](https://github.com/RJ-4/spend-cairn/issues/152)). Version `0.1.6` of the backend was deployed on 29 December 2026, as `v0.1.7`. Version `0.1.8` of the backend was deployed on 29 December 2026, as `v0.1.9`. **Step 3.13**, a one-time import of the owner's earlier expenses, is done: the owner ran it on the server, as [docs/import.md](import.md) describes ([164](https://github.com/RJ-4/spend-cairn/issues/164)). **Step 3.14**, the period "All time" ([168](https://github.com/RJ-4/spend-cairn/issues/168)), and **step 3.15**, expense search ([170](https://github.com/RJ-4/spend-cairn/issues/170)), are done: deployed in version `0.1.9` of the backend (as `v0.1.10`, on 30 December 2026) and tested on the owner's phone. **Steps 4.3 and 4.4**, the profile ([177](https://github.com/RJ-4/spend-cairn/issues/177)) and account deletion ([178](https://github.com/RJ-4/spend-cairn/issues/178)), are done. **Step 4.5**, the review of all screens ([179](https://github.com/RJ-4/spend-cairn/issues/179)), is built and waits for the owner's TalkBack check. **Next:** the owner releases and deploys the backend, installs the app, does the TalkBack check with the list in the issue, which also covers steps 3.14 and 3.15, and then the Phase 4 check. The same release has version 2 of the privacy notice, which says how to delete the account. The owner approves its text with the pull request, and everyone accepts it again. **Phase 1** is complete: the owner repeated the memory reading, found it fine, and did the phase check. The Caddy image has known flaws, which the owner accepts for now ([decision 0007](decisions/0007-image-findings-without-a-fix.md)).

**Phase 5** started early on 28 December 2026, at the owner's request, while Phase 3 was in progress. **Step 5.3** is done: the owner triggered the alerts on 31 December. **Steps 5.1 and 5.2** are merged, and their proofs are open. The owner switched the backup timer off on 31 December to get the missing-backup alert. **Next for them:** when the alert arrives, switch the timer on again ([setup guide section 16](aws-setup.md#16-backups)), check that the script passes its backup checks, and restore a backup ([steps](restore.md)). **Step 5.6** is done ([187](https://github.com/RJ-4/spend-cairn/issues/187)): the app has its own key, and version 0.1.1 installed over 0.1.0 on the owner's phone. **Steps 5.4, 5.5 and 5.7** moved after Phase 6, at the owner's request on 1 January 2027. So Phase 6 starts before Phase 5 is approved. **Phase 6** was built on 1 January 2027 on the branch `feat/24-analysis` of each repository ([189](https://github.com/RJ-4/spend-cairn/issues/189) to [192](https://github.com/RJ-4/spend-cairn/issues/192)): the Analysis tab with breakdown, trend and comparison, and the matching-totals test. Version `0.1.11` of the backend is released, and `infra/compose.yaml` names it ([199](https://github.com/RJ-4/spend-cairn/issues/199)). **Next for it:** the owner deploys it, then installs the app, in that order, listens to the three tabs with TalkBack and does the Phase 6 check. Steps 5.4, 5.5 and 5.7 follow. **Step 3.16**, sorting the expense list ([201](https://github.com/RJ-4/spend-cairn/issues/201)), added at the owner's request, is merged. Version `0.1.12` of the backend, which sorts, is released, and `infra/compose.yaml` names it ([203](https://github.com/RJ-4/spend-cairn/issues/203)). It was deployed on 2 January 2027. **Next for it:** the owner installs the app and tries the four orders on their phone. **Phase 6b**, Collections ([205](https://github.com/RJ-4/spend-cairn/issues/205)), started on 2 January 2027 and is being built on the branch `feat/205-collections` of `shared`, `api` and `android`. All its steps are built and reviewed, and wait in [api#40](https://github.com/RJ-4/spend-cairn-api/pull/40), [android#41](https://github.com/RJ-4/spend-cairn-android/pull/41) and the pull request of `shared`. **Next for it:** the owner approves the text of privacy notice 3, merges the three, releases the backend, merges the deploy pull request and deploys, and then installs app version 0.2.0. Still to do: the UI tests of CI on the last app commit, the TalkBack check and the phase check.

- AWS is set up by hand in the console, without Terraform ([decision 0005](decisions/0005-aws-console-instead-of-terraform.md)). Phase 1 lists what the owner and the agent each do.
- Releases and deployments follow [decision 0003](decisions/0003-release-deployment-and-server.md).

This is the order in which the app is built, and the proof each step needs. [spec.md](spec.md) says what the app must do, and [technical-design.md](technical-design.md) says how. IDs such as MON-5 are requirements in the specification.

There is one plan for all four repositories, because most phases touch more than one. It replaces the build order that was in section 14 of the design.

---

## 1. How to use this plan

- Work from top to bottom. A step can take several pull requests, each with one idea.
- **Update "Current position" whenever work stops,** also before anything is merged: what is done, on which branches, and what comes next. A new session starts from it, and first checks it against the merged and open pull requests, because the owner may merge after a session has stopped.
- **Use a new conversation for each step,** so that each one stays short. "Continue with step 1.1" is enough to start it. Before it ends, everything the next one needs must be in the repositories. Private details, such as the server address, stay on the owner's PC or in AWS.
- **Update this plan in the same round of pull requests as the work,** written as it should read after merging: ticks, links and "Current position". For work in another repository, open a companion pull request in `shared`. The owner merges it last. If review changes the work, change it too.
- **Issues show how the work went,** and this plan says what to build ([decision 0006](decisions/0006-track-changes-as-github-issues.md)). Each phase has an epic, and each change has an issue below it. A closed issue means merged, not proven.
- **When a phase starts,** create an issue for each of its steps, in Todo. Later phases have only their epic, because their steps may still change. A step that needs several pull requests gets one more issue for each of the others.
- **Tick a step** only when its proof was shown. Add links to its pull requests after the step. Merging the plan's pull request confirms the step is done.
- **A phase ends** when all its steps are ticked, the owner has done the phase check, and the owner approves. The next phase starts after that.
- If a step turns out to be wrong or too large, change this plan first.

**Repositories:** `shared` is `spend-cairn`. `api`, `android` and `ai` are `spend-cairn-api`, `spend-cairn-android` and `spend-cairn-ai`.

| Phase | Release | Result |
|---|---|---|
| 0. Foundations | R1 | Three small programs run on the PC and are checked on every push |
| 1. Server | R1 | They run on AWS over HTTPS, within the memory limits |
| 2. Login | R1 | The owner can log in safely |
| 3. Expenses | R1 | Expenses can be added, edited, deleted and listed |
| 4. Home and profile | R1 | All R1 screens are complete |
| 5. R1 release | R1 | The owner uses the app with real expenses |
| 6. Analysis | R2 | Breakdown, trend and comparison |
| 7. Admin and opening up | R2 | Family and friends can join |
| 8. AI categorization | R3 | Categories are filled in automatically |
| 9. Chat assistant | R4 | The MVP is complete |

---

## 2. How every change is proven

**In every pull request**

1. **Tests** come with the code they check, and carry the requirement ID in their name.
2. **The test can fail.** For the key rules below, break the rule on purpose, show the test failing, then restore the rule.
3. **Real results:** the commands that were run and what they printed, including failures. CI is green.
4. **Screenshots** in light and dark mode for every changed screen, compared with `designs/final/`. The screen is also checked with larger text and TalkBack (UX-1, UX-2).
5. **How to try it:** short steps for the owner to repeat the check.

The repositories are public, so all proof uses made-up data and contains no secrets, server addresses or real email addresses.

**Key rules that need point 2**

- Money calculations and matching totals
- One user cannot reach another user's data
- Login, session and admin checks
- No private data in logs, at the AI provider or in LangSmith
- Nothing is saved from chat without Confirm

**What automated tests cannot prove** is checked by hand and written down in the pull request: the look of a screen, a real Google login, a restore, a certificate renewal, and adding an expense in under 15 seconds.

---

## 3. Needed from the owner

| Before | What |
|---|---|
| Phase 1 | An AWS account with multi-factor login (done) |
| Phase 2 | A Google Cloud project |
| Step 2.3 | Session length: 30 days, decided on 27 December 2026 (spec Q1) (done) |
| Step 5.6 | Two safe places outside the repositories for the app's signing key |
| Phase 7 | Confirmation that everyone's phone has Android 10 or later (spec Q3) |
| Step 7.8 | A Google account with 2-step verification and a payments profile |
| Phase 8 | A Claude Console workspace with a spend limit, and a LangSmith account without a card |

---

## 4. R1: Core tracking

### Phase 0. Foundations

- [x] **0.1 Backend skeleton** (`api`): [api#2](https://github.com/RJ-4/spend-cairn-api/pull/2), [shared#5](https://github.com/RJ-4/spend-cairn/pull/5)
  - Build: a Spring Boot app with a health endpoint and a first Flyway migration.
  - Proof: a test runs the migration on PostgreSQL 19. This settles the open question of whether Flyway supports it.
- [x] **0.2 AI service skeleton** (`ai`): [ai#2](https://github.com/RJ-4/spend-cairn-ai/pull/2), [shared#5](https://github.com/RJ-4/spend-cairn/pull/5). At rest: about 140 MiB, on Windows
  - Build: a FastAPI app with a health endpoint. It loads LangGraph and the Claude library but has no features.
  - Proof: a test calls the health endpoint. The memory used at rest is recorded.
- [x] **0.3 App skeleton** (`android`): [android#2](https://github.com/RJ-4/spend-cairn-android/pull/2), [shared#5](https://github.com/RJ-4/spend-cairn/pull/5)
  - Build: the Taxi theme and fonts, and one temporary screen showing whether the server can be reached. A test version and a real version.
  - Proof: both versions build, screenshots in light and dark, and the screen reacts when the backend is stopped.
- [x] **0.4 Pipelines** (`api`, `android`, `ai`) SEC-7: [ai#4](https://github.com/RJ-4/spend-cairn-ai/pull/4), [ai#5](https://github.com/RJ-4/spend-cairn-ai/pull/5), [api#5](https://github.com/RJ-4/spend-cairn-api/pull/5), [android#4](https://github.com/RJ-4/spend-cairn-android/pull/4)
  - Build: build, test, test report, 80% coverage check, Semgrep and Trivy on every push ([decision 0004](decisions/0004-what-the-pipelines-check.md)).
  - Proof: on a throwaway branch, a failing test, coverage below 80% and a dependency with a known critical issue each turn CI red. `main` is green.

**Phase check:** the owner starts all three programs from the README instructions alone. Done on 25 December 2026.

### Phase 1. Server

**AWS is set up by hand in the console** ([decision 0005](decisions/0005-aws-console-instead-of-terraform.md)). The agent has no access to the AWS account. It writes the guides, scripts and commands. The owner runs them and reports what they show, without secrets, account numbers or the server address. "Agent" and "Owner" below list only what comes on top of the usual pull request, in order.

- [x] **1.1 AWS resources** (`shared`) SEC-5: [shared#15](https://github.com/RJ-4/spend-cairn/pull/15), [shared#71](https://github.com/RJ-4/spend-cairn/pull/71)
  - Build: the server with Ubuntu 26.04 LTS, encrypted disk, reserved address, image storage, secrets store and budget alerts. No SSH.
  - Owner: check that the daily login is a separate admin user, not the root user, and whether the account is on AWS's Free or Paid plan. A Free plan ends after 6 months, or earlier when its credits run out.
  - Agent: write the setup guide `docs/aws-setup.md` with every setting and its reason, a deletion checklist, the server's start script (Docker, swap, and AWS's agent if it is missing) and a read-only check script.
  - Owner: follow the guide in Mumbai and tag everything `spend-cairn`. Budget alerts come first, then image storage, the server's role, the firewall, the server and its address. The cost, about ₹1,500 a month, starts with the server.
  - Proof: the check script, run in CloudShell, finds only port 443 open, no SSH key, an encrypted disk, private image storage and the budget alerts. The owner opens the server with Session Manager, which shows that AWS's agent runs on Ubuntu 26.04.
- [x] **1.2 Server images** (`api`, `ai`): [api#7](https://github.com/RJ-4/spend-cairn-api/pull/7), [ai#7](https://github.com/RJ-4/spend-cairn-ai/pull/7), [api#8](https://github.com/RJ-4/spend-cairn-api/pull/8), [ai#8](https://github.com/RJ-4/spend-cairn-ai/pull/8), [shared#76](https://github.com/RJ-4/spend-cairn/pull/76), [shared#77](https://github.com/RJ-4/spend-cairn/pull/77), [shared#79](https://github.com/RJ-4/spend-cairn/pull/79)
  - Build: ARM images, built and scanned on every push. A Release button works out the next version number and stores one in ECR under it, with short-lived AWS access. ECR keeps the newest 5 images of each service.
  - Agent: write the Dockerfiles and the Release workflows, and add the AWS part to the setup guide.
  - Owner: let GitHub sign in to AWS without a stored key, with a role that can only store images. Save the role's ID as a GitHub secret. After merging, press Release, then start both images on the server with the agent's commands. The backend needs a database to start, so they include a temporary PostgreSQL container.
  - Proof: a push stores no image. The owner presses Release in both repositories, and both images start on the server. A second release gets the next number by itself, and a release with a failing test stores nothing and uses no number. No AWS key is stored in GitHub.
- [x] **1.3 Containers and HTTPS** (`shared`) SEC-4: [shared#81](https://github.com/RJ-4/spend-cairn/pull/81), [shared#82](https://github.com/RJ-4/spend-cairn/pull/82)
  - Build: Compose file with memory limits, Caddy, a private network for PostgreSQL, and a daily certificate check that sends an alert.
  - Owner: create the database passwords in Parameter Store and the alert topic (SNS) in the console. Confirm its email, then start the containers with the agent's commands. Scan the server's ports from the PC with the agent's script, so that the address stays private.
  - Waiting: a certificate lasts about 6 days. Steps 1.4 to 1.6 continue until it has renewed, and this step is ticked afterwards. If Caddy cannot get a certificate for a bare IP address, stop and choose a domain name (concern T6 in the design).
  - Proof: a scan from outside finds only port 443. The AI container cannot reach PostgreSQL. The certificate has renewed by itself at least once, and a test alert arrived.
- [x] **1.4 Deployment and rollback** (`shared`) REL-2: [shared#83](https://github.com/RJ-4/spend-cairn/pull/83), [shared#85](https://github.com/RJ-4/spend-cairn/pull/85), [shared#87](https://github.com/RJ-4/spend-cairn/pull/87), [shared#89](https://github.com/RJ-4/spend-cairn/pull/89). Without an answer: 11 seconds for the new version, 12 for the rollback to `v0.1.0`, 10 for returning
  - Build: a Deploy button that deploys the Compose file on `main` and tags it, or an earlier tag to roll back.
  - Owner: create the Systems Manager document and a second role for GitHub that can only run it on our server, and save the role's ID as a GitHub secret. After merging, press Deploy for a new version, then again with the previous tag.
  - Agent: check the public logs.
  - Proof: the owner deploys a new version, rolls back to the previous tag, and records how long each interruption lasted, as the run's summary shows it. The public workflow logs show no secret or server address.
- [x] **1.5 App to server** (`android`): [android#6](https://github.com/RJ-4/spend-cairn-android/pull/6), [shared#90](https://github.com/RJ-4/spend-cairn/pull/90)
  - Build: the real version uses the server's address over HTTPS only. The address is set on the PC, not in Git. Until step 5.6 creates the signing key, this version is signed with the PC's debug key. It must be uninstalled once before the app from step 5.6 is installed.
  - Owner: install it on the phone and turn Wi-Fi off.
  - Proof: it connects from a real phone on mobile data. A test shows that plain HTTP is refused.
- [x] **1.6 First memory reading** (`shared`): [shared#91](https://github.com/RJ-4/spend-cairn/pull/91)
  - Build: nothing. The memory that each container uses without load is read on the server. A load test would say little now, because only the health check can be called, so the first one is step 5.4.
  - Owner: run the agent's commands on the server, which show memory, swap and restarts. Repeat them on 31 December, with the certificate check of step 1.3, to see whether memory use has grown.
  - Proof: every container uses less than 80% of its limit, and none was restarted or stopped for lack of memory. The numbers are in design section 1.2.

**Phase check:** the owner opens the app on their phone and sees that the server is reachable. Done on 1 January 2027.

### Phase 2. Login

- [x] **2.1 Users, expenses table and row security** (`api`, `shared`): [api#9](https://github.com/RJ-4/spend-cairn-api/pull/9), [android#7](https://github.com/RJ-4/spend-cairn-android/pull/7), [shared#100](https://github.com/RJ-4/spend-cairn/pull/100), [shared#101](https://github.com/RJ-4/spend-cairn/pull/101), [shared#103](https://github.com/RJ-4/spend-cairn/pull/103)
  - Build: the tables for users, logins, sessions and expenses, the two database accounts, and row-level security. Migrations run as `sc_owner`, which may not create accounts, so on the server `start.sh` creates `sc_app` before it starts the backend. It does this as `postgres`, inside the database's container, with the password from Parameter Store, and it must be safe to repeat. The backend's CI and README create the account too.
  - Proof: with two users, SQL without a user filter returns only the current user's rows, and no rows if no user is set. A reused connection does not keep the previous user.
- [x] **2.2 Google login on the server** (`api`, `shared`) AUTH-1, AUTH-2, AUTH-3: [api#10](https://github.com/RJ-4/spend-cairn-api/pull/10), [shared#105](https://github.com/RJ-4/spend-cairn/pull/105)
  - Build: one-time value, token checks, and the list of allowed emails.
  - Proof: tokens that are forged, expired, reused, or made for another app are refused. A changed email address finds the same account.
- [x] **2.3 Sessions** (`api`) AUTH-6: [api#11](https://github.com/RJ-4/spend-cairn-api/pull/11), [shared#106](https://github.com/RJ-4/spend-cairn/pull/106)
  - Build: random session tokens stored as hashes, the idle limit of 30 days, and logout.
  - Proof: a session works just before the limit and fails just after it, using a test clock. A logged-out token fails at once.
- [x] **2.4 Checks on every request** (`api`, `shared`) APP-2, LIM-1, LIM-5: [api#12](https://github.com/RJ-4/spend-cairn-api/pull/12), [shared#107](https://github.com/RJ-4/spend-cairn/pull/107)
  - Build: the app version check and rate limits, in the order given in design section 5.3.
  - Proof: request 101 within a minute is refused with a clear message. A faked IP address does not avoid the limit. An old app version gets `UPDATE_REQUIRED`.
- [x] **2.5 Safe logs** (`api`, `shared`) SEC-6: [api#13](https://github.com/RJ-4/spend-cairn-api/pull/13), [shared#108](https://github.com/RJ-4/spend-cairn/pull/108)
  - Build: logs with an approved list of fields only.
  - Proof: a test sends planted values in every field, including requests that fail, and finds none of them in the logs.
- [x] **2.6 Privacy notice** (`api`, `android`) AUTH-5, PRIV-1, PRIV-2: [api#14](https://github.com/RJ-4/spend-cairn-api/pull/14), [android#10](https://github.com/RJ-4/spend-cairn-android/pull/10), [shared#109](https://github.com/RJ-4/spend-cairn/pull/109)
  - Build: the notice, its version number, and acceptance with the 18+ confirmation. The owner approves the text.
  - Proof: expenses cannot be used before accepting. Raising the version asks again.
- [x] **2.7 Login in the app** (`android`) APP-3, APP-4: [android#8](https://github.com/RJ-4/spend-cairn-android/pull/8), [android#9](https://github.com/RJ-4/spend-cairn-android/pull/9)
  - Build: the login, not open, update required and no connection screens. The token is stored encrypted.
  - Proof: a real Google login on a phone. A test shows that the token is not stored as plain text and is left out of phone backups.

**Phase check:** the owner logs in, closes the app, opens it again and logs out. An email address that is not on the list sees "not open yet". Done on 28 December 2026.

### Phase 3. Expenses

- [x] **3.1 Add an expense on the server** (`api`) MON-1, MON-2, MON-3, MON-4, MON-5, MON-6, MON-8, EXP-10, CAT-1: [api#17](https://github.com/RJ-4/spend-cairn-api/pull/17), [shared#122](https://github.com/RJ-4/spend-cairn/pull/122)
  - Build: adding, all checks, and the calculated columns. The totals of MON-6 come with step 3.3.
  - Proof: all 9 cases of spec section 3.2 pass through the API. The same request twice, also at the same moment, creates one expense.
- [x] **3.2 View, edit and delete on the server** (`api`) MON-7, EXP-7, SEC-1: [api#18](https://github.com/RJ-4/spend-cairn-api/pull/18), [shared#123](https://github.com/RJ-4/spend-cairn/pull/123)
  - Build: the three endpoints, with a version check on edits.
  - Proof: an outdated edit is refused. Another user's expense gives exactly the same answer as one that does not exist. This test covers every endpoint from now on.
- [x] **3.3 Periods, totals and list on the server** (`api`) LIST-2, LIST-3, LIST-4: [api#20](https://github.com/RJ-4/spend-cairn-api/pull/20), [shared#125](https://github.com/RJ-4/spend-cairn/pull/125)
  - Build: `PeriodResolver`, `ReportingService` and the list.
  - Proof: tests for month ends, 29 February, 31 March, 1 April and midnight in India. Totals cover all matches, not only the first page. No item is skipped or repeated while scrolling.
- [x] **3.4 Amounts in the app** (`android`) MON-9: [android#12](https://github.com/RJ-4/spend-cairn-android/pull/12), [shared#126](https://github.com/RJ-4/spend-cairn/pull/126)
  - Build: text to `BigDecimal` and back, with Indian grouping.
  - Proof: tests for ₹0, ₹0.01, ₹1,23,456.50, ₹10,00,00,000, too many decimals and pasted text.
- [x] **3.5 Add form** (`android`) EXP-1, EXP-2, EXP-3, EXP-4, EXP-5, EXP-11
  - Build: the form with its collapsed parts. Design the category choice first. Insurance needs an icon and a stone colour, which the final design does not have yet (step 4.2 uses the stone colours). Decide where the last payment mode is remembered.
  - Proof: UI tests for a normal, a shared and an invalid expense. After a lost connection the text is still there and Retry creates one expense. Five typical expenses are timed on a real phone.
  - Built in [android#14](https://github.com/RJ-4/spend-cairn-android/pull/14), [android#16](https://github.com/RJ-4/spend-cairn-android/pull/16), [shared#127](https://github.com/RJ-4/spend-cairn/pull/127). The owner timed five additions, each under 15 seconds.
- [x] **3.6 List and filters** (`android`) LIST-1
  - Build: the list, totals, periods and categories. Design the custom dates and the empty result first.
  - Proof: UI tests for combined filters. The shown totals equal those from the API.
  - Done in [android#15](https://github.com/RJ-4/spend-cairn-android/pull/15), [shared#128](https://github.com/RJ-4/spend-cairn/pull/128).
- [x] **3.7 Edit and delete in the app** (`android`) EXP-6, EXP-8, EXP-9
  - Build: editing, repayment status, delete confirmation, and the "changed elsewhere" screen.
  - Proof: UI tests for each. The list and its totals change right after saving.
  - Done in [android#17](https://github.com/RJ-4/spend-cairn-android/pull/17), [shared#135](https://github.com/RJ-4/spend-cairn/pull/135).
- [x] **3.8 A total for each day** (`api`, `android`) LIST-5
  - Build: the list's answer has the My expenses total of each day on the page, and the app shows it on the day's header.
  - Proof: tests that a day's total covers expenses on other pages and follows the filters, and UI tests that the app shows the server's figure.
  - Done in [api#22](https://github.com/RJ-4/spend-cairn-api/pull/22), [android#19](https://github.com/RJ-4/spend-cairn-android/pull/19), [shared#143](https://github.com/RJ-4/spend-cairn/pull/143).
- [x] **3.9 Education category** (`api`, `android`, `shared`) CAT-1: [154](https://github.com/RJ-4/spend-cairn/issues/154)
  - Build: Education, stored as `EDUCATION` and listed after Insurance, with a graduation cap icon and the third stone colour (`s3`). A migration lets the database store it. Added at the owner's request.
  - Proof: tests that the backend stores and returns it, also in the home summary, and UI tests that the app offers and shows it. Screenshots in light and dark mode.
  - Done in [api#25](https://github.com/RJ-4/spend-cairn-api/pull/25), [android#24](https://github.com/RJ-4/spend-cairn-android/pull/24), [shared#156](https://github.com/RJ-4/spend-cairn/pull/156). Deployed in version `0.1.7` and tested on the owner's phone.
- [x] **3.10 Periods of the list** (`api`, `android`, `shared`) LIST-1: [155](https://github.com/RJ-4/spend-cairn/issues/155)
  - Build: the list offers current month, previous month, current year, previous year (the old "Last year") and custom dates. Today, the last 12 months and both financial years are removed from the app and the server. Home does not change. Added at the owner's request.
  - Proof: tests for the previous month in January and after a month of another length, and that the removed values are refused. UI tests that the app offers exactly these periods. Screenshots in light and dark mode.
  - Done in [api#26](https://github.com/RJ-4/spend-cairn-api/pull/26), [android#25](https://github.com/RJ-4/spend-cairn-android/pull/25), [shared#157](https://github.com/RJ-4/spend-cairn/pull/157). Deployed in version `0.1.7` and tested on the owner's phone.
- [x] **3.11 Other household** (`api`, `android`, `shared`) CAT-1: [160](https://github.com/RJ-4/spend-cairn/issues/160)
  - Build: "Rent & home" is renamed "Other household", and its value `RENT_HOME` becomes `OTHER_HOUSEHOLD`. A migration moves the existing expenses. The icon, colour and position stay. Added at the owner's request ([decision 0020](decisions/0020-rename-rent-and-home.md)).
  - Proof: tests that the migration moves a stored expense, that the backend stores and returns the new value and refuses the old one, and UI tests that the app shows the new name. Screenshots in light and dark mode.
  - Done in [api#27](https://github.com/RJ-4/spend-cairn-api/pull/27), [android#26](https://github.com/RJ-4/spend-cairn-android/pull/26), [shared#162](https://github.com/RJ-4/spend-cairn/pull/162). Deployed in version `0.1.8` and tested on the owner's phone.
- [x] **3.12 Paid above the bill** (`api`, `android`, `shared`) MON-2: [161](https://github.com/RJ-4/spend-cairn/issues/161)
  - Build: the amount paid may be more than the bill amount, up to ₹10,00,00,000, because a card can add a surcharge. Expected back stays up to the amount paid. A migration changes the database's constraint. Added at the owner's request ([decision 0021](decisions/0021-paid-above-the-bill.md)).
  - Proof: case 8 of spec section 3.2 is accepted through the API, the largest amount is accepted and a larger one refused, and expected back above the amount paid is still refused. UI tests that the app saves such an expense. Screenshots in light and dark mode.
  - Done in [api#28](https://github.com/RJ-4/spend-cairn-api/pull/28), [android#27](https://github.com/RJ-4/spend-cairn-android/pull/27), [shared#163](https://github.com/RJ-4/spend-cairn/pull/163). Deployed in version `0.1.8` and tested on the owner's phone.

- [x] **3.13 Import earlier expenses** (`shared`): [164](https://github.com/RJ-4/spend-cairn/issues/164)
  - Build: a converter on the owner's PC that turns a CSV into one SQL file, which replaces that user's expenses in a range of dates ([decision 0022](decisions/0022-import-from-csv.md)). Not a feature of the app. Added at the owner's request.
  - Proof: no automated tests, at the owner's request. The totals match the sheet after the rehearsal on the PC and after the import on the server, and the uploaded file is deleted ([steps](import.md)).
  - Built in [shared#167](https://github.com/RJ-4/spend-cairn/pull/167). The owner ran it on the server and confirmed on 30 December 2026 that everything is complete.

- [x] **3.14 All time** (`api`, `android`, `shared`) LIST-1, HOME-1: [168](https://github.com/RJ-4/spend-cairn/issues/168)
  - Build: the period "All time" on Home and on the list, after "Previous year", from 1 January 1900 to today. Home titles it by its name, without arrows, and a tap on a stone opens the list on "All time". Added at the owner's request.
  - Proof: expenses on 1 January 1900 and today count, and Home and the list show equal totals. UI tests, and screenshots in light and dark, with large text and TalkBack. On the phone, after release `0.1.9`.
  - Done in [api#29](https://github.com/RJ-4/spend-cairn-api/pull/29), [android#28](https://github.com/RJ-4/spend-cairn-android/pull/28), [shared#169](https://github.com/RJ-4/spend-cairn/pull/169). Deployed in version `0.1.9` (`v0.1.10`) and tested on the owner's phone. TalkBack check not yet recorded.

- [x] **3.15 Search** (`api`, `android`, `shared`) LIST-6, a new requirement. Added at the owner's request. The owner approved this plan and its mock-ups on 30 December 2026: [170](https://github.com/RJ-4/spend-cairn/issues/170).
  - **Order:** `api`, then `android`, then `shared` with the specification (LIST-6), the design, this plan and `designs/final/`. Decision 0023 records how search matches. No database migration.
  - **API:** `GET /expenses` takes `search`, up to 200 characters. Longer text, or text the database cannot store, gives 400. Blank means no search.
  - **Matching:** every word must be somewhere in the description, in any order, ignoring capitals. `%` and `_` are ordinary characters.
  - **Totals:** the page, the three totals and the day totals use the same condition (LIST-3, LIST-5).
  - **Try first:** how the list's JPQL query takes several words. If it cannot do so cleanly, that one query becomes plain SQL.
  - **App:** it searches half a second after typing stops, or at once with the keyboard's Search key. A new search cancels the older one. A tap on a stone on Home clears an old search.
  - **Field:** above the period and categories, with a search icon, the hint "Search descriptions" and, with text, a cross that clears it. It never scrolls away: `ExpenseListScreen` moves its top part into the scrolling list below 560 dp of height, which the open keyboard can cause, so the field stays outside that part, or it loses the cursor.
  - **Filter screen:** choosing a period keeps the search. `FilterScreen` builds a new `ExpenseFilter` when a period is chosen, which would drop it. "Clear" there resets the period and categories only. The line above the button says it, such as `All categories, matching "swiggy"`.
  - **Nothing found:** "No expenses found", then "Nothing in Current month matches "geyser".", naming the period, with the button "Search all time" and the link "Clear search". On "All time", only "Clear search".
  - **Proof:** tests for word order, capitals, `%` and `_`, later pages, categories and another user's expenses. For random data, the totals equal the sum of all pages. `SafeLogsTest` plants a search text and does not find it. Measured with 10,000 expenses, as "All time" is too, and search joins the load test of step 5.4. UI tests, and screenshots in light and dark, with large text and TalkBack.
  - Done in [api#30](https://github.com/RJ-4/spend-cairn-api/pull/30), [android#29](https://github.com/RJ-4/spend-cairn-android/pull/29), [shared#171](https://github.com/RJ-4/spend-cairn/pull/171), [shared#172](https://github.com/RJ-4/spend-cairn/pull/172). Deployed in version `0.1.9` (`v0.1.10`) and tested on the owner's phone. TalkBack check not yet recorded.

- [ ] **3.16 Sort the expense list** (`api`, `android`, `shared`) LIST-7, a new requirement. Added at the owner's request: [201](https://github.com/RJ-4/spend-cairn/issues/201).
  - **Order:** `api`, `android` and `shared` with the specification (LIST-4, LIST-5, LIST-7), the design, this plan and `designs/final/`. Decision 0025 records the choices. No database migration.
  - **API:** `GET /expenses` takes `sort`: newest, oldest, highest or lowest own share first ([design 4](technical-design.md#4-api-for-the-app)).
  - **App:** a sort button beside the search field, and dates on the rows in the orders by amount ([design 9](technical-design.md#9-android-app)). The search hint is "Search expenses".
  - **Proof:** tests for the four orders, equal amounts, later pages, totals that stay the same and another user's expenses. UI tests, and screenshots in light and dark, with large text and TalkBack. On the phone, after the backend is deployed.
  - **Pull requests:** [api#39](https://github.com/RJ-4/spend-cairn-api/pull/39), [android#40](https://github.com/RJ-4/spend-cairn-android/pull/40).

**Phase check:** the owner enters the 7 valid cases of spec section 3.2 on their phone and compares each result with the table. Done on 29 December 2026.

### Phase 4. Home and profile

- [x] **4.1 Home summary on the server** (`api`) MON-10
  - Build: totals and categories for a period, from `ReportingService`.
  - Proof: for random expenses, home and list match a separate simple calculation, in both views and for every period.
  - Done in [api#23](https://github.com/RJ-4/spend-cairn-api/pull/23), [shared#149](https://github.com/RJ-4/spend-cairn/pull/149).
- [x] **4.2 Home screen** (`android`) HOME-1, HOME-2, HOME-3, HOME-4, HOME-5, HOME-6
  - Build: the stones, the switch, moving between periods, and the empty state. Design the period choice first.
  - Proof: UI tests for the switch, for tapping a category, and for an empty period.
  - Done in [android#22](https://github.com/RJ-4/spend-cairn-android/pull/22), [shared#150](https://github.com/RJ-4/spend-cairn/pull/150).
- [x] **4.3 Profile** (`api`, `android`) PROF-1, PROF-2
  - Build: display name, link to the notice, app version, logout.
  - Proof: names of 1 and 50 characters are accepted, and 0 and 51 are refused.
  - Done in [api#31](https://github.com/RJ-4/spend-cairn-api/pull/31), [android#31](https://github.com/RJ-4/spend-cairn-android/pull/31), [shared#180](https://github.com/RJ-4/spend-cairn/pull/180).
- [x] **4.4 Account deletion** (`api`, `android`) PROF-3
  - Build: deletion after typing DELETE.
  - Proof: a test finds no row of that user in any table, and another user's data is unchanged. The old session fails.
  - Done in [api#32](https://github.com/RJ-4/spend-cairn-api/pull/32), [android#32](https://github.com/RJ-4/spend-cairn-android/pull/32), [shared#181](https://github.com/RJ-4/spend-cairn/pull/181).
- [ ] **4.5 Review of all screens** (`android`) UX-1, UX-2
  - Build: fixes only.
  - Proof: every R1 screen is checked on Android 14 and on the newest version, in light and dark, with the largest text and with TalkBack. Not on Android 10, at the owner's request, because most of the group's phones have Android 12 or later. Everyone's version is still confirmed before Phase 7 (spec Q3).
  - Built in [android#33](https://github.com/RJ-4/spend-cairn-android/pull/33). Checked on the emulators; listening with TalkBack is still to do.

**Phase check:** the owner uses the whole app for a few days with made-up expenses.

### Phase 5. R1 release

- [ ] **5.1 Backups** (`shared`) SEC-3
  - Build: a nightly encrypted backup to S3, deleted after 7 days, with an alert if one is missing.
  - Proof: a backup exists after a normal night. Disabling it on purpose sends the alert.
  - Built in [shared#134](https://github.com/RJ-4/spend-cairn/pull/134). The proof is still to do.
- [ ] **5.2 Restore** (`shared`) REL-1
  - Build: written steps for a restore and for a full rebuild, which starts from the setup guide of step 1.1.
  - Proof: a backup is restored into a second database, and row counts and totals match.
  - Built in [shared#136](https://github.com/RJ-4/spend-cairn/pull/136): [`restore.sh`](../infra/restore.sh) and [the steps](restore.md). The proof is still to do.
- [x] **5.3 Logs and alerts** (`shared`)
  - Build: logs in CloudWatch for 30 days. Alerts for server failure, low disk space and repeated errors.
  - Proof: each alert is triggered once on purpose and arrives.
  - Built in [shared#138](https://github.com/RJ-4/spend-cairn/pull/138), as [decision 0018](decisions/0018-logs-and-server-alerts.md) describes. The owner showed the proof on 31 December.
- [x] **5.6 Signed app** (`android`) APP-1
  - Build: the signing key with two backups, the Google login setup for the real version, and the release steps.
  - Proof: a newer APK installs over the older one on a phone, and the user stays logged in. The key opens from both backups.
  - Done on 1 January 2027 ([187](https://github.com/RJ-4/spend-cairn/issues/187)): the key was backed up and checked, and 0.1.1 installed over 0.1.0 on the owner's phone.
Steps 5.4, 5.5 and 5.7 follow Phases 6 and 6b.

---

## 5. R2: Analysis and admin

### Phase 6. Analysis

- [x] **6.1 Breakdown** (`api`, `android`) ANA-1, ANA-6
  - Proof: tests for percentages, a total of ₹0, and both views.
  - Done in [api#34](https://github.com/RJ-4/spend-cairn-api/pull/34), [android#36](https://github.com/RJ-4/spend-cairn-android/pull/36), [shared#193](https://github.com/RJ-4/spend-cairn/pull/193).
- [x] **6.2 Trend** (`api`, `android`) ANA-2
  - Proof: empty days and months show zero. February in a leap year has 29 days.
  - Done in [api#35](https://github.com/RJ-4/spend-cairn-api/pull/35), [android#37](https://github.com/RJ-4/spend-cairn-android/pull/37), [shared#195](https://github.com/RJ-4/spend-cairn/pull/195).
- [x] **6.3 Comparison** (`api`, `android`) ANA-3, ANA-4, ANA-5
  - Build: design the "No earlier data" state first.
  - Proof: tests for 23 December, for 31 March against February, for no earlier data, and for an earlier total of ₹0.
  - Done in [api#36](https://github.com/RJ-4/spend-cairn-api/pull/36), [android#38](https://github.com/RJ-4/spend-cairn-android/pull/38), [shared#194](https://github.com/RJ-4/spend-cairn/pull/194), [shared#196](https://github.com/RJ-4/spend-cairn/pull/196).
- [x] **6.4 Matching totals** (`api`)
  - Proof: the random-data test from step 4.1 now also covers analysis (MON-10).
  - Done in [api#37](https://github.com/RJ-4/spend-cairn-api/pull/37).

**Phase check:** the owner compares one month of their own expenses on home, list and analysis.

### Phase 6b. Collections

Added at the owner's request on 2 January 2027, part of R1 ([205](https://github.com/RJ-4/spend-cairn/issues/205)). It is built as one round: a branch `feat/205-collections` and one pull request in `shared`, `api` and `android`, with a branch for each step merged into it.

- [ ] **6b.0 Documents** (`shared`) [206](https://github.com/RJ-4/spend-cairn/issues/206): specification, design, [decision 0026](decisions/0026-collections.md) and [decision 0027](decisions/0027-periods-and-the-chat-tab.md)
- [ ] **6b.1 Chat tab** (`android`) CHAT-1, [207](https://github.com/RJ-4/spend-cairn/issues/207)
- [ ] **6b.2 Earlier periods on the list** (`api`) LIST-1, [208](https://github.com/RJ-4/spend-cairn/issues/208)
- [ ] **6b.3 Period bar and panels** (`android`) HOME-1, LIST-1, [209](https://github.com/RJ-4/spend-cairn/issues/209)
- [ ] **6b.4 Search icon** (`android`) LIST-6, [210](https://github.com/RJ-4/spend-cairn/issues/210)
- [ ] **6b.5 Store collections** (`api`) COL-1 to COL-3, [211](https://github.com/RJ-4/spend-cairn/issues/211)
- [ ] **6b.6 Expenses in collections** (`api`) COL-2, COL-11, COL-12, [212](https://github.com/RJ-4/spend-cairn/issues/212)
- [ ] **6b.7 Totals of collections** (`api`) COL-5 to COL-10, [213](https://github.com/RJ-4/spend-cairn/issues/213)
- [ ] **6b.8 Collections page** (`android`) COL-4 to COL-9, [214](https://github.com/RJ-4/spend-cairn/issues/214)
- [ ] **6b.9 One collection** (`android`) COL-1, COL-3, COL-10, [215](https://github.com/RJ-4/spend-cairn/issues/215)
- [ ] **6b.10 Choose expenses** (`android`) COL-11, [216](https://github.com/RJ-4/spend-cairn/issues/216)
- [ ] **6b.11 On the expense form** (`android`) COL-12, [217](https://github.com/RJ-4/spend-cairn/issues/217)
- [ ] **6b.12 Notice and finish** (all) PRIV-2, [218](https://github.com/RJ-4/spend-cairn/issues/218)

Built in [api#40](https://github.com/RJ-4/spend-cairn-api/pull/40) and [android#41](https://github.com/RJ-4/spend-cairn-android/pull/41).

**Proof:** tests named with the requirements, and for one user reaching another's collection and for matching totals, shown failing when the rule is broken. Screens in light and dark, with large text and TalkBack, compared with the mock-ups.

**Release order:** merge `api`, release and deploy it, then install the app. The old app keeps working with the new backend.

**Phase check:** the owner makes a collection from their own expenses, and compares its total with the expenses in it.

### Phase 5, continued. R1 release

Moved here at the owner's request on 1 January 2027, so that Analysis is built first. R1 is released only after these steps, and Phase 7 starts after them.

- [ ] **5.4 Full load test** (`shared`) PERF-1
  - Build: a 30-minute k6 test with 10 active users and 10,000 expenses each, searches among its requests. It is the first load test.
  - Agent: ask before downloading k6. Keep the server's address out of Git and of k6's output.
  - Owner: run the agent's commands on the server that show memory, swap and restarts.
  - Also check two things left over from Phase 2, which the load test does not show by itself. The commands are in [shared#110](https://github.com/RJ-4/spend-cairn/pull/110).
  - Proof: on the real server, 95% of requests take under 500 ms, no container was stopped or restarted, and swap use stayed flat. If memory is too small, move to 4 GB and record the decision. After one network is refused for too many requests without a login, another network still gets in. The database's log holds no values.
- [ ] **5.5 Security check** (all) SEC-2
  - Build: go through the OWASP Top 10 and design section 10, and fix what is found.
  - Proof: a written result for each point, with the test that covers it. No open critical or high issue.
- [ ] **5.7 Release R1**
  - Proof: all R1 requirements are ticked here, and every "Ready when" condition in spec section 7 is met. Made-up data is removed.

**Phase check:** the owner approves R1 and starts to record real expenses.

### Phase 7. Admin and opening up

- [ ] **7.1 Admin numbers and records** (`api`) ADM-1, ADM-2, ADM-3, ADM-8, ADM-9
  - Build: admin rights from server configuration, statistics, the user list, and the record of admin actions.
  - Proof: responses contain only an approved list of fields. A normal user is refused on every admin endpoint. The application's database account cannot change or delete a record.
- [ ] **7.2 Block and log out all** (`api`) ADM-4, ADM-7
  - Proof: a blocked user's next request fails, and so does a new login. An admin cannot be blocked. Only the acting admin's session remains after "log out all".
- [ ] **7.3 Maintenance mode** (`api`, `android`) ADM-6
  - Proof: customers with an open session are stopped, and an admin can still log in.
- [ ] **7.4 Admin screens** (`android`)
  - Proof: UI tests for each action. The screens do not appear for a normal user.
- [ ] **7.5 Sign-up emails** (`api`, `shared`) AUTH-7
  - Proof: the email shows a masked contact. Sign-up still works when sending fails.
- [ ] **7.6 Sign-up for up to 10 accounts** (`api`, `android`) AUTH-4
  - Proof: two sign-ups at the same moment for the tenth place create one account. Deleting an account frees a place.
- [ ] **7.7 Script to delete an account** (`shared`) PROF-4
  - Proof: it removes one made-up account completely and leaves the others unchanged.
- [ ] **7.8 Google registration** (owner, with help)
  - Proof: the app's name and signing key are registered, and the APK installs on a phone that is not the owner's.
- [ ] **7.9 Release R2**
  - Proof: all R2 requirements are ticked, and the "Ready when" conditions are met. The APK installs over R1.

**Phase check:** the owner approves, and invites one person before the others.

---

## 6. R3: AI categorization

### Phase 8. AI categorization

No real AI call is made before steps 8.1 to 8.4 are finished.

- [ ] **8.1 Provider terms** (`shared`) PRIV-6
  - Proof: Anthropic's and LangSmith's terms on training and retention are recorded in the design, with the date.
- [ ] **8.2 Redaction** (`api`) PRIV-3, PRIV-4
  - Proof: a set of real-looking and tricky examples for every type in design section 8.5. Restoring gives back the exact original text.
- [ ] **8.3 Limits and spending cap** (`api`) LIM-2, LIM-4
  - Proof: with a fake AI, categorization 101 of the day is not sent, and nothing is sent once the cap is reached. Emails arrive at 80% and 100%. Saving expenses keeps working.
- [ ] **8.4 Tracing** (`ai`) PRIV-5, PRIV-7
  - Proof: a fake AI provider and a fake LangSmith record everything sent to them. No planted value, name, email address or user ID appears, also when errors occur.
- [ ] **8.5 Categorization** (`api`, `ai`) CAT-3, CAT-4, CAT-5, CAT-6, CAT-7, CAT-8, AUTH-8
  - Proof: tests with a fake AI that is slow, unsure, unavailable or gives a bad answer. A category chosen by the user while the AI works is kept. A restart leaves no expense waiting.
- [ ] **8.6 "Categorizing…" in the app** (`android`) CAT-2
  - Proof: a UI test shows the category appearing by itself. On the real server, 95% of at least 100 made-up expenses are done within 5 seconds.
- [ ] **8.7 Accuracy** (`ai`, `api`) CAT-9
  - Build: 100 or more made-up Indian descriptions, and the app-wide correction rate.
  - Proof: at least 85% are correct. The wrong ones and the cost of the run are listed. The owner approves each paid run.
- [ ] **8.8 Memory, notice and release R3** (all)
  - Proof: the test from step 5.4 passes again with categorization running. The new notice is shown to existing users. The "Ready when" conditions are met.

**Phase check:** the owner adds ten everyday expenses and checks their categories.

---

## 7. R4: Chat assistant

### Phase 9. Chat assistant

- [ ] **9.1 Speed trial** (`api`, `ai`) CHAT-15
  - Build: one type of question, for test accounts only. The server already refuses users without chat.
  - Proof: the time to the first text or card is measured on the real server for at least 50 messages. If fewer than 95% are under 3 seconds, decide what to do before continuing.
- [ ] **9.2 Conversation and limits** (`api`, `ai`) CHAT-2, CHAT-14, LIM-3
  - Proof: tests for message 51 of the day and for a message that is too long. After 30 minutes, a logout or a new chat, the old one is gone from both services.
- [ ] **9.3 Search and totals** (`api`, `ai`) CHAT-9, CHAT-11, CHAT-12, CHAT-13, SEC-8
  - Proof: card totals match the list (MON-10). A wrong amount from a fake AI is removed. A tool call for another user's data fails. Planted private values in expenses and tool results are redacted.
- [ ] **9.4 Drafts and Confirm** (`api`, `ai`) CHAT-3, CHAT-4, CHAT-5, CHAT-6, CHAT-7, CHAT-8, CHAT-10
  - Proof: the database is compared before and after every scripted chat, and changes only after Confirm. Confirming twice saves once. A draft for a changed expense is refused. Tests cover dates without a year, including today's date.
- [ ] **9.5 Chat screens** (`android`)
  - Build: messages, cards, Edit in the normal form, and limits.
  - Proof: UI tests for Confirm, Edit and Cancel. Links in a reply are shown as plain text.
- [ ] **9.6 Chat test set** (`ai`)
  - Build: the acceptance examples in spec section 4.8, unclear requests and manipulation attempts.
  - Proof: all pass with the real model, and nothing is saved without Confirm. The owner approves each paid run.
- [ ] **9.7 Chat switch for admins** (`api`, `android`) CHAT-1, ADM-5
  - Proof: turning it off stops the next message. New accounts start with chat off (AUTH-8).
- [ ] **9.8 Memory, notice and release R4** (all)
  - Proof: the test from step 5.4 passes again with chat running. The new notice is shown. The "Ready when" conditions are met, and totals match on every screen and in chat.

**Phase check:** the owner tries every acceptance example on their phone. The MVP is then complete.
