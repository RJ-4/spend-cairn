"""The calls to AWS, answered by botocore's Stubber instead of AWS.

The Stubber rejects parameters and answers that do not fit the real API, so
these tests also show that the made-up data uses AWS's names and types.
"""

import json
from urllib.parse import quote

import boto3
import pytest
from botocore.exceptions import ClientError
from botocore.stub import ANY, Stubber

import check
import rules
import samples
from client import AwsAccount


@pytest.fixture
def stubbed():
    """Makes an AwsAccount whose clients answer from a list.

    Returns:
        The account and a dict of Stubbers, one for each service.

    Raises:
        BotoCoreError: A client cannot be created.
    """
    session = boto3.session.Session(aws_access_key_id="test", aws_secret_access_key="test")
    clients, stubbers = {}, {}

    class Session:
        """Hands out clients that have a Stubber."""

        def client(self, service, region_name):
            """Makes one stubbed client.

            Args:
                service: The AWS service.
                region_name: Its region.

            Returns:
                The client.

            Raises:
                BotoCoreError: The client cannot be created.
            """
            clients[service] = session.client(service, region_name=region_name)
            stubbers[service] = Stubber(clients[service])
            stubbers[service].activate()
            return clients[service]

    return AwsAccount(Session()), stubbers


def test_servers_asks_for_our_tag_and_reads_every_page(stubbed):
    """Terminated servers are not asked for, and both pages are read.

    Args:
        stubbed: The account and its Stubbers.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws, stubbers = stubbed
    filters = [
        {"Name": "tag:project", "Values": ["spend-cairn"]},
        {"Name": "instance-state-name", "Values": ["pending", "running", "stopping", "stopped"]},
    ]
    stubbers["ec2"].add_response(
        "describe_instances",
        {"Reservations": [{"Instances": [samples.server()]}], "NextToken": "more"},
        {"Filters": filters},
    )
    stubbers["ec2"].add_response(
        "describe_instances",
        {"Reservations": [{"Instances": [samples.server()]}]},
        {"Filters": filters, "NextToken": "more"},
    )

    assert aws.servers() == [samples.server(), samples.server()]


def test_server_parts_are_read(stubbed):
    """Each part of the server is taken from the right place in the answer.

    Args:
        stubbed: The account and its Stubbers.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws, stubbers = stubbed
    ec2 = stubbers["ec2"]
    server_id = samples.SERVER_ID
    ec2.add_response(
        "describe_images",
        {"Images": [samples.image()]},
        {"ImageIds": ["ami-1"], "IncludeDeprecated": True},
    )
    ec2.add_response(
        "describe_instance_attribute",
        {"DisableApiTermination": {"Value": True}},
        {"InstanceId": server_id, "Attribute": "disableApiTermination"},
    )
    ec2.add_response(
        "describe_instance_attribute",
        {"InstanceInitiatedShutdownBehavior": {"Value": "stop"}},
        {"InstanceId": server_id, "Attribute": "instanceInitiatedShutdownBehavior"},
    )
    ec2.add_response(
        "describe_instance_credit_specifications",
        {"InstanceCreditSpecifications": [{"InstanceId": server_id, "CpuCredits": "standard"}]},
        {"InstanceIds": [server_id]},
    )
    ec2.add_response("describe_volumes", {"Volumes": [samples.volume()]}, {"VolumeIds": ["vol-1"]})
    ec2.add_response(
        "describe_security_groups",
        {"SecurityGroups": [samples.security_group()]},
        {"GroupIds": ["sg-1"]},
    )
    ec2.add_response(
        "describe_addresses",
        {"Addresses": [samples.address()]},
        {"Filters": [{"Name": "instance-id", "Values": [server_id]}]},
    )
    stubbers["ssm"].add_response(
        "describe_instance_information",
        {"InstanceInformationList": [samples.agent()]},
        {"Filters": [{"Key": "InstanceIds", "Values": [server_id]}]},
    )

    assert aws.image("ami-1") == samples.image()
    assert aws.server_attribute(server_id, "disableApiTermination") is True
    assert aws.server_attribute(server_id, "instanceInitiatedShutdownBehavior") == "stop"
    assert aws.cpu_credits(server_id) == "standard"
    assert aws.volumes(["vol-1"]) == [samples.volume()]
    assert aws.security_groups(["sg-1"]) == [samples.security_group()]
    assert aws.addresses(server_id) == [samples.address()]
    assert aws.agent(server_id) == samples.agent()


def test_empty_answers_become_empty_values(stubbed):
    """A gone image, unknown credits and a silent agent do not crash.

    Args:
        stubbed: The account and its Stubbers.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws, stubbers = stubbed
    stubbers["ec2"].add_response("describe_images", {"Images": []})
    stubbers["ec2"].add_response(
        "describe_instance_credit_specifications", {"InstanceCreditSpecifications": []}
    )
    stubbers["ssm"].add_response("describe_instance_information", {"InstanceInformationList": []})

    assert aws.image("ami-1") == {}
    assert aws.cpu_credits(samples.SERVER_ID) is None
    assert aws.agent(samples.SERVER_ID) == {}


def test_repository_parts_are_read(stubbed):
    """A repository's settings and tags are read, and a missing policy means None.

    Args:
        stubbed: The account and its Stubbers.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws, stubbers = stubbed
    ecr = stubbers["ecr"]
    repository = samples.repository("spend-cairn-api")
    name = {"repositoryName": "spend-cairn-api"}
    ecr.add_response(
        "describe_repositories",
        {"repositories": [repository]},
        {"repositoryNames": ["spend-cairn-api"]},
    )
    ecr.add_response(
        "list_tags_for_resource",
        {"tags": samples.TAGS},
        {"resourceArn": repository["repositoryArn"]},
    )
    ecr.add_response("get_repository_policy", {"policyText": "{}"}, name)
    ecr.add_client_error(
        "get_repository_policy", "RepositoryPolicyNotFoundException", expected_params=name
    )
    ecr.add_client_error("get_repository_policy", "AccessDeniedException", expected_params=name)

    text = samples.lifecycle_policy()
    missing = "LifecyclePolicyNotFoundException"
    ecr.add_response("get_lifecycle_policy", {"lifecyclePolicyText": text}, name)
    ecr.add_client_error("get_lifecycle_policy", missing, expected_params=name)
    ecr.add_client_error("get_lifecycle_policy", "AccessDeniedException", expected_params=name)

    assert aws.repository("spend-cairn-api") == repository
    assert aws.repository_tags(repository["repositoryArn"]) == samples.TAGS
    assert aws.repository_policy("spend-cairn-api") == "{}"
    assert aws.repository_policy("spend-cairn-api") is None
    # Any other error must not look like "no policy".
    with pytest.raises(ClientError):
        aws.repository_policy("spend-cairn-api")
    assert aws.lifecycle_policy("spend-cairn-api") == text
    assert aws.lifecycle_policy("spend-cairn-api") is None
    with pytest.raises(ClientError):
        aws.lifecycle_policy("spend-cairn-api")


def test_role_and_its_policies_are_read(stubbed):
    """The role, both kinds of policy and the document are read.

    Args:
        stubbed: The account and its Stubbers.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws, stubbers = stubbed
    iam = stubbers["iam"]
    name = "spend-cairn-server"
    # AWS sends policy documents as URL-encoded text, and boto3 decodes them.
    trust_policy = samples.role()["AssumeRolePolicyDocument"]
    role = {**samples.role(), "AssumeRolePolicyDocument": quote(json.dumps(trust_policy))}
    iam.add_response("get_role", {"Role": role}, {"RoleName": name})
    arn = rules.AGENT_POLICY
    iam.add_response(
        "list_attached_role_policies",
        {"AttachedPolicies": [{"PolicyName": "core", "PolicyArn": arn}], "IsTruncated": False},
        {"RoleName": name},
    )
    iam.add_response(
        "list_role_policies", {"PolicyNames": [name], "IsTruncated": False}, {"RoleName": name}
    )
    iam.add_response(
        "get_role_policy",
        {"RoleName": name, "PolicyName": name, "PolicyDocument": quote(json.dumps(samples.policy()))},
        {"RoleName": name, "PolicyName": name},
    )

    assert aws.role(name)["AssumeRolePolicyDocument"] == trust_policy
    assert aws.attached_policies(name) == [arn]
    assert aws.inline_policies(name) == [name]
    assert aws.inline_policy(name, name) == samples.policy()


def test_deploy_document_and_its_tags_are_read(stubbed):
    """The default version is asked for, and its text and tags are returned.

    Args:
        stubbed: The account and its Stubbers.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws, stubbers = stubbed
    ssm = stubbers["ssm"]
    name = rules.DEPLOY_DOCUMENT
    content = json.dumps(samples.deploy_document())
    ssm.add_response(
        "get_document",
        {"Name": name, "Content": content},
        {"Name": name, "DocumentVersion": "$DEFAULT", "DocumentFormat": "JSON"},
    )
    ssm.add_response(
        "list_tags_for_resource",
        {"TagList": samples.TAGS},
        {"ResourceType": "Document", "ResourceId": name},
    )

    assert aws.document(name) == content
    assert aws.document_tags(name) == samples.TAGS


def test_identity_providers_audiences_are_read(stubbed):
    """The list of audiences is taken from the provider.

    Args:
        stubbed: The account and its Stubbers.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws, stubbers = stubbed
    arn = f"arn:aws:iam::{samples.ACCOUNT_ID}:oidc-provider/token.actions.githubusercontent.com"
    stubbers["iam"].add_response(
        "get_open_id_connect_provider",
        {"ClientIDList": ["sts.amazonaws.com"]},
        {"OpenIDConnectProviderArn": arn},
    )

    assert aws.oidc_audiences(arn) == ["sts.amazonaws.com"]


def test_backup_bucket_settings_are_read(stubbed):
    """Each setting is taken from the answer, and one never made reads as empty.

    Args:
        stubbed: The account and its Stubbers.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws, stubbers = stubbed
    s3 = stubbers["s3"]
    bucket = {"Bucket": samples.BUCKET}
    encryption = {"Rules": [{"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "AES256"}}]}
    stubbers["sts"].add_response("get_caller_identity", {"Account": samples.ACCOUNT_ID})
    s3.add_response(
        "get_public_access_block",
        {"PublicAccessBlockConfiguration": samples.public_access_block()},
        bucket,
    )
    s3.add_response(
        "get_bucket_encryption", {"ServerSideEncryptionConfiguration": encryption}, bucket
    )
    s3.add_response("get_bucket_versioning", {}, bucket)
    s3.add_response("get_bucket_policy", {"Policy": "{}"}, bucket)
    s3.add_response(
        "get_bucket_lifecycle_configuration",
        {"Rules": [samples.backup_lifecycle_rule()]},
        bucket,
    )
    s3.add_response("get_bucket_tagging", {"TagSet": samples.TAGS}, bucket)
    for operation, code in (
        ("get_public_access_block", "NoSuchPublicAccessBlockConfiguration"),
        ("get_bucket_policy", "NoSuchBucketPolicy"),
        ("get_bucket_lifecycle_configuration", "NoSuchLifecycleConfiguration"),
        ("get_bucket_tagging", "NoSuchTagSet"),
        ("get_bucket_policy", "AccessDenied"),
    ):
        s3.add_client_error(operation, code, expected_params=bucket)

    name = aws.backup_bucket()

    assert name == samples.BUCKET
    assert aws.public_access_block(name) == samples.public_access_block()
    assert aws.bucket_encryption(name) == "AES256"
    assert aws.bucket_versioning(name) is None
    assert aws.bucket_policy(name) == "{}"
    assert aws.bucket_lifecycle(name) == [samples.backup_lifecycle_rule()]
    assert aws.bucket_tags(name) == samples.TAGS
    assert aws.public_access_block(name) == {}
    assert aws.bucket_policy(name) is None
    assert aws.bucket_lifecycle(name) == []
    assert aws.bucket_tags(name) == []
    # Any other error must not look like "not set".
    with pytest.raises(ClientError):
        aws.bucket_policy(name)


def test_alarm_is_read_by_name(stubbed):
    """The one alarm is returned, and none reads as None.

    Args:
        stubbed: The account and its Stubbers.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws, stubbers = stubbed
    cloudwatch = stubbers["cloudwatch"]
    asked = {"AlarmNames": [rules.BACKUP_ALARM], "AlarmTypes": ["MetricAlarm"]}
    cloudwatch.add_response("describe_alarms", {"MetricAlarms": [samples.alarm()]}, asked)
    cloudwatch.add_response("describe_alarms", {"MetricAlarms": []}, asked)
    arn = samples.alarm()["AlarmArn"]
    cloudwatch.add_response("list_tags_for_resource", {"Tags": samples.TAGS}, {"ResourceARN": arn})

    assert aws.alarm(rules.BACKUP_ALARM) == samples.alarm()
    assert aws.alarm(rules.BACKUP_ALARM) is None
    assert aws.alarm_tags(arn) == samples.TAGS


def test_log_group_is_found_by_its_exact_name(stubbed):
    """A group whose name only starts the same is not ours.

    Args:
        stubbed: The account and its Stubbers.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws, stubbers = stubbed
    logs = stubbers["logs"]
    asked = {"logGroupNamePrefix": rules.LOG_GROUP}
    other = {**samples.log_group(), "logGroupName": f"{rules.LOG_GROUP}-old"}
    found = {"logGroups": [other, samples.log_group()]}
    logs.add_response("describe_log_groups", found, asked)
    logs.add_response("describe_log_groups", {"logGroups": [other]}, asked)

    assert aws.log_group(rules.LOG_GROUP) == samples.log_group()
    assert aws.log_group(rules.LOG_GROUP) is None


def test_log_group_tags_and_metric_filters_are_read(stubbed):
    """The tags are asked for without the ":*" at the end of the group's ARN.

    Args:
        stubbed: The account and its Stubbers.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws, stubbers = stubbed
    logs = stubbers["logs"]
    arn = samples.log_group()["arn"]
    tags = {"project": "spend-cairn"}
    logs.add_response("list_tags_for_resource", {"tags": tags}, {"resourceArn": arn[:-2]})
    logs.add_response(
        "describe_metric_filters",
        {"metricFilters": [samples.metric_filter()]},
        {"logGroupName": rules.LOG_GROUP},
    )

    assert aws.log_group_tags(arn) == tags
    assert aws.metric_filters(rules.LOG_GROUP) == [samples.metric_filter()]


def test_budget_alerts_say_only_whether_an_email_is_set(stubbed):
    """The email address is not passed on.

    Args:
        stubbed: The account and its Stubbers.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws, stubbers = stubbed
    identity = {"Account": samples.ACCOUNT_ID}
    budget_name = {"AccountId": samples.ACCOUNT_ID, "BudgetName": "spend-cairn-monthly"}
    notification = samples.notification(50)
    stubbers["sts"].add_response("get_caller_identity", identity)
    stubbers["budgets"].add_response("describe_budget", {"Budget": samples.budget()}, budget_name)
    stubbers["sts"].add_response("get_caller_identity", identity)
    stubbers["budgets"].add_response(
        "describe_notifications_for_budget", {"Notifications": [notification]}, budget_name
    )
    stubbers["budgets"].add_response(
        "describe_subscribers_for_notification",
        {"Subscribers": [{"SubscriptionType": "EMAIL", "Address": "someone@example.com"}]},
        {**budget_name, "Notification": ANY},
    )

    assert aws.budget("spend-cairn-monthly") == samples.budget()
    assert aws.budget_alerts("spend-cairn-monthly") == [(notification, True)]


def test_main_uses_the_policy_files_and_reports_refused_calls():
    """With every call refused, every check fails and the run ends with 1.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """

    class Refusing:
        """A session whose clients refuse every call."""

        def client(self, service, region_name):
            """Makes a client that only raises.

            Args:
                service: Not used.
                region_name: Not used.

            Returns:
                The client.

            Raises:
                Nothing.
            """
            return RefusingClient()

    class RefusingClient:
        """Raises the same error for any call."""

        def __getattr__(self, operation):
            """Gives a function that refuses.

            Args:
                operation: The call's name.

            Returns:
                The function.

            Raises:
                Nothing.
            """

            def refuse(*args, **kwargs):
                """Refuses.

                Args:
                    args: Not used.
                    kwargs: Not used.

                Returns:
                    Never returns.

                Raises:
                    ClientError: Always.
                """
                raise ClientError({"Error": {"Code": "UnauthorizedOperation"}}, operation)

            return refuse

    lines = []

    assert check.main(Refusing(), lines.append) == 1
    assert lines[-1] == "15 checks, 15 failed"
    assert "        AWS could not answer: UnauthorizedOperation" in lines
