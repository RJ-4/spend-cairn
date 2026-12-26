"""Checks the AWS resources against the setup guide, and changes nothing.

Run it in AWS CloudShell, which has Python, boto3 and your sign-in:

    python3 spend-cairn/infra/aws_check/check.py

It prints PASS or FAIL for each part and ends with status 1 if anything failed.
The output has no account number, server address or email address, so it can be
copied into a chat.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError

import rules
from client import AwsAccount

INFRA = Path(__file__).resolve().parent.parent
# What the checks call each policy, and the file in infra/ that holds it.
POLICY_FILES = {
    "server": "server-role-policy.json",
    "release": "github-release-role-policy.json",
    "release_trust": "github-release-trust-policy.json",
    "deploy": "github-deploy-role-policy.json",
    "deploy_trust": "github-deploy-trust-policy.json",
    "deploy_document": "deploy-document.json",
}


def run(aws, policies, out=print):
    """Runs every check and prints the results.

    AWS's error messages can contain the account number and names, so only the
    short error code is printed.

    Args:
        aws: The AWS account to read.
        policies: The expected policies and document, with the keys of POLICY_FILES.
        out: Prints one line.

    Returns:
        0 if everything passed, otherwise 1.

    Raises:
        Nothing for AWS errors, which become failed checks.
    """
    failed = 0
    for name, check in rules.CHECKS:
        try:
            problems = check(aws, policies)
        except rules.Missing as missing:
            problems = [str(missing)]
        except ClientError as error:
            problems = [f"AWS could not answer: {error.response['Error']['Code']}"]
        except BotoCoreError as error:
            problems = [f"AWS could not be reached: {type(error).__name__}"]

        out(f"{'FAIL' if problems else 'PASS'}  {name}")
        for problem in problems:
            out(f"        {problem}")
        failed += bool(problems)

    out(f"{len(rules.CHECKS)} checks, {failed} failed")
    return 1 if failed else 0


def main(session=None, out=print):
    """Reads the expected policies and checks the account you are signed in to.

    Args:
        session: A boto3 session. CloudShell's own sign-in is used if not given.
        out: Prints one line.

    Returns:
        The exit status of run().

    Raises:
        OSError: A policy file cannot be read.
        BotoCoreError: The AWS clients cannot be created.
    """
    policies = {
        name: json.loads((INFRA / file).read_text(encoding="utf-8"))
        for name, file in POLICY_FILES.items()
    }
    return run(AwsAccount(session or boto3.session.Session()), policies, out)


if __name__ == "__main__":
    sys.exit(main())
