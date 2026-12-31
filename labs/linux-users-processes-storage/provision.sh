#!/usr/bin/env bash
# Provision Stage 0 lab: Users, ACLs, processes, and swap storage.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

apt-get update -y
apt-get install -y acl jq

mkdir -p /srv/releases
chmod 0750 /srv/releases

cat > /usr/local/bin/rogue-worker.sh <<'SH'
#!/usr/bin/env bash
while true; do sleep 5; done
SH
chmod +x /usr/local/bin/rogue-worker.sh
nohup /usr/local/bin/rogue-worker.sh >/dev/null 2>&1 </dev/null &

echo "==> Provisioning complete"
