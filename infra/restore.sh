#!/usr/bin/env bash
# Restores one backup of SpendCairn's database from S3 (REL-1). The steps, also for
# a full rebuild, are in docs/restore.md. Run it on the server, as root:
#
#   sudo bash /opt/spend-cairn/infra/restore.sh check     a test of a backup
#   sudo bash /opt/spend-cairn/infra/restore.sh replace   makes the backup the live database
#
# The server may not read the bucket, so the script asks for a link to the backup
# that works for a few minutes (a presigned URL), which you create in the S3
# console. The link is not shown and not saved.
#
# Both first restore the backup into a second database, spendcairn_restore.
# "check" compares its row counts and totals with the live database and removes it
# again. "replace" stops the backend, renames the live database to spendcairn_old
# and the restored one to spendcairn, and starts the backend.
#
# It prints no account number, link, amount or row, so the output can be shared.
#
# Parameters: check or replace. It reads the link from the keyboard.
# Returns: exit status 0 when the backup matches the live database ("check"), or
# has become it ("replace").
# Fails: 1 when it does not match or a step fails, or with the status of the
# failing command. The live database is then unchanged, unless the line "the
# backup is now the live database" was printed before.
set -euo pipefail
# Without this, a failure inside $(...) would be missed.
shopt -s inherit_errexit
# A backup holds everyone's expenses, so only root may read it.
umask 077

# The names Docker Compose gives, from compose.yaml.
readonly DATABASE_CONTAINER='spend-cairn-db-1'
readonly API_CONTAINER='spend-cairn-api-1'
# The live database, the one a backup is restored into, and the live one that
# "replace" keeps.
readonly DATABASE='spendcairn'
readonly RESTORE_DATABASE='spendcairn_restore'
readonly OLD_DATABASE='spendcairn_old'
# A file of a backup bucket. Restoring runs what the file holds, so nothing else
# is accepted.
readonly LINK_PATTERN='^https://spend-cairn-backups-[a-z0-9-]+\.s3[a-z0-9.-]*\.amazonaws\.com/database/[^"\\[:space:]]+$'

# Prints one line of progress.
# Parameters: the words to print.
# Returns: 0. Fails: never.
say() {
  echo "spend-cairn-restore: $*"
}

# Runs the SQL it reads in the database's container, as postgres, which needs no
# password there and sees every row, also those that row-level security hides
# from the backend. Rows come out as their values only, separated by "|".
# Parameters: the database to run it in.
# Returns: 0 and prints the rows. Fails: when a statement fails.
sql() {
  docker exec -i "$DATABASE_CONTAINER" psql --username postgres --dbname "$1" \
    --no-psqlrc --quiet --tuples-only --no-align -v ON_ERROR_STOP=1 -v VERBOSITY=terse
}

# Tells whether a database exists.
# Parameters: its name.
# Returns: 0 when it does, 1 when not. Fails: with 1 when the database server
# cannot be asked.
database_exists() {
  local found
  found=$(echo "SELECT count(*) FROM pg_database WHERE datname = '$1';" | sql postgres)
  [[ $found == 1 ]]
}

# Checks that the database server answers and has the two accounts that the
# tables of a backup belong to and are granted to. start.sh creates them.
# Parameters: none.
# Returns: 0. Fails: with 1 when an account is missing or it cannot be asked.
require_accounts() {
  local found
  found=$(echo "SELECT count(*) FROM pg_roles WHERE rolname IN ('sc_owner', 'sc_app');" |
    sql postgres)
  [[ $found == 2 ]] || {
    say "the database accounts are missing: run start.sh first (setup guide section 11)"
    return 1
  }
}

# Asks for the link and downloads the backup. The link reaches curl on its input,
# so it is never part of a command line.
# Parameters: the file to write.
# Returns: 0. Fails: with 1 when it is not a link to a backup, or the download fails.
download() {
  local link=''
  echo "Paste the link to the backup, then press Enter. It is not shown:"
  # -n reads key by key, because a line typed the usual way ends after 4095
  # characters, and a link can be long.
  IFS= read -r -s -n 8192 link || true
  link=${link%$'\r'}
  [[ $link =~ $LINK_PATTERN ]] || {
    say "that is not a link to a backup in our bucket"
    return 1
  }
  printf 'url = "%s"\n' "$link" |
    curl --config - --fail --silent --show-error --max-time 300 --output "$1" || {
    say "the download failed: the link may have expired"
    return 1
  }
  say "backup downloaded, $(stat -c %s "$1") bytes"
}

# Removes a database, if it exists.
# Parameters: its name.
# Returns: 0. Fails: when it cannot be removed.
drop_database() {
  # Without the first line, a database that does not exist gives a notice.
  sql postgres <<SQL
SET client_min_messages = warning;
DROP DATABASE IF EXISTS $1 WITH (FORCE);
SQL
}

# Restores a dump into a new second database. It is all or nothing. Of a failure,
# only the error's first line is shown, without what it quotes, because the rest
# can hold rows.
# Parameters: the dump.
# Returns: 0. Fails: when the database cannot be created or the dump not restored.
load() {
  drop_database "$RESTORE_DATABASE"
  echo "CREATE DATABASE $RESTORE_DATABASE OWNER sc_owner TEMPLATE template0;" | sql postgres
  docker exec -i "$DATABASE_CONTAINER" pg_restore --username postgres \
    --dbname "$RESTORE_DATABASE" --exit-on-error --single-transaction <"$1" 2>"$work/errors" || {
    { grep '^pg_restore: error:' "$work/errors" | sed -E 's/"[^"]*"/"..."/g' >&2; } || true
    say "the restore failed"
    return 1
  }
  say "restored into $RESTORE_DATABASE"
}

# Reads what a comparison needs: for each table, its number of rows and the sum of
# every column of exact decimals, which is what money is stored as.
# Parameters: the database.
# Returns: 0 and prints one line per table, "table|rows|sums". Fails: when the
# database cannot be read.
figures() {
  sql "$1" <<'SQL'
SELECT format(
  'SELECT %L, count(*), concat_ws('','', NULL%s) FROM public.%I',
  t.tablename,
  (SELECT string_agg(format(', coalesce(sum(%I), 0)', c.column_name), '' ORDER BY c.column_name)
     FROM information_schema.columns c
    WHERE c.table_schema = 'public' AND c.table_name = t.tablename AND c.data_type = 'numeric'),
  t.tablename)
FROM pg_tables t
WHERE t.schemaname = 'public'
ORDER BY t.tablename
\gexec
SQL
}

# Compares the figures of the live database with those of the restored one, and
# says for each table whether they match. It prints no sum.
# Parameters: the live figures, the restored figures, as figures prints them.
# Returns: 0 when all match, 1 when one differs or a table is in only one of the
# two. Fails: never else.
compare() {
  local table rows sums different=0
  local -A live_rows=() live_sums=()
  while IFS='|' read -r table rows sums; do
    [[ -n $table ]] || continue
    live_rows[$table]=$rows
    live_sums[$table]=$sums
  done <<<"$1"

  while IFS='|' read -r table rows sums; do
    if [[ -z ${live_rows[$table]-} ]]; then
      say "$table: not in the live database"
      different=1
    elif [[ ${live_rows[$table]} != "$rows" ]]; then
      say "$table: $rows rows in the backup, ${live_rows[$table]} in the live database"
      different=1
    elif [[ ${live_sums[$table]} != "$sums" ]]; then
      say "$table: $rows rows, but the totals differ"
      different=1
    elif [[ -n $sums ]]; then
      say "$table: $rows rows and the totals match"
    else
      say "$table: $rows rows match"
    fi
    unset "live_rows[$table]"
  done <<<"$2"

  for table in "${!live_rows[@]}"; do
    say "$table: not in the backup"
    different=1
  done
  return "$different"
}

# Makes the restored database the live one, and keeps the live one under another
# name. Both renames happen, or neither.
# Parameters: none. The backend must be stopped.
# Returns: 0. Fails: when a database cannot be renamed.
swap() {
  sql postgres >/dev/null <<SQL
-- A database with an open connection cannot be renamed.
SELECT pg_terminate_backend(pid) FROM pg_stat_activity
WHERE datname IN ('$DATABASE', '$RESTORE_DATABASE');
BEGIN;
ALTER DATABASE $DATABASE RENAME TO $OLD_DATABASE;
ALTER DATABASE $RESTORE_DATABASE RENAME TO $DATABASE;
COMMIT;
SQL
}

# Removes the downloaded file and the second database, and starts the backend
# again if "replace" stopped it. It runs however the script ends.
# Parameters: none. Reads work and backend_stopped.
# Returns: 0. Fails: when one of them cannot be done.
clean_up() {
  rm -rf "$work"
  drop_database "$RESTORE_DATABASE" || say "could not remove $RESTORE_DATABASE"
  if [[ $backend_stopped == yes ]]; then
    docker start "$API_CONTAINER" >/dev/null
  fi
}

# Restores a backup, and compares it or makes it the live database.
# Parameters: check or replace.
# Returns: 0. Fails: with 1 when the backup does not match or cannot be used, and
# otherwise with the status of the failing command.
main() {
  local mode=${1-}
  if [[ $mode != check && $mode != replace ]]; then
    say "run it with check or with replace"
    return 1
  fi
  if [[ $(id -u) -ne 0 ]]; then
    say "run it with sudo"
    return 1
  fi

  require_accounts
  if [[ $mode == replace ]] && database_exists "$OLD_DATABASE"; then
    say "$OLD_DATABASE is left from an earlier replace: remove it first (docs/restore.md)"
    return 1
  fi

  # Global, because the trap also runs after this function has ended. Not in
  # /tmp, which can be held in the server's little memory.
  work=$(mktemp -d /var/tmp/spend-cairn-restore.XXXXXX)
  backend_stopped=no
  trap clean_up EXIT

  download "$work/database.dump"
  load "$work/database.dump"

  local restored live
  restored=$(figures "$RESTORE_DATABASE")
  if [[ -z $restored ]]; then
    say "FAIL, the backup holds no table"
    return 1
  fi

  if [[ $mode == check ]]; then
    live=$(figures "$DATABASE")
    if ! compare "$live" "$restored"; then
      say "FAIL, the backup differs from the live database. A change after the backup also does this."
      return 1
    fi
    say "PASS, the backup matches the live database"
    return 0
  fi

  local table rows
  while IFS='|' read -r table rows _; do
    say "$table: $rows rows in the backup"
  done <<<"$restored"
  docker stop "$API_CONTAINER" >/dev/null
  backend_stopped=yes
  say "backend stopped"
  swap
  say "the backup is now the live database. The old one is kept as $OLD_DATABASE."
  docker start "$API_CONTAINER" >/dev/null
  backend_stopped=no
  say "PASS, backend started. Now run start.sh, which checks that the app works."
}

main "$@"
