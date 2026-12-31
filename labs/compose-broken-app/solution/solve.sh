#!/usr/bin/env bash
# Reference solution. Used by CI to prove the lab is solvable (solve, then check.sh must pass).
# Not shipped into the VM; learners only see it if they open the repo.
set -euo pipefail
cd /home/vagrant/app

# Fault 1: nginx listens on 80 inside the container, so publish 8080 -> 80.
sed -i 's/"8080:8080"/"8080:80"/' docker-compose.yml
# Fault 2: the API only accepted connections from inside its own container.
sed -i 's/BIND_ADDR: "127.0.0.1"/BIND_ADDR: "0.0.0.0"/' docker-compose.yml
# Fault 3: "localhost" inside the api container is the api container itself.
sed -i 's/REDIS_HOST: "localhost"/REDIS_HOST: "redis"/' docker-compose.yml

docker compose up -d --force-recreate
sleep 3
