#!/usr/bin/env bash
# Reference solution for linux-service-rescue.
set -euo pipefail

sudo chmod +x /opt/statuspage/server.py
sudo sed -i 's|/opt/statuspage/serve.py|/opt/statuspage/server.py|' /etc/systemd/system/statuspage.service
sudo systemctl daemon-reload
sudo systemctl enable --now statuspage
sudo ufw allow 8081/tcp

sudo -u vagrant git -C /home/vagrant/statuspage-config checkout main
sudo -u vagrant git -C /home/vagrant/statuspage-config merge --no-edit fix/enable-production
sleep 1
