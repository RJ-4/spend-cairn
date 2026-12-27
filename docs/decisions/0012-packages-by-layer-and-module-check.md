# Packages by layer, and a test of the module borders

*27 December 2026.*

**Problem:** each backend module was one flat package, where controllers, services, repositories and security classes were mixed. Splitting it into packages makes classes public, so Java no longer stops one module from using another's inner classes. The design promised a Spring Modulith test for this, which did not exist yet.

**Options:**
- **Flat modules.** Java guards the borders, but a module gets harder to read as it grows.
- **Packages by layer, checked in review.** No new library, but a wrong use is easy to miss.
- **Packages by layer, checked by a test.**

**Decision:** the third, on the owner's wish for the packages.
- A module has the packages `controller`, `service`, `repository`, `security`, `config` and `model`, as far as it needs them. `common` stays flat.
- `ModuleBoundariesTest` uses Spring Modulith 2.2.0. It fails when a module uses more of another than its root package and the packages marked for others, or when two modules need each other. Only `user.service` is marked.
- The test checks the borders between modules, not between layers.
