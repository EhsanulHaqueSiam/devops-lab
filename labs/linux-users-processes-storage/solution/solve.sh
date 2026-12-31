#!/usr/bin/env bash
set -euo pipefail
groupadd -f ops
id deployer >/dev/null 2>&1 || useradd -m -s /bin/bash -G ops deployer
usermod -aG ops deployer
setfacl -m u:deployer:rwx /srv/releases
pkill -f rogue-worker.sh || true
if [ ! -f /swapfile-lab ]; then
  fallocate -l 256M /swapfile-lab
  chmod 600 /swapfile-lab
  mkswap /swapfile-lab
fi
swapon --show=NAME --noheadings | grep -qx '/swapfile-lab' || swapon /swapfile-lab
