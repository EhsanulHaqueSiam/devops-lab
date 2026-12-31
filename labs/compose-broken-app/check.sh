#!/usr/bin/env bash
# Checker for "Fix a broken Docker Compose app".
#
# Contract (shared by every lab): print exactly one JSON object on the LAST line
# of stdout:  {"passed": bool, "checks": [{"name", "passed", "message", "hint"}]}
# The controller uploads this file and runs it with sudo inside the VM.
set -uo pipefail

APP_DIR=/home/vagrant/app
URL=http://localhost:8080/
results='[]'

add() { # add <name> <true|false> <message> <hint>
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}
compose() { docker compose --project-directory "$APP_DIR" -f "$APP_DIR/docker-compose.yml" "$@"; }
fetch() { # fetch <outfile> -> prints HTTP status (000 = no answer)
  local code
  code=$(curl -s -o "$1" -w '%{http_code}' --max-time 5 "$URL" 2>/dev/null) || true
  echo "${code:-000}"
}

# 1. All three services are running
running=$(compose ps --status running --services 2>/dev/null | tr '\n' ' ')
missing=""
for svc in web api redis; do
  grep -qw "$svc" <<<"$running" || missing+="$svc "
done
if [ -z "$missing" ]; then
  add "All services running" true "web, api and redis are up." ""
else
  add "All services running" false "Not running: ${missing% }." \
    "Run 'docker compose up -d' in ~/app, then 'docker compose logs <service>' to see why a container stopped."
fi

# 2. Something answers on port 8080
code=$(fetch /tmp/lab-check-1.json)
if [ "$code" != "000" ]; then
  add "Port 8080 answers" true "Got HTTP $code from $URL." ""
else
  add "Port 8080 answers" false "Nothing answered on $URL." \
    "Which port does nginx listen on inside its container? Compare it with the 'ports' mapping (HOST:CONTAINER)."
fi

# 3. nginx can reach the API
case "$code" in
  000) add "nginx reaches the API" false "Skipped: port 8080 is not answering yet." "Fix the previous check first." ;;
  502|504) add "nginx reaches the API" false "nginx returned $code (bad gateway / timeout)." \
    "nginx is up but cannot connect to api:5000. A server bound to 127.0.0.1 only accepts connections from inside its own container." ;;
  *) add "nginx reaches the API" true "The request got through nginx to the API." "" ;;
esac

# 4. The API talks to Redis and the counter increments
hits1=$(jq -r '.hits // empty' /tmp/lab-check-1.json 2>/dev/null || true)
code2=$(fetch /tmp/lab-check-2.json)
hits2=$(jq -r '.hits // empty' /tmp/lab-check-2.json 2>/dev/null || true)
if [ "$code" = "200" ] && [ "$code2" = "200" ] && [ -n "$hits1" ] && [ -n "$hits2" ] && [ "$hits2" -gt "$hits1" ]; then
  add "Hit counter works" true "Counter went from $hits1 to $hits2." ""
else
  err=$(jq -r '.error // empty' /tmp/lab-check-1.json 2>/dev/null || true)
  add "Hit counter works" false "${err:-The API did not return an increasing hit counter (HTTP $code).}" \
    "Inside a Compose network, 'localhost' means the container itself. Containers reach each other by service name."
fi

rm -f /tmp/lab-check-1.json /tmp/lab-check-2.json
jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
