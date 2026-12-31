#!/usr/bin/env bash
# Reference solution for automation-log-watchdog.
set -euo pipefail

mkdir -p /home/vagrant/bin
cat > /home/vagrant/bin/log-report <<'PYEOF'
#!/usr/bin/env python3
import json
from pathlib import Path

LOG = Path("/var/log/webapp/access.log")
OUT = Path("/home/vagrant/report.json")

lines = [line.strip() for line in LOG.read_text(encoding="utf-8").splitlines() if line.strip()]
server_errors = sum(1 for line in lines if len(line.split()) >= 4 and line.split()[3].startswith("5"))

OUT.write_text(
    json.dumps({"total_requests": len(lines), "server_errors": server_errors}, indent=2) + "\n",
    encoding="utf-8",
)
PYEOF

chmod +x /home/vagrant/bin/log-report
chown vagrant:vagrant /home/vagrant/bin/log-report
su - vagrant -c "/home/vagrant/bin/log-report"
(crontab -u vagrant -l 2>/dev/null | grep -v '/home/vagrant/bin/log-report' || true; echo "*/5 * * * * /home/vagrant/bin/log-report") | crontab -u vagrant -
