#!/usr/bin/env bash
# Reference solution for devsecops-container-hardening.
set -euo pipefail

cat > /home/vagrant/secapp/Dockerfile <<'DOCKER'
FROM python:3.12-alpine

RUN adduser -D appuser
WORKDIR /app
COPY app.py /app/app.py
RUN chown -R appuser:appuser /app

USER appuser
EXPOSE 8088
CMD ["python", "-u", "/app/app.py"]
DOCKER

cat > /home/vagrant/secapp/docker-compose.yml <<'YAML'
services:
  secapi:
    build: .
    ports:
      - "8088:8088"
    volumes:
      - ./secrets/api_secret:/run/secrets/api_secret:ro
    restart: unless-stopped
YAML

chmod 0644 /home/vagrant/secapp/secrets/api_secret
chown -R vagrant:vagrant /home/vagrant/secapp/Dockerfile /home/vagrant/secapp/docker-compose.yml
cd /home/vagrant/secapp
docker compose up -d --build --force-recreate
sleep 3
