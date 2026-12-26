#!/usr/bin/env bash
# Sends an email through the alert topic when the server's certificate is about
# to end, or HTTPS does not answer (docs/technical-design.md section 11). A
# certificate lasts about 6 days, so a renewal that fails must be noticed. A
# timer that start.sh installs runs this once a day, on the server, as root.
#
# To test the alert, ask for more days than a certificate lasts. systemd-run
# runs it as the timer does:
#
#   sudo systemd-run --quiet --wait --pipe bash /opt/spend-cairn/infra/check-certificate.sh 30
#
# It prints no account number and no address, so the output can be shared.
#
# Parameters: optionally, the fewest days the certificate must still have. 2 if
# not given.
# Returns: exit status 0 when the certificate has that long, 1 when it does not
# and the alert was sent.
# Fails: stops with another command's exit status when the alert cannot be sent.
set -euo pipefail
# Without this, a failure inside $(...) would be missed.
shopt -s inherit_errexit

# A timer gives no HOME, and AWS's tool needs one.
export HOME=/root

# The server's own service for facts about itself. Only the server reaches it.
readonly METADATA_URL='http://169.254.169.254/latest'
# server-setup.sh installs it here.
readonly AWS_CLI='/snap/bin/aws'
readonly TOPIC='spend-cairn-alerts'

# Prints one line of progress.
# Parameters: the words to print.
# Returns: 0. Fails: never.
say() {
  echo "spend-cairn-certificate: $*"
}

# Copies its input to its output, with account numbers and IP addresses hidden.
# Parameters: none.
# Returns: 0. Fails: never.
hide() {
  sed -E -e 's/[0-9]{12}/ACCOUNT/g' -e 's/([0-9]{1,3}[.-]){3}[0-9]{1,3}/ADDRESS/g'
}

# Prints the certificate that HTTPS answers with. It tries for 2 minutes, because
# the containers may still be starting after a restart of the server.
# Parameters: none.
# Returns: 0 and prints the certificate, 1 when there is no answer. Fails: never
# else.
served_certificate() {
  local answer
  for attempt in $(seq 12); do
    answer=$(timeout 10 openssl s_client -connect 127.0.0.1:443 </dev/null 2>/dev/null) || true
    if openssl x509 <<<"$answer" 2>/dev/null; then
      return 0
    fi
    [[ $attempt -eq 12 ]] || sleep 10
  done
  return 1
}

# Sends an email to everyone who is subscribed to the alert topic. The topic's
# address holds the account number, so it is put together here, on the server.
# Parameters: the message.
# Returns: 0. Fails: when the server cannot tell its account and region, or the
# message cannot be published.
send_alert() {
  local token document region topic_address
  token=$(curl -fsS --retry 5 -X PUT "$METADATA_URL/api/token" \
    -H 'X-aws-ec2-metadata-token-ttl-seconds: 60')
  document=$(curl -fsS --retry 5 -H "X-aws-ec2-metadata-token: $token" \
    "$METADATA_URL/dynamic/instance-identity/document")
  region=$(python3 -c 'import json, sys; print(json.load(sys.stdin)["region"])' <<<"$document")
  topic_address=$(python3 -c '
import json, sys
facts = json.load(sys.stdin)
print("arn:aws:sns:" + facts["region"] + ":" + facts["accountId"] + ":" + sys.argv[1])
' "$TOPIC" <<<"$document")

  "$AWS_CLI" sns publish --region "$region" --topic-arn "$topic_address" \
    --subject 'SpendCairn: certificate alert' --message "$1" \
    2> >(hide >&2) >/dev/null
}

# Checks the certificate and sends the alert when needed.
# Parameters: optionally, the fewest days it must still have.
# Returns: 0 when it has that long. Fails: with 1 after sending the alert, or
# with another status when the alert cannot be sent.
main() {
  local days=${1:-2}
  if [[ ! $days =~ ^[0-9]+$ ]]; then
    say "give a number of days, for example: 30"
    return 2
  fi

  local certificate problem
  if ! certificate=$(served_certificate); then
    problem="HTTPS does not answer with a certificate."
  elif ! openssl x509 -noout -checkend $((days * 86400)) <<<"$certificate" >/dev/null; then
    problem="The certificate has fewer than $days days left. $(openssl x509 -noout -enddate <<<"$certificate")"
  else
    say "PASS, the certificate has more than $days days left"
    return 0
  fi

  send_alert "$problem See docs/aws-setup.md, 'The certificate alert'."
  say "FAIL, fewer than $days days left or no answer: alert sent"
  return 1
}

main "$@"
