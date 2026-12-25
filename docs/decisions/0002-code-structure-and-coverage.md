# Code structure and test coverage

*25 December 2026.*

## Where the coding rules live

**Problem:** all four repositories need the same rules for structure, design patterns and tests.

**Options:** a separate document linked from each `AGENTS.md`, or the `AGENTS.md` files themselves.

**Decision:** the `AGENTS.md` files. Agents read them at the start of a task, but may not open a linked document. Shared rules are in `spend-cairn/AGENTS.md`, and each repository's own file names its layers.

## What counts towards 80% coverage

**Problem:** a minimum of 80% is useful only if it does not reward tests without a purpose.

**Options:** count only tests that run without a database or emulator, or decide for each repository.

**Decision:** 80% of lines in each repository, checked in CI from step 0.4.
- **Backend:** tests that use the real PostgreSQL count. The money rules must be tested that way, and copies with mocks would prove less.
- **App:** composables do not count, because UI tests check them on an emulator. ViewModels, repositories and amount handling do.
