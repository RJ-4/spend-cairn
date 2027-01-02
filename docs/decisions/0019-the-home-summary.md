# The home summary

*29 December 2026.*

**Problem:** Home shows two views, My expenses and Total paid, for a week, month, year or custom range, and steps back to earlier periods (HOME-1 to HOME-3). Its totals and the list's must be of the same days (MON-10), and the server decides.

**Options for the two views:**
- **A `view` parameter.** A smaller answer, but every switch needs a new request and can fail.
- **Both views in one answer.** The app switches at once, and sorts and adds nothing.

**Options for earlier periods:**
- **Dates computed in the app,** sent as a custom range. No change to the period names, but the rules for periods would then be in two places.
- **A new period name for each previous period.** Simple to read, but it gets no further than one step for each name.
- **A parameter `back`** on the summary: how many weeks, months or years before the current one. The app works out no dates.

**Decision:** both views in one answer, and `back` ([design 4](../technical-design.md#4-api-for-the-app)).

**What follows:**
- The list got no `back`. To show a category of a period that the list cannot name, the app gives it the summary's `from` and `to` as a custom range.
- `back` is counted from the server's today. So on a new day the app counts it again before it asks, and a month or year chosen by name stays the same one. After midnight, a tap on an arrow first only loads the shown choice again.
