#!/usr/bin/env bash
# Checker for linux-networking-ssh-troubleshoot.
set -uo pipefail

results='[]'
add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

if getent hosts api.internal 2>/dev/null | grep -q '127\.0\.0\.1'; then
  add "DNS /etc/hosts resolves api.internal" true "api.internal resolves to 127.0.0.1." ""
else
  add "DNS /etc/hosts resolves api.internal" false "api.internal does not resolve to 127.0.0.1." \
    "Run: echo '127.0.0.1 api.internal' | sudo tee -a /etc/hosts"
fi

if [ -f /home/vagrant/.ssh/id_ed25519 ] && [ -f /home/vagrant/.ssh/id_ed25519.pub ]; then
  add "Ed25519 SSH key pair generated" true "Found ~/.ssh/id_ed25519 and .pub." ""
else
  add "Ed25519 SSH key pair generated" false "Missing ~/.ssh/id_ed25519 key pair." \
    "Run: ssh-keygen -t ed25519 -N '' -f ~/.ssh/id_ed25519"
fi

if [ -f /home/vagrant/.ssh/config ] && grep -Eq '^Host\s+localbox' /home/vagrant/.ssh/config; then
  add "SSH config alias 'localbox' exists" true "Found Host localbox in ~/.ssh/config." ""
else
  add "SSH config alias 'localbox' exists" false "Missing Host localbox in ~/.ssh/config." \
    "Add 'Host localbox' with HostName 127.0.0.1 and User vagrant to ~/.ssh/config."
fi

if [ -f /home/vagrant/sync-dst/data.txt ] && [ -f /home/vagrant/sync-dst/app.cfg ]; then
  add "Files synced with rsync" true "data.txt and app.cfg are present in ~/sync-dst." ""
else
  add "Files synced with rsync" false "Files missing in ~/sync-dst." \
    "Run: rsync -av ~/sync-src/ ~/sync-dst/"
fi

if ufw status | grep -Eq '8085(/tcp)?\s+ALLOW'; then
  add "UFW allows port 8085/tcp" true "Found ALLOW rule for 8085/tcp." ""
else
  add "UFW allows port 8085/tcp" false "Port 8085/tcp is not allowed in UFW." \
    "Run: sudo ufw allow 8085/tcp"
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
