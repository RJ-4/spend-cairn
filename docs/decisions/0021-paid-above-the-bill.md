# The amount paid may be more than the bill

*29 December 2026.*

**Problem:** A card can add a surcharge, so the user can pay more than the bill amount. MON-2 refused this.

**Options:**
- **A separate surcharge field.** It keeps the old limit, but adds a field to the form, the database and the API.
- **A limit relative to the bill,** such as 10% above it. It would catch some typing mistakes, but any such number is a guess.
- **Allow up to the largest amount of MON-8.** Simple, with no new field.

**Decision:** amount paid is from ₹0 to the largest amount of MON-8, with no separate surcharge field and no limit relative to the bill. Expected back stays from ₹0 up to the amount paid. The migration `V5__paid_amount_above_bill.sql` replaces the database constraint with `expense_paid_range`.

**What follows:**
- A typing mistake in the amount paid is saved. The owner accepts this.
- My expense and Total paid include the surcharge, because both come from the amount paid.
- An older app, or the previous backend after a rollback, refuses to save an edit of an expense that was paid above its bill, unless the edit raises the bill or lowers the amount paid so that it is within the bill.
