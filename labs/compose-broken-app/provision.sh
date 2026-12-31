#!/usr/bin/env bash
# Provision the "broken Docker Compose app" lab.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

echo "==> Installing Docker Engine and the Compose plugin"
if ! command -v docker >/dev/null 2>&1; then
  apt-get update -y
  if ! apt-get install -y docker.io docker-compose-v2 curl jq; then
    echo "==> distro packages unavailable, falling back to get.docker.com"
    curl -fsSL https://get.docker.com | sh
    apt-get install -y curl jq
  fi
fi
systemctl enable --now docker
usermod -aG docker vagrant

echo "==> Pre-pulling images so the lab works offline"
for image in nginx:1.27-alpine python:3.12-alpine redis:7-alpine; do
  docker pull -q "$image"
done

echo "==> Installing the (broken) app into /home/vagrant/app"
rm -rf /home/vagrant/app
mv /tmp/lab-app /home/vagrant/app
chown -R vagrant:vagrant /home/vagrant/app

echo "==> Starting the app in its broken state"
cd /home/vagrant/app
docker compose up -d || true

cat > /etc/motd <<'EOF'

  DevOps Lab: Fix a broken Docker Compose app
  -------------------------------------------
  The app lives in ~/app. Make  curl http://localhost:8080/  return a hit counter.
  Press "Check" in the portal when you think it's fixed.

EOF
echo "==> Provisioning complete"
