# Release, deployment and the server's system

*25 December 2026.*

## How a release reaches the server

**Problem:** the design said that a deployment waits for approval, but not how it starts, or how GitHub reaches a server without SSH.

**Options:**
- Store an image on every push, and approve each deployment in GitHub.
- A Release button, and a Deploy button where the version is chosen when pressing it.
- The same two buttons, but the versions are written in the Compose file.

**Decision:** the third. Release stores an image under a version number. A pull request puts that version into the Compose file. Deploy uses the Compose file on `main`, or an earlier version tag to roll back (see below).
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

## Who can start a release or a deployment

*Added on 26 December 2026.*

**Problem:** the repositories are public, and only the owner should be able to release or deploy.

**Options:** rely on GitHub's rule that only people with write access can run a workflow, check the user name in the workflow, or ask for the owner's approval through a GitHub environment.

**Decision:** rely on the write access, which only the owner has. A name check in the workflow would not stop a collaborator, who could merge its removal. Before anyone is added as a collaborator, put both workflows behind an environment that needs the owner's approval, and let AWS trust only that environment.

## How a rollback names a version

*Added on 26 December 2026.*

**Problem:** a rollback needs a way to say which version to go back to, and it must restore the backend, the AI service and the settings that worked together.

**Options:** a commit ID, the two services' release tags, or tags of `spend-cairn`.

**Decision:** tags of `spend-cairn`, such as `v0.1.0`, which Deploy creates after a successful deployment.
- One tag names both service versions and the Compose and Caddy settings, and every tag has run on the server.
- Choosing the two services' tags would remove the pull request for each release, but Git would no longer record a working pair, and the settings would not be rolled back.
- A commit ID restores the same, but is hard to find and says nothing about whether it ever ran.
- These tags are numbered apart from the services' tags, so `v0.1.1` of `spend-cairn` can hold version `0.1.2` of the backend.

## What GitHub may run on the server

*Added on 26 December 2026.*

**Problem:** Run Command runs commands as root, and the workflow is in a public repository.

**Options:** let GitHub's role use AWS's document `AWS-RunShellScript`, or a document of our own.

**Decision:** our own document, `spend-cairn-deploy`, which accepts only a commit's ID.
- With `AWS-RunShellScript`, anyone who took over the role could run anything on the server. With ours they can only deploy a commit of `main`.
- The price: the document is one more thing to create by hand, and to update in the console when its file changes. It therefore only fetches and runs `infra/deploy.sh` from `main`, so it rarely changes.

## How the server signs in to ECR

*Added on 26 December 2026.*

**Problem:** the server must download private images, and should not store a password.

**Options:** Amazon's ECR credential helper from Ubuntu's packages, or the AWS CLI with `docker login` before each download.

**Decision:** the credential helper.
- Docker asks it when it needs to sign in, and it uses the server's role. There is no login step, also later in Deploy.
- It is one small package. The AWS CLI is a large extra tool.
- The price: it is in Ubuntu's `universe` section, where security fixes are not guaranteed without Ubuntu Pro. It is set up for our registry only.

## How the server reads secrets

*Added on 26 December 2026.*

**Problem:** the server must read the database password from Parameter Store when it starts the containers, and from step 1.3 also send alerts through SNS.

**Options:** AWS's command line tool, `curl` with its own signing of the requests, or a Python program with AWS's library.

**Decision:** the command line tool, from AWS's official snap. The owner agreed.
- Each task is one readable command, and it uses the server's role.
- The price: it is a large extra tool, which is why it was not used for the ECR sign-in above. The snap updates itself, so its version is not fixed.

## Where the Terraform state is kept

**No longer valid:** [decision 0005](0005-aws-console-instead-of-terraform.md) removed Terraform, so there is no state to keep.

**Problem:** Terraform records what it created in a state file. Without it, Terraform no longer knows which resources are its own. The file can contain secrets, and the repositories are public.

**Options:** a file on the owner's PC, or an S3 bucket.

**Decision:** a private, encrypted S3 bucket that keeps older versions, so a broken PC or a damaged file does not lose it. The bucket is created by hand, because it must exist before Terraform first runs.
