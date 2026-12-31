#!/usr/bin/env bash
# Auto-grader for CKA Practice Lab.
set -uo pipefail
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml

results='[]'
add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

# 1. Namespace cka-exam & ConfigMap app-cfg (APP_MODE=exam)
cm_val=$(kubectl -n cka-exam get cm app-cfg -o jsonpath='{.data.APP_MODE}' 2>/dev/null || true)
if [ "$cm_val" = "exam" ]; then
  add "Namespace cka-exam & ConfigMap app-cfg" true "ConfigMap app-cfg has APP_MODE=exam." ""
else
  add "Namespace cka-exam & ConfigMap app-cfg" false "Missing namespace cka-exam or ConfigMap app-cfg (APP_MODE=exam)." \
    "Run: kubectl create ns cka-exam && kubectl -n cka-exam create cm app-cfg --from-literal=APP_MODE=exam"
fi

# 2. Deployment web-cka with 3 ready replicas and label tier=frontend
ready=$(kubectl -n cka-exam get deploy web-cka -o jsonpath='{.status.readyReplicas}' 2>/dev/null || echo "0")
tier=$(kubectl -n cka-exam get deploy web-cka -o jsonpath='{.spec.template.metadata.labels.tier}' 2>/dev/null || true)
if [ "${ready:-0}" = "3" ] && [ "$tier" = "frontend" ]; then
  add "Deployment web-cka (3/3 Ready, tier=frontend)" true "web-cka has 3 ready replicas with label tier=frontend." ""
else
  add "Deployment web-cka (3/3 Ready, tier=frontend)" false "ready=${ready:-0}/3, tier=${tier:-missing}." \
    "Create Deployment web-cka (nginx:1.27-alpine, replicas: 3, label tier: frontend, envFrom app-cfg, readinessProbe :80)."
fi

# 3. ClusterIP Service web-cka-svc with 3 endpoints
ep=$(kubectl -n cka-exam get endpoints web-cka-svc -o json 2>/dev/null | jq '[.subsets[]?.addresses[]?] | length' || echo "0")
if [ "${ep:-0}" -ge 3 ]; then
  add "Service web-cka-svc has 3 endpoints" true "web-cka-svc routes to $ep endpoints." ""
else
  add "Service web-cka-svc has 3 endpoints" false "web-cka-svc has ${ep:-0} endpoints (expected 3)." \
    "Run: kubectl -n cka-exam expose deploy web-cka --name=web-cka-svc --port=80 --target-port=80"
fi

# 4. NetworkPolicy allow-frontend selecting tier=frontend
np_tier=$(kubectl -n cka-exam get networkpolicy allow-frontend -o jsonpath='{.spec.podSelector.matchLabels.tier}' 2>/dev/null || true)
if [ "$np_tier" = "frontend" ]; then
  add "NetworkPolicy allow-frontend" true "NetworkPolicy allow-frontend selects tier=frontend." ""
else
  add "NetworkPolicy allow-frontend" false "Missing NetworkPolicy allow-frontend selecting tier=frontend." \
    "Apply a NetworkPolicy named allow-frontend in namespace cka-exam with podSelector.matchLabels.tier: frontend."
fi

# 5. Exported pod names in /home/vagrant/cka-pods.txt (>= 3 lines matching web-cka)
pod_lines=$(grep -c '^web-cka-' /home/vagrant/cka-pods.txt 2>/dev/null || echo 0)
if [ "$pod_lines" -ge 3 ]; then
  add "Pod list exported to ~/cka-pods.txt" true "Found $pod_lines web-cka pod names in ~/cka-pods.txt." ""
else
  add "Pod list exported to ~/cka-pods.txt" false "Expected >= 3 web-cka pod names in ~/cka-pods.txt (found $pod_lines)." \
    "Run: kubectl -n cka-exam get pods -l tier=frontend -o jsonpath='{range .items[*]}{.metadata.name}{\"\\n\"}{end}' > ~/cka-pods.txt"
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
