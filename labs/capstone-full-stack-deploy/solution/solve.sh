#!/usr/bin/env bash
# Reference solution for capstone-full-stack-deploy.
set -euo pipefail

cd /home/vagrant/capstone
sed -i 's/"8090:8090"/"8090:80"/' docker-compose.yml
sed -i 's/REDIS_HOST: "localhost"/REDIS_HOST: "redis"/' docker-compose.yml
sed -i 's/api:9999/api:5000/' prometheus/prometheus.yml
chmod +x backup.sh
chown -R vagrant:vagrant /home/vagrant/capstone

docker compose up -d --force-recreate
su - vagrant -c '/home/vagrant/capstone/backup.sh'
(crontab -u vagrant -l 2>/dev/null | grep -v '/home/vagrant/capstone/backup.sh' || true; echo "0 * * * * /home/vagrant/capstone/backup.sh") | crontab -u vagrant -
su - vagrant -c 'cd /home/vagrant/capstone && git add -A && git commit -m "Fix stack, Prometheus scrape, and backup script"'
sleep 7
