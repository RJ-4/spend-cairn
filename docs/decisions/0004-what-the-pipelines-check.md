# What the pipelines check

*25 December 2026.*

## Dependency updates

**Problem:** step 0.4 included weekly pull requests that propose newer versions of libraries and tools.

**Options:** propose updates weekly, or update by hand.

**Decision:** by hand, on the owner's choice. There is no weekly scan either, so a newly published flaw is noticed at the next push, when Trivy fails the build.

## Libraries of the build tools

**Problem:** the Android code checker (lint), which comes with the Android Gradle plugin, uses libraries with 1 critical and 3 high known flaws. They are not in the app, and their versions change only with the plugin.

**Options:** ignore these flaws one by one, force newer versions into the tool, or check only what the programs and their tests run with.

**Decision:** check only what the programs and their tests run with. In the app, `gradle.lockfile` lists just those libraries. In the backend, the lock file has all the project's libraries, but not those of Gradle's plugins.
