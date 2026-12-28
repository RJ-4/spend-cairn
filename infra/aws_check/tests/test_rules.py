"""Each rule passes for a correct account and fails when its one thing is wrong."""

import pytest

import rules
import samples
from fake_aws import FakeAws


def problems(check, aws):
    """Runs one check against the expected policies.

    Args:
        check: A check function from rules.
        aws: The account.

    Returns:
        The problems.

    Raises:
        rules.Missing: The check cannot look at anything.
    """
    return check(aws, samples.policies())


@pytest.mark.parametrize("name, check", rules.CHECKS)
def test_account_set_up_as_the_guide_says_passes(name, check):
    """A correct account has no problem in any check.

    Args:
        name: The check's name.
        check: The check.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    assert problems(check, FakeAws()) == []


def change(path, value):
    """Makes a function that sets one value in a fake account.

    Args:
        path: The attribute's name, followed by keys and indexes.
        value: The new value.

    Returns:
        A function that changes the account given to it.

    Raises:
        Nothing.
    """

    def apply(aws):
        """Sets the value.

        Args:
            aws: The account to change.

        Returns:
            None.

        Raises:
            KeyError, IndexError: The path does not exist.
        """
        if len(path) == 1:
            setattr(aws, path[0], value)
            return
        target = getattr(aws, path[0])
        for key in path[1:-1]:
            target = target[key]
        target[path[-1]] = value

    return apply


SERVER = ("server_list", 0)
RULE = ("groups", 0, "IpPermissions", 0)
DOWN = ("server_alarm_data", "spend-cairn-server-down")
DISK = ("server_alarm_data", "spend-cairn-disk-full")
ERRORS = ("server_alarm_data", "spend-cairn-errors")
API = ("repositories", "spend-cairn-api")
KEPT = ("lifecycle_by_repository", "spend-cairn-api")
TRUST = ("release_role_data", "AssumeRolePolicyDocument", "Statement", 0)
SUBJECT = "token.actions.githubusercontent.com:sub"


@pytest.mark.parametrize(
    "check, path, value, expected",
    [
        (rules.check_server, (*SERVER, "State"), {"Name": "stopped"}, "not running"),
        (rules.check_server, (*SERVER, "InstanceType"), "t4g.medium", "type is not"),
        (rules.check_server, ("image_data", "OwnerId"), "999999999999", "image is not"),
        (rules.check_server, ("image_data", "Name"), "ubuntu-noble-24.04", "image is not"),
        (rules.check_server, (*SERVER, "KeyName"), "my-key", "SSH key"),
        (rules.check_server, (*SERVER, "MetadataOptions", "HttpTokens"), "optional", "version 2"),
        (rules.check_server, (*SERVER, "MetadataOptions", "HttpPutResponseHopLimit"), 2, "hop"),
        (rules.check_server, (*SERVER, "IamInstanceProfile"), {}, "role"),
        (rules.check_server, ("attributes", "disableApiTermination"), False, "protection"),
        (
            rules.check_server,
            ("attributes", "instanceInitiatedShutdownBehavior"),
            "terminate",
            "shutting down",
        ),
        (rules.check_server, (*SERVER, "Monitoring"), {"State": "enabled"}, "monitoring"),
        (rules.check_server, ("credits",), "unlimited", "credits"),
        (rules.check_disk, ("volume_list", 0, "Encrypted"), False, "not encrypted"),
        (rules.check_disk, ("volume_list", 0, "Size"), 8, "20 GiB"),
        (rules.check_disk, ("volume_list", 0, "VolumeType"), "gp2", "gp3"),
        (rules.check_disk, ("volume_list", 0, "Tags"), [], "tag"),
        (
            rules.check_disk,
            (*SERVER, "BlockDeviceMappings", 0, "Ebs", "DeleteOnTermination"),
            False,
            "stays",
        ),
        (rules.check_firewall, (*RULE, "FromPort"), 22, "inbound rules"),
        (rules.check_firewall, (*RULE, "ToPort"), 8443, "inbound rules"),
        (rules.check_firewall, (*RULE, "IpProtocol"), "-1", "inbound rules"),
        (rules.check_firewall, (*RULE, "IpRanges"), [{"CidrIp": "10.0.0.0/8"}], "inbound rules"),
        (rules.check_firewall, (*RULE, "Ipv6Ranges"), [{"CidrIpv6": "::/0"}], "inbound rules"),
        (rules.check_firewall, ("groups", 0, "IpPermissions"), [], "inbound rules"),
        (rules.check_firewall, ("groups", 0, "GroupName"), "default", "security group"),
        (rules.check_firewall, ("groups", 0, "Tags"), [], "tag"),
        (rules.check_address, ("address_list",), [], "Elastic IP"),
        (rules.check_address, ("address_list", 0, "Tags"), [], "tag"),
        (rules.check_agent, ("agent_data", "PingStatus"), "ConnectionLost", "not online"),
        (rules.check_agent, ("agent_data", "PlatformVersion"), "24.04", "26.04"),
        (rules.check_images, (*API, "imageTagMutability"), "MUTABLE", "immutable"),
        (rules.check_images, (*API, "encryptionConfiguration"), {"encryptionType": "KMS"}, "AES"),
        (rules.check_images, ("policies_by_repository", "spend-cairn-api"), "{}", "others access"),
        (rules.check_images, ("tags_by_repository", "spend-cairn-ai"), [], "tag"),
        (rules.check_images, KEPT, None, "newest 5"),
        (rules.check_images, KEPT, samples.lifecycle_policy(samples.lifecycle_rule(10)), "newest 5"),
        (
            rules.check_images,
            KEPT,
            samples.lifecycle_policy(samples.lifecycle_rule(tag_status="untagged")),
            "newest 5",
        ),
        (
            rules.check_images,
            KEPT,
            samples.lifecycle_policy(samples.lifecycle_rule(action="transition")),
            "newest 5",
        ),
        (
            rules.check_images,
            KEPT,
            samples.lifecycle_policy(samples.lifecycle_rule(), samples.lifecycle_rule(1)),
            "newest 5",
        ),
        (
            rules.check_role,
            ("attached",),
            [
                "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore",
                "arn:aws:iam::aws:policy/AdministratorAccess",
            ],
            "attached policies",
        ),
        (rules.check_role, ("inline", "extra"), {}, "inline policy"),
        (
            rules.check_role,
            ("inline", "spend-cairn-server", "Statement", 2, "Resource"),
            "*",
            "inline policy",
        ),
        (
            rules.check_role,
            ("role_data", "AssumeRolePolicyDocument", "Statement", 0, "Principal"),
            {"AWS": "*"},
            "only EC2",
        ),
        (
            rules.check_role,
            ("role_data", "AssumeRolePolicyDocument", "Statement"),
            [],
            "only EC2",
        ),
        (rules.check_role, ("role_data", "Tags"), [], "tag"),
        (rules.check_release_role, ("release_attached",), [rules.AGENT_POLICY], "attached"),
        (rules.check_release_role, ("release_inline", "extra"), {}, "inline policy"),
        (
            rules.check_release_role,
            ("release_inline", "spend-cairn-release", "Statement", 1, "Resource"),
            "*",
            "inline policy",
        ),
        (
            rules.check_release_role,
            (*TRUST, "Condition"),
            {"StringLike": {SUBJECT: "repo:RJ-4*"}},
            "trust policy",
        ),
        (
            rules.check_release_role,
            (*TRUST, "Condition", "StringEquals", SUBJECT),
            "repo:someone@1/other@2:ref:refs/heads/main",
            "trust policy",
        ),
        (rules.check_release_role, (*TRUST, "Principal"), {"AWS": "*"}, "trust policy"),
        (rules.check_release_role, (*TRUST, "Action"), "sts:AssumeRole", "trust policy"),
        (rules.check_release_role, TRUST[:-1], [], "trust policy"),
        (rules.check_release_role, ("audiences",), [], "audience"),
        (rules.check_release_role, ("release_role_data", "Tags"), [], "tag"),
        (rules.check_deploy_document, ("document_data", "parameters"), {}, "differs"),
        (
            rules.check_deploy_document,
            ("document_data", "mainSteps", 0, "inputs", "runCommand"),
            ["{{ commit }}"],
            "differs",
        ),
        (rules.check_deploy_document, ("document_tag_list",), [], "tag"),
        (rules.check_deploy_role, ("deploy_attached",), [rules.AGENT_POLICY], "attached"),
        (
            rules.check_deploy_role,
            ("deploy_inline", "spend-cairn-deploy", "Statement", 0, "Resource"),
            "*",
            "inline policy",
        ),
        (
            rules.check_deploy_role,
            ("deploy_role_data", "AssumeRolePolicyDocument", "Statement", 0, "Condition"),
            {"StringLike": {SUBJECT: "repo:RJ-4*"}},
            "trust policy",
        ),
        (rules.check_deploy_role, ("audiences",), [], "audience"),
        (rules.check_deploy_role, ("deploy_role_data", "Tags"), [], "tag"),
        (rules.check_budget, ("budget_data", "BudgetType"), "USAGE", "cost budget"),
        (rules.check_budget, ("budget_data", "TimeUnit"), "ANNUALLY", "monthly"),
        (rules.check_budget, ("budget_data", "BudgetLimit", "Amount"), "100", "$29"),
        (rules.check_budget, ("budget_data", "CostFilters"), {"Service": ["EC2"]}, "filters"),
        (rules.check_budget, ("alerts", 0), (samples.notification(60), True), "50%"),
        (rules.check_budget, ("alerts", 1), (samples.notification(80), False), "80%"),
        (rules.check_budget, ("alerts", 2, 0), None, "100%"),
        (rules.check_backup_bucket, ("blocked",), {}, "public access"),
        (rules.check_backup_bucket, ("blocked", "BlockPublicPolicy"), False, "public access"),
        (rules.check_backup_bucket, ("encryption",), "aws:kms", "SSE-S3"),
        (rules.check_backup_bucket, ("versioning",), "Suspended", "versioning"),
        (rules.check_backup_bucket, ("backup_policy",), "{}", "bucket policy"),
        (rules.check_backup_bucket, ("backup_lifecycle",), [], "7 days"),
        (rules.check_backup_bucket, ("backup_lifecycle", 0, "Status"), "Disabled", "7 days"),
        (rules.check_backup_bucket, ("backup_lifecycle", 0, "Expiration"), {"Days": 30}, "7 days"),
        (rules.check_backup_bucket, ("backup_lifecycle", 0, "Filter"), {"Prefix": "a/"}, "7 days"),
        (rules.check_backup_bucket, ("backup_tags",), [], "tag"),
        (rules.check_backup_alarm, ("alarm_data", "MetricName"), "Other", "BackupsStored"),
        (rules.check_backup_alarm, ("alarm_data", "Threshold"), 0.0, "lower than 1"),
        (rules.check_backup_alarm, ("alarm_data", "EvaluationPeriods"), 48, "26 out of 26"),
        (rules.check_backup_alarm, ("alarm_data", "DatapointsToAlarm"), 1, "26 out of 26"),
        (rules.check_backup_alarm, ("alarm_data", "TreatMissingData"), "missing", "missing data"),
        (rules.check_backup_alarm, ("alarm_data", "ActionsEnabled"), False, "only action"),
        (rules.check_backup_alarm, ("alarm_data", "AlarmActions"), [], "only action"),
        (rules.check_backup_alarm, ("alarm_tag_list",), [], "tag"),
        (rules.check_logs, ("log_group_data", "retentionInDays"), 90, "30 days"),
        (rules.check_logs, ("filter_list",), [], "metric filter"),
        (rules.check_logs, ("filter_list", 0, "filterPattern"), "ERROR", "metric filter"),
        (
            rules.check_logs,
            ("filter_list", 0, "metricTransformations", 0, "metricName"),
            "Other",
            "metric filter",
        ),
        (rules.check_logs, ("log_group_tag_dict",), {}, "tag"),
        (
            rules.check_server_alarms,
            (*DOWN, "MetricName"),
            "StatusCheckFailed",
            "spend-cairn-server-down: it does not watch",
        ),
        (rules.check_server_alarms, (*DOWN, "EvaluationPeriods"), 30, "3 out of 3"),
        (rules.check_server_alarms, (*DOWN, "TreatMissingData"), "ignore", "as bad"),
        (rules.check_server_alarms, (*DISK, "Threshold"), 99.0, "greater than 80"),
        (rules.check_server_alarms, (*DISK, "TreatMissingData"), "breaching", "as good"),
        (rules.check_server_alarms, (*ERRORS, "Threshold"), 500.0, "at least 5"),
        (rules.check_server_alarms, (*ERRORS, "AlarmActions"), [], "spend-cairn-errors: its only"),
        (
            rules.check_server_alarms,
            ("server_alarm_tags", "spend-cairn-disk-full"),
            [],
            "spend-cairn-disk-full: the alarm does not have the tag",
        ),
    ],
)
def test_sec4_sec5_one_wrong_setting_is_reported(check, path, value, expected):
    """Changing one setting makes its check report exactly that.

    Args:
        check: The check.
        path: Where the value is in the fake account.
        value: The wrong value.
        expected: Words the problem must contain.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws = FakeAws()
    if path == ("alerts", 2, 0):
        # A pair cannot be changed in place, so the alert is removed.
        del aws.alerts[2]
    else:
        change(path, value)(aws)

    found = problems(check, aws)

    assert len(found) == 1, found
    assert expected in found[0]


def test_forecast_alert_does_not_count_as_an_alert_on_actual_cost():
    """An alert on forecast cost does not replace one on actual cost.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws = FakeAws()
    aws.alerts[0][0]["NotificationType"] = "FORECASTED"

    assert problems(rules.check_budget, aws) == ["there is no email alert at 50% of actual cost"]


@pytest.mark.parametrize("count", [0, 2])
def test_no_server_or_two_servers_is_reported(count):
    """The server checks stop unless there is exactly one server.

    Args:
        count: How many servers there are.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws = FakeAws()
    aws.server_list = [samples.server() for _ in range(count)]

    with pytest.raises(rules.Missing, match="exactly one server"):
        problems(rules.check_server, aws)


@pytest.mark.parametrize(
    "check, field, expected",
    [
        (rules.check_disk, "BlockDeviceMappings", "no disk"),
        (rules.check_firewall, "SecurityGroups", "no security group"),
    ],
)
def test_server_without_a_disk_or_firewall_is_reported(check, field, expected):
    """A missing part is reported, and AWS is not asked about an empty list.

    Args:
        check: The check.
        field: The part to empty.
        expected: Words of the message.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws = FakeAws()
    aws.server_list[0][field] = []

    with pytest.raises(rules.Missing, match=expected):
        problems(check, aws)


def test_sec4_sec5_order_of_the_trusted_branches_does_not_matter():
    """AWS may return the same values in another order.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws = FakeAws()
    statement = aws.release_role_data["AssumeRolePolicyDocument"]["Statement"][0]
    statement["Condition"]["StringEquals"][SUBJECT].reverse()

    assert problems(rules.check_release_role, aws) == []


def test_only_the_main_branches_of_the_two_services_may_release():
    """The trust policy file names both main branches, without any wildcard.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    condition = samples.policies()["release_trust"]["Statement"][0]["Condition"]

    assert list(condition) == ["StringEquals"]
    subjects = condition["StringEquals"][SUBJECT]
    assert [s.split("/")[1].split("@")[0] for s in subjects] == list(rules.REPOSITORIES)
    for subject in subjects:
        assert subject.endswith(":ref:refs/heads/main") and "*" not in subject


def test_sec5_only_the_main_branch_of_spend_cairn_may_deploy():
    """The trust policy file names one branch of one repository, without any wildcard.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    condition = samples.policies()["deploy_trust"]["Statement"][0]["Condition"]

    assert list(condition) == ["StringEquals"]
    subject = condition["StringEquals"][SUBJECT]
    assert subject.split("/")[1].split("@")[0] == "spend-cairn"
    assert subject.endswith(":ref:refs/heads/main") and "*" not in subject


def test_sec5_the_deploy_role_may_only_send_our_document_to_our_server():
    """No other document can be named, and only a server with our tag is reached.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    statements = samples.deploy_policy()["Statement"]
    send = [s for s in statements if "ssm:SendCommand" in s["Action"]]

    assert [s["Resource"] for s in send] == [
        f"arn:aws:ssm:ap-south-1:*:document/{rules.DEPLOY_DOCUMENT}",
        "arn:aws:ec2:ap-south-1:*:instance/*",
    ]
    assert send[1]["Condition"] == {"StringEquals": {"ssm:resourceTag/project": "spend-cairn"}}
    others = [s for s in statements if s not in send]
    assert [s["Action"] for s in others] == [
        ["ssm:GetCommandInvocation", "ssm:ListCommandInvocations"]
    ]


def test_sec5_the_deploy_document_accepts_only_a_commit_id():
    """Its one parameter cannot carry a command.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    parameters = samples.deploy_document()["parameters"]

    assert list(parameters) == ["commit"]
    assert parameters["commit"]["allowedPattern"] == "^[0-9a-f]{40}$"



def test_sec3_a_missing_alarm_is_reported():
    """Without the alarm the check says so instead of crashing.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws = FakeAws()
    aws.alarm_data = None

    with pytest.raises(rules.Missing, match="spend-cairn-backup-missing"):
        problems(rules.check_backup_alarm, aws)


def test_a_missing_log_group_is_reported():
    """Without the log group the check says so instead of crashing.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws = FakeAws()
    aws.log_group_data = None

    with pytest.raises(rules.Missing, match="/spend-cairn/containers"):
        problems(rules.check_logs, aws)


def test_every_missing_server_alarm_is_named():
    """One missing alarm does not hide another.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws = FakeAws()
    del aws.server_alarm_data["spend-cairn-server-down"]
    del aws.server_alarm_data["spend-cairn-errors"]

    assert problems(rules.check_server_alarms, aws) == [
        "there is no alarm spend-cairn-server-down",
        "there is no alarm spend-cairn-errors",
    ]


def test_sec6_the_server_may_only_add_lines_to_our_log_group():
    """No statement lets the server read or delete logs.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    statements = samples.policy()["Statement"]
    logs = [statement for statement in statements if "logs:" in str(statement["Action"])]

    assert [(statement["Action"], statement["Resource"]) for statement in logs] == [
        (
            ["logs:CreateLogStream", "logs:PutLogEvents"],
            "arn:aws:logs:ap-south-1:*:log-group:/spend-cairn/containers:*",
        )
    ]


def test_sec3_the_server_may_only_add_backups_to_its_own_accounts_bucket():
    """No statement lets the server read, replace or delete a backup.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    statements = samples.policy()["Statement"]
    s3 = [statement for statement in statements if "s3:" in str(statement["Action"])]

    assert [statement["Action"] for statement in s3] == ["s3:PutObject"]
    assert s3[0]["Condition"] == {
        "StringEquals": {"aws:ResourceAccount": "${aws:PrincipalAccount}"},
        "Null": {"s3:if-none-match": "false"},
    }
