#!/usr/bin/env bash
set -euo pipefail
grep -q 'api.internal' /etc/hosts || echo '127.0.0.1 api.internal' >> /etc/hosts
su - vagrant -c '
  [ -f ~/.ssh/id_ed25519 ] || ssh-keygen -t ed25519 -N "" -f ~/.ssh/id_ed25519
  cat > ~/.ssh/config <<EOF
Host localbox
  HostName 127.0.0.1
  User vagrant
  IdentityFile ~/.ssh/id_ed25519
EOF
  chmod 600 ~/.ssh/config
  rsync -av ~/sync-src/ ~/sync-dst/
'
ufw allow 8085/tcp
