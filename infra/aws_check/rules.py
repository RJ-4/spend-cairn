"""What the AWS resources must look like. The reasons are in docs/aws-setup.md.

Each check returns a list of problems, which is empty when all is well. A
problem says what was expected and never repeats what AWS returned, so that no
address, account number or name can appear in the output.
"""

from __future__ import annotations

import json

from client import TAG_KEY, TAG_VALUE

SERVER_NAME = "spend-cairn-server"
INSTANCE_TYPE = "t4g.small"
# Canonical's account, and the name of its Ubuntu 26.04 images for ARM.
IMAGE_OWNER = "099720109477"
IMAGE_NAME = "/ubuntu-resolute-26.04-arm64-server-"
UBUNTU_VERSION = "26.04"
DISK_GIB = 20
REPOSITORIES = ("spend-cairn-api", "spend-cairn-ai")
KEPT_IMAGES = 5
AGENT_POLICY = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
RELEASE_ROLE = "spend-cairn-release"
DEPLOY_ROLE = "spend-cairn-deploy"
DEPLOY_DOCUMENT = "spend-cairn-deploy"
# GitHub's identity provider, as the end of its ARN, and who its sign-ins are for.
GITHUB_PROVIDER = ":oidc-provider/token.actions.githubusercontent.com"
AWS_AUDIENCE = "sts.amazonaws.com"
BUDGET_NAME = "spend-cairn-monthly"
BUDGET_USD = 29
ALERT_PERCENTAGES = (50, 80, 100)
KEPT_BACKUP_DAYS = 7
ALERT_TOPIC = "spend-cairn-alerts"
# The namespace of our own numbers in CloudWatch.
NAMESPACE = "SpendCairn"
BACKUP_ALARM = "spend-cairn-backup-missing"
# The alarm sends its email when no backup was reported for this many hours.
ALARM_HOURS = 26
LOG_GROUP = "/spend-cairn/containers"
KEPT_LOG_DAYS = 30
# The filter that counts the backend's errors, and the line that it counts.
ERROR_FILTER = "spend-cairn-errors"
ERROR_PATTERN = '"Z ERROR ["'
ERROR_METRIC = "BackendErrors"
SERVER_ALARM = "spend-cairn-server-down"
DISK_ALARM = "spend-cairn-disk-full"
ERROR_ALARM = "spend-cairn-errors"
# For each alarm: the number it watches, how it sums the number up, when that is
# bad, the seconds of one period, how many periods in a row, and what no data means.
SERVER_ALARMS = {
    SERVER_ALARM: ("ServerHealthy", "Sum", "LessThanThreshold", 1, 300, 3, "breaching"),
    DISK_ALARM: ("DiskUsedPercent", "Maximum", "GreaterThanThreshold", 80, 300, 1, "notBreaching"),
    ERROR_ALARM: (ERROR_METRIC, "Sum", "GreaterThanOrEqualToThreshold", 5, 300, 1, "notBreaching"),
}
# What the problem calls each comparison.
COMPARISONS = {
    "LessThanThreshold": "lower than",
    "GreaterThanThreshold": "greater than",
    "GreaterThanOrEqualToThreshold": "at least",
}


class Missing(Exception):
    """What a check needs does not exist, so it cannot look any further."""


def check_server(aws, policies):
    """Checks the server's own settings (SEC-5).

    Args:
        aws: The AWS account to read.
        policies: Not used.

    Returns:
        A list of problems.

    Raises:
        Missing: There is not exactly one server.
        ClientError, BotoCoreError: AWS could not be read.
    """
    server = _server(aws)
    server_id = server["InstanceId"]
    image = aws.image(server["ImageId"])
    metadata = server.get("MetadataOptions", {})
    profile = server.get("IamInstanceProfile", {}).get("Arn", "")

    return _problems(
        (server["State"]["Name"] == "running", "the server is not running"),
        (server["InstanceType"] == INSTANCE_TYPE, f"the type is not {INSTANCE_TYPE}"),
        (
            image.get("OwnerId") == IMAGE_OWNER and IMAGE_NAME in image.get("Name", ""),
            "the image is not Canonical's Ubuntu 26.04 for ARM",
        ),
        ("KeyName" not in server, "the server has an SSH key pair"),
        (metadata.get("HttpTokens") == "required", "metadata version 2 is not required"),
        (metadata.get("HttpPutResponseHopLimit") == 1, "the metadata hop limit is not 1"),
        (
            profile.endswith(f":instance-profile/{SERVER_NAME}"),
            f"the server does not have the role {SERVER_NAME}",
        ),
        (
            aws.server_attribute(server_id, "disableApiTermination") is True,
            "termination protection is off",
        ),
        (
            aws.server_attribute(server_id, "instanceInitiatedShutdownBehavior") == "stop",
            "shutting down does not just stop the server",
        ),
        (server["Monitoring"]["State"] == "disabled", "detailed monitoring is on"),
        (aws.cpu_credits(server_id) == "standard", "CPU credits are not Standard"),
    )


def check_disk(aws, policies):
    """Checks the server's disk (SEC-5).

    Args:
        aws: The AWS account to read.
        policies: Not used.

    Returns:
        A list of problems.

    Raises:
        Missing: There is no server, or it has no disk.
        ClientError, BotoCoreError: AWS could not be read.
    """
    mappings = _server(aws).get("BlockDeviceMappings", [])
    if not mappings:
        raise Missing("the server has no disk")
    volumes = aws.volumes([mapping["Ebs"]["VolumeId"] for mapping in mappings])

    return _problems(
        (len(volumes) == 1, "the server does not have exactly one disk"),
        (all(v["Encrypted"] for v in volumes), "a disk is not encrypted"),
        (all(v["Size"] == DISK_GIB for v in volumes), f"a disk is not {DISK_GIB} GiB"),
        (all(v["VolumeType"] == "gp3" for v in volumes), "a disk is not gp3"),
        (
            all(m["Ebs"]["DeleteOnTermination"] for m in mappings),
            "a disk stays when the server is terminated",
        ),
        (all(_tagged(v.get("Tags")) for v in volumes), "a disk does not have the tag"),
    )


def check_firewall(aws, policies):
    """Checks that only port 443 is open (SEC-4).

    Args:
        aws: The AWS account to read.
        policies: Not used.

    Returns:
        A list of problems.

    Raises:
        Missing: There is no server, or it has no security group.
        ClientError, BotoCoreError: AWS could not be read.
    """
    group_ids = [group["GroupId"] for group in _server(aws).get("SecurityGroups", [])]
    if not group_ids:
        raise Missing("the server has no security group")
    groups = aws.security_groups(group_ids)
    rules = [rule for group in groups for rule in group.get("IpPermissions", [])]

    return _problems(
        (
            len(groups) == 1 and groups[0]["GroupName"] == SERVER_NAME,
            f"the server does not have only the security group {SERVER_NAME}",
        ),
        (
            len(rules) == 1 and _is_https_from_anywhere(rules[0]),
            "the inbound rules are not exactly: TCP 443 from 0.0.0.0/0",
        ),
        (all(_tagged(g.get("Tags")) for g in groups), "the security group does not have the tag"),
    )


def check_address(aws, policies):
    """Checks that the server has a reserved address.

    Args:
        aws: The AWS account to read.
        policies: Not used.

    Returns:
        A list of problems.

    Raises:
        Missing: There is not exactly one server.
        ClientError, BotoCoreError: AWS could not be read.
    """
    addresses = aws.addresses(_server(aws)["InstanceId"])

    return _problems(
        (len(addresses) == 1, "the server does not have exactly one Elastic IP address"),
        (all(_tagged(a.get("Tags")) for a in addresses), "the address does not have the tag"),
    )


def check_agent(aws, policies):
    """Checks that AWS's agent is connected, so that the server can be opened.

    Args:
        aws: The AWS account to read.
        policies: Not used.

    Returns:
        A list of problems.

    Raises:
        Missing: There is not exactly one server.
        ClientError, BotoCoreError: AWS could not be read.
    """
    agent = aws.agent(_server(aws)["InstanceId"])

    return _problems(
        (agent.get("PingStatus") == "Online", "AWS's agent is not online"),
        (
            agent.get("PlatformName") == "Ubuntu" and agent.get("PlatformVersion") == UBUNTU_VERSION,
            f"the agent does not report Ubuntu {UBUNTU_VERSION}",
        ),
    )


def check_images(aws, policies):
    """Checks both image repositories: private, and only the newest images are kept.

    Args:
        aws: The AWS account to read.
        policies: Not used.

    Returns:
        A list of problems.

    Raises:
        ClientError: A repository does not exist, or AWS refused a call.
        BotoCoreError: AWS could not be reached.
    """
    problems = []
    for name in REPOSITORIES:
        repository = aws.repository(name)
        problems += _problems(
            (repository["imageTagMutability"] == "IMMUTABLE", f"{name}: tags are not immutable"),
            (
                repository["encryptionConfiguration"]["encryptionType"] == "AES256",
                f"{name}: encryption is not AES-256",
            ),
            (aws.repository_policy(name) is None, f"{name}: a policy gives others access"),
            (
                _tagged(aws.repository_tags(repository["repositoryArn"])),
                f"{name}: it does not have the tag",
            ),
            (
                _keeps_newest_images(aws.lifecycle_policy(name)),
                f"{name}: there is no rule that keeps exactly the newest {KEPT_IMAGES} images",
            ),
        )
    return problems


def check_role(aws, policies):
    """Checks that the server's role allows what the guide says and no more.

    Args:
        aws: The AWS account to read.
        policies: The expected policies. "server" is the inline policy the role must have.

    Returns:
        A list of problems.

    Raises:
        ClientError: The role does not exist, or AWS refused a call.
        BotoCoreError: AWS could not be reached.
    """
    role = aws.role(SERVER_NAME)
    names = aws.inline_policies(SERVER_NAME)
    policy_matches = names == [SERVER_NAME] and (
        aws.inline_policy(SERVER_NAME, SERVER_NAME) == policies["server"]
    )

    return _problems(
        (_only_ec2_may_use(role["AssumeRolePolicyDocument"]), "not only EC2 may use the role"),
        (
            aws.attached_policies(SERVER_NAME) == [AGENT_POLICY],
            "the attached policies are not exactly AmazonSSMManagedInstanceCore",
        ),
        (policy_matches, "the inline policy differs from infra/server-role-policy.json"),
        (_tagged(role.get("Tags")), "the role does not have the tag"),
    )


def check_release_role(aws, policies):
    """Checks that only our releases can sign in, and can only store images.

    Args:
        aws: The AWS account to read.
        policies: The expected policies. "release" is the role's inline policy, and
            "release_trust" says who may use the role.

    Returns:
        A list of problems.

    Raises:
        ClientError: The role or the identity provider does not exist, or AWS
            refused a call.
        BotoCoreError: AWS could not be reached.
    """
    return _github_role_problems(aws, policies, RELEASE_ROLE, "release")


def check_deploy_document(aws, policies):
    """Checks the only command GitHub may run on the server.

    Args:
        aws: The AWS account to read.
        policies: The expected policies. "deploy_document" is the document's content.

    Returns:
        A list of problems.

    Raises:
        ClientError: The document does not exist, or AWS refused a call.
        BotoCoreError: AWS could not be reached.
        ValueError: The document is not JSON.
    """
    return _problems(
        (
            json.loads(aws.document(DEPLOY_DOCUMENT)) == policies["deploy_document"],
            "its default version differs from infra/deploy-document.json",
        ),
        (_tagged(aws.document_tags(DEPLOY_DOCUMENT)), "the document does not have the tag"),
    )


def check_deploy_role(aws, policies):
    """Checks that only our Deploy workflow can sign in, and can only deploy.

    Args:
        aws: The AWS account to read.
        policies: The expected policies. "deploy" is the role's inline policy, and
            "deploy_trust" says who may use the role.

    Returns:
        A list of problems.

    Raises:
        ClientError: The role or the identity provider does not exist, or AWS
            refused a call.
        BotoCoreError: AWS could not be reached.
    """
    return _github_role_problems(aws, policies, DEPLOY_ROLE, "deploy")


def check_budget(aws, policies):
    """Checks the budget and its three email alerts.

    Args:
        aws: The AWS account to read.
        policies: Not used.

    Returns:
        A list of problems.

    Raises:
        ClientError: The budget does not exist, or AWS refused a call.
        BotoCoreError: AWS could not be reached.
    """
    budget = aws.budget(BUDGET_NAME)
    limit = budget.get("BudgetLimit", {})
    emailed = {
        notification["Threshold"]
        for notification, has_email in aws.budget_alerts(BUDGET_NAME)
        if has_email
        and notification["NotificationType"] == "ACTUAL"
        and notification["ComparisonOperator"] == "GREATER_THAN"
        and notification.get("ThresholdType", "PERCENTAGE") == "PERCENTAGE"
    }

    return _problems(
        (budget["BudgetType"] == "COST", "it is not a cost budget"),
        (budget["TimeUnit"] == "MONTHLY", "the period is not monthly"),
        (
            limit.get("Unit") == "USD" and float(limit.get("Amount", 0)) == BUDGET_USD,
            f"the amount is not ${BUDGET_USD}",
        ),
        (
            not budget.get("CostFilters") and not budget.get("FilterExpression"),
            "the budget has filters, so it does not count everything",
        ),
        *[
            (percentage in emailed, f"there is no email alert at {percentage}% of actual cost")
            for percentage in ALERT_PERCENTAGES
        ],
    )


def check_backup_bucket(aws, policies):
    """Checks where the backups are kept: private, encrypted and deleted in time (SEC-3).

    Args:
        aws: The AWS account to read.
        policies: Not used.

    Returns:
        A list of problems.

    Raises:
        ClientError: The bucket does not exist, or AWS refused a call.
        BotoCoreError: AWS could not be reached.
    """
    bucket = aws.backup_bucket()
    blocked = aws.public_access_block(bucket)

    return _problems(
        (len(blocked) == 4 and all(blocked.values()), "not all public access is blocked"),
        (aws.bucket_encryption(bucket) == "AES256", "the default encryption is not SSE-S3"),
        (aws.bucket_versioning(bucket) is None, "versioning is or was on, so old copies stay"),
        (aws.bucket_policy(bucket) is None, "it has a bucket policy, which can give others access"),
        (
            _deletes_old_backups(aws.bucket_lifecycle(bucket)),
            f"there is not exactly one rule that deletes every file after {KEPT_BACKUP_DAYS} days",
        ),
        (_tagged(aws.bucket_tags(bucket)), "the bucket does not have the tag"),
    )


def check_backup_alarm(aws, policies):
    """Checks the alarm that sends an email when a backup is missing.

    Args:
        aws: The AWS account to read.
        policies: Not used.

    Returns:
        A list of problems.

    Raises:
        Missing: There is no alarm with that name.
        ClientError, BotoCoreError: AWS could not be read.
    """
    alarm = aws.alarm(BACKUP_ALARM)
    if alarm is None:
        raise Missing(f"there is no alarm {BACKUP_ALARM}")
    expected = ("BackupsStored", "Sum", "LessThanThreshold", 1, 3600, ALARM_HOURS, "breaching")

    return _alarm_problems(aws, alarm, expected)


def check_logs(aws, policies):
    """Checks where the containers' logs are kept, and that errors are counted (SEC-6).

    Args:
        aws: The AWS account to read.
        policies: Not used.

    Returns:
        A list of problems.

    Raises:
        Missing: There is no log group with that name.
        ClientError, BotoCoreError: AWS could not be read.
    """
    group = aws.log_group(LOG_GROUP)
    if group is None:
        raise Missing(f"there is no log group {LOG_GROUP}")
    counted = [
        (
            found.get("filterName"),
            found.get("filterPattern"),
            [
                (to.get("metricNamespace"), to.get("metricName"), to.get("metricValue"))
                for to in found.get("metricTransformations", [])
            ],
        )
        for found in aws.metric_filters(LOG_GROUP)
    ]

    return _problems(
        (
            group.get("retentionInDays") == KEPT_LOG_DAYS,
            f"the logs are not kept for exactly {KEPT_LOG_DAYS} days",
        ),
        (
            counted == [(ERROR_FILTER, ERROR_PATTERN, [(NAMESPACE, ERROR_METRIC, "1")])],
            f"its only metric filter is not {ERROR_FILTER}, which counts {ERROR_PATTERN} "
            f"as 1 of {NAMESPACE}'s {ERROR_METRIC}",
        ),
        (
            aws.log_group_tags(group["arn"]).get(TAG_KEY) == TAG_VALUE,
            "the log group does not have the tag",
        ),
    )


def check_server_alarms(aws, policies):
    """Checks the alarms for a server that is down, a full disk and repeated errors.

    Args:
        aws: The AWS account to read.
        policies: Not used.

    Returns:
        A list of problems, each starting with the alarm's name.

    Raises:
        ClientError, BotoCoreError: AWS could not be read.
    """
    problems = []
    for name, expected in SERVER_ALARMS.items():
        alarm = aws.alarm(name)
        if alarm is None:
            problems.append(f"there is no alarm {name}")
        else:
            problems += [f"{name}: {found}" for found in _alarm_problems(aws, alarm, expected)]
    return problems


# The order of the setup guide, so that the first failure is the first thing to fix.
CHECKS = (
    ("Budget alerts", check_budget),
    ("Image storage", check_images),
    ("Server's role", check_role),
    ("Firewall", check_firewall),
    ("Server", check_server),
    ("Disk", check_disk),
    ("Reserved address", check_address),
    ("AWS agent", check_agent),
    ("GitHub's role for releases", check_release_role),
    ("Deploy document", check_deploy_document),
    ("GitHub's role for deployments", check_deploy_role),
    ("Backup bucket", check_backup_bucket),
    ("Backup alarm", check_backup_alarm),
    ("Logs", check_logs),
    ("Server alarms", check_server_alarms),
)


def _github_role_problems(aws, policies, role_name, kind):
    """Checks a role that a GitHub workflow signs in to.

    Args:
        aws: The AWS account to read.
        policies: The expected policies, with the keys kind and f"{kind}_trust".
        role_name: The role, whose one inline policy has the same name.
        kind: "release" or "deploy".

    Returns:
        A list of problems.

    Raises:
        ClientError: The role or the identity provider does not exist, or AWS
            refused a call.
        BotoCoreError: AWS could not be reached.
    """
    role = aws.role(role_name)
    trust = role["AssumeRolePolicyDocument"]
    names = aws.inline_policies(role_name)
    policy_matches = names == [role_name] and (
        aws.inline_policy(role_name, role_name) == policies[kind]
    )
    provider = _github_provider(trust)
    trust_matches = provider is not None and (
        _conditions(trust) == _conditions(policies[f"{kind}_trust"])
    )

    return _problems(
        (trust_matches, f"the trust policy differs from infra/github-{kind}-trust-policy.json"),
        (aws.attached_policies(role_name) == [], "it has attached policies"),
        (policy_matches, f"the inline policy differs from infra/github-{kind}-role-policy.json"),
        # Without our trust policy there is no provider to read, and that is reported above.
        (
            provider is None or AWS_AUDIENCE in aws.oidc_audiences(provider),
            f"GitHub's identity provider does not have the audience {AWS_AUDIENCE}",
        ),
        (_tagged(role.get("Tags")), "the role does not have the tag"),
    )


def _alarm_problems(aws, alarm, expected):
    """Compares an alarm with what the guide says, and checks that it sends an email.

    Args:
        aws: The AWS account to read.
        alarm: The alarm as CloudWatch describes it.
        expected: The number it watches, the statistic, the comparison, the threshold,
            the seconds of one period, the periods in a row and the treatment of
            missing data.

    Returns:
        A list of problems.

    Raises:
        ClientError, BotoCoreError: AWS could not be read.
    """
    metric, statistic, comparison, threshold, seconds, periods, missing = expected
    actions = alarm.get("AlarmActions", [])
    length = "1 hour" if seconds == 3600 else f"{seconds // 60} minutes"

    return _problems(
        (
            alarm.get("Namespace") == NAMESPACE
            and alarm.get("MetricName") == metric
            and not alarm.get("Dimensions"),
            f"it does not watch {NAMESPACE}'s {metric} without dimensions",
        ),
        (
            alarm.get("Statistic") == statistic
            and alarm.get("ComparisonOperator") == comparison
            and alarm.get("Threshold") == threshold,
            f"the condition is not: {statistic} {COMPARISONS[comparison]} {threshold}",
        ),
        (
            alarm.get("Period") == seconds
            and alarm.get("EvaluationPeriods") == periods
            and alarm.get("DatapointsToAlarm", periods) == periods,
            f"it is not {periods} out of {periods} periods of {length}",
        ),
        (
            alarm.get("TreatMissingData") == missing,
            f"missing data is not treated as {'bad' if missing == 'breaching' else 'good'}",
        ),
        (
            alarm.get("ActionsEnabled") is True
            and len(actions) == 1
            and actions[0].endswith(f":{ALERT_TOPIC}"),
            f"its only action is not an email through {ALERT_TOPIC}, switched on",
        ),
        (_tagged(aws.alarm_tags(alarm["AlarmArn"])), "the alarm does not have the tag"),
    )


def _server(aws):
    """Finds our one server.

    Args:
        aws: The AWS account to read.

    Returns:
        The instance as EC2 describes it.

    Raises:
        Missing: There is no server with our tag, or more than one.
        ClientError, BotoCoreError: AWS could not be read.
    """
    servers = aws.servers()
    if len(servers) != 1:
        raise Missing(f"expected exactly one server with the tag {TAG_KEY} = {TAG_VALUE} in Mumbai")
    return servers[0]


def _problems(*rules):
    """Collects the messages of the rules that do not hold.

    Args:
        rules: Pairs of (whether the rule holds, what to say if it does not).

    Returns:
        A list of messages.

    Raises:
        Nothing.
    """
    return [message for holds, message in rules if not holds]


def _tagged(tags):
    """Tells whether a resource has our tag.

    Args:
        tags: AWS's list of {"Key": ..., "Value": ...} tags, or None.

    Returns:
        True if the tag is there.

    Raises:
        Nothing.
    """
    return {"Key": TAG_KEY, "Value": TAG_VALUE} in (tags or [])


def _is_https_from_anywhere(rule):
    """Tells whether a firewall rule is exactly TCP 443 from any IPv4 address.

    Args:
        rule: One entry of a security group's IpPermissions.

    Returns:
        True if the rule opens that and nothing else.

    Raises:
        Nothing.
    """
    return (
        rule.get("IpProtocol") == "tcp"
        and rule.get("FromPort") == 443
        and rule.get("ToPort") == 443
        and [entry.get("CidrIp") for entry in rule.get("IpRanges", [])] == ["0.0.0.0/0"]
        and not rule.get("Ipv6Ranges")
        and not rule.get("PrefixListIds")
        and not rule.get("UserIdGroupPairs")
    )


def _github_provider(trust_policy):
    """Finds GitHub's identity provider in a trust policy that lets only it sign in.

    Args:
        trust_policy: The role's AssumeRolePolicyDocument.

    Returns:
        The provider's ARN, or None if the policy has not exactly one statement that
        allows signing in through GitHub's provider and nothing else.

    Raises:
        Nothing.
    """
    statements = trust_policy.get("Statement", [])
    if len(statements) != 1:
        return None
    statement = statements[0]
    principal = statement.get("Principal", {})
    if not (
        statement.get("Effect") == "Allow"
        and statement.get("Action") == "sts:AssumeRoleWithWebIdentity"
        and list(principal) == ["Federated"]
        and str(principal["Federated"]).endswith(GITHUB_PROVIDER)
    ):
        return None
    return principal["Federated"]


def _conditions(trust_policy):
    """Makes a trust policy's conditions comparable.

    AWS may write one value as text or as a list, and a list in any order.

    Args:
        trust_policy: A trust policy with one statement.

    Returns:
        A dict of operators, each with a dict of keys and their sets of values.

    Raises:
        KeyError, IndexError: The policy has no statement.
    """
    return {
        operator: {
            key: set(value) if isinstance(value, list) else {value}
            for key, value in values.items()
        }
        for operator, values in trust_policy["Statement"][0].get("Condition", {}).items()
    }


def _keeps_newest_images(policy_text):
    """Tells whether a lifecycle policy removes all but the newest images.

    The rule's number and description are not compared, because they change nothing.

    Args:
        policy_text: The policy as JSON text, or None if there is none.

    Returns:
        True if its only rule expires every image beyond the newest KEPT_IMAGES.

    Raises:
        ValueError: The text is not JSON.
    """
    found = json.loads(policy_text).get("rules", []) if policy_text else []
    if len(found) != 1:
        return False
    selection = found[0].get("selection", {})
    return (
        selection.get("tagStatus") == "any"
        and selection.get("countType") == "imageCountMoreThan"
        and selection.get("countNumber") == KEPT_IMAGES
        and found[0].get("action", {}).get("type") == "expire"
    )


def _deletes_old_backups(lifecycle_rules):
    """Tells whether the only rule of a bucket deletes every file in time.

    The rule's name is not compared, because it changes nothing.

    Args:
        lifecycle_rules: The bucket's lifecycle rules.

    Returns:
        True if there is one enabled rule, for all files, that only expires them
        after KEPT_BACKUP_DAYS days.

    Raises:
        Nothing.
    """
    if len(lifecycle_rules) != 1:
        return False
    rule = lifecycle_rules[0]
    return (
        rule.get("Status") == "Enabled"
        and rule.get("Filter", {}) in ({}, {"Prefix": ""})
        and not rule.get("Prefix")
        and rule.get("Expiration") == {"Days": KEPT_BACKUP_DAYS}
    )


def _only_ec2_may_use(trust_policy):
    """Tells whether a role's trust policy lets only EC2 use the role.

    AWS writes single values either as text or as a list with one entry.

    Args:
        trust_policy: The role's AssumeRolePolicyDocument.

    Returns:
        True if EC2 is the only one.

    Raises:
        Nothing.
    """
    statements = trust_policy.get("Statement", [])
    if len(statements) != 1:
        return False
    statement = statements[0]
    principal = statement.get("Principal", {})
    return (
        statement.get("Effect") == "Allow"
        and list(principal) == ["Service"]
        and principal["Service"] in ("ec2.amazonaws.com", ["ec2.amazonaws.com"])
        and statement.get("Action") in ("sts:AssumeRole", ["sts:AssumeRole"])
    )
