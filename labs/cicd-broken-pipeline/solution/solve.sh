#!/usr/bin/env bash
# Reference solution for cicd-broken-pipeline.
set -euo pipefail

sed -i 's/return a + b/return a * b/' /home/vagrant/webapp/app.py
# Restore add() which was also matched by sed above
python3 -c '
from pathlib import Path
p = Path("/home/vagrant/webapp/app.py")
p.write_text("""\"\"\"Small calculator module.\"\"\"


def add(a: int, b: int) -> int:
    return a + b


def multiply(a: int, b: int) -> int:
    return a * b
""", encoding="utf-8")
'
sed -i 's|/srv/deploys/webapp/|/srv/deploy/webapp/|' /home/vagrant/webapp/.ci/pipeline.sh
chown -R vagrant:vagrant /home/vagrant/webapp
su - vagrant -c '
  cd /home/vagrant/webapp
  git add app.py .ci/pipeline.sh
  git commit -m "Fix multiply bug and deploy path"
  git push origin main
'
