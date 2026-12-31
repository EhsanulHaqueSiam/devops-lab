#!/usr/bin/env bash
# Reference solution for sre-incident-response.
set -euo pipefail

systemctl disable --now chaos-logflood.service || true
truncate -s 0 /var/log/chaos-app/flood.log
sed -i 's|127.0.0.1:9099|127.0.0.1:9001|' /etc/nginx/sites-available/prod
systemctl reload nginx

cat > /home/vagrant/postmortem.md <<'MD'
# Incident Postmortem: Checkout 502 & Disk Exhaustion

## Root Cause
1. nginx proxy_pass pointed to port 9099 instead of the healthy backend on port 9001.
2. chaos-logflood.service continuously wrote unbounded debug logs to /var/log/chaos-app/flood.log.

## Action Items
- Add automated upstream health checks and config validation in CI before reloading nginx.
- Configure logrotate and disk-usage alerts for /var/log/chaos-app.
MD
chown vagrant:vagrant /home/vagrant/postmortem.md
