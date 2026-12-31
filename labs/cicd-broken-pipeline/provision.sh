#!/usr/bin/env bash
# Provision Stage 3 lab: local Git bare remote + post-receive CI/CD pipeline.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

echo "==> Installing Git, Python, pytest, jq"
apt-get update -y
apt-get install -y git python3 python3-pytest jq

mkdir -p /srv/git/webapp.git /srv/deploy/webapp /var/log/ci /tmp/ci-work
chown -R vagrant:vagrant /srv/git /srv/deploy /var/log/ci /tmp/ci-work

su - vagrant -c 'git init --bare -b main /srv/git/webapp.git'

cat > /srv/git/webapp.git/hooks/post-receive <<'HOOK'
#!/usr/bin/env bash
set -uo pipefail
LOG=/var/log/ci/latest.log
WORK=/tmp/ci-work/webapp
STATUS=/var/log/ci/status.json

{
  echo "=== CI run started at $(date -u +%Y-%m-%dT%H:%M:%SZ) ==="
  rm -rf "$WORK"
  git clone --quiet /srv/git/webapp.git "$WORK"
  cd "$WORK"
  if bash .ci/pipeline.sh; then
    echo "=== CI PASSED ==="
    jq -cn --arg sha "$(git rev-parse --short HEAD)" '{status: "passed", commit: $sha}' > "$STATUS"
  else
    echo "=== CI FAILED ==="
    jq -cn --arg sha "$(git rev-parse --short HEAD)" '{status: "failed", commit: $sha}' > "$STATUS"
  fi
} > "$LOG" 2>&1
cat "$LOG"
HOOK
chmod +x /srv/git/webapp.git/hooks/post-receive
chown vagrant:vagrant /srv/git/webapp.git/hooks/post-receive

rm -rf /home/vagrant/webapp
mkdir -p /home/vagrant/webapp/.ci /home/vagrant/webapp/tests

cat > /home/vagrant/webapp/app.py <<'PY'
"""Small calculator module."""


def add(a: int, b: int) -> int:
    return a + b


def multiply(a: int, b: int) -> int:
    # Fault 1: wrong operator
    return a + b
PY

cat > /home/vagrant/webapp/tests/test_app.py <<'PY'
from app import add, multiply


def test_add():
    assert add(2, 3) == 5


def test_multiply():
    assert multiply(3, 4) == 12
PY

cat > /home/vagrant/webapp/VERSION <<'VER'
1.2.0
VER

cat > /home/vagrant/webapp/.ci/pipeline.sh <<'PIPE'
#!/usr/bin/env bash
set -euo pipefail
echo "[1/2] Running unit tests..."
pytest -q
echo "[2/2] Deploying artifact..."
# Fault 2: typo in deploy directory (/srv/deploys instead of /srv/deploy)
cp app.py VERSION /srv/deploys/webapp/
echo "Deployed version $(cat VERSION)"
PIPE
chmod +x /home/vagrant/webapp/.ci/pipeline.sh

chown -R vagrant:vagrant /home/vagrant/webapp
su - vagrant -c '
  cd /home/vagrant/webapp
  git init -b main
  git config user.name "DevOps Learner"
  git config user.email "learner@devlab.local"
  git remote add origin /srv/git/webapp.git
  git add .
  git commit -m "Initial broken pipeline"
  git push -u origin main || true
'

cat > /etc/motd <<'EOF'

  DevOps Lab: Fix a broken Git CI/CD pipeline
  -------------------------------------------
  Repo: ~/webapp   CI log: /var/log/ci/latest.log
  Fix the failing test and pipeline script, commit, and `git push origin main`.

EOF
echo "==> Provisioning complete"
