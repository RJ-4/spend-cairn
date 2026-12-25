# Choices made for the three skeletons (steps 0.1 to 0.3)

*24 December 2026.*

## Names the repositories share

**Problem:** the three programs were built at the same time and must fit together. The app's name is also hard to change once it is registered with Google (step 7.8).

**Options:** a name based on a domain we would have to own, or one based on the GitHub account.

**Decision:**
- Java package and Android application ID: `io.github.rj_4.spendcairn`. The test version adds `.debug`. It is the GitHub address of the owner written backwards; the hyphen in `RJ-4` is not allowed, so it becomes an underscore.
- Backend: port 8080, health at `GET /actuator/health`.
- AI service: port 8000, health at `GET /health`.

## First database migration

**Problem:** step 0.1 needs a migration, but the tables belong to step 2.1, and a migration cannot be changed once it is on `main`.

**Options:** create a table early, or a migration that creates nothing.

**Decision:** `V1__baseline.sql` creates nothing. It proves that Flyway runs on PostgreSQL 19 and fixes no design choice early.

## Gradle versions

**Problem:** the backend and the app each have their own Gradle build.

**Decision:** each uses the newest version that its own plugins support. They do not have to match.
