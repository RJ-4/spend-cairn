# Pages of the expense list, and where totals are calculated

*28 December 2026.*

**Problem:** the list loads more expenses on scrolling (LIST-4), while its totals cover all matches (LIST-3). The design gave only the names of the filters. Totals must also be calculated in one place for the list, the home screen, analysis and chat (MON-10).

**Options for pages:**
- **Skip a number of rows.** Simple, but adding or deleting an expense while the user scrolls repeats or skips another one.
- **Continue after the last expense shown,** by its date, time of adding and ID. No repeats or gaps from added or deleted expenses, but the app cannot jump to a page.

**Options for the code:**
- **In the `expense` module.** Less to set up, but the home screen and chat would then depend on the list's module for their totals.
- **A `reporting` module** with the periods and the totals, as the design's module list already names.

**Decision:** continue after the last expense, and a `reporting` module ([design 4](../technical-design.md#4-api-for-the-app) and [6](../technical-design.md#6-expenses-and-reporting)).

**What follows:**
- The app scrolls and never jumps to a page, so nothing is lost.
- The query of a later page also asks for dates up to the cursor's date. It changes no result, but the index then starts at the page: with 10,000 expenses, a late page took 0.08 ms instead of 6.2 ms.
- The cursor is not signed and holds no filters. Every query names the user, so a changed cursor shows only the user's own expenses.
- `expense` uses `reporting`, never the other way. `reporting.service` and `reporting.model` are open to other modules, beside `user.service` ([decision 0012](0012-packages-by-layer-and-module-check.md)).
- The reports are plain SQL with `JdbcClient`, because a JPA repository in `reporting` would need the entity of `expense`.
- Each day of the list has its total from `reporting` too (LIST-5, added later), because the app holds only the pages it has loaded and never adds up.
