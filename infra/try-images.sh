#!/usr/bin/env bash
# The proof of step 1.2 (docs/plan.md): downloads a released version of the
# backend and of the AI service from ECR, starts both beside a temporary
# PostgreSQL, checks their health and removes the containers again. Nothing
# can be reached from outside the server. Run it on the server, as root:
#
#   sudo bash try-images.sh 0.1.1 0.1.1
#
# It prints no account number and no address, so the output can be shared.
# Step 1.3 replaces it with the Compose file and deletes it.
#
# Parameters: the backend's version and the AI service's version.
# Returns: exit status 0 when both services answer as healthy.
# Fails: exit status 1 when one does not, or when a download or a start fails.
set -euo pipefail

# Docker and the ECR helper look for their settings and cache here. "sudo" may
# leave the folder of the user who called it.
export HOME=/root

# The same image as in spend-cairn-api's CI.
readonly POSTGRES_IMAGE='postgres:19@sha256:a3b48114862b375a73475637947e96ac529f8833eb805f85e9b3c7257e5f03e8'
readonly NETWORK='spend-cairn-try'
readonly DATABASE='try-db'
readonly API='try-api'
readonly AI='try-ai'

# Prints one line of progress.
# Parameters: the words to print.
# Returns: 0. Fails: never.
say() {
  echo "spend-cairn-try: $*"
}

# Copies its input to its output, with account numbers and IP addresses hidden.
# Parameters: none.
# Returns: 0. Fails: never.
hide() {
  sed -E -e 's/[0-9]{12}/ACCOUNT/g' -e 's/([0-9]{1,3}[.-]){3}[0-9]{1,3}/ADDRESS/g'
}

# Runs docker without its normal output, which can name the registry. Errors are
# shown, with the account number hidden.
# Parameters: the arguments for docker.
# Returns: docker's exit status. Fails: when docker fails.
quiet_docker() {
  docker "$@" 2>&1 >/dev/null | hide
}

# Removes the containers, with their data, and the network.
# Parameters: none.
# Returns: 0. Fails: never, also when there is nothing to remove.
remove_all() {
  docker rm --force --volumes "$DATABASE" "$API" "$AI" >/dev/null 2>&1 || true
  docker network rm "$NETWORK" >/dev/null 2>&1 || true
}

# Starts an empty PostgreSQL and waits until it accepts connections.
# Parameters: none. Reads POSTGRES_PASSWORD from the environment.
# Returns: 0. Fails: when it does not start within 2 minutes.
start_database() {
  quiet_docker run --detach --name "$DATABASE" --network "$NETWORK" \
    --env POSTGRES_USER=sc_owner --env POSTGRES_DB=spendcairn \
    --env POSTGRES_PASSWORD "$POSTGRES_IMAGE"

  for _ in $(seq 60); do
    # Over the network only, because the first setup also answers locally.
    if docker exec "$DATABASE" pg_isready -q -h 127.0.0.1 -U sc_owner -d spendcairn; then
      say "database: ready"
      return 0
    fi
    sleep 2
  done
  say "database: did not start"
  return 1
}

# Waits until a service answers as healthy, and shows its last log lines if not.
# Parameters: the container's name and the address of its health endpoint.
# Returns: 0 when healthy, 1 after 3 minutes without that. Fails: never else.
check_health() {
  local container=$1 url=$2
  for _ in $(seq 90); do
    if curl -fsS --max-time 5 "$url" 2>/dev/null | grep -q '"status":"UP"'; then
      say "$container: PASS"
      return 0
    fi
    sleep 2
  done
  say "$container: FAIL, its last log lines:"
  docker logs --tail 30 "$container" 2>&1 | hide
  return 1
}

# Downloads the two images, starts everything and checks both services.
# Parameters: the backend's version and the AI service's version.
# Returns: 0 when both are healthy. Fails: with 1 otherwise.
main() {
  if [[ $# -ne 2 ]]; then
    say "give two versions, for example: sudo bash try-images.sh 0.1.1 0.1.1"
    return 1
  fi
  if [[ $(id -u) -ne 0 ]]; then
    say "run it with sudo"
    return 1
  fi

  # server-setup.sh wrote the registry's address into Docker's settings.
  local registry
  registry=$(python3 -c '
import json
print(next(iter(json.load(open("/root/.docker/config.json"))["credHelpers"])))
')
  local api_image="$registry/spend-cairn-api:$1"
  local ai_image="$registry/spend-cairn-ai:$2"

  quiet_docker pull "$api_image"
  quiet_docker pull "$ai_image"
  say "downloaded: backend $1, AI service $2"

  trap remove_all EXIT
  remove_all
  quiet_docker network create "$NETWORK"

  # A new password for each run, never shown. Given by name only, so that it
  # does not appear in the list of running commands.
  local password
  password=$(openssl rand -hex 16)
  export POSTGRES_PASSWORD="$password"
  export SPENDCAIRN_DB_PASSWORD="$password"
  start_database

  quiet_docker run --detach --name "$API" --network "$NETWORK" \
    --publish 127.0.0.1:8080:8080 \
    --env "SPENDCAIRN_DB_URL=jdbc:postgresql://$DATABASE:5432/spendcairn" \
    --env SPENDCAIRN_DB_USER=sc_owner --env SPENDCAIRN_DB_PASSWORD "$api_image"
  quiet_docker run --detach --name "$AI" --network "$NETWORK" \
    --publish 127.0.0.1:8000:8000 "$ai_image"

  local failed=0
  check_health "$API" http://127.0.0.1:8080/actuator/health || failed=1
  check_health "$AI" http://127.0.0.1:8000/health || failed=1

  if [[ $failed -eq 0 ]]; then
    say "both images started"
  fi
  return "$failed"
}

main "$@"
