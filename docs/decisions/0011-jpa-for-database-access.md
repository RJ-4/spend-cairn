# Spring Data JPA for database access

*27 December 2026.*

**Problem:** the backend read and wrote accounts and sessions with `JdbcTemplate`, a choice that was never recorded. The expense endpoints come next, with loading, partial edits and the version check of EXP-7, which all take much code in hand-written SQL. A change was cheapest now, with only two repositories.

**Options:**
- **Stay with `JdbcTemplate` or `JdbcClient`.** Every statement is visible, and no library is added. All mapping and change tracking is written by hand.
- **Spring Data JPA (Hibernate) everywhere,** reports too. One way of working, but totals are awkward to write in JPQL and their SQL is harder to see.
- **JPA for accounts, sessions and expenses, and SQL for reports.**

**Decision:** the third, on the owner's choice.

**What follows:**
- `UserTransaction` still sets the user for row-level security ([design 3.1](../technical-design.md#31-keeping-users-data-separate)). JPA and JDBC share its transaction and connection, and a test proves it.
- `open-in-view` is off, so that no data is loaded lazily after the transaction, without the user, and no request keeps its connection until it ends. A query on `expense` still needs `UserTransaction`.
- Only Flyway changes the schema.
- The calculated columns will be read-only in the expense entity, and read again after a save.
- A change that could overwrite someone else's column updates only its own columns. Accepting the notice must not undo a block, and the AI's category must not change `version` ([design 7](../technical-design.md#7-ai-categorization-r3)).
- MapStruct, which writes the code that copies one object into another, waits until the expense endpoints. There, several amounts of the same type are easy to swap, so an unmapped field will be an error.

**Cost:** more memory ([design 1.2](../technical-design.md#12-memory)).
