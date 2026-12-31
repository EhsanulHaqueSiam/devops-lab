#!/usr/bin/env bash
# Reference solution for exam-rhcsa-mock.
set -euo pipefail

groupadd -f sysadmins
id sarah >/dev/null 2>&1 || useradd -m -s /bin/bash -G sysadmins sarah
usermod -aG sysadmins sarah
echo 'sarah ALL=(ALL) NOPASSWD: ALL' > /etc/sudoers.d/sarah
chmod 0440 /etc/sudoers.d/sarah

mkdir -p /srv/collab
chgrp sysadmins /srv/collab
chmod 2770 /srv/collab

if [ ! -f /swapfile-rhcsa ]; then
  fallocate -l 256M /swapfile-rhcsa
  chmod 600 /swapfile-rhcsa
  mkswap /swapfile-rhcsa
fi
swapon --show=NAME --noheadings | grep -qx '/swapfile-rhcsa' || swapon /swapfile-rhcsa
grep -q '/swapfile-rhcsa' /etc/fstab || echo '/swapfile-rhcsa none swap sw 0 0' >> /etc/fstab

cat > /etc/systemd/system/rhcsa-web.service <<'UNIT'
[Unit]
Description=RHCSA Practice HTTP Service
After=network.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 -m http.server 8095 --directory /srv/collab
Restart=on-failure

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now rhcsa-web.service
ufw allow 8095/tcp

tar -czf /root/etc-hosts.tar.gz /etc/hosts
sleep 1
