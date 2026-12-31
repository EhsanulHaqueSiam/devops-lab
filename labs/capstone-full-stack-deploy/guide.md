# Capstone — Deploy, monitor, harden, and back up a production stack

This capstone brings together everything from Stages 0–9 inside `~/capstone` (a Git repository):

- **web** (`nginx`) proxying to **api** (`Python`) backed by **redis**
- **prometheus** scraping metrics from the API
- **backup.sh** for automated backups
- **Git** tracking all configuration changes

## Goal

1. `curl -s http://localhost:8090/` returns JSON with an incrementing `hits` counter.
2. Prometheus (`http://localhost:9091`) shows `capstone-api` target as `UP`.
3. `~/capstone/backup.sh` is executable, has run at least once (creating `/var/backups/capstone/latest.txt`), and is scheduled in `crontab`.
4. All changes in `~/capstone` are committed in Git with a clean working tree.

## Steps

1. Fix `~/capstone/docker-compose.yml` (`8090:80` and `REDIS_HOST: "redis"`) and `~/capstone/prometheus/prometheus.yml` (`api:5000`).
2. Restart the stack:

   ```bash
   cd ~/capstone
   docker compose up -d --force-recreate
   ```

3. Enable, run, and schedule `backup.sh`:

   ```bash
   chmod +x ~/capstone/backup.sh
   ~/capstone/backup.sh
   (crontab -l 2>/dev/null; echo "0 * * * * /home/vagrant/capstone/backup.sh") | crontab -
   ```

4. Commit all fixes in Git:

   ```bash
   git add -A
   git commit -m "Fix capstone stack, monitoring, and backup"
   ```

5. Press **Check**.

## What you'll learn

- Operating a complete containerized, monitored, backed-up, version-controlled production stack
