#!/usr/bin/env bash
# Checker for Stage 9: SRE incident response.
set -uo pipefail

URL=http://127.0.0.1:8089/
FLOOD=/var/log/chaos-app/flood.log
PM=/home/vagrant/postmortem.md
results='[]'

add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

# 1. Runaway log-flood service is stopped and disabled
if ! systemctl is-active --quiet chaos-logflood && ! systemctl is-enabled --quiet chaos-logflood 2>/dev/null; then
  add "Runaway service stopped & disabled" true "chaos-logflood.service is inactive and disabled." ""
else
  add "Runaway service stopped & disabled" false "chaos-logflood.service is still active or enabled." \
    "Run: sudo systemctl disable --now chaos-logflood.service"
fi

# 2. Bloated log file cleaned up (< 1 MB)
size=$(stat -c%s "$FLOOD" 2>/dev/null || echo 0)
if [ "$size" -lt 1048576 ]; then
  add "Bloated log reclaimed" true "$FLOOD is now $size bytes." ""
else
  add "Bloated log reclaimed" false "$FLOOD is still $size bytes (> 1 MB)." \
    "Truncate or remove it: sudo truncate -s 0 /var/log/chaos-app/flood.log"
fi

# 3. Production endpoint returns 200 healthy
body=$(curl -s --max-time 3 "$URL" 2>/dev/null || true)
st=$(jq -r '.status // empty' <<<"$body" 2>/dev/null || true)
if [ "$st" = "healthy" ]; then
  add "Production traffic restored" true "GET $URL returned status=healthy." ""
else
  add "Production traffic restored" false "GET $URL returned: ${body:-no response}." \
    "Fix proxy_pass in /etc/nginx/sites-available/prod to http://127.0.0.1:9001 and reload nginx."
fi

# 4. Postmortem written with Root Cause and Action Items
if [ -f "$PM" ] && grep -qi "root cause" "$PM" && grep -qi "action" "$PM"; then
  add "Postmortem documented" true "Found ~/postmortem.md with root cause and action items." ""
else
  add "Postmortem documented" false "~/postmortem.md is missing or lacks Root Cause / Action Items." \
    "Create ~/postmortem.md with headings for 'Root Cause' and 'Action Items'."
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
