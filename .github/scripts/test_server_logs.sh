#!/usr/bin/env bash
# Checks that the database and Caddy write no data to their logs (SEC-6), with the
# containers of infra/compose.yaml and infra/Caddyfile. Each is first run without
# its protection, which shows that the check would find a value. Needs Docker, so
# CI runs it. Every value is made up, and starts with "planted".
#
# Parameters: none.
# Returns: exit status 0 when no planted value is in a protected log.
# Fails: 1 when one is, when an unprotected log holds none, or when a container
# does not start.
set -euo pipefail
# Without this, a failure inside $(...) would be missed.
shopt -s inherit_errexit

ROOT=$(cd "$(dirname "$0")/../.." && pwd)
readonly ROOT
WORK=$(mktemp -d)
readonly WORK
readonly PROJECT='spend-cairn-logs'
readonly CADDY='spend-cairn-logs-caddy'
readonly CADDY_PORT=18443

# What compose.yaml needs. All of it is made up.
export REGISTRY=registry.example.com SERVER_ADDRESS=192.0.2.1 DB_OWNER_PASSWORD=made-up \
  DB_APP_PASSWORD=made-up GOOGLE_CLIENT_ID=made-up.apps.example.com \
  ALLOWED_EMAILS=person@example.com

# Prints why the check failed, also as a note on the run's page, and stops.
# Parameters: the words to print.
# Returns: never. Fails: always, with 1.
fail() {
  echo "::error::$*"
  exit 1
}

# Runs Docker Compose on our file, in a project of its own.
# Parameters: the arguments for "docker compose".
# Returns: its exit status. Fails: when it fails.
compose() {
  docker compose --project-name "$PROJECT" --file "$ROOT/infra/compose.yaml" "$@"
}

# Removes the containers and files of this check.
# Parameters: none.
# Returns: 0. Fails: never.
clean_up() {
  compose down --volumes --remove-orphans >/dev/null 2>&1 || true
  docker rm --force "$CADDY" >/dev/null 2>&1 || true
  rm -rf "$WORK"
}

# Starts the database, sends it statements that fail with planted values in them,
# and saves its log.
# Parameters: the file for the log, then more arguments for "docker compose", which
# can change how the database starts.
# Returns: 0. Fails: when the database does not start or cannot be asked.
database_log() {
  local log=$1
  shift
  compose down --volumes >/dev/null 2>&1
  compose "$@" up --detach --wait --wait-timeout 180 db >/dev/null 2>&1 \
    || fail "the database did not start"
  # Each statement but the first fails, on purpose: a value in the message, a row in
  # the details, a key in the details, a parameter, and a warning of its own.
  compose exec -T db psql --no-psqlrc --quiet --username postgres --dbname spendcairn \
    >"$WORK/answers" 2>&1 <<'SQL'
CREATE TEMPORARY TABLE probe (name text PRIMARY KEY, other text CHECK (other = ''));
SELECT 'planted-value'::integer;
INSERT INTO probe VALUES ('planted-row', 'planted-check');
INSERT INTO probe VALUES ('planted-key', '');
INSERT INTO probe VALUES ('planted-key', '');
SELECT $1::integer \bind planted-parameter \g
DO $$ BEGIN RAISE WARNING 'planted-warning'; END $$;
SQL
  grep -q 'planted-value' "$WORK/answers" || fail "the statements did not run"
  compose logs --no-color db >"$log" 2>&1
  grep -q 'database system is ready' "$log" || fail "the database's log was not read"
}

# Starts Caddy with a Caddyfile that serves plain HTTP, and no backend behind it,
# sends it requests with planted values, which it cannot pass on, and saves its log.
# Parameters: the file for the log, the Caddyfile.
# Returns: 0. Fails: when Caddy does not start or does not answer 502.
caddy_log() {
  local image status
  image=$(compose config --images caddy)
  docker rm --force "$CADDY" >/dev/null 2>&1 || true
  docker run --detach --name "$CADDY" --env SERVER_ADDRESS \
    --publish "127.0.0.1:$CADDY_PORT:8080" \
    --volume "$2:/etc/caddy/Caddyfile:ro" "$image" >/dev/null
  status=$(curl -s -o /dev/null -w '%{http_code}' --retry 30 --retry-delay 1 --retry-all-errors \
    -H 'X-Planted: planted-header' -H 'Cookie: planted-cookie' \
    "http://127.0.0.1:$CADDY_PORT/api/planted-path?q=planted-query") || true
  [[ $status == 502 ]] || fail "Caddy answered $status, not 502"
  curl -s -o /dev/null -X PLANTEDMETHOD -H 'Host: planted-host.example.com' \
    "http://127.0.0.1:$CADDY_PORT/api/v1"
  sleep 2
  docker logs "$CADDY" >"$1" 2>&1
  grep -q '"status":502' "$1" || fail "Caddy's log was not read"
}

# Writes the Caddyfile as CI can run it: the server's site on port 8080 without
# TLS, because no certificate can be had here. Everything about logs stays.
# Parameters: the file to write.
# Returns: 0. Fails: when the Caddyfile no longer has the site or its tls block.
plain_caddyfile() {
  awk '
    $0 == "{$SERVER_ADDRESS} {" { print "http://:8080 {"; site = 1; next }
    site && $1 == "tls" { skip = 1 }
    skip { if ($0 == "\t}") { skip = 0; tls = 1 }; next }
    { print }
    END { exit !(site && tls) }
  ' "$ROOT/infra/Caddyfile" >"$1" || fail "the Caddyfile has changed: update this check"
}

# Checks one service, first without its protection and then with it.
# Parameters: its name, its log without the protection, its log with it.
# Returns: 0. Fails: with 1 when the first log holds no planted value, or the
# second holds one.
judge() {
  grep -qi 'planted' "$2" || fail "$1: the unprotected log holds no planted value"
  echo "$1 without protection, lines with a planted value: $(grep -ci 'planted' "$2")"
  if grep -qi 'planted' "$3"; then
    grep -i 'planted' "$3"
    fail "$1: a planted value is in the log: $(grep -i -m 1 'planted' "$3")"
  fi
  echo "$1 with protection: no planted value"
}

# Checks the database and then Caddy.
# Parameters: none.
# Returns: 0 when both pass. Fails: as described at the top.
main() {
  trap clean_up EXIT

  # The image's own start command, without our settings.
  printf 'services:\n  db:\n    command: [postgres]\n' >"$WORK/unprotected.yaml"
  database_log "$WORK/db-unprotected.log" --file "$ROOT/infra/compose.yaml" \
    --file "$WORK/unprotected.yaml"
  database_log "$WORK/db.log"
  judge "database" "$WORK/db-unprotected.log" "$WORK/db.log"

  plain_caddyfile "$WORK/Caddyfile"
  grep -v 'import private' "$WORK/Caddyfile" >"$WORK/Caddyfile.unprotected"
  chmod 0644 "$WORK/Caddyfile" "$WORK/Caddyfile.unprotected"
  caddy_log "$WORK/caddy-unprotected.log" "$WORK/Caddyfile.unprotected"
  caddy_log "$WORK/caddy.log" "$WORK/Caddyfile"
  judge "Caddy" "$WORK/caddy-unprotected.log" "$WORK/caddy.log"
}

main "$@"
