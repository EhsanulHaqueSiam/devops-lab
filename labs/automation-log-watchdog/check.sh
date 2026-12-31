#!/usr/bin/env bash
# Checker for Stage 1: Build an automated log watchdog.
set -uo pipefail

SCRIPT=/home/vagrant/bin/log-report
REPORT=/home/vagrant/report.json
LOG=/var/log/webapp/access.log
results='[]'

add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

# 1. Script exists and is executable
if [ -x "$SCRIPT" ]; then
  add "Script is executable" true "$SCRIPT exists and is executable." ""
else
  add "Script is executable" false "$SCRIPT is missing or not executable." \
    "Create /home/vagrant/bin/log-report with a shebang (#!/usr/bin/env python3 or #!/usr/bin/env bash) and run chmod +x /home/vagrant/bin/log-report."
fi

# 2. Running the script produces valid JSON at /home/vagrant/report.json
rm -f "$REPORT"
if [ -x "$SCRIPT" ] && su - vagrant -c "$SCRIPT" >/dev/null 2>&1 && [ -f "$REPORT" ] && jq -e . "$REPORT" >/dev/null 2>&1; then
  add "Generates valid JSON report" true "$REPORT was generated and is valid JSON." ""
else
  add "Generates valid JSON report" false "Running $SCRIPT did not produce valid JSON at $REPORT." \
    "Test your script manually: /home/vagrant/bin/log-report && jq . /home/vagrant/report.json"
fi

# 3. Counts match the actual log file (including dynamic test: check against real counts)
expected_total=$(wc -l < "$LOG" | tr -d ' ')
expected_5xx=$(awk '$4 ~ /^5[0-9][0-9]$/ {c++} END {print c+0}' "$LOG")
got_total=$(jq -r '.total_requests // empty' "$REPORT" 2>/dev/null || true)
got_5xx=$(jq -r '.server_errors // empty' "$REPORT" 2>/dev/null || true)

if [ "$got_total" = "$expected_total" ] && [ "$got_5xx" = "$expected_5xx" ]; then
  add "Accurate request and 5xx counts" true "total_requests=$got_total, server_errors=$got_5xx." ""
else
  add "Accurate request and 5xx counts" false "Expected total_requests=$expected_total, server_errors=$expected_5xx; got total_requests=${got_total:-missing}, server_errors=${got_5xx:-missing}." \
    "Count all lines as total_requests and lines whose 4th column starts with 5 (500-599) as server_errors."
fi

# 4. Cron job is scheduled for vagrant user
cron_list=$(crontab -u vagrant -l 2>/dev/null || true)
if grep -Eq '^\*/5\s+\*\s+\*\s+\*\s+\*\s+.*(/home/vagrant/bin/log-report|\$HOME/bin/log-report)' <<<"$cron_list"; then
  add "Scheduled in crontab (every 5 min)" true "Found */5 cron entry for log-report." ""
else
  add "Scheduled in crontab (every 5 min)" false "No matching */5 * * * * cron entry found for vagrant." \
    "Run: (crontab -l 2>/dev/null; echo '*/5 * * * * /home/vagrant/bin/log-report') | crontab -"
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
