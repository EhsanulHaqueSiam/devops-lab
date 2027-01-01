#!/usr/bin/env bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

apt-get update -y
apt-get install -y \
  ca-certificates curl git jq python3 python3-pip \
  vim nano htop net-tools dnsutils iputils-ping ufw cron \
  docker.io docker-compose-v2

systemctl enable --now docker
usermod -aG docker vagrant

if ! command -v code-server >/dev/null 2>&1; then
  curl -fsSL https://code-server.dev/install.sh | sh
fi

apt-get autoremove -y
apt-get clean
rm -rf /var/lib/apt/lists/* /tmp/*
