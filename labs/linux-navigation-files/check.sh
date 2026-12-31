#!/usr/bin/env bash
# Checker for linux-navigation-files.
set -uo pipefail

OPS=/home/vagrant/ops
results='[]'
add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

mode=$(stat -c '%a' "$OPS/secret.key" 2>/dev/null || echo "")
if [ "$mode" = "600" ]; then
  add "secret.key locked to 600" true "secret.key has mode 600." ""
else
  add "secret.key locked to 600" false "secret.key mode is '${mode:-missing}' (expected 600)." \
    "Run: chmod 600 ~/ops/secret.key"
fi

if [ -x "$OPS/run.sh" ]; then
  add "run.sh is executable" true "run.sh has execute permission." ""
else
  add "run.sh is executable" false "run.sh is not executable." \
    "Run: chmod +x ~/ops/run.sh"
fi

target=$(readlink -f "$OPS/current" 2>/dev/null || echo "")
if [ -L "$OPS/current" ] && [ "$target" = "$OPS/releases/v2" ]; then
  add "current symlink points to v2" true "current -> $target." ""
else
  add "current symlink points to v2" false "current points to '${target:-missing}'." \
    "Run: ln -sfn ~/ops/releases/v2 ~/ops/current"
fi

if [ -f "$OPS/backup.tar.gz" ] && tar -tzf "$OPS/backup.tar.gz" 2>/dev/null | grep -q 'app.conf'; then
  add "backup.tar.gz contains v2/app.conf" true "Verified app.conf inside backup.tar.gz." ""
else
  add "backup.tar.gz contains v2/app.conf" false "backup.tar.gz missing or does not contain app.conf." \
    "Run: tar -czf ~/ops/backup.tar.gz -C ~/ops/releases v2"
fi

expected=$(grep -c 'ERROR' "$OPS/server.log" 2>/dev/null || echo 0)
got=$(tr -d '[:space:]' < "$OPS/error_count.txt" 2>/dev/null || echo "")
if [ "$got" = "$expected" ]; then
  add "ERROR count extracted accurately" true "error_count.txt contains $got." ""
else
  add "ERROR count extracted accurately" false "Expected $expected, got '${got:-missing}'." \
    "Run: grep -c 'ERROR' ~/ops/server.log > ~/ops/error_count.txt"
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
