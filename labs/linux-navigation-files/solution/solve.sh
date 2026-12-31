#!/usr/bin/env bash
set -euo pipefail
OPS=/home/vagrant/ops
chmod 600 "$OPS/secret.key"
chmod +x "$OPS/run.sh"
ln -sfn "$OPS/releases/v2" "$OPS/current"
tar -czf "$OPS/backup.tar.gz" -C "$OPS/releases" v2
grep -c 'ERROR' "$OPS/server.log" > "$OPS/error_count.txt"
chown -R vagrant:vagrant "$OPS"
