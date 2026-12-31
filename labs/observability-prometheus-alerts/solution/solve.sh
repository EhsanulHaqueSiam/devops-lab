#!/usr/bin/env bash
# Reference solution for observability-prometheus-alerts.
set -euo pipefail

cat > /home/vagrant/obs/prometheus/prometheus.yml <<'YAML'
global:
  scrape_interval: 5s

rule_files:
  - "alerts.yml"

scrape_configs:
  - job_name: "demo-app"
    static_configs:
      - targets: ["metrics-app:8000"]
YAML

chown vagrant:vagrant /home/vagrant/obs/prometheus/prometheus.yml
curl -sf -X POST http://127.0.0.1:9090/-/reload || (cd /home/vagrant/obs && docker compose restart prometheus)
sleep 7
