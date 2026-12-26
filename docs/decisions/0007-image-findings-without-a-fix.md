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

## Flaws in a ready-made image

*Added on 26 December 2026.*

**Problem:** the server also runs images that we do not build. The newest Caddy image, 2.11.9, has high flaws in Alpine's packages and in Caddy's own libraries. Fixes exist, but no Caddy image has them yet.

**Options:** use the image as it is until Caddy publishes a newer one, or build our own Caddy image.

**Decision:** use it as it is, on the owner's choice. Judging by their descriptions, most are denial of service, or in parts that we do not use.
- No pipeline scans this image, so nobody is told when a fixed one appears. Look for a newer Caddy image when the other versions are updated.
