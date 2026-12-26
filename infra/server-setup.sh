#!/usr/bin/env bash
# Sets up a new SpendCairn server with Ubuntu 26.04 LTS on ARM: AWS's agent,
# swap space, Docker, its sign-in to ECR and AWS's command line tool. EC2 runs
# this file once, as root, on the first start (see docs/aws-setup.md). Running
# it again is safe.
#
# Parameters: none.
# Returns: exit status 0 when everything is in place.
# Fails: stops at the first command that fails, with that command's exit status.
set -euo pipefail

# Exact versions, so that a rebuilt server gets the same ones. To update Docker,
# change them here and run this script again on the server.
readonly DOCKER_VERSION='5:29.10.2-1~ubuntu.26.04~resolute'
readonly CONTAINERD_VERSION='2.4.3-1~ubuntu.26.04~resolute'
readonly COMPOSE_VERSION='5.8.1-1~ubuntu.26.04~resolute'

# Room for short peaks of memory use (design section 1.2).
readonly SWAP_FILE='/swapfile'
readonly SWAP_SIZE='1G'

# Where Docker, run as root, looks for its settings.
readonly DOCKER_CONFIG_DIR='/root/.docker'

# The server's own service for facts about itself. Only the server reaches it.
readonly METADATA_URL='http://169.254.169.254/latest'

export DEBIAN_FRONTEND=noninteractive

# Prints one line of progress. The mark at the start lets the owner pick these
# lines out of the server's start log, which also holds its addresses.
# Parameters: the words to print.
# Returns: 0. Fails: never.
say() {
  echo "spend-cairn-setup: $*"
}

# Runs apt-get, waiting up to 10 minutes while Ubuntu's own updates hold the lock.
# Parameters: the arguments for apt-get.
# Returns: apt-get's exit status. Fails: when apt-get fails.
apt_get() {
  apt-get -o DPkg::Lock::Timeout=600 "$@"
}

# Makes sure AWS's agent runs, and installs it if the image does not have it.
# Without the agent nobody can open the server, because there is no SSH.
# Parameters: none.
# Returns: 0. Fails: when the agent cannot be installed or started.
ensure_aws_agent() {
  # On a first start, snap may not be ready yet.
  snap wait system seed.loaded

  if snap list amazon-ssm-agent >/dev/null 2>&1; then
    say "AWS agent: already installed (snap)"
    snap start --enable amazon-ssm-agent
  elif systemctl cat amazon-ssm-agent.service >/dev/null 2>&1; then
    say "AWS agent: already installed (package)"
    systemctl enable --now amazon-ssm-agent.service
  else
    snap install amazon-ssm-agent --classic
    say "AWS agent: was missing, installed now"
  fi
}

# Creates the swap file, turns it on and keeps it on after a restart.
# Parameters: none.
# Returns: 0. Fails: when the file cannot be created or turned on.
add_swap() {
  if ! swapon --show=NAME --noheadings | grep -qx "$SWAP_FILE"; then
    [[ -f $SWAP_FILE ]] || fallocate -l "$SWAP_SIZE" "$SWAP_FILE"
    chmod 600 "$SWAP_FILE"
    mkswap "$SWAP_FILE"
    swapon "$SWAP_FILE"
  fi

  if ! grep -q "^$SWAP_FILE " /etc/fstab; then
    echo "$SWAP_FILE none swap sw 0 0" >>/etc/fstab
  fi
}

# Installs Docker and Docker Compose from Docker's own package source, as its
# guide for Ubuntu describes.
# Parameters: none.
# Returns: 0. Fails: when a download or an installation fails.
install_docker() {
  apt_get update
  apt_get install -y ca-certificates curl

  install -m 0755 -d /etc/apt/keyrings
  curl -fsSL --retry 5 https://download.docker.com/linux/ubuntu/gpg \
    -o /etc/apt/keyrings/docker.asc
  chmod a+r /etc/apt/keyrings/docker.asc

  local codename
  # shellcheck source=/dev/null
  codename=$(. /etc/os-release && echo "$VERSION_CODENAME")
  cat >/etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $codename
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF

  apt_get update
  apt_get install -y \
    "docker-ce=$DOCKER_VERSION" \
    "docker-ce-cli=$DOCKER_VERSION" \
    "containerd.io=$CONTAINERD_VERSION" \
    "docker-compose-plugin=$COMPOSE_VERSION"
  systemctl enable --now docker
}

# Lets Docker download our images from ECR with the server's role, so that no
# password is stored and nobody has to log in. Docker then asks Amazon's
# credential helper, for our own registry only. The registry's address holds the
# account number, so it is read from the server and never written in Git or
# printed. Replaces Docker's settings file, which holds nothing else.
# Parameters: none.
# Returns: 0. Fails: when the helper cannot be installed or the server cannot
# tell its account and region.
add_ecr_sign_in() {
  # Without this option, apt could add Ubuntu's own Docker beside Docker's.
  apt_get install -y --no-install-recommends amazon-ecr-credential-helper

  local token document registry
  token=$(curl -fsS --retry 5 -X PUT "$METADATA_URL/api/token" \
    -H 'X-aws-ec2-metadata-token-ttl-seconds: 60')
  document=$(curl -fsS --retry 5 -H "X-aws-ec2-metadata-token: $token" \
    "$METADATA_URL/dynamic/instance-identity/document")
  registry=$(python3 -c '
import json, sys
facts = json.load(sys.stdin)
print(facts["accountId"] + ".dkr.ecr." + facts["region"] + ".amazonaws.com")
' <<<"$document")

  install -m 0700 -d "$DOCKER_CONFIG_DIR"
  printf '{"credHelpers": {"%s": "ecr-login"}}\n' "$registry" \
    >"$DOCKER_CONFIG_DIR/config.json"
  say "ECR sign-in: ready"
}

# Installs AWS's command line tool from its official snap. start.sh uses it to
# read the secrets in Parameter Store. The channel is named, because the snap's
# default one can hold version 1. The snap updates itself.
# Parameters: none.
# Returns: 0. Fails: when the tool cannot be installed or does not start.
install_aws_cli() {
  if ! snap list aws-cli >/dev/null 2>&1; then
    snap install aws-cli --classic --channel=v2/stable
  fi
  say "$(/snap/bin/aws --version)"
}

# Runs the five parts and prints what is now on the server. The agent comes
# first, so that the server can be opened even if a later part fails.
# Parameters: none.
# Returns: 0. Fails: when any part fails.
main() {
  say "started"
  ensure_aws_agent
  add_swap
  install_docker
  add_ecr_sign_in
  install_aws_cli

  say "$(docker --version)"
  say "$(docker compose version)"
  say "swap: $(swapon --show=NAME,SIZE --noheadings)"
  say "finished"
}

main "$@"
