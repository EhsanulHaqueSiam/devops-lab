# Fix Prometheus scraping and configure an alert rule

Prometheus cannot scrape the Python service `metrics-app` and has no alert rules loaded. The configuration files are in `~/obs`. The app listens on port 8000. Prometheus listens on port 9090 in the VM and port 19090 on your computer.

## Goal

- Prometheus reports `health: "up"` for `metrics-app:8000`.
- The `demo_requests_total` metric appears in Prometheus queries.
- The `HighErrorRate` alert rule from `alerts.yml` is loaded in Prometheus.

## Steps

1. Inspect the current Prometheus targets and rules:

   ```bash
   curl -s http://localhost:9090/api/v1/targets | jq '.data.activeTargets[] | {job: .labels.job, health, lastError}'
   curl -s http://localhost:9090/api/v1/rules | jq .
   ```

2. Edit `~/obs/prometheus/prometheus.yml`:
   - Uncomment `rule_files` so `alerts.yml` is loaded.
   - Change the scrape target from `localhost:8001` to `metrics-app:8000`.
3. Use the lifecycle API to reload Prometheus:

   ```bash
   curl -X POST http://localhost:9090/-/reload
   ```

4. Wait about five seconds for the next scrape, then press **Check my work**.

## What you'll learn

- Use the Prometheus HTTP API to inspect scrape targets.
- Load an alert rule without restarting Prometheus.
