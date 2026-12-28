"""Reads the settings of our AWS resources. Nothing here changes anything."""

from __future__ import annotations

from botocore.exceptions import ClientError

REGION = "ap-south-1"
TAG_KEY = "project"
TAG_VALUE = "spend-cairn"
# The start of the backup bucket's name, as infra/backup.sh has it.
BACKUP_PREFIX = "spend-cairn-backups"


class AwsAccount:
    """The read-only calls that the checks need.

    Every method raises botocore's ClientError when AWS refuses the call or does
    not find what was asked for, and BotoCoreError when AWS cannot be reached.
    """

    def __init__(self, session):
        """Creates one AWS client for each service.

        Args:
            session: A boto3 session with the credentials to use.

        Raises:
            BotoCoreError: A client cannot be created.
        """
        self._ec2 = session.client("ec2", region_name=REGION)
        self._ecr = session.client("ecr", region_name=REGION)
        self._ssm = session.client("ssm", region_name=REGION)
        self._sts = session.client("sts", region_name=REGION)
        self._s3 = session.client("s3", region_name=REGION)
        self._cloudwatch = session.client("cloudwatch", region_name=REGION)
        self._logs = session.client("logs", region_name=REGION)
        # IAM and Budgets are global services.
        self._iam = session.client("iam", region_name="us-east-1")
        self._budgets = session.client("budgets", region_name="us-east-1")

    def servers(self):
        """Lists the servers with our tag that have not been terminated.

        Returns:
            A list of instances, as EC2 describes them.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        pages = self._ec2.get_paginator("describe_instances").paginate(
            Filters=[
                {"Name": f"tag:{TAG_KEY}", "Values": [TAG_VALUE]},
                {
                    "Name": "instance-state-name",
                    "Values": ["pending", "running", "stopping", "stopped"],
                },
            ]
        )
        return [
            instance
            for page in pages
            for reservation in page["Reservations"]
            for instance in reservation["Instances"]
        ]

    def image(self, image_id):
        """Reads the image a server was started from, also if it is deprecated.

        Args:
            image_id: The image's ID.

        Returns:
            The image as EC2 describes it, or an empty dict if it is gone.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        images = self._ec2.describe_images(ImageIds=[image_id], IncludeDeprecated=True)["Images"]
        return images[0] if images else {}

    def server_attribute(self, instance_id, attribute):
        """Reads one setting of a server that its description leaves out.

        Args:
            instance_id: The server's ID.
            attribute: "disableApiTermination" or "instanceInitiatedShutdownBehavior".

        Returns:
            The setting's value, or None if AWS returns none.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        response = self._ec2.describe_instance_attribute(InstanceId=instance_id, Attribute=attribute)
        # The answer's key is the attribute's name with a capital first letter.
        key = attribute[0].upper() + attribute[1:]
        return response.get(key, {}).get("Value")

    def cpu_credits(self, instance_id):
        """Reads how a server may use CPU credits.

        Args:
            instance_id: The server's ID.

        Returns:
            "standard" or "unlimited", or None if AWS returns nothing.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        response = self._ec2.describe_instance_credit_specifications(InstanceIds=[instance_id])
        specifications = response["InstanceCreditSpecifications"]
        return specifications[0]["CpuCredits"] if specifications else None

    def volumes(self, volume_ids):
        """Reads disks.

        Args:
            volume_ids: A list of volume IDs.

        Returns:
            A list of volumes, as EC2 describes them.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        return self._ec2.describe_volumes(VolumeIds=volume_ids)["Volumes"]

    def security_groups(self, group_ids):
        """Reads firewall rules.

        Args:
            group_ids: A list of security group IDs.

        Returns:
            A list of security groups, as EC2 describes them.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        return self._ec2.describe_security_groups(GroupIds=group_ids)["SecurityGroups"]

    def addresses(self, instance_id):
        """Lists the reserved (Elastic IP) addresses of a server.

        Args:
            instance_id: The server's ID.

        Returns:
            A list of addresses, as EC2 describes them.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        filters = [{"Name": "instance-id", "Values": [instance_id]}]
        return self._ec2.describe_addresses(Filters=filters)["Addresses"]

    def agent(self, instance_id):
        """Reads what Systems Manager knows about the agent on a server.

        Args:
            instance_id: The server's ID.

        Returns:
            The agent's information, or an empty dict if it never connected.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        response = self._ssm.describe_instance_information(
            Filters=[{"Key": "InstanceIds", "Values": [instance_id]}]
        )
        found = response["InstanceInformationList"]
        return found[0] if found else {}

    def repository(self, name):
        """Reads an image repository.

        Args:
            name: The repository's name.

        Returns:
            The repository as ECR describes it.

        Raises:
            ClientError, BotoCoreError: See the class. A missing repository is a
                ClientError.
        """
        return self._ecr.describe_repositories(repositoryNames=[name])["repositories"][0]

    def repository_tags(self, arn):
        """Reads an image repository's tags.

        Args:
            arn: The repository's ARN.

        Returns:
            A list of tags.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        return self._ecr.list_tags_for_resource(resourceArn=arn)["tags"]

    def repository_policy(self, name):
        """Reads who else may use an image repository.

        Args:
            name: The repository's name.

        Returns:
            The policy as text, or None if the repository has none.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        try:
            return self._ecr.get_repository_policy(repositoryName=name)["policyText"]
        except ClientError as error:
            if error.response["Error"]["Code"] == "RepositoryPolicyNotFoundException":
                return None
            raise

    def lifecycle_policy(self, name):
        """Reads the rules that remove an image repository's old images.

        Args:
            name: The repository's name.

        Returns:
            The lifecycle policy as text, or None if the repository has none.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        try:
            return self._ecr.get_lifecycle_policy(repositoryName=name)["lifecyclePolicyText"]
        except ClientError as error:
            if error.response["Error"]["Code"] == "LifecyclePolicyNotFoundException":
                return None
            raise

    def role(self, name):
        """Reads a role, with its trust policy and tags.

        Args:
            name: The role's name.

        Returns:
            The role as IAM describes it.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        return self._iam.get_role(RoleName=name)["Role"]

    def attached_policies(self, role_name):
        """Lists the ready-made policies attached to a role.

        Args:
            role_name: The role's name.

        Returns:
            A list of policy ARNs.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        pages = self._iam.get_paginator("list_attached_role_policies").paginate(RoleName=role_name)
        return [policy["PolicyArn"] for page in pages for policy in page["AttachedPolicies"]]

    def inline_policies(self, role_name):
        """Lists the names of the policies written into a role.

        Args:
            role_name: The role's name.

        Returns:
            A list of policy names.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        pages = self._iam.get_paginator("list_role_policies").paginate(RoleName=role_name)
        return [name for page in pages for name in page["PolicyNames"]]

    def inline_policy(self, role_name, policy_name):
        """Reads one policy written into a role.

        Args:
            role_name: The role's name.
            policy_name: The policy's name.

        Returns:
            The policy document as a dict.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        response = self._iam.get_role_policy(RoleName=role_name, PolicyName=policy_name)
        return response["PolicyDocument"]

    def oidc_audiences(self, arn):
        """Reads who an identity provider may issue sign-ins for.

        Args:
            arn: The provider's ARN.

        Returns:
            A list of audiences.

        Raises:
            ClientError, BotoCoreError: See the class. A missing provider is a
                ClientError.
        """
        response = self._iam.get_open_id_connect_provider(OpenIDConnectProviderArn=arn)
        return response["ClientIDList"]

    def document(self, name):
        """Reads the version of a Systems Manager document that runs when none is named.

        Args:
            name: The document's name.

        Returns:
            The document as JSON text.

        Raises:
            ClientError, BotoCoreError: See the class. A missing document is a
                ClientError.
        """
        response = self._ssm.get_document(
            Name=name, DocumentVersion="$DEFAULT", DocumentFormat="JSON"
        )
        return response["Content"]

    def document_tags(self, name):
        """Reads a Systems Manager document's tags.

        Args:
            name: The document's name.

        Returns:
            A list of tags.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        response = self._ssm.list_tags_for_resource(ResourceType="Document", ResourceId=name)
        return response["TagList"]

    def budget(self, name):
        """Reads a budget.

        Args:
            name: The budget's name.

        Returns:
            The budget as AWS Budgets describes it.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        return self._budgets.describe_budget(AccountId=self._account_id(), BudgetName=name)["Budget"]

    def budget_alerts(self, name):
        """Lists a budget's alerts and whether each one sends an email.

        The email addresses themselves are not returned, so that they cannot
        end up in the output.

        Args:
            name: The budget's name.

        Returns:
            A list of (notification, has_email) pairs.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        account_id = self._account_id()
        notifications = self._budgets.describe_notifications_for_budget(
            AccountId=account_id, BudgetName=name
        ).get("Notifications", [])
        alerts = []
        for notification in notifications:
            subscribers = self._budgets.describe_subscribers_for_notification(
                AccountId=account_id, BudgetName=name, Notification=notification
            ).get("Subscribers", [])
            has_email = any(s["SubscriptionType"] == "EMAIL" for s in subscribers)
            alerts.append((notification, has_email))
        return alerts

    def backup_bucket(self):
        """Makes the name of the backup bucket, which holds the account number.

        Returns:
            The name. It is never printed.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        return f"{BACKUP_PREFIX}-{self._account_id()}-{REGION}-an"

    def public_access_block(self, bucket):
        """Reads which kinds of public access a bucket blocks.

        Args:
            bucket: The bucket's name.

        Returns:
            A dict of the four settings, or an empty dict if none is set.

        Raises:
            ClientError, BotoCoreError: See the class. A missing bucket is a
                ClientError.
        """
        response = self._unless_missing(
            "NoSuchPublicAccessBlockConfiguration",
            self._s3.get_public_access_block,
            Bucket=bucket,
        )
        return response["PublicAccessBlockConfiguration"] if response else {}

    def bucket_encryption(self, bucket):
        """Reads how a bucket encrypts a new file by itself.

        Args:
            bucket: The bucket's name.

        Returns:
            The algorithm, such as "AES256".

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        response = self._s3.get_bucket_encryption(Bucket=bucket)
        rule = response["ServerSideEncryptionConfiguration"]["Rules"][0]
        return rule["ApplyServerSideEncryptionByDefault"]["SSEAlgorithm"]

    def bucket_versioning(self, bucket):
        """Reads whether a bucket keeps old versions of files.

        Args:
            bucket: The bucket's name.

        Returns:
            "Enabled" or "Suspended", or None if it was never turned on.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        return self._s3.get_bucket_versioning(Bucket=bucket).get("Status")

    def bucket_policy(self, bucket):
        """Reads the policy of a bucket.

        Args:
            bucket: The bucket's name.

        Returns:
            The policy as text, or None if the bucket has none.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        response = self._unless_missing(
            "NoSuchBucketPolicy", self._s3.get_bucket_policy, Bucket=bucket
        )
        return response["Policy"] if response else None

    def bucket_lifecycle(self, bucket):
        """Reads the rules that delete a bucket's old files.

        Args:
            bucket: The bucket's name.

        Returns:
            A list of rules, empty if the bucket has none.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        response = self._unless_missing(
            "NoSuchLifecycleConfiguration",
            self._s3.get_bucket_lifecycle_configuration,
            Bucket=bucket,
        )
        return response["Rules"] if response else []

    def bucket_tags(self, bucket):
        """Reads a bucket's tags.

        Args:
            bucket: The bucket's name.

        Returns:
            A list of tags, empty if the bucket has none.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        response = self._unless_missing("NoSuchTagSet", self._s3.get_bucket_tagging, Bucket=bucket)
        return response["TagSet"] if response else []

    def alarm(self, name):
        """Reads a CloudWatch alarm on one metric.

        Args:
            name: The alarm's name.

        Returns:
            The alarm as CloudWatch describes it, or None if there is none.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        response = self._cloudwatch.describe_alarms(AlarmNames=[name], AlarmTypes=["MetricAlarm"])
        found = response["MetricAlarms"]
        return found[0] if found else None

    def alarm_tags(self, arn):
        """Reads a CloudWatch alarm's tags.

        Args:
            arn: The alarm's ARN.

        Returns:
            A list of tags.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        return self._cloudwatch.list_tags_for_resource(ResourceARN=arn)["Tags"]

    def log_group(self, name):
        """Reads a CloudWatch log group.

        Args:
            name: The group's full name.

        Returns:
            The group as CloudWatch Logs describes it, or None if there is none.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        pages = self._logs.get_paginator("describe_log_groups").paginate(logGroupNamePrefix=name)
        found = [group for page in pages for group in page["logGroups"]]
        return next((group for group in found if group["logGroupName"] == name), None)

    def log_group_tags(self, arn):
        """Reads a log group's tags.

        Args:
            arn: The group's ARN, with or without ":*" at its end.

        Returns:
            A dict of the tags' keys and values.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        response = self._logs.list_tags_for_resource(resourceArn=arn.removesuffix(":*"))
        return response.get("tags", {})

    def metric_filters(self, group_name):
        """Lists the filters that count lines of a log group.

        Args:
            group_name: The group's full name.

        Returns:
            A list of metric filters.

        Raises:
            ClientError, BotoCoreError: See the class. A missing group is a
                ClientError.
        """
        pages = self._logs.get_paginator("describe_metric_filters").paginate(
            logGroupName=group_name
        )
        return [found for page in pages for found in page["metricFilters"]]

    def _unless_missing(self, code, call, **arguments):
        """Makes a call whose answer may be that the setting was never made.

        Args:
            code: The error code that means so.
            call: The boto3 method.
            arguments: What to pass to it.

        Returns:
            The answer, or None when AWS answers with that code.

        Raises:
            ClientError, BotoCoreError: See the class. Any other code is raised.
        """
        try:
            return call(**arguments)
        except ClientError as error:
            if error.response["Error"]["Code"] == code:
                return None
            raise

    def _account_id(self):
        """Reads the account number, which the budget and bucket calls need.

        Returns:
            The account number. It is never printed.

        Raises:
            ClientError, BotoCoreError: See the class.
        """
        return self._sts.get_caller_identity()["Account"]
