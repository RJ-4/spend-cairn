# Search matches every word of the description

*30 December 2026.*

**Problem:** the owner wants to find past expenses by what was typed, and see what they add up to (LIST-6).

**Options for matching:**
- **The whole text as one piece.** Simple, but "dinner swiggy" would not find "Swiggy dinner".
- **Every word, anywhere in the description.** Finds it in any order.
- **PostgreSQL's full-text search.** It matches word forms of one language, not parts of a word such as "swig", and needs its own index.
- **Fuzzy search,** which forgives typing mistakes. It needs an extension, and its totals would count expenses the user did not mean.

**Decision:** every word, ignoring capitals, with `ILIKE`. Notes are not searched.

**How:** the words become patterns, with `%`, `_` and `\` taken as ordinary characters. The page and the totals take the same patterns, so their sums agree (MON-10). They go to the database as one text with spaces, split there by `string_to_array`, because Hibernate writes a list inside `ARRAY[...]` as a record. The list's query is native SQL, because JPQL cannot match one column against several patterns.

**What follows:**
- No new index and no migration. A search reads the user's expenses of the period, which the existing index finds. With 10,000 made-up expenses over all time, the owner's PC answered in under 70 ms; the load test of step 5.4 includes searches.
- How capitals of letters outside English are matched depends on the database's locale.
- The words are in the address of the request. The backend logs the route without the query, and Caddy logs no requests (design 10.1).
