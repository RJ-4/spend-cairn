# Build and deployment

How a change gets from the owner's PC to the server and the phones when all pipelines exist. [plan.md](../plan.md) says what is built so far, and sections 9 and 11 of the [technical design](../technical-design.md) have the details and reasons.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 340}}}%%
flowchart TB
    code["<b>Code on a branch</b>, on the owner's PC<br/>Gitleaks checks each commit for secrets"]

    subgraph gh["GitHub Actions: checks run on every push, and the owner merges to main"]
        android["<b>spend-cairn-android</b><br/>secret check, build, tests,<br/>Semgrep, Trivy"]
        services["<b>spend-cairn-api, spend-cairn-ai</b><br/>secret check, build, tests,<br/>Semgrep, Trivy, ARM image"]
        shared["<b>spend-cairn</b><br/>secret check, Trivy on<br/>Terraform and Compose files"]
    end

    apk["<b>Build signed APK</b>, on the owner's PC<br/>the signing key is never in GitHub"]
    own["<b>Owner's phone</b><br/>test over the previous version"]
    family["<b>Phones of family and friends</b><br/>each update installed by hand<br/>(from R2)"]
    approve{"Owner<br/>approves?"}

    subgraph aws["AWS, Mumbai: all resources are created with Terraform"]
        ecr[("<b>ECR</b><br/>server images")]
        ec2["<b>EC2 server</b><br/>1. pull the images named in Compose<br/>2. run database migrations<br/>3. restart the containers"]
    end

    code -->|"push, pull request"| android
    code -->|"push, pull request"| services
    code -->|"push, pull request"| shared
    android -.->|"merged code"| apk
    apk --> own
    own -.->|"share the file, for example<br/>through Google Drive"| family
    services -->|"push image with<br/>short-lived AWS access"| ecr
    services -.->|"new image version goes<br/>into the Compose file"| shared
    shared --> approve
    approve -->|"yes: deploy"| ec2
    ecr -->|"images"| ec2

    classDef pc fill:#ffd54a,stroke:#8a6d00,color:#1a1a1a
    classDef person fill:#b9e3c6,stroke:#2f6b45,color:#1a1a1a
    classDef cloud fill:#ffcfa3,stroke:#a85a10,color:#1a1a1a
    classDef ext fill:#c9d8f5,stroke:#3d5a96,color:#1a1a1a
    classDef group fill:none,stroke:#888888
    class gh,aws group
    class code,apk pc
    class approve,own,family person
    class ecr,ec2 cloud
    class android,services,shared ext
```

**Colours:** yellow happens on the owner's PC, blue on GitHub and orange on AWS. Green is the owner's decision or a phone. Dotted arrows are steps that a person starts by hand.

- **A failed check stops the change.** Critical or high findings from Semgrep or Trivy count as failures.
- **Terraform** changes are applied only after the owner has read the plan and its cost.
- **Rollback:** deploy the previous image version. Each migration must therefore also work with the previous version of the backend.
- **There is no test server.** Development and tests run on the PC and in the pipelines.
- **The app has no automatic release.** The pipeline only checks it, because the signing key stays out of GitHub.
