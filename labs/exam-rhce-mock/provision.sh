#!/usr/bin/env bash
# Provision RHCE-style Ansible practice lab.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

apt-get update -y
apt-get install -y ansible curl jq

mkdir -p /home/vagrant/rhce/roles
chown -R vagrant:vagrant /home/vagrant/rhce

cat > /etc/motd <<'EOF'

  RHCE Practice Lab (Independent Ansible Objective-Aligned Mock)
  --------------------------------------------------------------
  Workspace: ~/rhce
  Complete all tasks in the Mock Exam Lab tab, then press Check my work.

EOF
echo "==> Provisioning complete"
