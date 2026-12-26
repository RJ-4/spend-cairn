"""The output: what is printed, the exit status, and what is never printed."""

from botocore.exceptions import ClientError, EndpointConnectionError

import check
import rules
import samples
from fake_aws import FakeAws


def run(aws):
    """Runs all checks and collects the output.

    Args:
        aws: The account.

    Returns:
        The exit status and the printed lines.

    Raises:
        Nothing.
    """
    lines = []
    status = check.run(aws, samples.policies(), lines.append)
    return status, lines


def test_correct_account_passes_every_check():
    """Everything is PASS and the exit status is 0.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    status, lines = run(FakeAws())

    assert status == 0
    assert lines == [f"PASS  {name}" for name, _ in rules.CHECKS] + ["11 checks, 0 failed"]


def test_sec4_open_ssh_port_is_printed_and_fails_the_run():
    """An open SSH port is shown under Firewall, with exit status 1.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws = FakeAws()
    aws.groups[0]["IpPermissions"].append({"IpProtocol": "tcp", "FromPort": 22, "ToPort": 22})

    status, lines = run(aws)

    assert status == 1
    position = lines.index("FAIL  Firewall")
    assert "TCP 443" in lines[position + 1]
    assert lines[-1] == "11 checks, 1 failed"


def test_missing_server_fails_its_checks_and_the_others_still_run():
    """Without a server, the other parts are still checked.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws = FakeAws()
    aws.server_list = []

    status, lines = run(aws)

    assert status == 1
    assert "PASS  Budget alerts" in lines
    assert "FAIL  AWS agent" in lines
    assert lines[-1] == "11 checks, 5 failed"


def test_aws_error_shows_only_its_code_and_not_its_message():
    """AWS's messages can hold the account number, so they are not printed.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """

    class Refusing(FakeAws):
        """An account where reading the role is refused."""

        def role(self, name):
            """Refuses, with private values in the message.

            Args:
                name: Not used.

            Returns:
                Never returns.

            Raises:
                ClientError: Always.
            """
            message = f"User arn:aws:iam::{samples.ACCOUNT_ID}:user/planted-name is not allowed"
            raise ClientError({"Error": {"Code": "AccessDenied", "Message": message}}, "GetRole")

    status, lines = run(Refusing())
    output = "\n".join(lines)

    assert status == 1
    assert "AWS could not answer: AccessDenied" in output
    assert samples.ACCOUNT_ID not in output
    assert "planted-name" not in output


def test_unreachable_aws_is_reported_without_its_address():
    """A connection error becomes a failed check, not a crash.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """

    class Offline(FakeAws):
        """An account that cannot be reached for its budget."""

        def budget(self, name):
            """Fails to connect.

            Args:
                name: Not used.

            Returns:
                Never returns.

            Raises:
                EndpointConnectionError: Always.
            """
            raise EndpointConnectionError(endpoint_url="https://planted.example")

    status, lines = run(Offline())

    assert status == 1
    assert "        AWS could not be reached: EndpointConnectionError" in lines
    assert "planted" not in "\n".join(lines)


def test_values_found_in_the_account_are_never_printed():
    """Wrong settings are described by what was expected, not what was found.

    Returns:
        None.

    Raises:
        AssertionError: The test fails.
    """
    aws = FakeAws()
    planted = "planted-private-value"
    aws.server_list[0].update(InstanceType=planted, KeyName=planted)
    aws.image_data["Name"] = planted
    aws.groups[0]["GroupName"] = planted
    aws.groups[0]["IpPermissions"][0]["IpRanges"] = [{"CidrIp": "198.51.100.7/32"}]
    aws.agent_data["PlatformVersion"] = planted
    aws.attached = [planted]
    aws.inline = {planted: {}}
    aws.budget_data["BudgetLimit"] = {"Amount": "12345", "Unit": planted}
    aws.policies_by_repository["spend-cairn-api"] = planted

    status, lines = run(aws)
    output = "\n".join(lines)

    assert status == 1
    for value in (planted, "198.51.100.7", "203.0.113.10", samples.ACCOUNT_ID, "12345"):
        assert value not in output
