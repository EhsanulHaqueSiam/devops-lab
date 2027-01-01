#!/usr/bin/env bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

apt-get update -y
apt-get install -y python3 curl jq ufw cron acl

ufw --force reset
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp
ufw --force enable

cat > /etc/motd <<'EOF'
  RHCSA practice lab

  Complete the five tasks in the Practice lab tab.
  Select "Check my work" when you finish.
EOF
echo "==> Provisioning complete"
