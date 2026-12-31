#!/usr/bin/env bash
# Provision Stage 0 lab: Linux navigation, permissions, symlinks, tar, text processing.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

apt-get update -y
apt-get install -y jq

rm -rf /home/vagrant/ops
mkdir -p /home/vagrant/ops/releases/v1 /home/vagrant/ops/releases/v2

echo "version=1.0" > /home/vagrant/ops/releases/v1/app.conf
echo "version=2.0" > /home/vagrant/ops/releases/v2/app.conf
ln -s /home/vagrant/ops/releases/v1 /home/vagrant/ops/current

echo "TOP_SECRET_API_KEY" > /home/vagrant/ops/secret.key
chmod 0666 /home/vagrant/ops/secret.key

cat > /home/vagrant/ops/run.sh <<'SH'
#!/usr/bin/env bash
echo "ops-ok"
SH
chmod 0644 /home/vagrant/ops/run.sh

cat > /home/vagrant/ops/server.log <<'LOG'
2026-10-01 09:00:01 INFO  boot complete
2026-10-01 09:01:12 ERROR db connection timeout
2026-10-01 09:02:00 INFO  health ok
2026-10-01 09:03:45 WARN  slow query 910ms
2026-10-01 09:04:10 ERROR upstream 502
2026-10-01 09:05:22 INFO  request ok
2026-10-01 09:06:05 ERROR redis connection refused
2026-10-01 09:07:18 ERROR disk threshold exceeded
LOG

chown -R vagrant:vagrant /home/vagrant/ops
echo "==> Provisioning complete"
