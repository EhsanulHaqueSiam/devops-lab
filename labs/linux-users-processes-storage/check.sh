#!/usr/bin/env bash
# Checker for linux-users-processes-storage.
set -uo pipefail

results='[]'
add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

if id deployer >/dev/null 2>&1 && id -nG deployer | grep -qw ops; then
  add "User deployer in group ops" true "deployer exists and belongs to ops." ""
else
  add "User deployer in group ops" false "User deployer missing or not in group ops." \
    "Run: sudo groupadd -f ops && sudo useradd -m -G ops deployer"
fi

if getfacl -p /srv/releases 2>/dev/null | grep -q '^user:deployer:rwx'; then
  add "ACL granted on /srv/releases" true "user:deployer:rwx ACL is set." ""
else
  add "ACL granted on /srv/releases" false "No user:deployer:rwx ACL on /srv/releases." \
    "Run: sudo setfacl -m u:deployer:rwx /srv/releases"
fi

if ! pgrep -f 'rogue-worker.sh' >/dev/null 2>&1; then
  add "Rogue worker terminated" true "rogue-worker.sh is no longer running." ""
else
  add "Rogue worker terminated" false "rogue-worker.sh is still running." \
    "Run: sudo pkill -f rogue-worker.sh"
fi

if swapon --show=NAME --noheadings 2>/dev/null | grep -qx '/swapfile-lab'; then
  add "256 MB swap file active" true "/swapfile-lab is active in swapon --show." ""
else
  add "256 MB swap file active" false "/swapfile-lab is not active." \
    "Run: sudo fallocate -l 256M /swapfile-lab && sudo chmod 600 /swapfile-lab && sudo mkswap /swapfile-lab && sudo swapon /swapfile-lab"
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
