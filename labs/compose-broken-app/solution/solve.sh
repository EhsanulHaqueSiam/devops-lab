#!/usr/bin/env bash
set -euo pipefail
cd /home/vagrant/app

sed -i 's/"8080:8080"/"8080:80"/' docker-compose.yml
sed -i 's/BIND_ADDR: "127.0.0.1"/BIND_ADDR: "0.0.0.0"/' docker-compose.yml
sed -i 's/REDIS_HOST: "localhost"/REDIS_HOST: "redis"/' docker-compose.yml

docker compose up -d --force-recreate
sleep 3
