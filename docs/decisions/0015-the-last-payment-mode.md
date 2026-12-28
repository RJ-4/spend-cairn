# Where the last payment mode is remembered

*28 December 2026.*

**Problem:** the add form preselects the payment mode the user used last, or UPI the first time (EXP-2). Something has to remember it.

**Options:**
- **On the server,** as a setting of the user. It follows the user to a new phone, but needs a new field and a call for it.
- **From the user's latest expense.** Nothing new is stored, but the form must wait for a request, and the latest date is not always the expense saved last.
- **On the phone,** in the app's preferences. No change on the server and no wait.

**Decision:** on the phone. It is not an expense, so the phone may keep it (APP-4).

**What follows:**
- It is forgotten when the session ends, by logout or otherwise, so that the next account on the phone does not see it. After logging in again, the form starts with UPI.
- A new phone starts with UPI too.
