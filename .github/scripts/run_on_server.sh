#!/usr/bin/env bash
# Deploys one commit: runs the Systems Manager document spend-cairn-deploy on
# the server, waits for it, and shows the result. The workflow's log is public,
# so only the lines that our server scripts mark as their own are printed, and
# errors have account numbers, addresses and server IDs hidden.
#
# Parameters: the commit's 40 character ID. Reads POLL_SECONDS, the pause
# between two questions to AWS, 10 if not set.
# Returns: exit status 0 when the deployment succeeded.
# Fails: exit status 1 when it did not, when no server answered or when it did
# not end in time. Stops with AWS's status when AWS refuses a call.
set -euo pipefail
# Without this, a failure inside $(...) would be missed.
shopt -s inherit_errexit

readonly DOCUMENT='spend-cairn-deploy'
readonly TARGET='Key=tag:Name,Values=spend-cairn-server'
readonly PAUSE=${POLL_SECONDS:-10}

# Copies its input to its output, with private values hidden.
# Parameters: none.
# Returns: 0. Fails: never.
hide() {
  sed -E -e 's/[0-9]{12}/ACCOUNT/g' -e 's/([0-9]{1,3}[.-]){3}[0-9]{1,3}/ADDRESS/g' \
    -e 's/m?i-[0-9a-f]{8,}/SERVER/g'
}

# Calls AWS's Systems Manager.
# Parameters: the arguments for "aws ssm".
# Returns: its exit status. Fails: when AWS refuses the call.
ssm() {
  aws ssm "$@" 2> >(hide >&2)
}

# Sends the command and waits for its end.
# Parameters: the commit's ID.
# Returns: 0 when it succeeded. Fails: as described at the top.
main() {
  local command_id server='None' status='Pending'
  # A server that does not take the command within a minute is not running.
  command_id=$(ssm send-command --document-name "$DOCUMENT" --targets "$TARGET" \
    --parameters "commit=$1" --timeout-seconds 60 \
    --query Command.CommandId --output text)

  for _ in $(seq 12); do
    sleep "$PAUSE"
    server=$(ssm list-command-invocations --command-id "$command_id" \
      --query 'CommandInvocations[0].InstanceId' --output text)
    [[ $server == None ]] || break
  done
  if [[ $server == None ]]; then
    echo "::error::No server took the command. Check that it is running."
    return 1
  fi

  # 25 minutes, a little more than the document allows the script.
  for _ in $(seq 150); do
    status=$(ssm get-command-invocation --command-id "$command_id" --instance-id "$server" \
      --query Status --output text)
    case $status in
      Pending | InProgress | Delayed) sleep "$PAUSE" ;;
      *) break ;;
    esac
  done

  local output
  output=$(ssm get-command-invocation --command-id "$command_id" --instance-id "$server" \
    --query StandardOutputContent --output text)
  grep -E '^spend-cairn-(deploy|start): ' <<<"$output" || true

  if [[ $status != Success ]]; then
    echo "::error::The deployment did not succeed (status $status). The full output is in the AWS console, under Systems Manager, Run Command."
    return 1
  fi
}

main "$1"
