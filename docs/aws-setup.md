# AWS setup

How to create SpendCairn's AWS resources in the console, and how to delete them. The same steps are used for a rebuild. Every change made in the console is also made here, in the same round ([decision 0005](decisions/0005-aws-console-instead-of-terraform.md)).

**Costs start in section 5**, when the server is launched: about ₹1,500 a month with GST ([design 1.1](technical-design.md#11-cost)). There is no free tier.

## Rules for every section

- Sign in as your **admin user**, not the root user.
- Choose the region **Asia Pacific (Mumbai) `ap-south-1`**, at the top right. A resource created in another region is easy to forget, and still costs money. IAM and Budgets have no region.
- Give everything the **tag** with key `project` and value `spend-cairn`. It shows what belongs to this app when you delete it.
- **Never put these in Git, an issue or a chat with a coding agent:** the account number, the server's address, email addresses or passwords. The repository is public.
- Follow the sections in order.

## Before you start

| Check | Why |
|---|---|
| The root user has MFA and no access keys (IAM dashboard, while signed in as root) | The root user can do anything, and its use cannot be limited |
| Your admin user can open **Billing and Cost Management → Budgets** | If access is denied, sign in as root, open **Account**, and activate **IAM user and role access to Billing information** |
| **VPC → Your VPCs** shows a default VPC in Mumbai | The server uses it, so there is no network to build |

## 1. Budget alerts

They come first, so that a mistake later is noticed.

**Billing and Cost Management → Budgets → Create budget → Customize (advanced) → Cost budget**

| Setting | Value | Reason |
|---|---|---|
| Name | `spend-cairn-monthly` | The check script looks for it |
| Period | Monthly, recurring | The limit is per month |
| Method and amount | Fixed, **$29** | ₹3,500, less 18% GST, less the ₹200 AI cap (LIM-4), at ₹93 a dollar. If AWS counts GST, an alert comes early, never late. |
| Filters | None | A forgotten resource without the tag must count too. If the account is used for other things, their cost counts as well. |
| Alerts | 50%, 80% and 100% of the amount, **Actual**, to your email | |

Skip the actions page. If AWS sends an email to confirm your address, confirm it, or the alerts will not arrive.

The expected bill is $14 to $15, so the 50% alert normally arrives near the end of a month.

## 2. Image storage

**Elastic Container Registry → Private registry → Repositories → Create repository**, once for each name: `spend-cairn-api` and `spend-cairn-ai`.

| Setting | Value | Reason |
|---|---|---|
| Visibility | Private | Only our role can read the images |
| Image tag mutability | **Immutable**, without exclusions | A version number must always mean the same image |
| Encryption | AES-256 | Free. A KMS key costs extra. |

Then add the tag to each repository.

### Keep only the newest 5 images

Without this rule, every release adds to the storage bill. In each of the two repositories: **Actions → Lifecycle policies → Edit test rules → Create rule**

| Setting | Value | Reason |
|---|---|---|
| Rule priority | `1` | It is the only rule |
| Rule description | `Keep the newest 5 images` | |
| Image status | **Any** | |
| Match criteria | **Image count**, `5` | The version in use and 4 earlier ones |
| Rule action | **Expire** | It deletes the older images |

Choose **Save and run test**. The list of matching images must not contain any of your newest 5. Then choose **Apply as lifecycle policy**. AWS deletes older images within 24 hours.

ECR counts by when an image was stored, not by what the server runs. After 5 releases without a deployment, the running version would be deleted from ECR, so deploy before that.

## 3. The server's role

The role is what the server may do in AWS. It gets no stored keys.

**IAM → Roles → Create role**

1. Trusted entity: **AWS service**, use case **EC2**.
2. Permission: attach **`AmazonSSMManagedInstanceCore`**. It lets AWS's agent connect, so that you can open the server without SSH.
3. Name: `spend-cairn-server`. Add the tag. Create it.
4. Open the role, **Add permissions → Create inline policy → JSON**, paste the contents of [`infra/server-role-policy.json`](../infra/server-role-policy.json), and name it `spend-cairn-server`.

The policy lets the server download our images, read our secrets, send alerts to our topic, add backups to our bucket and report them (section 16), and write our logs and report its health (section 17). The `*` in its addresses stands for the account number, so that it does not appear in the repository.

**When the policy file changes:** open the role, open the inline policy `spend-cairn-server`, choose **Edit** and **JSON**, replace everything with the file's new contents, and save.

**Secrets** and the settings of the Google login are kept in **Parameter Store**, under `/spend-cairn/`. Section 9 creates them. The policy above lets the server read everything there.

`AmazonSSMManagedInstanceCore` also lets the server read **every** parameter in this account. Keep nothing there that the server must not see.

## 4. Firewall

**EC2 → Security Groups → Create security group**

| Setting | Value | Reason |
|---|---|---|
| Name and description | `spend-cairn-server` | |
| VPC | The default VPC | |
| Inbound rules | One only: **HTTPS** (TCP 443) from **Anywhere-IPv4** | SEC-4. There is no port 22, because there is no SSH, and no port 80, because Caddy can get its certificate over 443. |
| Outbound rules | Leave as they are | The server downloads updates and calls AWS |

Add the tag.

## 5. Server

**EC2 → Instances → Launch instances.** Set only what is listed, and leave the rest.

| Setting | Value | Reason |
|---|---|---|
| Name | `spend-cairn-server` | |
| Additional tags | The `project` tag, for **Instances**, **Volumes** and **Network interfaces** | So the disk is tagged too |
| Image | Quick Start → Ubuntu → **Ubuntu Server 26.04 LTS**, architecture **64-bit (Arm)**, from a verified provider | [Decision 0003](decisions/0003-release-deployment-and-server.md) |
| Instance type | **`t4g.small`** (2 GB) | [Design 1.2](technical-design.md#12-memory) |
| Key pair | **Proceed without a key pair** | No SSH |
| Network | Default VPC, **Auto-assign public IP: Enable** | The setup needs the internet on the first start, before the reserved address exists |
| Security group | Select the existing `spend-cairn-server` | |
| Storage | **20 GiB gp3** | |
| Storage → advanced | **Encrypted**, key `aws/ebs`, delete on termination | The database will be on this disk |

Open **Advanced details**:

| Setting | Value | Reason |
|---|---|---|
| IAM instance profile | `spend-cairn-server` | The role from section 3 |
| Shutdown behaviour | Stop | Shutting down must not delete the server |
| Termination protection | **Enable** | It cannot be deleted by one wrong click |
| Detailed CloudWatch monitoring | Disable | Costs extra |
| Credit specification | **Standard** | The server can never cost more than its fixed price. With "Unlimited", a program stuck in a loop would add to the bill. The price: it is slow while it has no CPU credits, mostly just after the first start. |
| Metadata accessible | Enabled | |
| Metadata version | **V2 only (token required)** | The older version is easier to misuse |
| Metadata response hop limit | **1** | Containers then cannot use the server's role |
| User data | **Choose file:** [`infra/server-setup.sh`](../infra/server-setup.sh) from your copy of this repository | It installs AWS's agent if missing, swap, Docker, Docker's sign-in to ECR and AWS's command line tool |

Launch the instance.

## 6. Reserved address

The app is built with this address, so it must survive a rebuild.

**EC2 → Elastic IPs → Allocate Elastic IP address**, with the tag. Then **Actions → Associate Elastic IP address**, and choose `spend-cairn-server`.

It costs money for as long as you hold it, also without a server.

## 7. Open the server

Wait about five minutes. Then **EC2 → Instances → `spend-cairn-server` → Connect → Session Manager → Connect**, and run:

```
cloud-init status --wait
sudo grep spend-cairn-setup /var/log/cloud-init-output.log
```

The setup worked if the first command ends with `status: done` and the second ends with `spend-cairn-setup: finished`. The first setup can take more than ten minutes.

Copy only these lines when you report. The rest of the log contains the server's addresses.

- **Connect is greyed out:** wait a few more minutes, then check that the instance has the role and a public address.
- **The setup failed:** report the `spend-cairn-setup` lines and the last error. It is safe to run the file again with `sudo bash`.

### Run the setup again

The start script runs by itself only on the first start. After it changes, run the new version on the existing server, in its **Session Manager window**:

```
cd ~
curl -fsSLO https://raw.githubusercontent.com/RJ-4/spend-cairn/main/infra/server-setup.sh
sudo bash server-setup.sh
```

It ends with `spend-cairn-setup: finished`.

## 8. GitHub's sign-in for releases

The **Release** button in `spend-cairn-api` and `spend-cairn-ai` stores an image in ECR. GitHub signs in to AWS for that one run, so no AWS key is stored anywhere. AWS has to trust GitHub first.

**IAM → Identity providers → Add provider**

| Setting | Value | Reason |
|---|---|---|
| Provider type | **OpenID Connect** | |
| Provider URL | `https://token.actions.githubusercontent.com` | GitHub's sign-in service |
| Audience | `sts.amazonaws.com` | The sign-in is only for AWS |

Add the tag, then **Add provider**.

**IAM → Roles → Create role**

1. Trusted entity: **Custom trust policy**. Paste the contents of [`infra/github-release-trust-policy.json`](../infra/github-release-trust-policy.json), and replace `ACCOUNT_NUMBER` with your account number, which the account menu at the top right shows. Never write it into the file in Git.
2. Add no permissions. Name: `spend-cairn-release`. Add the tag. Create it.
3. Open the role, **Add permissions → Create inline policy → JSON**, paste the contents of [`infra/github-release-role-policy.json`](../infra/github-release-role-policy.json), and name it `spend-cairn-release`.

Only the `main` branch of `spend-cairn-api` and of `spend-cairn-ai` may use the role, and it can only store images in those two repositories. The numbers after the names in the trust policy are GitHub's IDs of the owner and the repository. GitHub names repositories created after 15 July 2026 this way. A repository that is deleted and created again gets a new ID, so the file must then change.

**The secret:** in each of the two repositories on GitHub, **Settings → Secrets and variables → Actions → New repository secret**:

| Name | Value |
|---|---|
| `AWS_ROLE_ARN` | The **ARN** on the page of the role `spend-cairn-release` |

The ARN contains your account number, so copy it nowhere else.

## 9. Database passwords and login settings

The database has two accounts ([design 3.1](technical-design.md#31-keeping-users-data-separate)). Their passwords are kept in Parameter Store, and are created by hand so that they are never in Git or a chat.

Make two different passwords of at least 32 letters and digits, for example with a password manager. Then, in **Systems Manager → Parameter Store → Create parameter**, once for each:

| Setting | Value | Reason |
|---|---|---|
| Name | `/spend-cairn/db-owner-password`, then `/spend-cairn/db-app-password` | `start.sh` reads both: the first for `sc_owner`, the second for `sc_app` |
| Tier | **Standard** | Free |
| Type | **SecureString** | Stored encrypted |
| KMS key source and ID | My current account, `alias/aws/ssm` | AWS's own key, which is free |
| Value | The password | |
| Tags | The `project` tag | |

**Changing a password later:**
- **`sc_app`:** change the parameter, then press **Deploy** or run `start.sh` (section 11). It gives `sc_app` the new password at every start.
- **`sc_owner`:** PostgreSQL takes it only when the database is first created, so changing the parameter is not enough. Change the database's password together with it.

### Google login

The backend checks each login against the app's client ID, and lets in only the listed email addresses ([design 5.1](technical-design.md#51-google-login-without-a-website-or-domain)). Neither value is in Git. Create both **before the first deployment that has the login**: without them `start.sh` stops and changes nothing.

The client ID is in the Google Cloud console, under **Google Auth Platform → Clients**: the client of type **Web application**, not one of the Android ones.

In **Systems Manager → Parameter Store → Create parameter**, once for each:

| Setting | Client ID | Allowed emails |
|---|---|---|
| Name | `/spend-cairn/google-client-id` | `/spend-cairn/allowed-emails` |
| Tier | **Standard** | **Standard** |
| Type | **String**: it is not a secret, as the app holds it too | **SecureString**: it holds people's addresses |
| KMS key source and ID | | My current account, `alias/aws/ssm` |
| Value | The **Web** client ID | The addresses that may log in, separated by commas, such as `person@example.com,other@example.com` |
| Tags | The `project` tag | The `project` tag |

**Changing a value later,** for example to let one more person in: change the parameter, then press **Deploy** or run `start.sh` (section 11). The backend restarts with the new value.

**If a login fails,** the app's message says where to look:

- **Google sign-in did not work:** the sign-in on the phone failed. Check that the phone has a Google account, and that **Clients** has an **Android** client for this version of the app ([the app's README](https://github.com/RJ-4/spend-cairn-android#set-up-google-login)).
- **SpendCairn could not log you in:** the server did not accept the login. Try once more, then run this in the server's **Session Manager** window:

  ```bash
  sudo docker logs --since 1h spend-cairn-api-1 2>&1 | grep -E 'auth/|ERROR|Exception|Caused by'
  ```

  `status=401` for `/api/v1/auth/google` means that the server refused Google's token. First compare `/spend-cairn/google-client-id` with the Web client ID, because one typo there refuses every login. After a change, press **Deploy**.

## 10. Alert topic

The server's alerts go to an email address through a topic.

**Simple Notification Service → Topics → Create topic**

| Setting | Value | Reason |
|---|---|---|
| Type | **Standard** | Only Standard topics can send email |
| Name | `spend-cairn-alerts` | |
| Tags | The `project` tag | |

Then, on the topic's page, **Create subscription**: protocol **Email**, endpoint your email address. Open the email from AWS and choose **Confirm subscription**. Without that, no alert arrives.

The server's role may publish to this topic and to no other (section 3).

## 11. Start the app

This needs a release of both services (section 8), the passwords and login settings (section 9), and the log group (section 17). The server keeps a copy of this repository, and [`infra/start.sh`](../infra/start.sh) starts the containers of [`infra/compose.yaml`](../infra/compose.yaml) from it: Caddy, the backend, the AI service and PostgreSQL.

A server that was set up before the setup installed AWS's command line tool needs that first: [run the setup again](#run-the-setup-again).

The first time, in the server's **Session Manager window**:

```
sudo git clone https://github.com/RJ-4/spend-cairn.git /opt/spend-cairn
sudo bash /opt/spend-cairn/infra/start.sh
```

Later, the **Deploy** button takes over changes from `main` (section 13). If GitHub cannot be used, the same is done by hand:

```
sudo git -C /opt/spend-cairn fetch origin main
sudo git -C /opt/spend-cairn checkout --detach origin/main
sudo bash /opt/spend-cairn/infra/start.sh
```

It worked if the last line is `spend-cairn-start: everything is running`, after four lines with `PASS`. At every start, it also creates the backend's database account `sc_app`, or sets its password again, and says `database account of the backend: ready`. It also installs the daily certificate check (section 12), the nightly backup (section 16) and the health report (section 17). It prints no account number, address, password or login setting, so you can copy all of it into a report. The containers start again by themselves after a restart of the server.

The database is created on the first start only, by [`infra/db-init.sh`](../infra/db-init.sh). If that fails, the backend cannot sign in, and a new start does not try again. The top of the file says how to recover.

Caddy asks Let's Encrypt for the certificate on the first start, over port 443, and renews it by itself. It is kept in a Docker volume. Do not delete the volumes: one holds the database.

## 12. The certificate alert

The certificate lasts about 6 days, and Caddy renews it days before it ends. [`infra/check-certificate.sh`](../infra/check-certificate.sh) runs on the server every day at 9:30 in India. It sends an email to the topic's address when the certificate has fewer than 2 days left, or HTTPS does not answer. `start.sh` installs the timer. It cannot report a server that is down.

**Test it** after section 11, in the server's **Session Manager window**, by asking for more days than a certificate lasts:

```
sudo systemd-run --quiet --wait --pipe bash /opt/spend-cairn/infra/check-certificate.sh 30
```

It worked if it ends with `alert sent` and the email arrives. To see when the timer runs next, and what the last daily check said:

```
systemctl list-timers spend-cairn-certificate.timer
sudo journalctl -u spend-cairn-certificate -n 10 --no-pager
```

**When an alert arrives:** run `start.sh` again (section 11), which starts Caddy afresh, and then the test command without the `30`. If it still fails, look at Caddy's log with `sudo docker logs --tail 50 spend-cairn-caddy-1`. That log can hold the server's address, so remove it before you share any of it.

## 13. The Deploy button

The **Deploy** button in `spend-cairn` puts a version of the app on the server, without opening it. This needs GitHub's identity provider (section 8) and a server on which the app was started once (section 11).

### The command GitHub may send

GitHub cannot run whatever it likes on the server. It may run one Systems Manager document, which accepts only a commit's ID and runs [`infra/deploy.sh`](../infra/deploy.sh) from `main`.

**Systems Manager → Documents → Create document → Command or Session**

| Setting | Value | Reason |
|---|---|---|
| Name | `spend-cairn-deploy` | The role and the workflow name it |
| Document type | **Command document** | It is run on a server |
| Content | **JSON**, the contents of [`infra/deploy-document.json`](../infra/deploy-document.json) | |
| Tags | The `project` tag | |

**When the file changes:** open the document, **Actions → Create new version**, paste the new contents and save. Then, on its **Versions** tab, make the new version the **default**. Without that, the old one keeps running.

### GitHub's role for deployments

**IAM → Roles → Create role**

1. Trusted entity: **Custom trust policy**. Paste the contents of [`infra/github-deploy-trust-policy.json`](../infra/github-deploy-trust-policy.json), and replace `ACCOUNT_NUMBER` with your account number. Never write it into the file in Git.
2. Add no permissions. Name: `spend-cairn-deploy`. Add the tag. Create it.
3. Open the role, **Add permissions → Create inline policy → JSON**, paste the contents of [`infra/github-deploy-role-policy.json`](../infra/github-deploy-role-policy.json), and name it `spend-cairn-deploy`.

Only the `main` branch of `spend-cairn` may use the role. It can run that document on a server with the tag, and read the result of commands. It can read the results of every command run in this account, so no command may print a secret.

**The secret:** in `spend-cairn` on GitHub, **Settings → Secrets and variables → Actions → New repository secret**: name `AWS_DEPLOY_ROLE_ARN`, value the **ARN** on the page of the role `spend-cairn-deploy`.

### Deploy and roll back

In `spend-cairn` on GitHub: **Actions → Deploy → Run workflow**, with the branch `main`.

| Field | What happens |
|---|---|
| Empty | The newest `main` is deployed. If every check passes, it gets a version tag, such as `v0.1.1`. |
| A tag, such as `v0.1.0` | Roll back: the service versions and the Compose and Caddy settings of that tag are deployed. The database is not rolled back. |

The run's summary shows the service versions and how long the app did not answer. The log shows only the lines of our own scripts.

**When it fails**, the full output is in **Systems Manager → Run Command → Command history**. It holds the containers' log lines, with addresses hidden. Check it before you copy any of it.

- *No longer stored in ECR:* that version's image was deleted (section 2). Nothing was changed. Choose a newer tag.
- *`… could not be read from Parameter Store`:* the line names a setting of the Google login. Create it, or correct its name (section 9). Nothing was changed.
- *`the log group … cannot be written to`:* create the log group, or update the server's role (section 17). Nothing was changed.
- *A check failed:* the server may run the new version in part. Run Deploy with the last tag that worked.
- *No server took the command:* the server is stopped, or AWS's agent is not running (section 7).

## 14. Scan the ports

This shows from outside that only port 443 is open (SEC-4). Run it on **your own PC**, in the folder of this repository, after section 11:

```
powershell -ExecutionPolicy Bypass -File infra\scan-ports.ps1
```

It asks for the address: give the Elastic IP, from **EC2 → Elastic IPs**. It tries all TCP ports, which takes about 10 to 15 minutes, so keep the PC awake and connected. It ends with `PASS: only port 443 is open.`

If port 443 stops answering on the way, it stops with `FAIL` and says that the connection was lost. Then run it again.

The script never prints the address, but what you typed stays on the screen. **Copy only the last two lines** into a report. [The script](../infra/scan-ports.ps1) must not be changed to hold the address.

## 15. Check the settings

The script reads the settings and changes nothing. Open **CloudShell** (the terminal icon at the top of the console), with Mumbai selected. Do not use the server's Session Manager window: you cannot write in the folder it starts in, and the server's role may not read these settings. Run:

```
git clone https://github.com/RJ-4/spend-cairn.git
python3 spend-cairn/infra/aws_check/check.py
```

CloudShell keeps the folder. The next time, run `git -C spend-cairn pull` instead of the first command.

Each part shows `PASS`, or `FAIL` with what was expected. The last line must be `15 checks, 0 failed`. The two backup checks fail until section 16 is done, and the checks of the role, the logs and the server alarms until section 17 is done. The output has no account number, address or email, so you can copy all of it into a report.

Run it after every change in the console. It checks only what [`rules.py`](../infra/aws_check/rules.py) lists. It cannot see the start script, the region of other resources, or whether you confirmed the alert email.

## 16. Backups

Every night at 2:00 in India, [`infra/backup.sh`](../infra/backup.sh) dumps the database and stores the dump in S3. The server can only add files: it cannot read, replace or delete them. A CloudWatch alarm sends an email when no backup was reported for 26 hours ([decision 0016](decisions/0016-backups.md)). [Restore and rebuild](restore.md) has the steps to get the data back.

### The bucket

**S3 → Create bucket**

| Setting | Value | Reason |
|---|---|---|
| Bucket type | General purpose | |
| Bucket namespace | **Account regional namespace** | Only your account can ever have a bucket of this name |
| Bucket name prefix | `spend-cairn-backups` | AWS adds the account number and region. The script and the check build the same name. |
| Object ownership | ACLs disabled | Access is decided by policies only |
| Block Public Access | **Block all public access** | A backup holds everyone's expenses |
| Bucket versioning | **Disable** | Old versions would stay longer than the 7 days of the privacy notice |
| Default encryption | **SSE-S3** | Free, and there is no key that can be lost |
| Tags | The `project` tag | |

The full name holds the account number, so do not copy it into Git, an issue or a chat.

### Delete backups after 7 days

Open the bucket, **Management → Create lifecycle rule**:

| Setting | Value |
|---|---|
| Name | `delete-after-7-days` |
| Scope | **Apply to all objects in the bucket**, and confirm the warning |
| Action | **Expire current versions of objects** |
| Days after object creation | `7` |

AWS deletes in the background, so a file can stay a day longer.

### Let the server add backups

Update the inline policy of the role `spend-cairn-server` with [`infra/server-role-policy.json`](../infra/server-role-policy.json), as section 3 describes. Two parts are new:

- `s3:PutObject`, only in your own account, and only with the condition `if-none-match`, which S3 refuses when a file of that name exists.
- `cloudwatch:PutMetricData`, only for the namespace `SpendCairn`.

### The first backup

Deploy a version that has the script (section 13), or run `start.sh` (section 11). Then, in the server's **Session Manager window**:

```
sudo systemctl start spend-cairn-backup.service
sudo journalctl -u spend-cairn-backup -n 10 --no-pager
```

It worked if the last line of the script is `PASS, backup reported`, and the bucket shows a file under `database/`. The output can be copied into a report. To see when the next one runs: `systemctl list-timers spend-cairn-backup.timer`.

### The alarm

Do this after the first backup, because the console only offers a metric that exists. It can take some minutes to appear.

**CloudWatch → Alarms → All alarms → Create alarm → Select metric → `SpendCairn` → Metrics with no dimensions → `BackupsStored`**

| Setting | Value | Reason |
|---|---|---|
| Statistic | **Sum** | The number of backups |
| Period | **1 hour** | |
| Condition | Static, **Lower**, than `1` | No backup in that hour |
| Datapoints to alarm | `26` out of `26` | A day, and 2 hours to spare |
| Missing data treatment | **Treat missing data as bad** | A server that is down reports nothing |
| Action | **In alarm**, existing topic `spend-cairn-alerts` | The email of section 10 |
| Name | `spend-cairn-backup-missing` | The check script looks for it |

Then add the tag to the alarm. It stays in **OK** while backups arrive.

**Test it** by switching the backup off:

```
sudo systemctl disable --now spend-cairn-backup.timer
```

The email comes more than a day after the last backup. AWS can wait some hours longer before it decides. Switch the backup on again with `sudo systemctl enable --now spend-cairn-backup.timer`. A deployment also switches it on.

**When an alert arrives:** read the script's output with the `journalctl` command above, then start the backup by hand.

## 17. Logs and alerts

The containers' logs go to CloudWatch and are kept for 30 days. Three alarms send an email when the server is down, its disk is nearly full or the backend logs errors again and again ([decision 0018](decisions/0018-logs-and-server-alerts.md)). With the backup alarm, that is 4 alarms and 4 metrics, and a few MB of logs a month. AWS's price page gives 10 alarms, 10 metrics and 5 GB of logs free. Without that allowance they would cost under about ₹200 a month.

**Order:** create the log group and update the role **before the first deployment that has `compose.logs.yaml`**. Without them, the deployment stops and changes nothing.

### The log group

**CloudWatch → Logs → Log groups → Create log group**

| Setting | Value | Reason |
|---|---|---|
| Name | `/spend-cairn/containers` | `start.sh`, the role and the check script name it |
| Retention | **1 month (30 days)** | The default keeps logs for ever |
| Log class | **Standard** | The other one cannot count errors |
| Tags | The `project` tag | |

### Let the server write logs

Update the inline policy of the role `spend-cairn-server` with [`infra/server-role-policy.json`](../infra/server-role-policy.json), as section 3 describes. The new part, `WriteOurLogs`, lets the server add lines to this log group only. It cannot read or delete them.

Then deploy (section 13). The run's summary and log show as usual, and the line `health report every 5 minutes: installed` is new. After a few minutes, the log group has the streams `api`, `db`, `caddy`, `ai` and `start-check`. `sudo docker logs` on the server works as before.

### Count the backend's errors

Open the log group, **Metric filters → Create metric filter**:

| Setting | Value | Reason |
|---|---|---|
| Filter pattern | `"Z ERROR ["`, with the quotation marks | An error line of the backend has the time, ending in `Z`, then `ERROR` and the thread in `[` |
| Filter name | `spend-cairn-errors` | The check script looks for it |
| Metric namespace | `SpendCairn` | |
| Metric name | `BackendErrors` | |
| Metric value | `1` | Each error line counts once. Its stack trace is part of the same entry. |
| Default value | Leave empty | |

### The three alarms

First check that the server reports, in its **Session Manager window**:

```
sudo journalctl -u spend-cairn-health -n 5 --no-pager
```

It worked if a line says `PASS, healthy and reported`. The metrics can take some minutes to appear in the console.

For the first two alarms: **CloudWatch → Alarms → All alarms → Create alarm → Select metric → `SpendCairn` → Metrics with no dimensions**. For the third, the metric appears only after a first error, so start in the log group: **Metric filters**, select `spend-cairn-errors`, **Create alarm**.

| Setting | Server down | Disk full | Errors |
|---|---|---|---|
| Metric | `ServerHealthy` | `DiskUsedPercent` | `BackendErrors` |
| Statistic | **Sum** | **Maximum** | **Sum** |
| Period | **5 minutes** | **5 minutes** | **5 minutes** |
| Condition, static | **Lower** than `1` | **Greater** than `80` | **Greater/Equal** than `5` |
| Datapoints to alarm | `3` out of `3` | `1` out of `1` | `1` out of `1` |
| Missing data treatment | **Treat missing data as bad** | **Treat missing data as good** | **Treat missing data as good** |
| Action | **In alarm**, topic `spend-cairn-alerts` | The same | The same |
| Name | `spend-cairn-server-down` | `spend-cairn-disk-full` | `spend-cairn-errors` |

Then add the tag to each alarm. A server that is down reports nothing, so silence is what sets off the first one. It also goes off when the app stops answering, or cannot reach the database, for about 15 minutes.

### Trigger each alarm once

All in the server's **Session Manager window**, one at a time. Each ends with an email from AWS. The app does not work while Caddy or the database is stopped.

**Server down:** stop Caddy, wait for the email, about 20 minutes, then start it again.

```
sudo docker stop spend-cairn-caddy-1
```

```
sudo docker start spend-cairn-caddy-1
```

**Disk full:** fill the disk to about 85% with an empty file, wait for the email, about 10 minutes, then remove the file.

```
sudo bash -c 'read -r size used < <(df -B1 --output=size,used / | tail -n 1); fallocate -l $((size * 85 / 100 - used)) /var/tmp/spend-cairn-filler'
df -h /
```

```
sudo rm /var/tmp/spend-cairn-filler
```

**Errors:** stop the database and send 10 requests with a made-up session, which the backend cannot look up. Then start the database again. It takes under a minute, and the email comes within about 10 minutes.

```
sudo docker stop spend-cairn-db-1
for i in $(seq 10); do sudo docker exec spend-cairn-caddy-1 wget -q -O /dev/null --header 'X-App-Version: 9.9.9' --header 'Authorization: Bearer made-up' http://api:8080/api/v1/me & done; wait
sudo docker start spend-cairn-db-1
```

Each request should print `server returned error: HTTP/1.1 500`.

### Read the logs, and act on an alarm

**CloudWatch → Logs → Log groups → `/spend-cairn/containers`**, then a stream. Caddy's lines can hold the server's address, so remove it before you share any.

- **Server down:** check that the instance runs (EC2), then on the server `sudo docker ps` and `sudo journalctl -u spend-cairn-health -n 20 --no-pager`. `start.sh` (section 11) starts everything again.
- **Disk full:** `df -h /` and `sudo docker system df` show what fills it. Old images are removed with `sudo docker image prune -a`, which keeps those in use. A rollback then downloads its images again.
- **Errors:** search the stream `api` for `ERROR`. Each has its exception, and for the database the SQLSTATE ([design 10.1](technical-design.md#101-logs)).

A rollback to a tag from before this section stops sending logs to CloudWatch, so the error alarm stays silent. The other alarms keep working.

## Deleting everything

First download a final backup, once there is data. Then, in Mumbai, in this order:

- [ ] **EC2 instance:** Actions → Instance settings → turn off termination protection, then terminate it.
- [ ] **Volumes and snapshots:** none with the tag is left.
- [ ] **Elastic IP:** release it. It is charged until you do.
- [ ] **ECR:** delete both repositories.
- [ ] **Security group:** delete `spend-cairn-server`.
- [ ] **IAM roles:** delete `spend-cairn-server`, `spend-cairn-release` and `spend-cairn-deploy`.
- [ ] **Systems Manager document:** delete `spend-cairn-deploy`.
- [ ] **IAM identity provider:** delete `token.actions.githubusercontent.com`, unless something else in the account uses it.
- [ ] **GitHub secrets:** delete `AWS_ROLE_ARN` in `spend-cairn-api` and `spend-cairn-ai`, and `AWS_DEPLOY_ROLE_ARN` in `spend-cairn`.
- [ ] **Parameter Store:** delete everything under `/spend-cairn/`.
- [ ] **SNS:** delete the topic `spend-cairn-alerts` and its subscription.
- [ ] **CloudWatch:** delete the alarms `spend-cairn-backup-missing`, `spend-cairn-server-down`, `spend-cairn-disk-full` and `spend-cairn-errors`, and the log group `/spend-cairn/containers`, which takes its metric filter with it.
- [ ] **S3:** empty the backup bucket, then delete it.
- [ ] **Tag Editor** (in Resource Groups): a search in all regions for `project` = `spend-cairn` finds nothing.
- [ ] **Next month's bill** shows no new cost. Then delete the budget.

A step that adds a resource also adds it to this list.
