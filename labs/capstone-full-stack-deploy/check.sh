#!/usr/bin/env bash
# Checker for Stage 10 Capstone.
set -uo pipefail

DIR=/home/vagrant/capstone
URL=http://127.0.0.1:8090/
PROM=http://127.0.0.1:9091
results='[]'

add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

# 1. Production web endpoint returns incrementing hits
b1=$(curl -s --max-time 4 "$URL" 2>/dev/null || true)
b2=$(curl -s --max-time 4 "$URL" 2>/dev/null || true)
h1=$(jq -r '.hits // empty' <<<"$b1" 2>/dev/null || true)
h2=$(jq -r '.hits // empty' <<<"$b2" 2>/dev/null || true)
if [ -n "$h1" ] && [ -n "$h2" ] && [ "$h2" -gt "$h1" ]; then
  add "Web + API + Redis stack healthy" true "Counter incremented from $h1 to $h2 on $URL." ""
else
  add "Web + API + Redis stack healthy" false "Endpoint did not return incrementing hits (got: ${b1:-no response})." \
    "Fix ports ('8090:80') and REDIS_HOST ('redis') in ~/capstone/docker-compose.yml and run 'docker compose up -d'."
fi

# 2. Prometheus scrapes capstone-api cleanly
health=$(curl -s --max-time 3 "$PROM/api/v1/targets" 2>/dev/null \
  | jq -r '.data.activeTargets[] | select(.labels.job=="capstone-api") | .health' 2>/dev/null || true)
if [ "$health" = "up" ]; then
  add "Prometheus scraping capstone-api" true "Target capstone-api is UP in Prometheus." ""
else
  add "Prometheus scraping capstone-api" false "Target capstone-api health is '${health:-missing}'." \
    "Fix target in ~/capstone/prometheus/prometheus.yml to 'api:5000' and restart prometheus."
fi

# 3. Backup script executable, ran, and scheduled in cron
cron_list=$(crontab -u vagrant -l 2>/dev/null || true)
if [ -x "$DIR/backup.sh" ] && [ -f /var/backups/capstone/latest.txt ] && grep -q '/home/vagrant/capstone/backup.sh' <<<"$cron_list"; then
  add "Automated backup configured" true "backup.sh is executable, scheduled in cron, and latest.txt exists." ""
else
  add "Automated backup configured" false "Missing executable backup.sh, cron entry, or /var/backups/capstone/latest.txt." \
    "chmod +x ~/capstone/backup.sh, run it once, and schedule it in crontab for vagrant."
fi

# 4. All fixes committed cleanly in Git
clean=$(git -C "$DIR" status --porcelain 2>/dev/null || echo "dirty")
commits=$(git -C "$DIR" rev-list --count HEAD 2>/dev/null || echo "0")
if [ -z "$clean" ] && [ "$commits" -ge 2 ]; then
  add "Changes tracked cleanly in Git" true "Working tree is clean with $commits commits." ""
else
  add "Changes tracked cleanly in Git" false "Working tree dirty or no new commit yet (commits=$commits)." \
    "Run 'git add -A && git commit -m \"Fix capstone stack\"' in ~/capstone."
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
