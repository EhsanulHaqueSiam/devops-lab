#!/usr/bin/env bash
# Checker for Stage 7: GitOps reconciliation.
set -uo pipefail
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml

REPO=/home/vagrant/gitops-repo
results='[]'

add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

# 1. Git repo is clean and pushed to origin/main
clean=$(git -C "$REPO" status --porcelain 2>/dev/null || echo "dirty")
local_sha=$(git -C "$REPO" rev-parse main 2>/dev/null || echo "a")
remote_sha=$(git -C "$REPO" rev-parse origin/main 2>/dev/null || echo "b")
if [ -z "$clean" ] && [ "$local_sha" = "$remote_sha" ]; then
  add "Desired state pushed to Git" true "main matches origin/main with a clean working tree." ""
else
  add "Desired state pushed to Git" false "Local changes are uncommitted or not pushed to origin/main." \
    "Commit your manifest edits in ~/gitops-repo and run 'git push origin main'."
fi

# 2. Git manifests declare 3 replicas and APP_ENV=production
if grep -Eq 'replicas:\s*3' "$REPO/manifests/deployment.yaml" 2>/dev/null && grep -Eq 'APP_ENV:\s*"?production"?' "$REPO/manifests/configmap.yaml" 2>/dev/null; then
  add "Git manifests declare target state" true "Manifests in Git specify 3 replicas and APP_ENV=production." ""
else
  add "Git manifests declare target state" false "Manifests do not match replicas: 3 and APP_ENV: production." \
    "Edit ~/gitops-repo/manifests/deployment.yaml and configmap.yaml, then commit & push."
fi

# 3. Cluster has reconciled to 3 ready replicas
ready=$(kubectl -n gitops-app get deploy storefront -o jsonpath='{.status.readyReplicas}' 2>/dev/null || echo "0")
if [ "${ready:-0}" = "3" ]; then
  add "Cluster reconciled to 3 replicas" true "Deployment storefront has 3/3 ready replicas." ""
else
  add "Cluster reconciled to 3 replicas" false "Ready replicas: ${ready:-0}/3." \
    "Wait ~10 seconds after pushing so gitops-sync applies the manifests, then check 'kubectl -n gitops-app get pods'."
fi

# 4. ConfigMap in cluster has APP_ENV=production
cm_env=$(kubectl -n gitops-app get configmap app-config -o jsonpath='{.data.APP_ENV}' 2>/dev/null || true)
if [ "$cm_env" = "production" ]; then
  add "ConfigMap synced to production" true "app-config APP_ENV is production in cluster." ""
else
  add "ConfigMap synced to production" false "Cluster APP_ENV is '${cm_env:-missing}'." \
    "Update APP_ENV in ~/gitops-repo/manifests/configmap.yaml, commit, and push."
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
