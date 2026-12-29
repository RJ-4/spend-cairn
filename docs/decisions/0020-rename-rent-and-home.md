# "Rent & home" becomes "Other household"

*29 December 2026.*

**Problem:** The owner wants the category "Rent & home" to be called "Other household". Rent, maintenance, household help and similar belong in it. The category is stored and sent as `RENT_HOME`.

**Options:**
- **Change only the name in the app.** No migration, and older apps keep working. The stored value `RENT_HOME` would then no longer match the name.
- **Change the stored value too,** to `OTHER_HOUSEHOLD`. The name and the value match. It needs a migration, and older versions no longer handle the category.

**Decision:** change both. The migration `V4__other_household_category.sql` moves the existing expenses. The icon, colour and position stay.

**What follows:**
- An older app cannot read an answer that names `OTHER_HOUSEHOLD`, and the new backend refuses `RENT_HOME`. So the new app is installed right after the deployment.
- A rollback to the previous backend no longer handles this category. Saving an expense as Rent & home then fails with a server error. An expense with the new value is missing from the list without an error, although the totals count it, and it cannot be opened or edited.
- The owner accepts both, because nobody else uses the app yet.
