#!/usr/bin/env bash
# Checker contract: print ONE JSON object on the last line of stdout:
#   {"passed": bool, "checks": [{"name", "passed", "message", "hint"}]}
# Runs as root inside the VM. Always exit 0; report failures in the JSON.
set -uo pipefail
results='[]'
add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

if [ -f /tmp/example ]; then
  add "Example file exists" true "/tmp/example found." ""
else
  add "Example file exists" false "/tmp/example is missing." "Try: touch /tmp/example"
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
