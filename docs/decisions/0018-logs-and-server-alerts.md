# Logs in CloudWatch, and alerts from the server

*28 December 2026.*

**Problem:** logs stay on the server, so they are lost with it, and nobody is told when it is down, its disk fills up or requests keep failing (plan step 5.3). The server has little memory to spare ([design 1.2](../technical-design.md#12-memory)).

**Getting the logs to CloudWatch**
- **Docker's `awslogs` driver (chosen):** part of Docker, so nothing more runs. It sends what the containers write, which is already free of personal data ([decision 0010](0010-logs-with-approved-fields.md)). Docker keeps a copy, so `docker logs` still works.
- **The CloudWatch agent:** one more program in memory, to read what Docker can send itself.

The log settings are in `infra/compose.logs.yaml`, which only `start.sh` adds, because CI has no AWS. Delivery does not block: when CloudWatch is slow or unreachable, lines can be lost, but the app keeps answering. `start.sh` first checks that the log group can be written to, because Docker starts no container otherwise.

**Noticing a server that is down, or a full disk**
- **A small script (chosen):** every 5 minutes it reports the disk's use, and `ServerHealthy` if the app answers over HTTPS. The alarm treats silence as bad, so it also covers a server that is off, a stopped container and a database that cannot be reached.
- **The CloudWatch agent:** reports disk and memory, but not whether the app answers, and takes memory.
- **EC2's status checks:** need nothing on the server, but only see the machine, not the app.

**Repeated errors:** CloudWatch counts the backend's lines of level `ERROR`, and alarms at 5 in 5 minutes. Errors of Caddy and the database are not counted: a failing request of theirs is an error of the backend too, or stops the health report.

**Cost:** 4 metrics and 4 alarms with the backup's, and a few MB of logs: free within the allowance on AWS's price page, and otherwise under about ₹200 a month.

**Limits:** the alarm on errors depends on the start of the backend's log line. A rollback to a tag from before this decision stops sending logs, so that alarm stays silent.
