#!/usr/bin/env bash
# Puts one commit of spend-cairn's main branch on the server and starts it. The
# Deploy workflow runs it through the Systems Manager document
# spend-cairn-deploy (deploy-document.json), which takes this file from
# origin/main, so that a rollback never brings back an old copy of it.
#
# The workflow's log is public and shows only the lines that start with
# "spend-cairn-deploy: " or "spend-cairn-start: ", so they hold no address or
# account number. They are printed first, because AWS cuts off long output.
# The rest of start.sh's output follows, for the AWS console.
#
# Parameters: the commit's 40 character ID.
# Returns: 0 when the commit is running and every check of its start.sh passed.
# Fails: 1 when the commit is refused. Otherwise with start.sh's exit status.
# With its status 3 nothing was changed, and the server's copy goes back to the
# commit it was on.
set -euo pipefail
# Without this, a failure inside $(...) would be missed.
shopt -s inherit_errexit

# Git looks for its settings here. AWS's agent gives no HOME.
export HOME=/root

# Where docs/aws-setup.md says the server's copy of the repository is.
readonly REPOSITORY_FOLDER='/opt/spend-cairn'
# The server's own service for facts about itself. Only the server reaches it.
readonly METADATA_URL='http://169.254.169.254/latest'
# start.sh's exit status when it changed nothing.
readonly NOTHING_CHANGED=3
# The lines that may be shown in a public log.
readonly OUR_LINES='^spend-cairn-(deploy|start): '

# Prints one line of progress.
# Parameters: the words to print.
# Returns: 0. Fails: never.
say() {
  echo "spend-cairn-deploy: $*"
}

# Runs Git on the server's copy of the repository.
# Parameters: the arguments for "git".
# Returns: its exit status. Fails: when it fails.
repo() {
  git -C "$REPOSITORY_FOLDER" "$@"
}

# Reads the server's public IP address. It is never printed.
# Parameters: none.
# Returns: 0 and prints the address. Fails: when the server cannot tell it.
server_address() {
  local token
  token=$(curl -fsS --retry 5 -X PUT "$METADATA_URL/api/token" \
    -H 'X-aws-ec2-metadata-token-ttl-seconds: 60')
  curl -fsS --retry 5 -H "X-aws-ec2-metadata-token: $token" \
    "$METADATA_URL/meta-data/public-ipv4"
}

# Asks for the backend's health through Caddy, as a phone would.
# Parameters: the server's public address.
# Returns: 0 when healthy, 1 otherwise. Fails: never else.
healthy() {
  curl -fsS --max-time 2 --connect-to '::127.0.0.1:443' \
    "https://$1/actuator/health" 2>/dev/null | grep -q '"status":"UP"'
}

# Asks for the backend's health every second until a file appears, and adds up
# the time without a healthy answer. The result is right to a few seconds.
# Parameters: the server's public address, the file to wait for.
# Returns: 0 and prints the seconds. Fails: never.
watch_health() {
  local down_since='' total=0
  while [[ ! -e $2 ]]; do
    if healthy "$1"; then
      if [[ -n $down_since ]]; then
        total=$((total + $(date +%s) - down_since))
        down_since=''
      fi
    elif [[ -z $down_since ]]; then
      down_since=$(date +%s)
    fi
    sleep 1
  done
  [[ -z $down_since ]] || total=$((total + $(date +%s) - down_since))
  echo "$total"
}

# Checks the commit, checks it out, runs its start.sh and reports.
# Parameters: the commit's 40 character ID.
# Returns: 0 when everything runs. Fails: as described at the top.
main() {
  local commit=${1:-}
  if [[ $(id -u) -ne 0 ]]; then
    say "run it as root"
    return 1
  fi
  if [[ ! $commit =~ ^[0-9a-f]{40}$ ]]; then
    say "refused: give a commit's 40 character ID"
    return 1
  fi
  repo fetch --quiet origin main
  if ! repo merge-base --is-ancestor "$commit" origin/main 2>/dev/null; then
    say "refused: the commit is not on main"
    return 1
  fi
  if ! repo cat-file -e "$commit:infra/start.sh" 2>/dev/null; then
    say "refused: the commit has no start script"
    return 1
  fi

  local address previous
  address=$(server_address)
  previous=$(repo rev-parse HEAD)
  repo checkout --quiet --detach "$commit"

  # Global, because the trap also runs after this function has ended.
  work=$(mktemp -d)
  watcher=''
  trap '[[ -z $watcher ]] || kill "$watcher" 2>/dev/null || true; rm -rf "$work"' EXIT

  watch_health "$address" "$work/stop" >"$work/seconds" &
  watcher=$!
  local status=0
  bash "$REPOSITORY_FOLDER/infra/start.sh" >"$work/log" 2>&1 || status=$?
  touch "$work/stop"
  wait "$watcher"
  watcher=''

  if [[ $status -eq $NOTHING_CHANGED ]]; then
    repo checkout --quiet --detach "$previous"
  fi

  grep -E "$OUR_LINES" "$work/log" || true
  say "no answer for about $(<"$work/seconds") seconds"
  case $status in
    0) say "deployed commit ${commit:0:7}" ;;
    "$NOTHING_CHANGED") say "failed, and nothing was changed" ;;
    *) say "failed: the server may run a mix of old and new, deploy an earlier tag" ;;
  esac
  grep -vE "$OUR_LINES" "$work/log" || true
  return "$status"
}

main "$@"
