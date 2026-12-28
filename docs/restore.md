# Restore and rebuild

How to get the data back from a backup (REL-1). The backups are made as [setup guide section 16](aws-setup.md#16-backups) describes: one every night, kept for 7 days. [`infra/restore.sh`](../infra/restore.sh) restores one.

| What happened | Follow |
|---|---|
| Nothing: you want to know that a backup works | [Test a backup](#test-a-backup) |
| Data was lost or damaged, and the server works | [Restore the live database](#restore-the-live-database) |
| The server or its disk is lost | [Rebuild the server](#rebuild-the-server) |

## The link to a backup

The server may not read the bucket. So that it can download one file, you give the script a link that works for a few minutes. Make it just before you run the script.

**S3 → your bucket `spend-cairn-backups-…` → `database/`**, then choose a file. Its name ends with the time of the backup in UTC: `2026-12-28T203000Z` is 2:00 in India on 29 December.

Open the file and choose **Object actions → Share with a presigned URL**, for **5 minutes**. Then copy the URL.

**Never paste the link into a chat, an issue or a document.** Until it expires, anyone who has it can download everyone's expenses. Paste it only into the script, which does not show it.

## Test a backup

This changes nothing in the live database. Do it while nobody uses the app, because a change after the backup makes the two differ.

1. In the server's **Session Manager window**, make a fresh backup:

   ```
   sudo systemctl start spend-cairn-backup.service
   ```

2. Make the link to the newest file.
3. In the server's **Session Manager window**:

   ```
   sudo bash /opt/spend-cairn/infra/restore.sh check
   ```

   Paste the link when it asks, and press Enter.

It restores the backup into a second database, `spendcairn_restore`, compares each table's number of rows and the totals of its amounts with the live database, and removes the second database. It prints no amount, so you can copy the output into a report. It worked if the last line is `PASS, the backup matches the live database`.

## Restore the live database

**What is lost:** everything entered after the backup was made.

1. Choose the last file from **before** the problem. The nightly backup also stores damaged data, and the good files are deleted after 7 days, so do not wait.
2. Make the link to it.
3. In the server's **Session Manager window**:

   ```
   sudo bash /opt/spend-cairn/infra/restore.sh replace
   ```

   It restores the backup, stops the backend, makes the backup the live database and starts the backend. The database it replaced is kept as `spendcairn_old`. The app does not work for that moment.

4. End every login, so that everyone signs in with Google again. A restore also brings back logins that were ended after the backup, such as the one of a lost phone:

   ```
   sudo docker exec spend-cairn-db-1 psql -U postgres -d spendcairn -c 'DELETE FROM login_session'
   ```

5. Check that everything works:

   ```
   sudo bash /opt/spend-cairn/infra/start.sh
   ```

6. Log in with the app and look at the data. If someone deleted their account after the backup, it is back: delete it again.

### Undo, or clean up

**If the restored data is wrong,** go back to the database from before the restore. In the server's **Session Manager window**:

```
sudo docker stop spend-cairn-api-1
sudo docker exec spend-cairn-db-1 psql -U postgres -c 'ALTER DATABASE spendcairn RENAME TO spendcairn_bad' -c 'ALTER DATABASE spendcairn_old RENAME TO spendcairn'
sudo docker start spend-cairn-api-1
sudo docker exec spend-cairn-db-1 psql -U postgres -c 'DROP DATABASE spendcairn_bad'
```

**If it is right,** remove the old database within a few days, because it holds personal data too. The script refuses another `replace` while it exists. In the server's **Session Manager window**:

```
sudo docker exec spend-cairn-db-1 psql -U postgres -c 'DROP DATABASE spendcairn_old'
```

## Rebuild the server

For a server or disk that is lost. These stay in AWS, so do not create them again: the backups and their bucket, the images in ECR, the parameters, the roles, the firewall, the reserved address, the alert topic, the alarms, the log group and the Systems Manager document.

Follow these sections of the [setup guide](aws-setup.md):

1. **[Section 5](aws-setup.md#5-server):** launch a new server with the same settings.
2. **[Section 6](aws-setup.md#6-reserved-address):** associate the **existing** Elastic IP with it. Do not allocate a new one, because the app is built with this address.
3. **[Section 7](aws-setup.md#7-open-the-server):** open it and check that the setup finished.
4. **[Section 11](aws-setup.md#11-start-the-app):** clone the repository and run `start.sh`. The app now runs with an empty database, and Caddy gets a new certificate.
5. **[Restore the live database](#restore-the-live-database),** steps 1 to 6 above. Take the last backup from before the failure. The new server makes its own backups, of an empty database, from the next night on. Then remove `spendcairn_old`, which is empty.
6. **[Section 14](aws-setup.md#14-scan-the-ports) and [section 15](aws-setup.md#15-check-the-settings):** scan the ports and run the check script.
7. Terminate the old server, if it still exists. Turn off its termination protection first.

**If everything in AWS is gone,** for example after shutting down, follow the whole setup guide from section 1. Upload your saved backup file to the new bucket, into a folder `database`, and continue with [Restore the live database](#restore-the-live-database). The server then has a new address, so the app must be built and installed again.
