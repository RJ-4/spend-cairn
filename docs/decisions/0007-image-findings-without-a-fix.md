# Findings without a fix in a server image

*26 December 2026.*

**Problem:** a server image holds an operating system as well as our program. Trivy often finds high or critical flaws in it for which no fix exists yet. Failing on them would block every push, and we could do nothing about it.

**Options:**
- Fail on every high and critical finding, and accept each unfixed one by hand.
- In a server image, fail only on findings that have a fix, and list the others.

**Decision:** the second, on the owner's choice.
- Every run lists all high and critical findings of the image, so an unfixed one stays visible.
- A finding stops the build as soon as a fix exists. The fix is then a newer base image or library. Until the base image has it, the `Dockerfile` upgrades the package, or removes what the service does not use.
- This is only for the scan of an image. The scan of each repository's own dependencies still fails on every high and critical finding.
