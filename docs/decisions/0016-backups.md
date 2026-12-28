# Nightly backups to S3

*28 December 2026.*

**Problem:** the database runs on our own server, so a failed disk or a mistake could lose everything (SEC-3, REL-1). A backup must survive the server, stay private, be deleted after 7 days, and not go missing unnoticed.

**Keeping old backups safe from a server that was broken into**
- **Upload only new files (chosen):** the server's role allows `s3:PutObject` only with the `if-none-match` condition, so S3 refuses to replace a file. The role cannot read or delete.
- **Versioning:** also keeps a replaced file, but as an old version, which can stay longer than the 7 days the privacy notice gives.

**Encryption**
- **SSE-S3 (chosen):** S3 encrypts with keys that AWS manages. It is free, and no key can be lost. Anyone who may read the bucket can read the backups.
- **Our own key:** also protects against someone who gets into the AWS account, but losing the key loses every backup.

**Noticing a missing backup**
- **A CloudWatch alarm (chosen):** the script reports each stored backup, and the alarm treats silence as bad. It also works when the server is down.
- **A check on the server,** as for the certificate: it cannot report a server that is down, and it can fail together with the backup.

**The script** is copied out of the repository by `start.sh`. A rollback to a commit without it would otherwise stop the backups.
