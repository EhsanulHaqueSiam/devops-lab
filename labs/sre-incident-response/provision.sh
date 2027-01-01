#!/usr/bin/env bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

apt-get update -y
apt-get install -y nginx python3 curl jq

mkdir -p /opt/prod-backend /var/log/chaos-app
cat > /opt/prod-backend/server.py <<'PY'
#!/usr/bin/env python3
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"service": "checkout", "status": "healthy"}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 9001), Handler).serve_forever()
PY
chmod +x /opt/prod-backend/server.py

cat > /etc/systemd/system/prod-backend.service <<'UNIT'
[Unit]
Description=Production Checkout Backend
After=network.target

[Service]
Type=simple
ExecStart=/opt/prod-backend/server.py
Restart=always

[Install]
WantedBy=multi-user.target
UNIT

cat > /usr/local/bin/chaos-logflood.sh <<'SH'
#!/usr/bin/env bash
while true; do
  printf '%s ERROR runaway debug loop payload=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx\n' "$(date -u +%FT%TZ)" >> /var/log/chaos-app/flood.log
  sleep 0.2
done
SH
chmod +x /usr/local/bin/chaos-logflood.sh

head -c 26214400 /dev/zero | tr '\0' 'X' > /var/log/chaos-app/flood.log

cat > /etc/systemd/system/chaos-logflood.service <<'UNIT'
[Unit]
Description=Runaway Debug Logger (Incident Fault)
After=network.target

[Service]
Type=simple
ExecStart=/usr/local/bin/chaos-logflood.sh
Restart=always

[Install]
WantedBy=multi-user.target
UNIT

cat > /etc/nginx/sites-available/prod <<'NGINX'
server {
    listen 8089;
    location / {
        proxy_pass http://127.0.0.1:9099;
        proxy_connect_timeout 2s;
    }
}
NGINX
ln -sf /etc/nginx/sites-available/prod /etc/nginx/sites-enabled/prod

systemctl daemon-reload
systemctl enable --now prod-backend.service chaos-logflood.service nginx.service
systemctl reload nginx

cat > /etc/motd <<'EOF'
  DevOps Lab: Severity 1 incident

  Checkout returns HTTP 502 at http://localhost:8089/.
  The log at /var/log/chaos-app/flood.log is filling the disk.
  Free up space, restore traffic and write ~/postmortem.md.
EOF
echo "==> Provisioning complete"
