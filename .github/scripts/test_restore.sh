#!/usr/bin/env bash
# Tests infra/restore.sh against the database of infra/compose.yaml (REL-1): a
# backup is dumped as infra/backup.sh does it, and restored. Only the download
# from S3 is replaced, by a stand-in for curl, and the backend by a container that
# does nothing. Every value is made up. Needs Docker, so CI runs it. It removes
# the database when it ends, so it refuses to run where one exists already.
#
# Parameters: none.
# Returns: exit status 0 when every case passes.
# Fails: 1 when a case does not, or a container does not start.
set -euo pipefail
# Without this, a failure inside $(...) would be missed.
shopt -s inherit_errexit

ROOT=$(cd "$(dirname "$0")/../.." && pwd)
readonly ROOT
WORK=$(mktemp -d)
readonly WORK
readonly API='spend-cairn-api-1'
readonly LINK='https://spend-cairn-backups-000000000000-ap-south-1-an.s3.ap-south-1.amazonaws.com/database/made-up.dump?X-Amz-Signature=made-up'
# The made-up amounts. restore.sh must print none of them.
readonly AMOUNTS='1234\.56|99\.01|500\.25'

# What compose.yaml needs. All of it is made up.
export REGISTRY=registry.example.com SERVER_ADDRESS=192.0.2.1 DB_OWNER_PASSWORD=made-up \
  DB_APP_PASSWORD=made-up GOOGLE_CLIENT_ID=made-up.apps.example.com \
  ALLOWED_EMAILS=person@example.com

# The last run of restore.sh: what it printed and its exit status.
output=''
status=0

# Prints why the test failed, also as a note on the run's page, and stops.
# Parameters: the words to print.
# Returns: never. Fails: always, with 1.
fail() {
  echo "::error::$*"
  printf '%s\n' "$output"
  exit 1
}

# Runs Docker Compose on our file, under the name it has on the server, because
# restore.sh expects the server's container names.
# Parameters: the arguments for "docker compose".
# Returns: its exit status. Fails: when it fails.
compose() {
  docker compose --file "$ROOT/infra/compose.yaml" "$@"
}

# Removes the containers, the database and the files of this test.
# Parameters: none.
# Returns: 0. Fails: never.
clean_up() {
  compose down --volumes --remove-orphans >/dev/null 2>&1 || true
  docker rm --force "$API" >/dev/null 2>&1 || true
  # restore.sh ran as root, and may have left a file that only root can remove.
  sudo rm -rf "$WORK"
}

# Runs the SQL it reads in a database, as postgres.
# Parameters: the database.
# Returns: 0 and prints the rows. Fails: when a statement fails.
sql() {
  docker exec -i spend-cairn-db-1 psql --username postgres --dbname "$1" \
    --no-psqlrc --quiet --tuples-only --no-align -v ON_ERROR_STOP=1
}

# Asks one question of a database.
# Parameters: the database, the query.
# Returns: 0 and prints the answer. Fails: when the query fails.
ask() {
  echo "$2" | sql "$1"
}

# Makes tables like the backend's, with made-up rows: exact decimals, an owner,
# an account for the backend, and row-level security that hides every row from
# that account until it names a user.
# Parameters: none.
# Returns: 0. Fails: when a statement fails.
make_data() {
  sql spendcairn <<'SQL'
CREATE ROLE sc_app LOGIN;
SET ROLE sc_owner;
CREATE TABLE app_user (id int PRIMARY KEY, display_name text NOT NULL);
CREATE TABLE expense (
  id int PRIMARY KEY,
  user_id int NOT NULL REFERENCES app_user,
  bill_amount numeric NOT NULL,
  paid_amount numeric NOT NULL
);
ALTER TABLE expense ENABLE ROW LEVEL SECURITY;
CREATE POLICY own_rows ON expense
  USING (user_id = nullif(current_setting('app.user_id', true), '')::int);
GRANT SELECT ON app_user, expense TO sc_app;
INSERT INTO app_user VALUES (1, 'Made Up');
INSERT INTO expense VALUES (1, 1, 1234.56, 1234.56), (2, 1, 99.01, 99.01);
SQL
}

# Runs restore.sh as on the server, with a link typed on its input.
# Parameters: check or replace, then the link.
# Returns: 0, and sets output and status. Fails: never.
restore() {
  status=0
  output=$(sudo env "PATH=$WORK/bin:$PATH" "BACKUP=$WORK/backup.dump" \
    bash "$ROOT/infra/restore.sh" "$1" <<<"$2" 2>&1) || status=$?
}

# Checks the last run: its exit status, a text that it printed, that it printed no
# amount, and that it left no second database.
# Parameters: the case's name, the exit status, the text.
# Returns: 0. Fails: with 1 when one of them is not so.
expect() {
  [[ $status == "$2" ]] || fail "$1: exit status $status, not $2"
  grep -qF -- "$3" <<<"$output" || fail "$1: the output does not say: $3"
  if grep -qE "$AMOUNTS" <<<"$output"; then
    fail "$1: an amount was printed"
  fi
  [[ $(ask postgres "SELECT count(*) FROM pg_database WHERE datname = 'spendcairn_restore';") == 0 ]] ||
    fail "$1: the second database is left"
  echo "$1: PASS"
}

# Starts the database, takes a backup of made-up data, and runs every case.
# Parameters: none.
# Returns: 0 when all pass. Fails: as described at the top.
main() {
  # Before the trap, which removes the database.
  [[ -z $(docker volume ls --quiet --filter name=spend-cairn_db-data) ]] ||
    fail "a database of SpendCairn exists here, and this test would remove it"
  trap clean_up EXIT

  compose up --detach --wait --wait-timeout 180 db >/dev/null 2>&1 ||
    fail "the database did not start"
  make_data
  docker run --detach --name "$API" "$(compose config --images db)" sleep 600 >/dev/null

  mkdir "$WORK/bin"
  # Stands in for curl: takes the link from its input and writes the backup.
  cat >"$WORK/bin/curl" <<'STANDIN'
#!/usr/bin/env bash
cat >/dev/null
while [[ $# -gt 1 ]]; do
  [[ $1 != --output ]] || cp "$BACKUP" "$2"
  shift
done
STANDIN
  chmod +x "$WORK/bin/curl"

  docker exec spend-cairn-db-1 pg_dump --username postgres --format=custom spendcairn \
    >"$WORK/backup.dump"

  restore check "$LINK"
  expect "an unchanged database matches" 0 "PASS, the backup matches the live database"
  grep -qF 'expense: 2 rows and the totals match' <<<"$output" ||
    fail "the rows that row-level security hides were not compared"

  restore check 'https://example.com/database/made-up.dump'
  expect "another link is refused" 1 "that is not a link to a backup"

  ask spendcairn "UPDATE expense SET paid_amount = 500.25 WHERE id = 1;"
  restore check "$LINK"
  expect "a changed amount is found" 1 "expense: 2 rows, but the totals differ"

  ask spendcairn "DELETE FROM expense WHERE id = 2;"
  restore check "$LINK"
  expect "a missing row is found" 1 "expense: 2 rows in the backup, 1 in the live database"

  restore replace "$LINK"
  expect "replace makes the backup live" 0 "the backup is now the live database"
  [[ $(ask spendcairn "SELECT count(*) || ',' || sum(paid_amount) FROM expense;") == '2,1333.57' ]] ||
    fail "the live database does not hold the backup"
  [[ $(ask spendcairn_old "SELECT count(*) || ',' || sum(paid_amount) FROM expense;") == '1,500.25' ]] ||
    fail "the old database was not kept"
  [[ $(docker inspect --format '{{.State.Running}}' "$API") == true ]] ||
    fail "the backend was not started again"
  # The backend's account must read the restored table, and only its user's rows.
  [[ $(ask spendcairn "SET ROLE sc_app; SELECT count(*) FROM expense;") == 0 ]] ||
    fail "row-level security was not restored"
  [[ $(ask spendcairn "SET ROLE sc_app; SET app.user_id = '1'; SELECT count(*) FROM expense;") == 2 ]] ||
    fail "the backend's account cannot read its rows"

  restore replace "$LINK"
  expect "a second replace keeps the old database" 1 "left from an earlier replace"

  echo "not a dump" >"$WORK/backup.dump"
  restore check "$LINK"
  expect "a broken file is refused" 1 "the restore failed"
}

main "$@"
