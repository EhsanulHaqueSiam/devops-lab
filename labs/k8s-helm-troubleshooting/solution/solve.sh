#!/usr/bin/env bash
# Reference solution for k8s-helm-troubleshooting.
set -euo pipefail
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml

sed -i 's/tag: "99.99-broken"/tag: "1.27-alpine"/' /home/vagrant/charts/webapi/values.yaml
sed -i 's/port: 8080/port: 80/' /home/vagrant/charts/webapi/values.yaml
sed -i 's/app: web-api/app: webapi/' /home/vagrant/charts/webapi/templates/service.yaml

helm upgrade webapi /home/vagrant/charts/webapi -n devlab --wait --timeout 120s
