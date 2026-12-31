#!/usr/bin/env bash
# Checker for Stage 8: DevSecOps container hardening.
set -uo pipefail

DIR=/home/vagrant/secapp
URL=http://127.0.0.1:8088/
results='[]'

add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

# 1. Dockerfile pins base image (no :latest) and has no hardcoded API_SECRET
df="$DIR/Dockerfile"
if grep -Eq '^FROM\s+python:3\.12-alpine' "$df" && ! grep -qi 'API_SECRET' "$df"; then
  add "Dockerfile pinned & secret-free" true "Base image pinned to python:3.12-alpine and no API_SECRET in Dockerfile." ""
else
  add "Dockerfile pinned & secret-free" false "Dockerfile still uses :latest or contains API_SECRET." \
    "Use 'FROM python:3.12-alpine' and remove the ENV API_SECRET line from ~/secapp/Dockerfile."
fi

# 2. Container is running and answering on 8088
body=$(curl -s --max-time 3 "$URL" 2>/dev/null || true)
ok_val=$(jq -r '.ok // empty' <<<"$body" 2>/dev/null || true)
uid_val=$(jq -r '.uid // empty' <<<"$body" 2>/dev/null || true)
src_val=$(jq -r '.secret_source // empty' <<<"$body" 2>/dev/null || true)

if [ "$ok_val" = "true" ]; then
  add "Hardened service responds" true "GET $URL returned ok=true." ""
else
  add "Hardened service responds" false "Service did not return ok=true (got: ${body:-no response})." \
    "Run 'docker compose up -d --build' inside ~/secapp."
fi

# 3. Container runs as non-root (uid != 0)
if [ -n "$uid_val" ] && [ "$uid_val" != "0" ]; then
  add "Runs as non-root user" true "Process is running with UID $uid_val." ""
else
  add "Runs as non-root user" false "Process UID is ${uid_val:-unknown} (must not be 0)." \
    "Add 'RUN adduser -D appuser' and 'USER appuser' in ~/secapp/Dockerfile, then rebuild."
fi

# 4. Secret loaded from mounted file (not env)
if [ "$src_val" = "file" ]; then
  add "Secret mounted via file" true "API loaded secret from /run/secrets/api_secret." ""
else
  add "Secret mounted via file" false "secret_source is '${src_val:-unknown}' (expected 'file')." \
    "Mount ./secrets/api_secret:/run/secrets/api_secret:ro in ~/secapp/docker-compose.yml."
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
