# Respond to a live production incident and write a postmortem

Checkout returns `502 Bad Gateway` at `http://localhost:8089/`. A process keeps writing to `/var/log/chaos-app/flood.log` and the disk is filling up. Treat this as a severity 1 incident.

## Goal

1. Stop and disable the runaway `chaos-logflood.service`.
2. Reclaim disk space by truncating `/var/log/chaos-app/flood.log` below 1 MB.
3. Restore `http://localhost:8089/` so it returns `{"service": "checkout", "status": "healthy"}`.
4. Write a brief blameless postmortem in `~/postmortem.md` containing **Root Cause** and **Action Items**.

## Steps

1. Triage the symptoms:

   ```bash
   curl -i http://localhost:8089/
   ls -lh /var/log/chaos-app/flood.log
   ss -tulpn | grep -E '8089|9001'
   ```

2. Stop the log writer and reclaim disk space:

   ```bash
   sudo systemctl disable --now chaos-logflood.service
   sudo truncate -s 0 /var/log/chaos-app/flood.log
   ```

3. Fix `/etc/nginx/sites-available/prod` so `proxy_pass` targets `http://127.0.0.1:9001`, then run `sudo nginx -t && sudo systemctl reload nginx`.
4. Write `~/postmortem.md` with **Root Cause** and **Action Items** sections, then press **Check my work**.

## What you'll learn

- Use `ss` and `systemctl` to locate the failed service.
- Reclaim disk space with `truncate` and validate the nginx configuration with `nginx -t`.
- Write a blameless postmortem with specific actions to prevent a repeat.
