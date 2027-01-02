# Periods, and a Chat tab before chat exists

*2 January 2027.*

**Problem:** Home and the expense list offered different periods, the list only the current and previous month and year, and Collections needs periods too. The bottom bar looked uneven with three tabs and the add button.

**Decision:**
- One period bar and panel for Home, the list and Collections: month, year, custom dates and all time. Collections has no month. Weeks go away.
- The Chat tab is in the bar for everyone and says "Coming soon". It stays for everyone when chat works, and those without access are told that it is not switched on for them. This changes CHAT-1.

**What follows:**
- `GET /expenses` takes `back`, as the home summary does, so the server still works out the days.
- The backend keeps `WEEK`, `PREVIOUS_MONTH` and `LAST_YEAR`, which installed apps send.
