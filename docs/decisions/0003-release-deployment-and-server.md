# Release, deployment and the server's system

*25 December 2026.*

## How a release reaches the server

**Problem:** the design said that a deployment waits for approval, but not how it starts, or how GitHub reaches a server without SSH.

**Options:**
- Store an image on every push, and approve each deployment in GitHub.
- A Release button, and a Deploy button where the version is chosen when pressing it.
- The same two buttons, but the versions are written in the Compose file.

**Decision:** the third. Release stores an image under a version number. A pull request puts that version into the Compose file. Deploy uses the Compose file on `main`, or an earlier commit to roll back.
- Git records which backend, AI service and settings ran together, and a rollback restores all three. The cost is one small pull request for each release.
- Only the owner starts a deployment, so pressing the button is the approval.
- Deploy reaches the server through Systems Manager Run Command, so no port has to be opened.

## Where the version number comes from

**Problem:** every stored image needs its own number, and a number typed by hand can be wrong or already used.

**Options:** type it when pressing Release, keep it in a file, or work it out from the latest Git tag.

**Decision:** Release works it out from the latest Git tag. The owner only chooses patch (the default), minor or major. A file would need an extra pull request for every release, because `main` is protected.

Putting the new version into the Compose file stays a pull request made by hand. Release could open it, but would need a stored key with write access to `spend-cairn`.

## The server's system

**Problem:** the design named no operating system, but needs automatic security updates and Docker Compose.

**Options:** Ubuntu LTS or Amazon Linux 2023.

**Decision:** Ubuntu 26.04 LTS.
- It installs security updates by default. Amazon Linux 2023 does not, and stays on a fixed set of package versions until someone changes it.
- Docker's official packages for Ubuntu include Docker Compose. Amazon Linux needs a manual installation.
- Checked in step 1.1: AWS's agent comes preinstalled on 26.04, as a snap. The start script still installs it if it is ever missing.

## Where the Terraform state is kept

**No longer valid:** [decision 0005](0005-aws-console-instead-of-terraform.md) removed Terraform, so there is no state to keep.

**Problem:** Terraform records what it created in a state file. Without it, Terraform no longer knows which resources are its own. The file can contain secrets, and the repositories are public.

**Options:** a file on the owner's PC, or an S3 bucket.

**Decision:** a private, encrypted S3 bucket that keeps older versions, so a broken PC or a damaged file does not lose it. The bucket is created by hand, because it must exist before Terraform first runs.
