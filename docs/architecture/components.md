# Components and services

Everything SpendCairn consists of when the MVP is complete (R4). [plan.md](../plan.md) says what is built so far, and the [technical design](../technical-design.md) has the details and reasons. Labels such as "from R3" name the release that adds a part.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 340}}}%%
flowchart TB
    user(["Users: up to 10<br/>family and friends"])
    app["<b>Android app</b><br/>Kotlin, Jetpack Compose<br/>stores no expenses"]

    subgraph ec2["Our server: one AWS EC2 machine in Mumbai, Ubuntu 26.04 LTS, Docker Compose"]
        caddy["<b>Caddy</b><br/>HTTPS, the only open port"]
        api["<b>Backend</b>: Java, Spring Boot<br/>all rules, totals, permissions,<br/>redaction and AI limits"]
        ai["<b>AI service</b>: Python,<br/>FastAPI, LangGraph<br/>no database access<br/>(from R3)"]
        db[("<b>PostgreSQL 19</b><br/>users, sessions,<br/>expenses")]
    end

    subgraph third["Third-party services"]
        google["<b>Google</b><br/>login"]
        le["<b>Let's Encrypt</b><br/>HTTPS certificates"]
        claude["<b>Claude API</b><br/>Anthropic"]
        smith["<b>LangSmith</b><br/>AI monitoring"]
    end

    subgraph aws["AWS managed services"]
        ssm["<b>Parameter Store</b><br/>secrets"]
        s3[("<b>S3</b><br/>encrypted backups,<br/>kept 7 days")]
        cw["<b>CloudWatch</b><br/>logs, kept 30 days,<br/>and server alarms,<br/>emailed through SNS"]
        sns["<b>SNS</b><br/>emails to the admin"]
    end

    user --> app
    app -->|"HTTPS 443"| caddy
    app -->|"get ID token"| google
    caddy -->|"port 8080"| api
    caddy -->|"renew certificate"| le
    api -->|"check ID token"| google
    api -->|"SQL"| db
    api -->|"redacted text"| ai
    ai -->|"chat tools, port 8081<br/>(from R4)"| api
    ai -->|"redacted text"| claude
    ai -->|"measurements, no content<br/>from real users"| smith
    db -->|"nightly pg_dump"| s3
    api -->|"sign-ups (from R2),<br/>AI cap (from R3)"| sns
    ec2 -->|"daily check:<br/>certificate alert"| sns
    ec2 -->|"logs, disk use, health"| cw
    ec2 -->|"read secrets, separate<br/>for each container"| ssm

    classDef ours fill:#ffd54a,stroke:#8a6d00,color:#1a1a1a
    classDef ready fill:#b9e3c6,stroke:#2f6b45,color:#1a1a1a
    classDef cloud fill:#ffcfa3,stroke:#a85a10,color:#1a1a1a
    classDef ext fill:#c9d8f5,stroke:#3d5a96,color:#1a1a1a
    classDef group fill:none,stroke:#888888
    class ec2,third,aws group
    class app,api,ai ours
    class caddy,db ready
    class s3,ssm,cw,sns cloud
    class google,le,claude,smith ext
```

An arrow points from the side that starts the request to the side that answers it.

**Colours:** yellow is our own code, green is ready-made software that we run, orange is an AWS service, and blue belongs to another company.
