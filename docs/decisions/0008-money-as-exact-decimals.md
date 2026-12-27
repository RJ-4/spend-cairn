# Money as exact decimals

*27 December 2026.*

**Problem:** the design stored money as whole paise in `bigint` columns. The stored data was hard to read, and the app and backend had to convert to and from paise. The column names should also not fix one currency.

**Options:**
- Whole paise in `bigint`. Only integers, so nothing can be rounded by mistake. ₹500.50 is stored as `50050`.
- Exact decimals: `numeric` in PostgreSQL and `BigDecimal` in Java and Kotlin. ₹500.50 is stored as `500.50`.
- Floating-point numbers. Not exact, so never an option (MON-8).

**Decision:** exact decimals, on the owner's choice.
- The columns are `numeric` without a fixed scale, with a check for at most 2 decimal places. `numeric(12,2)` would round `10.005` to `10.01` instead of refusing it.
- Java and Kotlin compare amounts with `compareTo`, because `equals` also compares the decimal places.
- The API sends amounts as text, so that no JSON library reads them as floating-point numbers.
