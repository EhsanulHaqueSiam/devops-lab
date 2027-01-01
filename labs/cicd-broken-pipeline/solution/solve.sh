#!/usr/bin/env bash
set -euo pipefail

sed -i '/^def multiply(/,/^[^[:space:]]/s/^    return a + b$/    return a * b/' /home/vagrant/webapp/app.py
sed -i 's|/srv/deploys/webapp/|/srv/deploy/webapp/|' /home/vagrant/webapp/.ci/pipeline.sh
chown -R vagrant:vagrant /home/vagrant/webapp
su - vagrant -c '
  cd /home/vagrant/webapp
  git add app.py .ci/pipeline.sh
  git commit -m "Fix multiply bug and deploy path"
  git push origin main
'
