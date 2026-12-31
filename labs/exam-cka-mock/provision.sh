#!/usr/bin/env bash
# Provision CKA-style Kubernetes practice lab (k3s).
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

apt-get update -y
apt-get install -y curl jq

if ! command -v k3s >/dev/null 2>&1; then
  curl -sfL https://get.k3s.io | INSTALL_K3S_EXEC="--write-kubeconfig-mode 644 --disable traefik" sh -
fi

mkdir -p /home/vagrant/.kube
cp /etc/rancher/k3s/k3s.yaml /home/vagrant/.kube/config
chown -R vagrant:vagrant /home/vagrant/.kube
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml

for _ in $(seq 1 30); do
  kubectl get nodes 2>/dev/null | grep -q ' Ready ' && break
  sleep 2
done

cat > /etc/motd <<'EOF'

  CKA Practice Lab (Independent Kubernetes Objective-Aligned Mock)
  ----------------------------------------------------------------
  Cluster: k3s (kubectl ready). Complete all 5 tasks, then press Check my work.

EOF
echo "==> Provisioning complete"
