# Collections

*2 January 2027.*

**Problem:** the owner wants to see what a trip or an event cost. Its expenses are in several categories, and can be in several months.

**Options for the grouping:**
- **Tags typed on each expense.** Quick to add, but spelling differs, and a tag has no screen of its own.
- **A collection that holds expenses,** with its own name and screens. An expense can be in several.
- **A collection with its own dates,** which takes every expense between them. Simple to set up, but a trip's tickets are often paid weeks before.

**Decision:** a collection with only a name, whose expenses the user picks (spec 4.11). Its dates come from its expenses.

**What follows:**
- Two tables, with foreign keys that include `user_id`. PostgreSQL checks a foreign key without row-level security, so a key on the ID alone would let one user's expense join another's collection.
- Only `ReportingService` adds up, also for collections. The app shows what the server sends, including the total after each tick.
- An expense's collections can be sent with the expense (`collectionIds`), so that the form saves everything at once and a retry creates one expense. An app that does not send them changes nothing.
- Ticking on the choosing screen saves at once and does not raise the expense's `version`.
- A backend rolled back to the previous version, with the new migration applied, can answer 500 to one of two identical expense adds that arrive at the same moment. Its insert says `ON CONFLICT (id)`, and the new unique `(id, user_id)` is another constraint. One expense is stored and a retry gets 200. We accept this.
- At most 200 collections for a user, so the list needs no pages.
- The privacy notice names collections, so everyone accepts version 3.
