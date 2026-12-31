#!/usr/bin/env bash
# Reference solution for gitops-argocd-sync.
set -euo pipefail

sed -i 's/replicas: 1/replicas: 3/' /home/vagrant/gitops-repo/manifests/deployment.yaml
sed -i 's/APP_ENV: "dev"/APP_ENV: "production"/' /home/vagrant/gitops-repo/manifests/configmap.yaml
chown -R vagrant:vagrant /home/vagrant/gitops-repo
su - vagrant -c '
  cd /home/vagrant/gitops-repo
  git add manifests/
  git commit -m "Scale to 3 replicas and switch to production"
  git push origin main
'
sleep 12
