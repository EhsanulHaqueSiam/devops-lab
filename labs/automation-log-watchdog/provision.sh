#!/usr/bin/env bash
# Provision Stage 1 lab: Bash/Python automation & cron.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

echo "==> Installing base tools"
apt-get update -y
apt-get install -y python3 jq cron

systemctl enable --now cron

echo "==> Generating sample access logs in /var/log/webapp/access.log"
mkdir -p /var/log/webapp
cat > /var/log/webapp/access.log <<'LOG'
2026-10-01T10:00:01Z GET / 200 12ms
2026-10-01T10:00:04Z GET /api/items 200 34ms
2026-10-01T10:00:09Z POST /api/checkout 502 1201ms
2026-10-01T10:00:12Z GET /health 200 2ms
2026-10-01T10:00:15Z GET /api/items 404 9ms
2026-10-01T10:00:19Z POST /api/checkout 500 842ms
2026-10-01T10:00:22Z GET / 200 11ms
2026-10-01T10:00:25Z GET /api/orders 503 5002ms
2026-10-01T10:00:31Z GET /api/items 200 28ms
2026-10-01T10:00:39Z POST /api/checkout 500 910ms
LOG
chmod 0644 /var/log/webapp/access.log

mkdir -p /home/vagrant/bin
chown -R vagrant:vagrant /home/vagrant/bin

cat > /etc/motd <<'EOF'

  DevOps Lab: Build an automated log watchdog
  -------------------------------------------
  Read /var/log/webapp/access.log, build /home/vagrant/bin/log-report
  to write /home/vagrant/report.json, and schedule it in crontab.
  Press "Check" in the portal when ready.

EOF
echo "==> Provisioning complete"
