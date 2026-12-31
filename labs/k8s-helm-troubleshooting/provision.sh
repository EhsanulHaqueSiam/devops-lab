#!/usr/bin/env bash
# Provision Stage 5 lab: single-node k3s + Helm + broken chart.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

echo "==> Installing prerequisites"
apt-get update -y
apt-get install -y curl jq

echo "==> Installing k3s (lightweight Kubernetes)"
if ! command -v k3s >/dev/null 2>&1; then
  curl -sfL https://get.k3s.io | INSTALL_K3S_EXEC="--write-kubeconfig-mode 644 --disable traefik" sh -
fi

echo "==> Installing Helm"
if ! command -v helm >/dev/null 2>&1; then
  curl -fsSL https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
fi

mkdir -p /home/vagrant/.kube
cp /etc/rancher/k3s/k3s.yaml /home/vagrant/.kube/config
chown -R vagrant:vagrant /home/vagrant/.kube
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml

echo "==> Waiting for k3s node to be Ready"
for _ in $(seq 1 30); do
  kubectl get nodes 2>/dev/null | grep -q ' Ready ' && break
  sleep 2
done

echo "==> Creating broken Helm chart in /home/vagrant/charts/webapi"
rm -rf /home/vagrant/charts/webapi
mkdir -p /home/vagrant/charts/webapi/templates

cat > /home/vagrant/charts/webapi/Chart.yaml <<'YAML'
apiVersion: v2
name: webapi
description: Sample nginx webapi for Kubernetes troubleshooting
type: application
version: 0.1.0
appVersion: "1.27"
YAML

cat > /home/vagrant/charts/webapi/values.yaml <<'YAML'
replicaCount: 2
image:
  repository: nginx
  # Fault 1: non-existent tag (should be 1.27-alpine)
  tag: "99.99-broken"
service:
  port: 80
readinessProbe:
  # Fault 2: wrong port (nginx listens on 80, not 8080)
  port: 8080
YAML

cat > /home/vagrant/charts/webapi/templates/deployment.yaml <<'YAML'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: webapi
spec:
  replicas: {{ .Values.replicaCount }}
  selector:
    matchLabels:
      app: webapi
  template:
    metadata:
      labels:
        app: webapi
    spec:
      containers:
        - name: webapi
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag }}"
          ports:
            - containerPort: 80
          readinessProbe:
            httpGet:
              path: /
              port: {{ .Values.readinessProbe.port }}
            initialDelaySeconds: 2
            periodSeconds: 5
YAML

cat > /home/vagrant/charts/webapi/templates/service.yaml <<'YAML'
apiVersion: v1
kind: Service
metadata:
  name: webapi
spec:
  selector:
    # Fault 3: selector typo ("web-api" instead of "webapi")
    app: web-api
  ports:
    - port: {{ .Values.service.port }}
      targetPort: 80
YAML

chown -R vagrant:vagrant /home/vagrant/charts

kubectl create namespace devlab --dry-run=client -o yaml | kubectl apply -f -
helm upgrade --install webapi /home/vagrant/charts/webapi -n devlab

cat > /etc/motd <<'EOF'

  DevOps Lab: Troubleshoot a broken Kubernetes Helm release
  ---------------------------------------------------------
  Namespace: devlab   Chart: ~/charts/webapi
  Fix the chart so both replicas are Ready and the Service has endpoints.

EOF
echo "==> Provisioning complete"
