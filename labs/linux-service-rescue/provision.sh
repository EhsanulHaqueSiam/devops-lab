#!/usr/bin/env bash
# Provision Stage 0 lab: Linux, systemd, permissions, networking, and Git.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

echo "==> Installing base tools"
apt-get update -y
apt-get install -y python3 curl jq git ufw

echo "==> Creating statuspage service (intentionally broken)"
mkdir -p /opt/statuspage
cat > /opt/statuspage/server.py <<'PYEOF'
#!/usr/bin/env python3
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = int(os.environ.get("PORT", "8081"))
CONFIG_FILE = "/home/vagrant/statuspage-config/status.json"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as fh:
                data = json.load(fh)
        except Exception as exc:
            body = json.dumps({"status": "error", "detail": str(exc)}).encode()
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
PYEOF

# Fault 1: script is not executable (0644 instead of 0755)
chmod 0644 /opt/statuspage/server.py

# Fault 2: systemd unit has a typo in ExecStart (/opt/statuspage/serve.py) and is disabled
cat > /etc/systemd/system/statuspage.service <<'UNIT'
[Unit]
Description=Internal Status Page
After=network.target

[Service]
Type=simple
User=vagrant
ExecStart=/opt/statuspage/serve.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
UNIT

systemctl daemon-reload
systemctl disable statuspage.service || true
systemctl stop statuspage.service || true

# Fault 3: UFW firewall allows SSH (22) but blocks 8081
ufw --force reset
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp
ufw --force enable

# Fault 4: Git config repo has the updated status.json on a hotfix branch, not merged to main
rm -rf /home/vagrant/statuspage-config
mkdir -p /home/vagrant/statuspage-config
cd /home/vagrant/statuspage-config
git init -b main
git config user.name "DevOps Learner"
git config user.email "learner@devlab.local"
cat > status.json <<'JSON'
{"service": "statuspage", "status": "maintenance", "version": "1.0"}
JSON
git add status.json
git commit -m "Initial maintenance status"

git checkout -b fix/enable-production
cat > status.json <<'JSON'
{"service": "statuspage", "status": "operational", "version": "1.1"}
JSON
git add status.json
git commit -m "Switch statuspage to operational"

git checkout main
chown -R vagrant:vagrant /home/vagrant/statuspage-config

cat > /etc/motd <<'EOF'

  DevOps Lab: Rescue a broken Linux service and Git repo
  ------------------------------------------------------
  Fix the `statuspage` systemd service, allow port 8081 in UFW, and merge
  `fix/enable-production` into `main` in ~/statuspage-config.
  Press "Check" in the portal when ready.

EOF
echo "==> Provisioning complete"
