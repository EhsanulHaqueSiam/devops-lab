#!/usr/bin/env bash
# Checker for Stage 0: Rescue a broken Linux service and Git repo.
set -uo pipefail

REPO=/home/vagrant/statuspage-config
URL=http://127.0.0.1:8081/
results='[]'

add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

# 1. Script is executable
if [ -x /opt/statuspage/server.py ]; then
  add "Server script is executable" true "/opt/statuspage/server.py has execute permission." ""
else
  add "Server script is executable" false "/opt/statuspage/server.py is not executable." \
    "Run: sudo chmod +x /opt/statuspage/server.py"
fi

# 2. systemd service is active and enabled
if systemctl is-active --quiet statuspage && systemctl is-enabled --quiet statuspage; then
  add "systemd service active & enabled" true "statuspage.service is running and enabled on boot." ""
else
  state=$(systemctl is-active statuspage 2>/dev/null || true)
  enabled=$(systemctl is-enabled statuspage 2>/dev/null || true)
  add "systemd service active & enabled" false "active=${state:-unknown}, enabled=${enabled:-unknown}." \
    "Check ExecStart in /etc/systemd/system/statuspage.service, then run: sudo systemctl daemon-reload && sudo systemctl enable --now statuspage"
fi

# 3. UFW allows port 8081
if ufw status | grep -Eq '8081(/tcp)?\s+ALLOW'; then
  add "Firewall allows port 8081" true "UFW has an ALLOW rule for port 8081." ""
else
  add "Firewall allows port 8081" false "Port 8081 is not allowed in UFW." \
    "Run: sudo ufw allow 8081/tcp"
fi

# 4. Git repo on main with operational status merged
branch=$(git -C "$REPO" rev-parse --abbrev-ref HEAD 2>/dev/null || echo "unknown")
clean=$(git -C "$REPO" status --porcelain 2>/dev/null || echo "dirty")
if [ "$branch" = "main" ] && [ -z "$clean" ] && git -C "$REPO" merge-base --is-ancestor fix/enable-production main 2>/dev/null; then
  add "Git hotfix merged to main" true "main includes fix/enable-production and working tree is clean." ""
else
  add "Git hotfix merged to main" false "branch=$branch, clean=$([ -z "$clean" ] && echo yes || echo no)." \
    "In ~/statuspage-config, run: git checkout main && git merge fix/enable-production"
fi

# 5. HTTP endpoint responds with operational status
body=$(curl -s --max-time 3 "$URL" 2>/dev/null || true)
status_val=$(jq -r '.status // empty' <<<"$body" 2>/dev/null || true)
if [ "$status_val" = "operational" ]; then
  add "HTTP endpoint returns operational" true "GET $URL returned status=operational." ""
else
  add "HTTP endpoint returns operational" false "Got: ${body:-no response}." \
    "Make sure statuspage.service is running and ~/statuspage-config/status.json has status=operational."
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
