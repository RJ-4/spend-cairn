"""A made-up AWS account that is set up as the guide says.

Each function returns a new copy, so that a test can change one thing.
test_client.py feeds the same data through botocore, which rejects names and
types that the real AWS API does not have.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

TAGS = [{"Key": "project", "Value": "spend-cairn"}]
ACCOUNT_ID = "111122223333"
SERVER_ID = "i-0123456789abcdef0"
BUCKET = f"spend-cairn-backups-{ACCOUNT_ID}-ap-south-1-an"


def server():
    """Makes the server's description.

    Returns:
        An EC2 instance.

    Raises:
        Nothing.
    """
    return {
        "InstanceId": SERVER_ID,
        "ImageId": "ami-0123456789abcdef0",
        "InstanceType": "t4g.small",
        "State": {"Name": "running"},
        "Monitoring": {"State": "disabled"},
        "MetadataOptions": {"HttpTokens": "required", "HttpPutResponseHopLimit": 1},
        "IamInstanceProfile": {
            "Arn": f"arn:aws:iam::{ACCOUNT_ID}:instance-profile/spend-cairn-server"
        },
        "SecurityGroups": [{"GroupId": "sg-0123456789abcdef0"}],
        "BlockDeviceMappings": [
            {"Ebs": {"VolumeId": "vol-0123456789abcdef0", "DeleteOnTermination": True}}
        ],
        "Tags": list(TAGS),
    }


def image():
    """Makes the description of Canonical's Ubuntu image.

    Returns:
        An EC2 image.

    Raises:
        Nothing.
    """
    return {
        "OwnerId": "099720109477",
        "Name": "ubuntu/images/hvm-ssd-gp3/ubuntu-resolute-26.04-arm64-server-20261201",
    }


def volume():
    """Makes the server's disk.

    Returns:
        An EBS volume.

    Raises:
        Nothing.
    """
    return {"Encrypted": True, "Size": 20, "VolumeType": "gp3", "Tags": list(TAGS)}


def security_group():
    """Makes the firewall with only port 443 open.

    Returns:
        A security group.

    Raises:
        Nothing.
    """
    return {
        "GroupName": "spend-cairn-server",
        "Tags": list(TAGS),
        "IpPermissions": [
            {
                "IpProtocol": "tcp",
                "FromPort": 443,
                "ToPort": 443,
                "IpRanges": [{"CidrIp": "0.0.0.0/0"}],
                "Ipv6Ranges": [],
                "PrefixListIds": [],
                "UserIdGroupPairs": [],
            }
        ],
    }


def address():
    """Makes the reserved address. The address is from a range for examples.

    Returns:
        An Elastic IP address.

    Raises:
        Nothing.
    """
    return {"PublicIp": "203.0.113.10", "Tags": list(TAGS)}


def agent():
    """Makes what Systems Manager knows about a connected agent.

    Returns:
        Instance information.

    Raises:
        Nothing.
    """
    return {"PingStatus": "Online", "PlatformName": "Ubuntu", "PlatformVersion": "26.04"}


def repository(name):
    """Makes an image repository.

    Args:
        name: The repository's name.

    Returns:
        An ECR repository.

    Raises:
        Nothing.
    """
    return {
        "repositoryName": name,
        "repositoryArn": f"arn:aws:ecr:ap-south-1:{ACCOUNT_ID}:repository/{name}",
        "imageTagMutability": "IMMUTABLE",
        "encryptionConfiguration": {"encryptionType": "AES256"},
    }


def lifecycle_rule(count=5, tag_status="any", action="expire"):
    """Makes the rule that removes old images.

    Args:
        count: How many images are kept.
        tag_status: Which images the rule counts.
        action: What happens to the others.

    Returns:
        One rule of an ECR lifecycle policy.

    Raises:
        Nothing.
    """
    return {
        "rulePriority": 1,
        "description": "Keep the newest images",
        "selection": {
            "tagStatus": tag_status,
            "countType": "imageCountMoreThan",
            "countNumber": count,
        },
        "action": {"type": action},
    }


def lifecycle_policy(*rules):
    """Makes a repository's lifecycle policy, as text, which is how ECR sends it.

    Args:
        rules: The rules. Without any, the one rule of the guide.

    Returns:
        The policy as JSON text.

    Raises:
        Nothing.
    """
    return json.dumps({"rules": list(rules) or [lifecycle_rule()]})


def role():
    """Makes the server's role, with the trust policy the console writes.

    Returns:
        An IAM role.

    Raises:
        Nothing.
    """
    return {
        "Path": "/",
        "RoleName": "spend-cairn-server",
        "RoleId": "AROAEXAMPLEEXAMPLE000",
        "Arn": f"arn:aws:iam::{ACCOUNT_ID}:role/spend-cairn-server",
        "CreateDate": datetime(2026, 12, 25, tzinfo=timezone.utc),
        "AssumeRolePolicyDocument": {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Effect": "Allow",
                    "Principal": {"Service": "ec2.amazonaws.com"},
                    "Action": "sts:AssumeRole",
                }
            ],
        },
        "Tags": list(TAGS),
    }


def release_role():
    """Makes GitHub's role for releases, trusted as the file in infra/ says.

    Returns:
        An IAM role.

    Raises:
        OSError: The trust policy file cannot be read.
    """
    return _github_role("release")


def deploy_role():
    """Makes GitHub's role for deployments, trusted as the file in infra/ says.

    Returns:
        An IAM role.

    Raises:
        OSError: The trust policy file cannot be read.
    """
    return _github_role("deploy")


def _github_role(kind):
    """Makes a role for a GitHub workflow.

    Args:
        kind: "release" or "deploy".

    Returns:
        An IAM role.

    Raises:
        OSError: The trust policy file cannot be read.
    """
    text = json.dumps(_infra_file(f"github-{kind}-trust-policy.json"))
    return {
        **role(),
        "RoleName": f"spend-cairn-{kind}",
        "Arn": f"arn:aws:iam::{ACCOUNT_ID}:role/spend-cairn-{kind}",
        "AssumeRolePolicyDocument": json.loads(text.replace("ACCOUNT_NUMBER", ACCOUNT_ID)),
    }


def deploy_policy():
    """Reads the inline policy GitHub's role for deployments must have.

    Returns:
        The policy document from infra/github-deploy-role-policy.json.

    Raises:
        OSError: The file cannot be read.
    """
    return _infra_file("github-deploy-role-policy.json")


def deploy_document():
    """Reads the Systems Manager document that GitHub may run.

    Returns:
        The document from infra/deploy-document.json.

    Raises:
        OSError: The file cannot be read.
    """
    return _infra_file("deploy-document.json")


def release_policy():
    """Reads the inline policy GitHub's role must have.

    Returns:
        The policy document from infra/github-release-role-policy.json.

    Raises:
        OSError: The file cannot be read.
    """
    return _infra_file("github-release-role-policy.json")


def policies():
    """Reads all the policies the checks compare with, as check.py does.

    Returns:
        A dict with the keys of check.POLICY_FILES.

    Raises:
        OSError: A file cannot be read.
    """
    return {
        "server": policy(),
        "release": release_policy(),
        "release_trust": _infra_file("github-release-trust-policy.json"),
        "deploy": deploy_policy(),
        "deploy_trust": _infra_file("github-deploy-trust-policy.json"),
        "deploy_document": deploy_document(),
    }


def policy():
    """Reads the inline policy the role must have.

    Returns:
        The policy document from infra/server-role-policy.json.

    Raises:
        OSError: The file cannot be read.
    """
    return _infra_file("server-role-policy.json")


def _infra_file(name):
    """Reads one JSON file of infra/.

    Args:
        name: The file's name.

    Returns:
        Its content.

    Raises:
        OSError: The file cannot be read.
    """
    path = Path(__file__).resolve().parents[2] / name
    return json.loads(path.read_text(encoding="utf-8"))


def public_access_block():
    """Makes a bucket's settings that block all public access.

    Returns:
        The four settings.

    Raises:
        Nothing.
    """
    return {
        "BlockPublicAcls": True,
        "IgnorePublicAcls": True,
        "BlockPublicPolicy": True,
        "RestrictPublicBuckets": True,
    }


def backup_lifecycle_rule():
    """Makes the rule that deletes old backups, as the console writes it.

    Returns:
        One lifecycle rule of a bucket.

    Raises:
        Nothing.
    """
    return {
        "ID": "delete-after-7-days",
        "Filter": {},
        "Status": "Enabled",
        "Expiration": {"Days": 7},
    }


def alarm(
    name="spend-cairn-backup-missing",
    metric="BackupsStored",
    statistic="Sum",
    comparison="LessThanThreshold",
    threshold=1.0,
    period=3600,
    periods=26,
    missing="breaching",
):
    """Makes an alarm, by default the one for a missing backup.

    Args:
        name: The alarm's name.
        metric: The number it watches.
        statistic: How the number is summed up in a period.
        comparison: When the result is bad.
        threshold: What the result is compared with.
        period: The seconds of one period.
        periods: How many periods in a row must be bad.
        missing: What a period without data means.

    Returns:
        A CloudWatch metric alarm.

    Raises:
        Nothing.
    """
    return {
        "AlarmName": name,
        "AlarmArn": f"arn:aws:cloudwatch:ap-south-1:{ACCOUNT_ID}:alarm:{name}",
        "Namespace": "SpendCairn",
        "MetricName": metric,
        "Dimensions": [],
        "Statistic": statistic,
        "ComparisonOperator": comparison,
        "Threshold": threshold,
        "Period": period,
        "EvaluationPeriods": periods,
        "DatapointsToAlarm": periods,
        "TreatMissingData": missing,
        "ActionsEnabled": True,
        "AlarmActions": [f"arn:aws:sns:ap-south-1:{ACCOUNT_ID}:spend-cairn-alerts"],
    }


def server_alarms():
    """Makes the alarms for a server that is down, a full disk and repeated errors.

    Returns:
        A dict of each alarm's name and the alarm, as the guide creates them.

    Raises:
        Nothing.
    """
    made = [
        alarm(
            "spend-cairn-server-down",
            "ServerHealthy",
            period=300,
            periods=3,
        ),
        alarm(
            "spend-cairn-disk-full",
            "DiskUsedPercent",
            "Maximum",
            "GreaterThanThreshold",
            80.0,
            300,
            1,
            "notBreaching",
        ),
        alarm(
            "spend-cairn-errors",
            "BackendErrors",
            "Sum",
            "GreaterThanOrEqualToThreshold",
            5.0,
            300,
            1,
            "notBreaching",
        ),
    ]
    return {found["AlarmName"]: found for found in made}


def log_group():
    """Makes the log group of the containers.

    Returns:
        A CloudWatch log group.

    Raises:
        Nothing.
    """
    arn = f"arn:aws:logs:ap-south-1:{ACCOUNT_ID}:log-group:/spend-cairn/containers"
    return {
        "logGroupName": "/spend-cairn/containers",
        "retentionInDays": 30,
        "arn": f"{arn}:*",
    }


def metric_filter():
    """Makes the filter that counts the backend's errors.

    Returns:
        A metric filter.

    Raises:
        Nothing.
    """
    return {
        "filterName": "spend-cairn-errors",
        "filterPattern": '"Z ERROR ["',
        "logGroupName": "/spend-cairn/containers",
        "metricTransformations": [
            {"metricNamespace": "SpendCairn", "metricName": "BackendErrors", "metricValue": "1"}
        ],
    }


def budget():
    """Makes the monthly budget.

    Returns:
        A budget.

    Raises:
        Nothing.
    """
    return {
        "BudgetName": "spend-cairn-monthly",
        "BudgetType": "COST",
        "TimeUnit": "MONTHLY",
        "BudgetLimit": {"Amount": "29.0", "Unit": "USD"},
    }


def notification(percentage):
    """Makes one budget alert on actual cost.

    Args:
        percentage: The share of the budget at which it is sent.

    Returns:
        A notification.

    Raises:
        Nothing.
    """
    return {
        "NotificationType": "ACTUAL",
        "ComparisonOperator": "GREATER_THAN",
        "Threshold": float(percentage),
        "ThresholdType": "PERCENTAGE",
    }
