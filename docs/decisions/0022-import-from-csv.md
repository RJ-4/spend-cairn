# Earlier expenses are imported with an SQL file

*29 December 2026.*

**Problem:** The owner has about two years of expenses in a sheet and wants them in the app. Only the owner needs this, very few times.

**Options:**
- **An import in the app or the API.** It would check rows with the backend's own rules, but it is a feature that the specification does not ask for.
- **A script that calls the API.** It needs a session token on the PC and runs into the rate limit.
- **A connection from the PC to the database.** It would open PostgreSQL's port (SEC-3, SEC-4).
- **A converter on the PC that writes one SQL file,** which is run in the database. No change to the app, the API or the server.

**Decision:** the SQL file ([steps](../import.md)). It runs in one transaction, works as `sc_app` so that row-level security protects other users, replaces that user's expenses in a range of dates, and undoes everything if the stored count and totals differ from the CSV's.

**No tests:** at the owner's request, the converter and its SQL have no unit or integration tests, and no coverage check, because they run very few times. The owner rehearses the file on their PC before the server, and compares the totals with the sheet both times.

**What follows:**
- The converter repeats the backend's checks and the category codes. A later change to them does not reach it by itself.
- Imported expenses have the payment mode Credit card and no notes.
- Running the file again deletes what was added in the app within the range.
