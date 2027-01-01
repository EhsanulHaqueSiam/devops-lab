#!/usr/bin/env bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

if ! command -v docker >/dev/null 2>&1; then
  apt-get update -y
  if ! apt-get install -y docker.io docker-compose-v2 curl jq; then
    curl -fsSL https://get.docker.com | sh
    apt-get install -y curl jq
  fi
fi
systemctl enable --now docker
usermod -aG docker vagrant

docker pull -q python:3.12-alpine

rm -rf /home/vagrant/secapp
mkdir -p /home/vagrant/secapp/secrets

cat > /home/vagrant/secapp/app.py <<'PY'
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

SECRET_FILE = Path("/run/secrets/api_secret")


def load_secret() -> tuple[str, str]:
    if SECRET_FILE.is_file():
        return SECRET_FILE.read_text(encoding="utf-8").strip(), "file"
    return os.environ.get("API_SECRET", ""), "env"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        secret, source = load_secret()
        payload = json.dumps({
            "ok": bool(secret),
            "uid": os.getuid(),
            "secret_source": source,
        }).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8088), Handler).serve_forever()
PY

cat > /home/vagrant/secapp/Dockerfile <<'DOCKER'
FROM python:latest

ENV API_SECRET="super-secret-prod-token-999"

WORKDIR /app
COPY app.py /app/app.py

EXPOSE 8088
CMD ["python", "-u", "/app/app.py"]
DOCKER

cat > /home/vagrant/secapp/docker-compose.yml <<'YAML'
services:
  secapi:
    build: .
    ports:
      - "8088:8088"
    restart: unless-stopped
YAML

echo "super-secret-prod-token-999" > /home/vagrant/secapp/secrets/api_secret
chmod 0644 /home/vagrant/secapp/secrets/api_secret

chown -R vagrant:vagrant /home/vagrant/secapp

cat > /etc/motd <<'EOF'

  DevOps Lab: Container security
  -----------------------------------------
  Work in ~/secapp.
  Pin the base image, remove the hardcoded secret, run as a non-root user,
  mount the secret read-only, and start with `docker compose up -d --build`.

EOF
echo "==> Provisioning complete"
