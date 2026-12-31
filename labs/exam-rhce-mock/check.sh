#!/usr/bin/env bash
# Auto-grader for RHCE Practice Lab.
set -uo pipefail

DIR=/home/vagrant/rhce
results='[]'
add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

# 1. ansible.cfg and inventory.ini
if [ -f "$DIR/ansible.cfg" ] && [ -f "$DIR/inventory.ini" ] && grep -q '\[webservers\]' "$DIR/inventory.ini"; then
  add "ansible.cfg & inventory configured" true "Found ansible.cfg and [webservers] inventory." ""
else
  add "ansible.cfg & inventory configured" false "Missing ~/rhce/ansible.cfg or [webservers] in ~/rhce/inventory.ini." \
    "Create ~/rhce/ansible.cfg (inventory = ./inventory.ini) and ~/rhce/inventory.ini with [webservers]."
fi

# 2. Reusable Ansible role webapp with tasks + Jinja2 template
if [ -f "$DIR/roles/webapp/tasks/main.yml" ] && [ -f "$DIR/roles/webapp/templates/index.html.j2" ]; then
  add "Ansible role webapp + Jinja2 template" true "Found roles/webapp/tasks/main.yml and templates/index.html.j2." ""
else
  add "Ansible role webapp + Jinja2 template" false "Missing roles/webapp/tasks/main.yml or templates/index.html.j2." \
    "Create ~/rhce/roles/webapp/tasks/main.yml and ~/rhce/roles/webapp/templates/index.html.j2."
fi

# 3. Playbook site.yml syntax check
if [ -f "$DIR/site.yml" ] && su - vagrant -c "cd $DIR && ansible-playbook --syntax-check site.yml" >/dev/null 2>&1; then
  add "Playbook site.yml passes syntax check" true "ansible-playbook --syntax-check site.yml succeeded." ""
else
  add "Playbook site.yml passes syntax check" false "~/rhce/site.yml missing or failed syntax check." \
    "Run: cd ~/rhce && ansible-playbook --syntax-check site.yml"
fi

# 4. nginx serves rendered banner on port 8096
body=$(curl -s --max-time 3 http://127.0.0.1:8096/ 2>/dev/null || true)
if grep -q "RHCE Practice Passed" <<<"$body"; then
  add "nginx serves rendered Jinja2 page on :8096" true "GET :8096 returned 'RHCE Practice Passed'." ""
else
  add "nginx serves rendered Jinja2 page on :8096" false "GET :8096 did not contain 'RHCE Practice Passed'." \
    "Run ansible-playbook site.yml and verify nginx listens on port 8096 serving your rendered template."
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
