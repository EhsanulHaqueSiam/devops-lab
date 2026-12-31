#!/usr/bin/env bash
# Provision Stage 7 lab: k3s + declarative GitOps reconciliation controller.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive

apt-get update -y
apt-get install -y curl jq git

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

mkdir -p /srv/git/gitops.git /home/vagrant/gitops-repo/manifests
chown -R vagrant:vagrant /srv/git /home/vagrant/gitops-repo
su - vagrant -c 'git init --bare -b main /srv/git/gitops.git'

cat > /home/vagrant/gitops-repo/manifests/namespace.yaml <<'YAML'
apiVersion: v1
kind: Namespace
metadata:
  name: gitops-app
YAML

cat > /home/vagrant/gitops-repo/manifests/configmap.yaml <<'YAML'
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
  namespace: gitops-app
data:
  APP_ENV: "dev"
YAML

cat > /home/vagrant/gitops-repo/manifests/deployment.yaml <<'YAML'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: storefront
  namespace: gitops-app
spec:
  replicas: 1
  selector:
    matchLabels:
      app: storefront
  template:
    metadata:
      labels:
        app: storefront
    spec:
      containers:
        - name: web
          image: nginx:1.27-alpine
          ports:
            - containerPort: 80
          envFrom:
            - configMapRef:
                name: app-config
YAML

chown -R vagrant:vagrant /home/vagrant/gitops-repo
su - vagrant -c '
  cd /home/vagrant/gitops-repo
  git init -b main
  git config user.name "DevOps Learner"
  git config user.email "learner@devlab.local"
  git remote add origin /srv/git/gitops.git
  git add .
  git commit -m "Initial GitOps desired state (1 replica, dev)"
  git push -u origin main
'

# Lightweight Argo CD-style reconciliation loop (polls origin/main every 5s and reconciles drift)
cat > /usr/local/bin/gitops-reconciler.sh <<'SYNC'
#!/usr/bin/env bash
set -uo pipefail
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
WORKDIR=/tmp/gitops-sync
while true; do
  if [ ! -d "$WORKDIR/.git" ]; then
    rm -rf "$WORKDIR"
    git clone --quiet /srv/git/gitops.git "$WORKDIR"
  else
    git -C "$WORKDIR" fetch --quiet origin main
    git -C "$WORKDIR" reset --hard --quiet origin/main
  fi
  if [ -d "$WORKDIR/manifests" ]; then
    kubectl apply -f "$WORKDIR/manifests" --prune -l devlab-managed=true 2>/dev/null || kubectl apply -f "$WORKDIR/manifests" >/dev/null 2>&1 || true
  fi
  sleep 5
done
SYNC
chmod +x /usr/local/bin/gitops-reconciler.sh

cat > /etc/systemd/system/gitops-sync.service <<'UNIT'
[Unit]
Description=DevLab GitOps Reconciler
After=k3s.service

[Service]
Type=simple
ExecStart=/usr/local/bin/gitops-reconciler.sh
Restart=always

[Install]
WantedBy=multi-user.target
UNIT

systemctl daemon-reload
systemctl enable --now gitops-sync.service

cat > /etc/motd <<'EOF'

  DevOps Lab: GitOps Declarative Sync
  -----------------------------------
  Repo: ~/gitops-repo   Remote: /srv/git/gitops.git   Namespace: gitops-app
  Scale storefront to 3 replicas and set APP_ENV=production via Git commit + push.

EOF
echo "==> Provisioning complete"
