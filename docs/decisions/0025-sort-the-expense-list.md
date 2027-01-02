# Sorting the expense list

*2 January 2027.*

**Problem:** the list shows only the newest expenses first. The owner wants to see them also oldest first, and by amount (LIST-7).

**Options for where the order is chosen,** shown to the owner as mock-ups:
- **A. A square button beside the search field,** which opens a small menu. It takes no height from the list, but shows an icon and not the name of the order.
- **A third part of the filter bar,** beside the period and categories. It shows the order, but three names are crowded on a narrow phone.
- **A line above the list.** It shows the order, but takes height from the list.
- **A part of the filter screen.** No new control on the list, but changing the order takes more taps, and an order is not a filter.

**Options for the amount:** the user's own share (My expenses), or Total paid.

**Options for who sorts:**
- **The app.** No change to the server, but it holds only the pages it has loaded, so the order would be wrong until all are loaded.
- **The server.** It sorts all matching expenses and sends them in pages.

**Decision:** option A, by the user's own share, sorted by the server ([design 4](../technical-design.md#4-api-for-the-app) and [9](../technical-design.md#9-android-app)).

**What follows:**
- `GET /expenses` takes an optional `sort`. Without it the order is as before, so an older app keeps working. The backend is deployed before the new app is installed.
- Pages still continue after the last expense ([decision 0014](0014-the-expense-list.md)). In the orders by amount, the cursor also holds the amount.
- The orders by amount have no day headings, so no day totals: each row shows its date.
- The filled button shows that the order is not Newest first, and TalkBack says which order it is.
- No database migration.
