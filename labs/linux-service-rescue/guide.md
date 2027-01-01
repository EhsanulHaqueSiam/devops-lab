# Rescue a broken Linux service and Git repo

The internal Ubuntu status page is down. Three problems prevent it from reporting the correct status:

1. The `statuspage` systemd service fails to start.
2. The firewall blocks external requests on port 8081.
3. In `~/statuspage-config`, `main` still reports `"maintenance"`. A teammate committed the fix on another branch.

## Goal

- The `statuspage.service` unit is active and starts at boot.
- The firewall allows inbound TCP traffic on port 8081.
- In `~/statuspage-config`, merge `fix/enable-production` into `main` and leave the working tree clean.
- Running `curl -s http://127.0.0.1:8081/` returns:

```json
{"service": "statuspage", "status": "operational", "version": "1.1"}
```

## Steps

1. Inspect the failing systemd service and its logs:

   ```bash
   systemctl status statuspage
   journalctl -u statuspage -n 20 --no-pager
   ```

2. Check the unit file and the Python script permissions:

   ```bash
   cat /etc/systemd/system/statuspage.service
   ls -la /opt/statuspage/
   ```

3. Fix the script permissions and the unit file. Reload systemd, then enable and start the service:

   ```bash
   sudo chmod +x /opt/statuspage/server.py
   sudo nano /etc/systemd/system/statuspage.service
   sudo systemctl daemon-reload
   sudo systemctl enable --now statuspage
   ```

4. Check the firewall and allow port `8081/tcp`:

   ```bash
   sudo ufw status
   sudo ufw allow 8081/tcp
   ```

5. Merge the teammate's branch in Git:

   ```bash
   cd ~/statuspage-config
   git branch -a
   git log --oneline --all --graph
   git checkout main
   git merge fix/enable-production
   ```

6. Verify with `curl -s http://127.0.0.1:8081/` and press **Check my work**.

## What you'll learn

- Use `systemctl status` and `journalctl` to find a startup error.
- Correct file permissions and the service unit.
- Check the firewall rules with `ufw`.
- Find and merge a Git branch.
