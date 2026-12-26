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


def policy():
    """Reads the inline policy the role must have.

    Returns:
        The policy document from infra/server-role-policy.json.

    Raises:
        OSError: The file cannot be read.
    """
    path = Path(__file__).resolve().parents[2] / "server-role-policy.json"
    return json.loads(path.read_text(encoding="utf-8"))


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
