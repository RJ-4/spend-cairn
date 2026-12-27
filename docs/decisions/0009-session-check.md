# Checking sessions with Spring Security

*27 December 2026.*

**Problem:** every request except the login and the health check must have a session, also endpoints that are added later. Session tokens are random values that only our database knows ([design 5.2](../technical-design.md#52-sessions)).

**Options:**
- **Our own check in Spring MVC** (an interceptor). No new library, but it covers only what Spring MVC handles, and a forgotten path pattern leaves an endpoint open.
- **Spring Security's support for opaque bearer tokens.** It reads the header itself. But a database error during the lookup leaves its filter as an unhandled exception, so the answer would need extra work to stay a server error in the API's format. A login request with an ended token would also need a second set of rules.
- **Spring Security with one small filter of our own.** Spring Security refuses every request without a user, and the filter only finds the user of a token.

**Decision:** the third. The open paths are listed in one place and everything else is refused. CSRF protection is off, because a request is logged in only by a header that the app adds itself, never by a cookie.
