#!/usr/bin/env bash
# Checker for Stage 6: Observability (Prometheus & Alerts).
set -uo pipefail

PROM=http://127.0.0.1:9090
results='[]'

add() {
  results=$(jq -c --arg n "$1" --argjson p "$2" --arg m "$3" --arg h "$4" \
    '. + [{name: $n, passed: $p, message: $m, hint: $h}]' <<<"$results")
}

# 1. Prometheus is reachable
if curl -sf --max-time 3 "$PROM/-/healthy" >/dev/null 2>&1; then
  add "Prometheus is healthy" true "Prometheus answered /-/healthy on port 9090." ""
else
  add "Prometheus is healthy" false "Prometheus did not answer on $PROM." \
    "Run 'docker compose ps' and 'docker compose logs prometheus' in ~/obs."
fi

# 2. demo-app target is UP
health=$(curl -s --max-time 3 "$PROM/api/v1/targets" 2>/dev/null \
  | jq -r '.data.activeTargets[] | select(.labels.job=="demo-app") | .health' 2>/dev/null || true)
if [ "$health" = "up" ]; then
  add "demo-app scrape target is UP" true "Prometheus is scraping metrics-app:8000." ""
else
  add "demo-app scrape target is UP" false "demo-app target health is '${health:-missing}'." \
    "In ~/obs/prometheus/prometheus.yml, set targets: ['metrics-app:8000'] and restart/reload Prometheus."
fi

# 3. demo_requests_total metric is ingested
metric_val=$(curl -s --max-time 3 "$PROM/api/v1/query?query=demo_requests_total" 2>/dev/null \
  | jq -r '.data.result[0].value[1] // empty' 2>/dev/null || true)
if [ -n "$metric_val" ]; then
  add "Metrics ingested" true "demo_requests_total=$metric_val in Prometheus." ""
else
  add "Metrics ingested" false "No data found for demo_requests_total yet." \
    "Wait 5-10 seconds after fixing the scrape target for the first scrape to complete."
fi

# 4. HighErrorRate alert rule is loaded
alert_found=$(curl -s --max-time 3 "$PROM/api/v1/rules" 2>/dev/null \
  | jq -r '[.data.groups[]?.rules[]? | select(.name=="HighErrorRate")] | length' 2>/dev/null || echo "0")
if [ "${alert_found:-0}" -ge 1 ]; then
  add "HighErrorRate alert rule loaded" true "Found alert rule HighErrorRate in Prometheus." ""
else
  add "HighErrorRate alert rule loaded" false "Alert rule HighErrorRate is not loaded." \
    "Uncomment rule_files: ['alerts.yml'] in ~/obs/prometheus/prometheus.yml and reload Prometheus."
fi

jq -cn --argjson c "$results" '{passed: ($c | all(.passed)), checks: $c}'
