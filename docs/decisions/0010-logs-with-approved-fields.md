# Logs with approved fields only

*27 December 2026.*

**Problem:** logs must hold no personal data, expenses or chats (SEC-6). Much of what is logged is written by libraries and by PostgreSQL, and their messages can quote a request, a setting or a row.

**Options:**
- **Hide patterns**, such as anything that looks like an email address. It keeps every message, but cannot recognise a name, a token or the description of an expense.
- **Turn down the loggers that are known to quote values.** It keeps most messages, but a new library, version or message can leak without anyone noticing.
- **Write only approved fields.** Everything else is left out, whoever wrote it.

**Decision:** the third ([design 10.1](../technical-design.md#101-logs)). The backend leaves out every message of a library and of an exception. PostgreSQL does not log the errors of statements. Caddy does not log requests.

**Cost:** a library's line says where it was written, not what it said, so reading it takes a look at the library's source. A database error is found in the backend's log, by its SQLSTATE and place, and not in the database's.
