#!/usr/bin/env bash
# Tests deploy_tags.sh with a throwaway Git repository, and run_on_server.sh with
# a made-up "aws" command. CI runs it on every push.
#
# Parameters: none.
# Returns: exit status 0 when every case gives the expected answer.
# Fails: exit status 1 when a case does not.
set -euo pipefail

SCRIPTS=$(cd "$(dirname "$0")" && pwd)
readonly SCRIPTS
work=$(mktemp -d)
readonly work
trap 'rm -rf "$work"' EXIT
failed=0

# Counts and reports a wrong answer.
# Parameters: what is checked, the expected answer, the answer found.
# Returns: 0. Fails: never, a wrong answer is only counted.
expect() {
  if [[ $2 != "$3" ]]; then
    echo "FAIL $1: expected '$2', found '$3'"
    failed=$((failed + 1))
  fi
}

# Runs deploy_tags.sh in the throwaway repository.
# Parameters: its arguments.
# Returns: 0 and prints its answer, or "refused". Fails: never.
tags() {
  (cd "$work/repo" && bash "$SCRIPTS/deploy_tags.sh" "$@" 2>/dev/null) || echo "refused"
}

# Makes one empty commit in the throwaway repository.
# Parameters: its message.
# Returns: 0 and prints the commit's ID. Fails: when Git fails.
commit() {
  git -C "$work/repo" -c user.name=test -c user.email=test@example.com \
    commit --quiet --allow-empty --no-verify --no-gpg-sign -m "$1"
  git -C "$work/repo" rev-parse HEAD
}

git init --quiet "$work/repo"
first=$(commit first)
second=$(commit second)
git -C "$work/repo" update-ref refs/remotes/origin/main "$second"
off_main=$(commit "not merged")

expect "REL-2 the first tag" v0.1.0 "$(tags next "$first")"
git -C "$work/repo" tag v0.1.0 "$first"
expect "REL-2 the next tag" v0.1.1 "$(tags next "$second")"
expect "REL-2 a tagged commit keeps its tag" v0.1.0 "$(tags next "$first")"
git -C "$work/repo" tag v0.1.9 "$first"
git -C "$work/repo" tag v0.1.10 "$first"
git -C "$work/repo" tag v9.0.0-rc1 "$first"
expect "REL-2 10 is above 9, and other tags are ignored" v0.1.11 "$(tags next "$second")"

expect "REL-2 a tag gives its commit" "$first" "$(tags commit v0.1.0)"
expect "REL-2 a missing tag" refused "$(tags commit v5.0.0)"
git -C "$work/repo" tag v0.2.0 "$off_main"
expect "REL-2 a tag that is not on main" refused "$(tags commit v0.2.0)"
expect "REL-2 a commit ID is not a tag" refused "$(tags commit "$first")"
expect "REL-2 a branch is not a tag" refused "$(tags commit main)"
expect "REL-2 an unknown action" refused "$(tags remove v0.1.0)"

# The made-up "aws". STATUS says how the command ends, SERVER which server took it.
mkdir "$work/bin"
cat >"$work/bin/aws" <<'AWS'
#!/usr/bin/env bash
case "$*" in
  *send-command*) echo "made-up-command" ;;
  *list-command-invocations*) echo "${SERVER:-i-0123456789abcdef0}" ;;
  *"--query Status"*) echo "${STATUS:-Success}" ;;
  *StandardOutputContent*)
    echo "spend-cairn-start: backend: PASS"
    echo "api-1  | planted-private-line"
    echo "spend-cairn-caddy-1  | planted-private-line"
    echo "spend-cairn-deploy: no answer for about 12 seconds"
    ;;
esac
AWS
chmod +x "$work/bin/aws"

# Runs run_on_server.sh against the made-up "aws".
# Parameters: none. Passes SERVER and STATUS on.
# Returns: its exit status, and prints its output. Fails: when the script does.
deploy() {
  PATH="$work/bin:$PATH" POLL_SECONDS=0 bash "$SCRIPTS/run_on_server.sh" \
    0000000000000000000000000000000000000000 2>&1
}

status=0
output=$(deploy) || status=$?
expect "REL-2 a successful deployment" 0 "$status"
expect "SEC-6 only our own lines reach the public log" \
  $'spend-cairn-start: backend: PASS\nspend-cairn-deploy: no answer for about 12 seconds' "$output"

status=0
output=$(STATUS=Failed deploy) || status=$?
expect "REL-2 a failed deployment fails the run" 1 "$status"
expect "SEC-6 a failure shows no container output" 0 "$(grep -c planted <<<"$output" || true)"

status=0
output=$(SERVER=None deploy) || status=$?
expect "REL-2 no server took the command" 1 "$status"

if ((failed > 0)); then
  echo "$failed cases failed"
  exit 1
fi
echo "All cases passed"
