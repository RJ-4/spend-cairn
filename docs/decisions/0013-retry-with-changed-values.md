# Adding an expense again with changed values

*28 December 2026.*

**Problem:** the app creates the ID of an expense, so that a retry does not add it twice (EXP-10). A save can reach the server while the reply is lost. The user then sees a failure, corrects a value and saves again, with the same ID. If the server only returns the saved expense, the app shows success and the correction is lost without a word.

**Options:**
- **Return the saved expense for any repeated ID,** as the design said so far. Simple, but it loses the correction.
- **Save the new values over the expense.** The correction is kept, but adding would also edit, without the version check of EXP-7. A late, older request could undo a newer change.
- **Let the app make a new ID when the user changes the form.** The app cannot know whether the first request was saved, so this can create two expenses.
- **Refuse when the values differ.** Nothing is lost or overwritten without the user knowing. The server has to compare every value.

**Decision:** the fourth. A repeated ID with the same values gives 200 with the stored expense. With any other value it gives 409 `EXPENSE_ID_CONFLICT`, and nothing changes ([design 4](../technical-design.md#4-api-for-the-app)).

**What follows:**
- "The same" is judged after defaults and trimming, and amounts by value.
- A request without a category matches any category that the user did not choose, so that a category that the server set later does not turn a retry into a conflict.
- The app has to handle the 409: the expense is saved already, so a correction is an edit.
- An ID that another user's expense has also gives this 409, with the same body and none of its data. It tells a caller only that a random UUID which they already hold is taken.
