#!/usr/bin/env bash
# Checker for Stage 4: OpenTofu + Ansible.
set -uo pipefail

GEN=/home/vagrant/iac/generated/app.json
STATE=/home/vagrant/iac/tofu/terraform.tfstate
URL=http://127.0.0.1:8082/
results='[]'

add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

# 1. OpenTofu applied and generated app.json
if [ -f "$STATE" ] && [ -f "$GEN" ]; then
  add "OpenTofu state & output exist" true "Found terraform.tfstate and generated/app.json." ""
else
  add "OpenTofu state & output exist" false "Missing OpenTofu state or $GEN." \
    "Inside ~/iac/tofu, run: tofu init && tofu apply -auto-approve"
fi

# 2. Generated metadata has production + port 8082
env_val=$(jq -r '.environment // empty' "$GEN" 2>/dev/null || true)
port_val=$(jq -r '.port // empty' "$GEN" 2>/dev/null || true)
if [ "$env_val" = "production" ] && [ "$port_val" = "8082" ]; then
  add "OpenTofu variables correct" true "environment=production, port=8082." ""
else
  add "OpenTofu variables correct" false "Got environment=${env_val:-missing}, port=${port_val:-missing}." \
    "Update the default values in ~/iac/tofu/main.tf to environment='production' and app_port=8082, then re-run tofu apply."
fi

# 3. nginx is running and serving the OpenTofu JSON on port 8082
body=$(curl -s --max-time 3 "$URL" 2>/dev/null || true)
served_env=$(jq -r '.environment // empty' <<<"$body" 2>/dev/null || true)
served_mgr=$(jq -r '.managed_by // empty' <<<"$body" 2>/dev/null || true)
if [ "$served_env" = "production" ] && [ "$served_mgr" = "opentofu" ]; then
  add "Ansible-configured nginx serves metadata" true "GET $URL returned production OpenTofu metadata." ""
else
  add "Ansible-configured nginx serves metadata" false "GET $URL returned: ${body:-no response}." \
    "Fix the listen port in ~/iac/ansible/site.yml to {{ web_port }} and run: ansible-playbook -i inventory.ini site.yml"
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
