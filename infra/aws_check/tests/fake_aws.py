"""A stand-in for AwsAccount, so that the rules are tested without AWS."""

import json

import samples


class FakeAws:
    """Holds a made-up account. A test changes a field to break one rule."""

    def __init__(self):
        """Creates an account that is set up as the guide says.

        Raises:
            OSError: The policy file cannot be read.
        """
        self.server_list = [samples.server()]
        self.image_data = samples.image()
        self.attributes = {
            "disableApiTermination": True,
            "instanceInitiatedShutdownBehavior": "stop",
        }
        self.credits = "standard"
        self.volume_list = [samples.volume()]
        self.groups = [samples.security_group()]
        self.address_list = [samples.address()]
        self.agent_data = samples.agent()
        self.repositories = {
            name: samples.repository(name) for name in ("spend-cairn-api", "spend-cairn-ai")
        }
        self.tags_by_repository = {name: list(samples.TAGS) for name in self.repositories}
        self.policies_by_repository = {name: None for name in self.repositories}
        self.lifecycle_by_repository = {
            name: samples.lifecycle_policy() for name in self.repositories
        }
        self.role_data = samples.role()
        self.attached = ["arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"]
        self.inline = {"spend-cairn-server": samples.policy()}
        self.release_role_data = samples.release_role()
        self.release_attached = []
        self.release_inline = {"spend-cairn-release": samples.release_policy()}
        self.deploy_role_data = samples.deploy_role()
        self.deploy_attached = []
        self.deploy_inline = {"spend-cairn-deploy": samples.deploy_policy()}
        self.document_data = samples.deploy_document()
        self.document_tag_list = list(samples.TAGS)
        self.audiences = ["sts.amazonaws.com"]
        self.budget_data = samples.budget()
        self.alerts = [(samples.notification(p), True) for p in (50, 80, 100)]
        self.blocked = samples.public_access_block()
        self.encryption = "AES256"
        self.versioning = None
        self.backup_policy = None
        self.backup_lifecycle = [samples.backup_lifecycle_rule()]
        self.backup_tags = list(samples.TAGS)
        self.alarm_data = samples.alarm()
        self.alarm_tag_list = list(samples.TAGS)
        self.server_alarm_data = samples.server_alarms()
        # The tags of a server alarm that differ from the usual ones, by its name.
        self.server_alarm_tags = {}
        self.log_group_data = samples.log_group()
        self.log_group_tag_dict = {"project": "spend-cairn"}
        self.filter_list = [samples.metric_filter()]

    def servers(self):
        """Lists the servers.

        Returns:
            The servers.

        Raises:
            Nothing.
        """
        return self.server_list

    def image(self, image_id):
        """Reads the image.

        Args:
            image_id: Not used.

        Returns:
            The image.

        Raises:
            Nothing.
        """
        return self.image_data

    def server_attribute(self, instance_id, attribute):
        """Reads one server setting.

        Args:
            instance_id: Not used.
            attribute: The setting's name.

        Returns:
            Its value.

        Raises:
            KeyError: The name is not one the checks may ask for.
        """
        return self.attributes[attribute]

    def cpu_credits(self, instance_id):
        """Reads the CPU credit setting.

        Args:
            instance_id: Not used.

        Returns:
            The setting.

        Raises:
            Nothing.
        """
        return self.credits

    def volumes(self, volume_ids):
        """Reads the disks.

        Args:
            volume_ids: Not used.

        Returns:
            The disks.

        Raises:
            Nothing.
        """
        return self.volume_list

    def security_groups(self, group_ids):
        """Reads the firewalls.

        Args:
            group_ids: Not used.

        Returns:
            The security groups.

        Raises:
            Nothing.
        """
        return self.groups

    def addresses(self, instance_id):
        """Lists the reserved addresses.

        Args:
            instance_id: Not used.

        Returns:
            The addresses.

        Raises:
            Nothing.
        """
        return self.address_list

    def agent(self, instance_id):
        """Reads the agent's information.

        Args:
            instance_id: Not used.

        Returns:
            The information.

        Raises:
            Nothing.
        """
        return self.agent_data

    def repository(self, name):
        """Reads a repository.

        Args:
            name: The repository's name.

        Returns:
            The repository.

        Raises:
            KeyError: There is no such repository.
        """
        return self.repositories[name]

    def repository_tags(self, arn):
        """Reads a repository's tags.

        Args:
            arn: The repository's ARN, which ends with its name.

        Returns:
            The tags.

        Raises:
            KeyError: There is no such repository.
        """
        return self.tags_by_repository[arn.split("/")[-1]]

    def repository_policy(self, name):
        """Reads a repository's policy.

        Args:
            name: The repository's name.

        Returns:
            The policy text, or None.

        Raises:
            KeyError: There is no such repository.
        """
        return self.policies_by_repository[name]

    def lifecycle_policy(self, name):
        """Reads a repository's lifecycle policy.

        Args:
            name: The repository's name.

        Returns:
            The policy text, or None.

        Raises:
            KeyError: There is no such repository.
        """
        return self.lifecycle_by_repository[name]

    def role(self, name):
        """Reads the role.

        Args:
            name: The role's name.

        Returns:
            The role.

        Raises:
            Nothing.
        """
        return {
            "spend-cairn-release": self.release_role_data,
            "spend-cairn-deploy": self.deploy_role_data,
        }.get(name, self.role_data)

    def attached_policies(self, role_name):
        """Lists the attached policies.

        Args:
            role_name: The role's name.

        Returns:
            The ARNs.

        Raises:
            Nothing.
        """
        return {
            "spend-cairn-release": self.release_attached,
            "spend-cairn-deploy": self.deploy_attached,
        }.get(role_name, self.attached)

    def inline_policies(self, role_name):
        """Lists the inline policies.

        Args:
            role_name: The role's name.

        Returns:
            The names.

        Raises:
            Nothing.
        """
        return list(self._inline_of(role_name))

    def inline_policy(self, role_name, policy_name):
        """Reads an inline policy.

        Args:
            role_name: The role's name.
            policy_name: The policy's name.

        Returns:
            The document.

        Raises:
            KeyError: There is no such policy.
        """
        return self._inline_of(role_name)[policy_name]

    def oidc_audiences(self, arn):
        """Reads who GitHub's identity provider may issue sign-ins for.

        Args:
            arn: Not used.

        Returns:
            The audiences.

        Raises:
            Nothing.
        """
        return self.audiences

    def _inline_of(self, role_name):
        """Finds the policies written into a role.

        Args:
            role_name: The role's name.

        Returns:
            A dict of policy names and documents.

        Raises:
            Nothing.
        """
        return {
            "spend-cairn-release": self.release_inline,
            "spend-cairn-deploy": self.deploy_inline,
        }.get(role_name, self.inline)

    def document(self, name):
        """Reads the deploy document.

        Args:
            name: Not used.

        Returns:
            The document as JSON text.

        Raises:
            Nothing.
        """
        return json.dumps(self.document_data)

    def document_tags(self, name):
        """Reads the deploy document's tags.

        Args:
            name: Not used.

        Returns:
            The tags.

        Raises:
            Nothing.
        """
        return self.document_tag_list

    def backup_bucket(self):
        """Names the backup bucket.

        Returns:
            The name.

        Raises:
            Nothing.
        """
        return samples.BUCKET

    def public_access_block(self, bucket):
        """Reads what is blocked.

        Args:
            bucket: Not used.

        Returns:
            The settings.

        Raises:
            Nothing.
        """
        return self.blocked

    def bucket_encryption(self, bucket):
        """Reads the default encryption.

        Args:
            bucket: Not used.

        Returns:
            The algorithm.

        Raises:
            Nothing.
        """
        return self.encryption

    def bucket_versioning(self, bucket):
        """Reads the versioning.

        Args:
            bucket: Not used.

        Returns:
            The status, or None.

        Raises:
            Nothing.
        """
        return self.versioning

    def bucket_policy(self, bucket):
        """Reads the bucket's policy.

        Args:
            bucket: Not used.

        Returns:
            The policy text, or None.

        Raises:
            Nothing.
        """
        return self.backup_policy

    def bucket_lifecycle(self, bucket):
        """Reads the lifecycle rules.

        Args:
            bucket: Not used.

        Returns:
            The rules.

        Raises:
            Nothing.
        """
        return self.backup_lifecycle

    def bucket_tags(self, bucket):
        """Reads the bucket's tags.

        Args:
            bucket: Not used.

        Returns:
            The tags.

        Raises:
            Nothing.
        """
        return self.backup_tags

    def alarm(self, name):
        """Reads an alarm.

        Args:
            name: The alarm's name.

        Returns:
            The alarm, or None.

        Raises:
            Nothing.
        """
        if name == "spend-cairn-backup-missing":
            return self.alarm_data
        return self.server_alarm_data.get(name)

    def alarm_tags(self, arn):
        """Reads an alarm's tags.

        Args:
            arn: The alarm's ARN.

        Returns:
            The tags.

        Raises:
            Nothing.
        """
        name = arn.rsplit(":", 1)[1]
        if name == "spend-cairn-backup-missing":
            return self.alarm_tag_list
        return self.server_alarm_tags.get(name, samples.TAGS)

    def log_group(self, name):
        """Reads the log group.

        Args:
            name: Not used.

        Returns:
            The group, or None.

        Raises:
            Nothing.
        """
        return self.log_group_data

    def log_group_tags(self, arn):
        """Reads the log group's tags.

        Args:
            arn: Not used.

        Returns:
            The tags.

        Raises:
            Nothing.
        """
        return self.log_group_tag_dict

    def metric_filters(self, group_name):
        """Lists the log group's metric filters.

        Args:
            group_name: Not used.

        Returns:
            The filters.

        Raises:
            Nothing.
        """
        return self.filter_list

    def budget(self, name):
        """Reads the budget.

        Args:
            name: Not used.

        Returns:
            The budget.

        Raises:
            Nothing.
        """
        return self.budget_data

    def budget_alerts(self, name):
        """Lists the alerts.

        Args:
            name: Not used.

        Returns:
            (notification, has_email) pairs.

        Raises:
            Nothing.
        """
        return self.alerts
