# Fix Prometheus scraping and configure an alert rule

Your monitoring stack lives in `~/obs`: a Python service (`metrics-app` on port `8000`) and **Prometheus** (port `9090`, forwarded to `19090` on your host). Right now Prometheus can't scrape the app and has no alert rules loaded.

## Goal

- Prometheus scrapes `metrics-app:8000` cleanly (`health: "up"`).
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
3. Reload Prometheus (lifecycle API is enabled):

   ```bash
   curl -X POST http://localhost:9090/-/reload
   ```

4. Wait ~5 seconds for a scrape, then press **Check**.

## What you'll learn

- Debugging Prometheus scrape targets using the HTTP API
- Loading alerting rules and reloading Prometheus without downtime
