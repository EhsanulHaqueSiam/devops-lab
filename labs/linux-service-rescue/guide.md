# Rescue a broken Linux service and Git repo

You inherited a small internal status page running on Ubuntu. After a hasty handover:

1. The `statuspage` systemd service fails to start.
2. The firewall (`ufw`) blocks external requests to port **8081**.
3. The config repository in `~/statuspage-config` still serves `"maintenance"` on `main`, even though a teammate already committed the fix on another branch.

## Goal

- `statuspage.service` is **active** and **enabled** on boot.
- `ufw` allows inbound TCP traffic on port **8081**.
- `~/statuspage-config` is on `main` with the `fix/enable-production` branch merged and a clean working tree.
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

3. Fix the permissions and the unit file, reload systemd, and enable + start the service:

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

6. Verify with `curl -s http://127.0.0.1:8081/` and press **Check**.

## What you'll learn

- Reading `systemctl status` and `journalctl` output to diagnose failed services
- Fixing Linux file permissions and editing systemd unit files
- Inspecting and updating `ufw` firewall rules
- Inspecting branches and merging changes in Git
