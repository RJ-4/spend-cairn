# Build and deployment

How a change gets from the owner's PC to the server and the phones when all pipelines exist. [plan.md](../plan.md) says what is built so far, and sections 9 and 11 of the [technical design](../technical-design.md) have the details and reasons.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 340}}}%%
flowchart TB
    code["<b>Code on a branch</b>, on the owner's PC<br/>Gitleaks checks each commit for secrets"]

    subgraph gh["GitHub Actions: checks run on every push, and the owner merges to main"]
        android["<b>spend-cairn-android</b><br/>secret check, build, tests,<br/>Semgrep, Trivy"]
        services["<b>spend-cairn-api, spend-cairn-ai</b><br/>secret check, build, tests,<br/>Semgrep, Trivy, ARM image<br/>(built, but not stored)"]
        shared["<b>spend-cairn</b><br/>secret check, Trivy on<br/>Terraform and Compose files"]
        release["<b>Release button</b>, in each of the two<br/>repeats the checks on main,<br/>sets the next version number,<br/>stores the image, tags the commit"]
        deploy["<b>Deploy button</b>, in spend-cairn<br/>uses the Compose file on main,<br/>or an earlier commit to roll back"]
    end

    apk["<b>Build signed APK</b>, on the owner's PC<br/>the signing key is never in GitHub"]
    own["<b>Owner's phone</b><br/>test over the previous version"]
    family["<b>Phones of family and friends</b><br/>each update installed by hand<br/>(from R2)"]

    subgraph aws["AWS, Mumbai: created with Terraform, except the state bucket"]
        ecr[("<b>ECR</b><br/>server images")]
        state[("<b>S3</b><br/>Terraform state")]
        ec2["<b>EC2 server</b><br/>1. pull the images named in Compose<br/>2. run database migrations<br/>3. restart the containers"]
    end

    code -->|"push, pull request"| android
    code -->|"push, pull request"| services
    code -->|"push, pull request"| shared
    android -.->|"merged code"| apk
    apk --> own
    own -.->|"share the file, for example<br/>through Google Drive"| family
    services -.->|"owner presses<br/>Release"| release
    release -->|"image, with short-lived<br/>AWS access"| ecr
    release -.->|"new version goes into the<br/>Compose file (pull request)"| shared
    shared -.->|"owner presses<br/>Deploy"| deploy
    deploy -->|"Systems Manager<br/>Run Command"| ec2
    shared -.->|"Terraform, after the owner<br/>has read the plan"| state
    ecr -->|"images"| ec2

    classDef pc fill:#ffd54a,stroke:#8a6d00,color:#1a1a1a
    classDef person fill:#b9e3c6,stroke:#2f6b45,color:#1a1a1a
    classDef cloud fill:#ffcfa3,stroke:#a85a10,color:#1a1a1a
    classDef ext fill:#c9d8f5,stroke:#3d5a96,color:#1a1a1a
    classDef group fill:none,stroke:#888888
    class gh,aws group
    class code,apk pc
    class own,family person
    class ecr,ec2,state cloud
    class android,services,shared,release,deploy ext
```

**Colours:** yellow happens on the owner's PC, blue on GitHub and orange on AWS. Green is a phone. Dotted arrows are steps that a person starts by hand.

- **A failed check stops the change.** Critical or high findings from Semgrep or Trivy count as failures.
- **Release and Deploy** run only when the owner starts them. Pressing Deploy is the approval.
- **Terraform** changes are applied only after the owner has read the plan and its cost. Terraform's state is in a private S3 bucket that is created by hand, because it must exist first.
- **Rollback:** run Deploy with an earlier commit. This restores the image versions and settings, but not the database. Each migration must therefore also work with the previous version of the backend.
- **Workflow logs are public.** They must not contain secrets or the server's address.
- **There is no test server.** Development and tests run on the PC and in the pipelines.
- **The app has no automatic release.** The pipeline only checks it, because the signing key stays out of GitHub.
