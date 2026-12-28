#!/usr/bin/env bash
# Tells CloudWatch how the server is doing (plan step 5.3, docs/technical-design.md
# section 11): how full the disk is, and whether the app answers. CloudWatch's
# alarms send the emails, so that one also arrives when the server is down and can
# report nothing. A timer runs this every 5 minutes, on the server, as root.
# start.sh installs the timer, and a copy of this file that a rollback leaves in
# place.
#
# It prints no account number, address or password, so the output can be shared.
#
# Parameters: none.
# Returns: exit status 0 when the app answers and both numbers are reported.
# Fails: 1 when the app does not answer, after reporting the disk. Otherwise stops
# at the first command that fails, with its exit status.
set -euo pipefail
# Without this, a failure inside $(...) would be missed.
shopt -s inherit_errexit

# A timer gives no HOME, and AWS's tool needs one.
export HOME=/root

# The server's own service for facts about itself. Only the server reaches it.
readonly METADATA_URL='http://169.254.169.254/latest'
# server-setup.sh installs it here.
readonly AWS_CLI='/snap/bin/aws'
# What the CloudWatch alarms watch.
readonly METRIC_NAMESPACE='SpendCairn'
readonly HEALTH_METRIC='ServerHealthy'
readonly DISK_METRIC='DiskUsedPercent'

# Prints one line of progress.
# Parameters: the words to print.
# Returns: 0. Fails: never.
say() {
  echo "spend-cairn-health: $*"
}

# Copies its input to its output, with account numbers and IP addresses hidden.
# Parameters: none.
# Returns: 0. Fails: never.
hide() {
  sed -E -e 's/[0-9]{12}/ACCOUNT/g' -e 's/([0-9]{1,3}[.-]){3}[0-9]{1,3}/ADDRESS/g'
}

# Reads one fact about this server.
# Parameters: the path after the metadata address, for example meta-data/public-ipv4.
# Returns: 0 and prints the fact. Fails: when the server cannot tell it.
metadata() {
  local token
  token=$(curl -fsS --retry 5 -X PUT "$METADATA_URL/api/token" \
    -H 'X-aws-ec2-metadata-token-ttl-seconds: 60')
  curl -fsS --retry 5 -H "X-aws-ec2-metadata-token: $token" "$METADATA_URL/$1"
}

# Reads how full the server's one disk is, which also holds Docker's data.
# Parameters: none.
# Returns: 0 and prints the percentage, as a whole number. Fails: when it cannot
# be read.
disk_used_percent() {
  df --output=pcent / | tail -n 1 | tr -dc '0-9'
}

# Asks for the backend's health through Caddy, as a phone would. The backend is
# only healthy when it reaches the database.
# Parameters: the server's public address.
# Returns: 0 when healthy, 1 otherwise. Fails: never else.
healthy() {
  curl -fsS --max-time 10 --connect-to '::127.0.0.1:443' \
    "https://$1/actuator/health" 2>/dev/null | grep -q '"status":"UP"'
}

# Sends one number to CloudWatch.
# Parameters: the region, the metric's name, the number, its unit.
# Returns: 0. Fails: when CloudWatch cannot be told.
report() {
  "$AWS_CLI" cloudwatch put-metric-data --region "$1" \
    --namespace "$METRIC_NAMESPACE" --metric-name "$2" \
    --value "$3" --unit "$4" 2> >(hide >&2)
}

# Reports the disk, and that the server is healthy if it is. An unhealthy server
# reports no health at all: the alarm treats silence as bad.
# Parameters: none.
# Returns: 0. Fails: when the app does not answer, or a number cannot be reported.
main() {
  if [[ $(id -u) -ne 0 ]]; then
    say "run it with sudo"
    return 1
  fi

  local region address used
  region=$(metadata meta-data/placement/region)
  address=$(metadata meta-data/public-ipv4)

  used=$(disk_used_percent)
  report "$region" "$DISK_METRIC" "$used" Percent
  say "disk ${used}% full, reported"

  if ! healthy "$address"; then
    say "FAIL, the app does not answer"
    return 1
  fi
  report "$region" "$HEALTH_METRIC" 1 Count
  say "PASS, healthy and reported"
}

main "$@"
