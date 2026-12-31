#!/usr/bin/env bash
# Provision Stage 6 lab: Observability with Prometheus & metrics app.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

echo "==> Installing Docker Engine and Compose"
if ! command -v docker >/dev/null 2>&1; then
  apt-get update -y
  if ! apt-get install -y docker.io docker-compose-v2 curl jq; then
    curl -fsSL https://get.docker.com | sh
    apt-get install -y curl jq
  fi
fi
systemctl enable --now docker
usermod -aG docker vagrant

for image in prom/prometheus:v2.55.1 python:3.12-alpine; do
  docker pull -q "$image"
done

rm -rf /home/vagrant/obs
mkdir -p /home/vagrant/obs/app /home/vagrant/obs/prometheus

cat > /home/vagrant/obs/app/app.py <<'PY'
"""Minimal app exposing Prometheus text-format metrics on :8000/metrics."""
from http.server import BaseHTTPRequestHandler, HTTPServer

REQUESTS = 0


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        global REQUESTS
        REQUESTS += 1
        body = (
            "# HELP demo_requests_total Total HTTP requests\n"
            "# TYPE demo_requests_total counter\n"
            f"demo_requests_total {REQUESTS}\n"
            "# HELP demo_errors_total Total 5xx errors\n"
            "# TYPE demo_errors_total counter\n"
            "demo_errors_total 0\n"
        ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
PY

cat > /home/vagrant/obs/docker-compose.yml <<'YAML'
services:
  metrics-app:
    image: python:3.12-alpine
    command: ["python", "-u", "/app/app.py"]
    volumes:
      - ./app:/app:ro
    ports:
      - "8000:8000"
    restart: unless-stopped

  prometheus:
    image: prom/prometheus:v2.55.1
    command:
      - "--config.file=/etc/prometheus/prometheus.yml"
      - "--web.enable-lifecycle"
    volumes:
      - ./prometheus:/etc/prometheus:ro
    ports:
      - "9090:9090"
    depends_on:
      - metrics-app
    restart: unless-stopped
YAML

cat > /home/vagrant/obs/prometheus/prometheus.yml <<'YAML'
global:
  scrape_interval: 5s

# Fault 1: rule_files is commented out (alerts.yml is not loaded)
# rule_files:
#   - "alerts.yml"

scrape_configs:
  - job_name: "demo-app"
    static_configs:
      # Fault 2: wrong target host/port (should be metrics-app:8000)
      - targets: ["localhost:8001"]
YAML

cat > /home/vagrant/obs/prometheus/alerts.yml <<'YAML'
groups:
  - name: demo-alerts
    rules:
      - alert: HighErrorRate
        expr: demo_errors_total > 5
        for: 1m
        labels:
          severity: warning
        annotations:
          summary: "High error count on demo-app"
YAML

chown -R vagrant:vagrant /home/vagrant/obs
cd /home/vagrant/obs
docker compose up -d

cat > /etc/motd <<'EOF'

  DevOps Lab: Prometheus Scraping & Alerting
  ------------------------------------------
  Stack lives in ~/obs. Prometheus UI: http://localhost:9090 (host: 19090).
  Fix the scrape target and load alerts.yml, then press Check.

EOF
echo "==> Provisioning complete"
