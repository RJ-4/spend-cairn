# AWS console instead of Terraform

*25 December 2026.*

**Problem:** the design used Terraform to create the AWS resources. That needs new tools on the owner's PC, a bucket for the Terraform state, and AWS access from the PC. The owner also wants to learn AWS by using it.

**Options:**
- **Terraform:** the setup is in Git, Trivy can check it, and one command deletes everything. Its state can contain secrets.
- **CloudFormation:** AWS's own version. A template is uploaded in the console, so nothing is installed and AWS keeps the state. The template does the work, so the owner learns less.
- **The AWS console, by hand:** nothing to install and the most to learn, but no record, no automatic check and no single command to delete everything.

**Decision:** the console, on the owner's choice. There is one server and about ten resources, set up once, so the advantages of the other two are small here.
- **Record:** a guide in `docs/` gives every setting and its reason. It is updated with every change in the console, and is also used for a rebuild.
- **Check:** a read-only script, run in CloudShell, replaces Trivy's check. It covers only the settings we list in it, and only when it is run.
- **Deletion:** everything has the tag `spend-cairn`, and the guide ends with a deletion checklist.
- **Inside the server,** the setup stays automated. A start script in Git installs what is needed.
- **Access:** the coding agent gets no access to the AWS account. The owner runs its commands.

Release and Deploy stay as in [decision 0003](0003-release-deployment-and-server.md). Its part about the Terraform state is no longer valid.
