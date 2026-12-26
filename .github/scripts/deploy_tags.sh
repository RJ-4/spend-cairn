#!/usr/bin/env bash
# The version tags of spend-cairn, such as v0.1.0. A tag names what has run on
# the server: both service versions and the Compose and Caddy settings. Run it
# in a clone with all tags and origin/main:
#
#   bash .github/scripts/deploy_tags.sh commit v0.1.0
#   bash .github/scripts/deploy_tags.sh next COMMIT
#
# Parameters: "commit" and a tag, or "next" and a commit's ID.
# Returns: exit status 0, with the commit's ID or the tag on standard output.
# Fails: exit status 1 when the tag or the call is refused.
set -euo pipefail

# What a version tag looks like.
readonly VERSION_TAG='^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$'

# Prints why something is refused, in GitHub's form for errors.
# Parameters: the words to print.
# Returns: 1, always. Fails: never else.
refuse() {
  echo "::error::$*" >&2
  return 1
}

# Picks the highest version tag from standard input.
# Parameters: none. The tags come on standard input, one on each line.
# Returns: 0, and prints the tag, or nothing when there is none. Fails: never.
highest() {
  grep -E "$VERSION_TAG" | sort -V | tail -n 1 || true
}

# Prints the commit that a tag names, if it may be deployed.
# Parameters: the tag.
# Returns: 0 and prints the commit's ID. Fails: with 1 when it is not a version
# tag, does not exist or is not on main.
commit_of() {
  [[ $1 =~ $VERSION_TAG ]] || refuse "Give a tag such as v0.1.0, or leave the field empty." || return 1
  local commit
  commit=$(git rev-parse --verify --quiet "refs/tags/$1^{commit}") ||
    refuse "There is no tag $1." || return 1
  git merge-base --is-ancestor "$commit" origin/main ||
    refuse "The tag $1 is not on main." || return 1
  echo "$commit"
}

# Prints the tag that a deployed commit gets: the one it has, or else the next
# one, which raises the last number. The first is v0.1.0.
# Parameters: the commit's ID.
# Returns: 0 and prints the tag. Fails: when Git does not know the commit.
tag_for() {
  local tag latest
  tag=$(git tag --points-at "$1" | highest)
  if [[ -z $tag ]]; then
    latest=$(git tag --list | highest)
    if [[ -z $latest ]]; then
      tag='v0.1.0'
    else
      tag="${latest%.*}.$((${latest##*.} + 1))"
    fi
  fi
  echo "$tag"
}

case ${1:-} in
  commit) commit_of "${2:-}" ;;
  next) tag_for "${2:-}" ;;
  *) refuse "Say commit or next." ;;
esac
