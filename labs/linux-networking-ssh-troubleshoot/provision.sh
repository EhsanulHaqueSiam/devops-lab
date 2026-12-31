#!/usr/bin/env bash
# Provision Stage 0 lab: Linux networking, DNS, SSH, rsync, and UFW.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

apt-get update -y
apt-get install -y rsync ufw curl jq dnsutils

rm -rf /home/vagrant/sync-src /home/vagrant/sync-dst
mkdir -p /home/vagrant/sync-src /home/vagrant/sync-dst
echo "hello-from-src" > /home/vagrant/sync-src/data.txt
echo "config=v1" > /home/vagrant/sync-src/app.cfg
chown -R vagrant:vagrant /home/vagrant/sync-src /home/vagrant/sync-dst

ufw --force reset
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp
ufw --force enable

echo "==> Provisioning complete"
