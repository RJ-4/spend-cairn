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
- MapStruct, which writes the code that copies one object into another, waited until the expense endpoints. It is now used (see below).

**Cost:** more memory ([design 1.2](../technical-design.md#12-memory)).

## Copying between objects, and the getters of entities

*Added on 28 December 2026.*

**Problem:** the expense endpoints copy the same fields from the entity to the values between the layers, and from those to the answers. The entities also have many getters written by hand. In the review, the owner asked for less such code.

**Options for copying:** by hand, or with MapStruct.

**Options for getters:** by hand, or with Lombok. A Java record, which has them by itself, cannot be a JPA entity.

**Decision:** MapStruct and Lombok, on the owner's wish.
- MapStruct copies an expense to the values between layers, and those and the totals to the answers. A field that nothing fills fails the build.
- Amounts become text by our own method, with exactly 2 decimal places, because MapStruct's own would give `500`.
- Code that holds rules, such as the merge of an edit, stays written by hand.
- Lombok is only for the getters and the empty constructor of entities. It adds no setters, `equals` or `toString`, so an entity changes only as its code says, and prints no data.
- The price: two more libraries, and code that is written during the build and not seen in the sources.

## Queries with many values

*Added on 28 December 2026.*

**Problem:** the queries that add and edit an expense took a parameter for each column, 10 or more, and several of the same type are easy to swap.

**Options:** keep the parameters, pass a record and read it in the query with expressions such as `:#{#expense.billAmount()}`, or write these queries in Java ourselves.

**Decision:** a record. The query stays in its annotation.
- The price: the compiler does not check the names in the expressions. Each such query therefore needs a test with the database.
