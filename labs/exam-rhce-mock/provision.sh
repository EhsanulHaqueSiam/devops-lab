#!/usr/bin/env bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

apt-get update -y
apt-get install -y ansible curl jq

mkdir -p /home/vagrant/rhce/roles
chown -R vagrant:vagrant /home/vagrant/rhce

cat > /etc/motd <<'EOF'
  RHCE practice lab

  Work in ~/rhce. Complete the Ansible tasks in the Practice lab tab
  and select "Check my work".
EOF
echo "==> Provisioning complete"
