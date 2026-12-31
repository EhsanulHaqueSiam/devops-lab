#!/usr/bin/env bash
# Provision Stage 10 Capstone: full stack (nginx + API + Redis + Prometheus + Git + backup).
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

if ! command -v docker >/dev/null 2>&1; then
  apt-get update -y
  if ! apt-get install -y docker.io docker-compose-v2 git curl jq cron; then
    curl -fsSL https://get.docker.com | sh
    apt-get install -y git curl jq cron
  fi
else
  apt-get update -y
  apt-get install -y git curl jq cron
fi
systemctl enable --now docker cron
usermod -aG docker vagrant

for image in nginx:1.27-alpine python:3.12-alpine redis:7-alpine prom/prometheus:v2.55.1; do
  docker pull -q "$image"
done

mkdir -p /var/backups/capstone
chown -R vagrant:vagrant /var/backups/capstone

rm -rf /home/vagrant/capstone
mkdir -p /home/vagrant/capstone/api /home/vagrant/capstone/nginx /home/vagrant/capstone/prometheus

cat > /home/vagrant/capstone/api/app.py <<'PY'
"""Capstone API: JSON health/hits endpoint + Prometheus /metrics."""
import json
import os
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REDIS_HOST = os.environ.get("REDIS_HOST", "redis")
REDIS_PORT = int(os.environ.get("REDIS_PORT", "6379"))
REQUESTS = 0


def redis_incr(key: str) -> int:
    cmd = f"*2\r\n$4\r\nINCR\r\n${len(key)}\r\n{key}\r\n".encode()
    with socket.create_connection((REDIS_HOST, REDIS_PORT), timeout=2) as sock:
        sock.sendall(cmd)
        reply = sock.recv(64).decode()
    if not reply.startswith(":"):
        raise RuntimeError(reply.strip())
    return int(reply[1:].strip())


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        global REQUESTS
        if self.path == "/metrics":
            body = (
                "# HELP capstone_requests_total Total API requests\n"
                "# TYPE capstone_requests_total counter\n"
                f"capstone_requests_total {REQUESTS}\n"
            ).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        REQUESTS += 1
        try:
            hits = redis_incr("capstone_hits")
        except Exception as exc:
            body = json.dumps({"error": str(exc)}).encode()
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        body = json.dumps({"status": "ok", "hits": hits}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 5000), Handler).serve_forever()
PY

cat > /home/vagrant/capstone/nginx/default.conf <<'NGINX'
server {
    listen 80;
    resolver 127.0.0.11 valid=5s ipv6=off;
    location / {
        set $upstream http://api:5000;
        proxy_pass $upstream;
        proxy_set_header Host $host;
    }
}
NGINX

cat > /home/vagrant/capstone/docker-compose.yml <<'YAML'
services:
  web:
    image: nginx:1.27-alpine
    ports:
      # Fault 1: publishes 8090:8090 instead of 8090:80
      - "8090:8090"
    volumes:
      - ./nginx/default.conf:/etc/nginx/conf.d/default.conf:ro
    depends_on:
      - api
    restart: unless-stopped

  api:
    image: python:3.12-alpine
    command: ["python", "-u", "/app/app.py"]
    volumes:
      - ./api:/app:ro
    environment:
      # Fault 2: REDIS_HOST points to localhost instead of redis
      REDIS_HOST: "localhost"
    depends_on:
      - redis
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    restart: unless-stopped

  prometheus:
    image: prom/prometheus:v2.55.1
    volumes:
      - ./prometheus/prometheus.yml:/etc/prometheus/prometheus.yml:ro
    ports:
      - "9091:9090"
    depends_on:
      - api
    restart: unless-stopped
YAML

cat > /home/vagrant/capstone/prometheus/prometheus.yml <<'YAML'
global:
  scrape_interval: 5s
scrape_configs:
  - job_name: "capstone-api"
    static_configs:
      # Fault 3: wrong target port (should be api:5000)
      - targets: ["api:9999"]
YAML

cat > /home/vagrant/capstone/backup.sh <<'SH'
#!/usr/bin/env bash
set -euo pipefail
date -u +"backup_ok %Y-%m-%dT%H:%M:%SZ" > /var/backups/capstone/latest.txt
SH
chmod 0644 /home/vagrant/capstone/backup.sh

chown -R vagrant:vagrant /home/vagrant/capstone
su - vagrant -c '
  cd /home/vagrant/capstone
  git init -b main
  git config user.name "DevOps Learner"
  git config user.email "learner@devlab.local"
  git add .
  git commit -m "Initial broken capstone stack"
'

cd /home/vagrant/capstone
docker compose up -d || true

cat > /etc/motd <<'EOF'

  DevOps Lab: Stage 10 Capstone
  -----------------------------
  Stack lives in ~/capstone (Git repo).
  Fix Compose, Prometheus scraping, make backup.sh executable + scheduled in cron,
  commit your work cleanly in Git, and press Check.

EOF
echo "==> Provisioning complete"
