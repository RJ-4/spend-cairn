#!/usr/bin/env bash
# Creates SpendCairn's database and its owner sc_owner, an ordinary account and no
# superuser, as on a developer's PC (spend-cairn-api's README). PostgreSQL's own
# superuser, postgres, then loses its password, so it works only from inside the
# database's container.
#
# The image runs this file from /docker-entrypoint-initdb.d, only when it creates
# the database on an empty volume. It runs or sources the file, depending on
# whether it is executable, so there is no "set" or "exit" here: in a sourced file
# they would act on the image's own script.
#
# If it fails halfway, the image does not run it again, and the backend cannot
# sign in. Then remove the half-made database and start again, on the server.
# ONLY for a database that was never used, because the volume is the database:
#
#   sudo docker rm --force spend-cairn-db-1
#   sudo docker volume rm spend-cairn_db-data
#   sudo bash /opt/spend-cairn/infra/start.sh
#
# Parameters: none. Reads POSTGRES_PASSWORD, which becomes sc_owner's password.
# Returns: 0. Fails: when a statement fails, and then the image stops.

# psql reads the password from the environment itself and quotes it, so it is
# never part of a command line or pasted into SQL.
psql -v ON_ERROR_STOP=1 --no-psqlrc --username postgres --dbname postgres <<'SQL'
-- A failed statement is written to the log, and one below holds the password.
SET log_min_error_statement = panic;
ALTER ROLE postgres PASSWORD NULL;
\getenv password POSTGRES_PASSWORD
CREATE ROLE sc_owner LOGIN PASSWORD :'password';
CREATE DATABASE spendcairn OWNER sc_owner;
SQL
