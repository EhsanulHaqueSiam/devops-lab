# Capstone: deploy, monitor, harden and back up a production stack

The Git repository in `~/capstone` contains a hit counter and its monitoring and backup configuration. Apply the skills you practiced in stages 0 to 9.

- The `web` container runs nginx and forwards requests to the Python service in `api`.
- The API stores the hit count in `redis`.
- Prometheus scrapes the API's metrics.
- Run `backup.sh` to write the backup to `/var/backups/capstone/`.

Track your configuration changes in Git.

## Goal

1. `curl -s http://localhost:8090/` returns JSON with an incrementing `hits` counter.
2. Prometheus shows `capstone-api` as `UP` at `http://localhost:9091`.
3. Make `~/capstone/backup.sh` executable and schedule it in `crontab`. Run it once and check that it creates `/var/backups/capstone/latest.txt`.
4. Commit all changes in `~/capstone`. Verify that the working tree is clean.

## Steps

1. In `~/capstone/docker-compose.yml`, publish `8090:80` and set `REDIS_HOST: "redis"`. In `~/capstone/prometheus/prometheus.yml`, set the scrape target to `api:5000`.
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

5. Press **Check my work**.

## What you'll learn

- Repair a multi-container service and verify its health through Prometheus.
- Schedule backups and record configuration changes in Git.
