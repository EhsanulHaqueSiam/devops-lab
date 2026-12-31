# Respond to a live production incident and write a postmortem

**SEV-1 Alert:** Users are getting `502 Bad Gateway` on `http://localhost:8089/`, and disk alerts are firing because `/var/log/chaos-app/flood.log` is growing rapidly.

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

2. Stop the bleeding:

   ```bash
   sudo systemctl disable --now chaos-logflood.service
   sudo truncate -s 0 /var/log/chaos-app/flood.log
   ```

3. Fix `/etc/nginx/sites-available/prod` so `proxy_pass` targets `http://127.0.0.1:9001`, then run `sudo nginx -t && sudo systemctl reload nginx`.
4. Write `~/postmortem.md` with **Root Cause** and **Action Items** sections, then press **Check**.

## What you'll learn

- Rapid Linux incident triage (`ss`, `systemctl`, `nginx -t`, `truncate`)
- Writing concise, blameless postmortems with preventative action items
