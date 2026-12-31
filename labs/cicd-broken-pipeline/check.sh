#!/usr/bin/env bash
# Checker for Stage 3: Fix a broken Git CI/CD pipeline.
set -uo pipefail

REPO=/home/vagrant/webapp
STATUS=/var/log/ci/status.json
DEPLOY=/srv/deploy/webapp
results='[]'

add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

# 1. Unit tests pass locally
if su - vagrant -c "cd $REPO && pytest -q" >/dev/null 2>&1; then
  add "Unit tests pass" true "pytest passed in ~/webapp." ""
else
  add "Unit tests pass" false "pytest is failing in ~/webapp." \
    "Run 'pytest' in ~/webapp and check multiply() in app.py."
fi

# 2. Working tree is clean and pushed to origin/main
clean=$(git -C "$REPO" status --porcelain 2>/dev/null || echo "dirty")
local_sha=$(git -C "$REPO" rev-parse main 2>/dev/null || echo "a")
remote_sha=$(git -C "$REPO" rev-parse origin/main 2>/dev/null || echo "b")
if [ -z "$clean" ] && [ "$local_sha" = "$remote_sha" ]; then
  add "Changes committed and pushed" true "main matches origin/main with a clean working tree." ""
else
  add "Changes committed and pushed" false "Uncommitted or unpushed changes in ~/webapp." \
    "Commit your fixes and run 'git push origin main' to trigger the CI hook."
fi

# 3. Last CI run passed
ci_status=$(jq -r '.status // empty' "$STATUS" 2>/dev/null || true)
if [ "$ci_status" = "passed" ]; then
  add "CI pipeline succeeded" true "Latest CI run status is passed." ""
else
  add "CI pipeline succeeded" false "Latest CI status is '${ci_status:-unknown}'." \
    "Inspect /var/log/ci/latest.log and check the deploy path in .ci/pipeline.sh."
fi

# 4. Artifact deployed to /srv/deploy/webapp
if [ -f "$DEPLOY/app.py" ] && [ -f "$DEPLOY/VERSION" ] && [ "$(tr -d '[:space:]' < "$DEPLOY/VERSION")" = "1.2.0" ]; then
  add "Artifact deployed" true "app.py and VERSION (1.2.0) are deployed in $DEPLOY." ""
else
  add "Artifact deployed" false "Expected app.py and VERSION in $DEPLOY." \
    "Fix the destination path in .ci/pipeline.sh to /srv/deploy/webapp/ and push again."
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
