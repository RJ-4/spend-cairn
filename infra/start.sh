#!/usr/bin/env bash
# Starts or updates SpendCairn on the server: the containers of compose.yaml,
# which log to CloudWatch as compose.logs.yaml says, with the image storage, the
# server's address, the database passwords and the settings of the Google login
# read on the server itself. It also creates the database account of the backend
# and installs the timers. Run it there, as root:
#
#   sudo bash /opt/spend-cairn/infra/start.sh
#
# It prints no account number, address or password, so the output can be shared.
#
# Parameters: none.
# Returns: exit status 0 when both services are healthy, HTTPS answers with a
# trusted certificate and the AI service cannot reach the database.
# Fails: exit status 3 when a setting of the Google login cannot be read, an
# image is no longer stored in ECR or cannot be downloaded, or the log group
# cannot be written to, and then nothing was changed. Exit status 1 when a start,
# the database account or a check fails, and the failing command's status when
# another setting cannot be read.
set -euo pipefail
# Without this, a failure inside $(...) would be missed.
shopt -s inherit_errexit

# Docker and the ECR helper look for their settings and cache here. "sudo" may
# leave the folder of the user who called it.
export HOME=/root

# The server's own service for facts about itself. Only the server reaches it.
readonly METADATA_URL='http://169.254.169.254/latest'
# server-setup.sh installs it here.
readonly AWS_CLI='/snap/bin/aws'
readonly OWNER_PASSWORD_PARAMETER='/spend-cairn/db-owner-password'
readonly APP_PASSWORD_PARAMETER='/spend-cairn/db-app-password'
readonly CLIENT_ID_PARAMETER='/spend-cairn/google-client-id'
readonly ALLOWED_EMAILS_PARAMETER='/spend-cairn/allowed-emails'
# The exit status when nothing was changed. deploy.sh relies on it.
readonly NOTHING_CHANGED=3

COMPOSE_FILE="$(dirname "$(readlink -f "$0")")/compose.yaml"
readonly COMPOSE_FILE
# Added to compose.yaml on the server only, so that the containers log to CloudWatch.
LOGS_FILE="$(dirname "$COMPOSE_FILE")/compose.logs.yaml"
readonly LOGS_FILE
# The log group of the setup guide, which compose.logs.yaml reads.
export LOG_GROUP='/spend-cairn/containers'

# Prints one line of progress.
# Parameters: the words to print.
# Returns: 0. Fails: never.
say() {
  echo "spend-cairn-start: $*"
}

# Copies its input to its output, with account numbers and IP addresses hidden.
# Parameters: none.
# Returns: 0. Fails: never.
hide() {
  sed -E -e 's/[0-9]{12}/ACCOUNT/g' -e 's/([0-9]{1,3}[.-]){3}[0-9]{1,3}/ADDRESS/g'
}

# Runs Docker Compose on our files.
# Parameters: the arguments for "docker compose".
# Returns: its exit status. Fails: when it fails.
compose() {
  docker compose --file "$COMPOSE_FILE" --file "$LOGS_FILE" "$@"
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

# Reads one value from Parameter Store, and decrypts it if it is a secret.
# Parameters: the value's name. Reads REGION.
# Returns: 0 and prints the value. Fails: with the status of AWS's tool.
parameter() {
  "$AWS_CLI" ssm get-parameter --region "$REGION" --name "$1" --with-decryption \
    --query Parameter.Value --output text 2> >(hide >&2)
}

# Sets what compose.yaml needs, as environment variables: REGISTRY,
# SERVER_ADDRESS, DB_OWNER_PASSWORD, DB_APP_PASSWORD, GOOGLE_CLIENT_ID and
# ALLOWED_EMAILS. None of them is printed or saved in a file of ours. It also
# sets REGION, the server's AWS region, which compose.logs.yaml reads too.
# Parameters: none.
# Returns: 0. Fails: with 3 when a setting of the Google login cannot be read,
# after naming its parameter, and otherwise when another one cannot be read.
load_settings() {
  REGION=$(metadata meta-data/placement/region)
  SERVER_ADDRESS=$(metadata meta-data/public-ipv4)

  # server-setup.sh wrote the registry's address into Docker's settings.
  REGISTRY=$(python3 -c '
import json
print(next(iter(json.load(open("/root/.docker/config.json"))["credHelpers"])))
')

  DB_OWNER_PASSWORD=$(parameter "$OWNER_PASSWORD_PARAMETER")
  DB_APP_PASSWORD=$(parameter "$APP_PASSWORD_PARAMETER")

  # Without these nobody could log in, so a missing one must not go unnoticed.
  GOOGLE_CLIENT_ID=$(parameter "$CLIENT_ID_PARAMETER") || {
    say "$CLIENT_ID_PARAMETER could not be read from Parameter Store"
    return "$NOTHING_CHANGED"
  }
  ALLOWED_EMAILS=$(parameter "$ALLOWED_EMAILS_PARAMETER") || {
    say "$ALLOWED_EMAILS_PARAMETER could not be read from Parameter Store"
    return "$NOTHING_CHANGED"
  }

  export REGION REGISTRY SERVER_ADDRESS DB_OWNER_PASSWORD DB_APP_PASSWORD \
    GOOGLE_CLIENT_ID ALLOWED_EMAILS
}

# Checks that ECR still has each of our images that compose.yaml names. ECR
# keeps only the newest 5 of each service, so an old version may be gone.
# Parameters: none. Reads REGISTRY and REGION.
# Returns: 0 when none is gone, 1 when one is. Fails: with 1 when ECR cannot be
# asked.
check_images_stored() {
  local images image name gone missing=0
  images=$(compose config --images) || return 1
  while read -r image; do
    [[ $image == "$REGISTRY/"* ]] || continue
    name=${image#"$REGISTRY/"}
    gone=$("$AWS_CLI" ecr batch-get-image --region "$REGION" \
      --repository-name "${name%:*}" --image-ids "imageTag=${name##*:}" \
      --query "length(failures[?failureCode=='ImageNotFound'])" --output text \
      </dev/null 2> >(hide >&2)) || {
      say "ECR could not be asked about $name"
      return 1
    }
    if [[ $gone != 0 ]]; then
      say "$name is no longer stored in ECR, so this version cannot be deployed"
      missing=1
    fi
  done <<<"$images"
  return "$missing"
}

# Checks that a container can log to the log group, by starting one that does
# nothing else. Without the group, or the right to write to it, Docker would
# refuse to start every container, and the app would be down.
# Parameters: none. Reads REGION and LOG_GROUP. The images must be downloaded.
# Returns: 0 when it can, 1 when it cannot. Fails: never else.
check_log_group() {
  local image
  image=$(compose config --images caddy) || return 1
  docker run --rm --network none --entrypoint true \
    --log-driver awslogs --log-opt "awslogs-region=$REGION" \
    --log-opt "awslogs-group=$LOG_GROUP" --log-opt awslogs-stream=start-check \
    "$image" 2>&1 | hide
}

# Creates sc_app, the database account that the backend signs in with, or sets
# its password again, so it is safe to repeat. sc_owner may not create accounts,
# so this is done as postgres, inside the database's container, which needs no
# password there. The password reaches psql in the environment, so it is never
# part of a command line.
# Parameters: none. Reads DB_APP_PASSWORD. The database must be running.
# Returns: 0. Fails: when a statement fails.
create_app_account() {
  compose exec -T -e DB_APP_PASSWORD db psql -v ON_ERROR_STOP=1 -v VERBOSITY=terse \
    --no-psqlrc --quiet --username postgres --dbname postgres <<'SQL'
-- A failed statement is written to the log, and one below holds the password.
SET log_min_error_statement = panic;
\getenv password DB_APP_PASSWORD
SELECT 'CREATE ROLE sc_app' WHERE NOT EXISTS
  (SELECT FROM pg_roles WHERE rolname = 'sc_app') \gexec
ALTER ROLE sc_app LOGIN NOSUPERUSER NOBYPASSRLS PASSWORD :'password';
SQL
}

# Asks a health endpoint from inside the AI service's container.
# Parameters: the endpoint's address.
# Returns: 0 when it answers as healthy, 1 otherwise. Fails: never else.
ai_sees_healthy() {
  compose exec -T ai python -c '
import sys, urllib.request
body = urllib.request.urlopen(sys.argv[1], timeout=5).read()
sys.exit(0 if b"\"status\":\"UP\"" in body else 1)
' "$1" >/dev/null 2>&1
}

# Tries to connect from the AI service to the database, by its address, so that
# a name which cannot be looked up does not count as closed.
# Parameters: none.
# Returns: 0 when no connection is possible, 1 when it is, or when the database
# or the AI service is not running. Fails: never else.
database_closed_to_ai() {
  local container address
  container=$(compose ps --quiet db) || return 1
  address=$(docker inspect --format \
    '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$container") || return 1
  [[ -n $address ]] || return 1

  compose exec -T ai python -c '
import socket, sys
try:
    socket.create_connection((sys.argv[1], 5432), timeout=5)
except OSError:
    sys.exit(0)
sys.exit(1)
' "$address" >/dev/null 2>&1
}

# Asks for the backend's health through Caddy, as a phone would, and so also
# checks that the certificate is trusted and made for the server's address.
# Parameters: none. Reads SERVER_ADDRESS.
# Returns: 0 when healthy, 1 otherwise. Fails: never else.
https_healthy() {
  curl -fsS --max-time 5 --connect-to '::127.0.0.1:443' \
    "https://$SERVER_ADDRESS/actuator/health" 2>/dev/null | grep -q '"status":"UP"'
}

# Shows the containers' last log lines, with account numbers and addresses hidden.
# Parameters: none.
# Returns: 0. Fails: when Compose cannot read the logs.
show_logs() {
  say "the last log lines:"
  compose logs --no-color --tail 30 2>&1 | hide
}

# Repeats a check until it passes, for at most 3 minutes and the time the check
# itself takes.
# Parameters: the words that name the check, then the command and its arguments.
# Returns: 0 when it passes, 1 when it never does. Fails: never else.
check() {
  local name=$1
  shift
  for _ in $(seq 90); do
    if "$@"; then
      say "$name: PASS"
      return 0
    fi
    sleep 2
  done
  say "$name: FAIL"
  return 1
}

# Installs one of our timers and what it runs, or updates it.
# Parameters: the name of the timer and of its service, without the ending.
# Returns: 0. Fails: when the files cannot be copied or the timer not started.
install_timer() {
  local folder
  folder=$(dirname "$COMPOSE_FILE")
  install -m 0644 "$folder/$1.service" "$folder/$1.timer" /etc/systemd/system/
  systemctl daemon-reload
  systemctl enable --quiet "$1.timer"
  systemctl restart "$1.timer"
}

# Installs the daily certificate check, or updates it.
# Parameters: none.
# Returns: 0. Fails: when the timer cannot be installed.
install_certificate_check() {
  install_timer spend-cairn-certificate
  say "daily certificate check: installed"
}

# Installs a timer and the script it runs. The script is copied out of the
# repository, so that a rollback to a commit without it keeps it running.
# Parameters: the script's file name, then the name of the timer and of its
# service, without the ending.
# Returns: 0. Fails: when the script or the timer cannot be installed.
install_kept_timer() {
  install -D -m 0755 "$(dirname "$COMPOSE_FILE")/$1" "/usr/local/lib/spend-cairn/$1"
  install_timer "$2"
}

# Installs the nightly backup, or updates it.
# Parameters: none.
# Returns: 0. Fails: when the script or the timer cannot be installed.
install_backup() {
  install_kept_timer backup.sh spend-cairn-backup
  say "nightly backup: installed"
}

# Installs the health report that the alarms watch, or updates it.
# Parameters: none.
# Returns: 0. Fails: when the script or the timer cannot be installed.
install_health_report() {
  install_kept_timer report-health.sh spend-cairn-health
  say "health report every 5 minutes: installed"
}

# Downloads the images, checks the log group, starts the database, creates the
# backend's account, starts or updates the containers, installs the timers and
# checks the containers.
# Parameters: none.
# Returns: 0 when every check passes. Fails: with 3 when the images, a setting of
# the Google login or the log group cannot be had, before anything is changed,
# with the failing command's status when another setting cannot be read, and
# with 1 otherwise.
main() {
  if [[ $(id -u) -ne 0 ]]; then
    say "run it with sudo"
    return 1
  fi
  if [[ ! -x $AWS_CLI ]]; then
    say "AWS's command line tool is missing: run server-setup.sh first"
    return 1
  fi

  load_settings

  check_images_stored || return "$NOTHING_CHANGED"
  if ! compose pull --quiet 2>&1 | hide; then
    say "images: the download failed"
    return "$NOTHING_CHANGED"
  fi
  say "images: downloaded"
  if ! check_log_group; then
    say "the log group $LOG_GROUP cannot be written to: see setup guide section 17"
    return "$NOTHING_CHANGED"
  fi
  # The account must exist before the backend starts, and it is made inside the
  # running database.
  if ! compose up --detach --wait --wait-timeout 180 db 2>&1 | hide; then
    show_logs
    return 1
  fi
  if ! create_app_account 2>&1 | hide; then
    say "database account of the backend: FAIL"
    return 1
  fi
  say "database account of the backend: ready"
  if ! compose up --detach --remove-orphans 2>&1 | hide; then
    show_logs
    return 1
  fi
  # Caddy reads its file only when it starts, and Compose does not see that the
  # file changed.
  compose up --detach --no-deps --force-recreate caddy 2>&1 | hide
  install_certificate_check
  install_backup
  install_health_report

  local failed=0
  check "backend" ai_sees_healthy http://api:8080/actuator/health || failed=1
  check "AI service" ai_sees_healthy http://127.0.0.1:8000/health || failed=1
  check "database is closed to the AI service" database_closed_to_ai || failed=1
  check "HTTPS with a trusted certificate" https_healthy || failed=1

  if [[ $failed -eq 0 ]]; then
    say "everything is running"
  else
    show_logs
  fi
  return "$failed"
}

main "$@"
