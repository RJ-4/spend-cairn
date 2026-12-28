#!/usr/bin/env bash
# Backs up SpendCairn's database to S3 and reports it to CloudWatch, whose alarm
# sends an email when no report arrives (SEC-3, docs/technical-design.md section
# 11). A timer runs it every night, on the server, as root. start.sh installs the
# timer, and a copy of this file that a rollback leaves in place.
#
# To back up now, as the timer does:
#
#   sudo systemctl start spend-cairn-backup.service
#
# The server may only add files to the bucket. It cannot read, replace or delete
# one. The bucket's lifecycle rule deletes them after 7 days.
#
# It prints no account number, address or password, so the output can be shared.
#
# Parameters: none.
# Returns: exit status 0 when the backup is stored and reported.
# Fails: stops at the first command that fails, with its exit status, and with 1
# when the dump is empty. Nothing is reported then, so the alarm sends the email.
set -euo pipefail
# Without this, a failure inside $(...) would be missed.
shopt -s inherit_errexit
# The dump holds everyone's expenses, so only root may read it.
umask 077

# A timer gives no HOME, and AWS's tool needs one.
export HOME=/root

# The server's own service for facts about itself. Only the server reaches it.
readonly METADATA_URL='http://169.254.169.254/latest'
# server-setup.sh installs it here.
readonly AWS_CLI='/snap/bin/aws'
# The names Docker Compose gives, from compose.yaml.
readonly DATABASE_CONTAINER='spend-cairn-db-1'
readonly DATABASE='spendcairn'
# The start of the bucket's name. AWS adds the account number and the region.
readonly BUCKET_PREFIX='spend-cairn-backups'
# What the CloudWatch alarm watches.
readonly METRIC_NAMESPACE='SpendCairn'
readonly METRIC_NAME='BackupsStored'

# Prints one line of progress.
# Parameters: the words to print.
# Returns: 0. Fails: never.
say() {
  echo "spend-cairn-backup: $*"
}

# Copies its input to its output, with account numbers and IP addresses hidden.
# Parameters: none.
# Returns: 0. Fails: never.
hide() {
  sed -E -e 's/[0-9]{12}/ACCOUNT/g' -e 's/([0-9]{1,3}[.-]){3}[0-9]{1,3}/ADDRESS/g'
}

# Reads the server's account number and region. Neither is printed in a log.
# Parameters: none.
# Returns: 0 and prints both on one line. Fails: when the server cannot tell them.
account_and_region() {
  local token document
  token=$(curl -fsS --retry 5 -X PUT "$METADATA_URL/api/token" \
    -H 'X-aws-ec2-metadata-token-ttl-seconds: 60')
  document=$(curl -fsS --retry 5 -H "X-aws-ec2-metadata-token: $token" \
    "$METADATA_URL/dynamic/instance-identity/document")
  python3 -c '
import json, sys
facts = json.load(sys.stdin)
print(facts["accountId"], facts["region"])
' <<<"$document"
}

# Writes a dump of the whole database to a file, in PostgreSQL's custom format,
# which is compressed and can be restored table by table. It runs inside the
# database's container as postgres, which needs no password there and sees every
# row, also those that row-level security hides from the backend.
# Parameters: the file to write.
# Returns: 0. Fails: when the database cannot be dumped, or the dump is empty.
dump_database() {
  docker exec "$DATABASE_CONTAINER" \
    pg_dump --username postgres --format=custom "$DATABASE" >"$1" 2> >(hide >&2)
  [[ -s $1 ]] || {
    say "the dump is empty"
    return 1
  }
}

# Stores a file in the backup bucket under a new name. The server's role allows
# only an upload that cannot replace an existing file.
# Parameters: the file, the account number, the region.
# Returns: 0. Fails: when the file cannot be stored.
store() {
  local key
  key="database/$DATABASE-$(date -u +%Y-%m-%dT%H%M%SZ).dump"
  "$AWS_CLI" s3api put-object --region "$3" \
    --bucket "$BUCKET_PREFIX-$2-$3-an" --key "$key" --body "$1" \
    --expected-bucket-owner "$2" --if-none-match '*' \
    2> >(hide >&2) >/dev/null
}

# Tells CloudWatch that one backup was stored.
# Parameters: the region.
# Returns: 0. Fails: when CloudWatch cannot be told.
report() {
  "$AWS_CLI" cloudwatch put-metric-data --region "$1" \
    --namespace "$METRIC_NAMESPACE" --metric-name "$METRIC_NAME" \
    --value 1 --unit Count 2> >(hide >&2)
}

# Dumps the database, stores the dump and reports it. The local copy is removed
# in every case.
# Parameters: none.
# Returns: 0. Fails: when any step fails.
main() {
  if [[ $(id -u) -ne 0 ]]; then
    say "run it with sudo"
    return 1
  fi

  local facts account region
  facts=$(account_and_region)
  read -r account region <<<"$facts"

  # Global, because the trap also runs after this function has ended. Not in
  # /tmp, which can be held in the server's little memory.
  work=$(mktemp -d /var/tmp/spend-cairn-backup.XXXXXX)
  trap 'rm -rf "$work"' EXIT

  dump_database "$work/database.dump"
  say "database dumped, $(stat -c %s "$work/database.dump") bytes"
  store "$work/database.dump" "$account" "$region"
  say "backup stored"
  report "$region"
  say "PASS, backup reported"
}

main "$@"
