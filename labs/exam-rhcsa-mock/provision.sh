#!/usr/bin/env bash
# Provision RHCSA-style practice lab.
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

  RHCSA Practice Lab (Independent Objective-Aligned Mock)
  -------------------------------------------------------
  Complete all 5 objectives in the Mock Exam Lab tab, then press Check my work.

EOF
echo "==> Provisioning complete"
