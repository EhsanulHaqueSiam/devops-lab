#!/usr/bin/env bash
# Checker for Stage 5: Kubernetes & Helm troubleshooting.
set -uo pipefail
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml

results='[]'
add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

# 1. Helm release deployed
status=$(helm status webapi -n devlab -o json 2>/dev/null | jq -r '.info.status // empty' || true)
if [ "$status" = "deployed" ]; then
  add "Helm release deployed" true "Helm release 'webapi' is deployed in namespace devlab." ""
else
  add "Helm release deployed" false "Helm release status is '${status:-missing}'." \
    "Run: helm upgrade --install webapi ~/charts/webapi -n devlab"
fi

# 2. Deployment has 2/2 ready replicas
ready=$(kubectl -n devlab get deploy webapi -o jsonpath='{.status.readyReplicas}' 2>/dev/null || echo "0")
if [ "${ready:-0}" = "2" ]; then
  add "All 2 replicas Ready" true "Deployment webapi has 2 ready replicas." ""
else
  add "All 2 replicas Ready" false "Ready replicas: ${ready:-0}/2." \
    "Check image.tag (use 1.27-alpine) and readinessProbe.port (80) in ~/charts/webapi/values.yaml, then run helm upgrade."
fi

# 3. Service has 2 endpoints
ep_count=$(kubectl -n devlab get endpoints webapi -o json 2>/dev/null | jq '[.subsets[]?.addresses[]?] | length' || echo "0")
if [ "${ep_count:-0}" -ge 2 ]; then
  add "Service has healthy endpoints" true "Service webapi routes to $ep_count pod endpoints." ""
else
  add "Service has healthy endpoints" false "Service webapi has ${ep_count:-0} endpoints." \
    "Compare spec.selector in ~/charts/webapi/templates/service.yaml with pod labels (app: webapi)."
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
