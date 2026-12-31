#!/usr/bin/env bash
# Reference solution for exam-cka-mock.
set -euo pipefail
export KUBECONFIG=/etc/rancher/k3s/k3s.yaml

kubectl create namespace cka-exam --dry-run=client -o yaml | kubectl apply -f -
kubectl -n cka-exam create configmap app-cfg --from-literal=APP_MODE=exam --dry-run=client -o yaml | kubectl apply -f -

cat <<'YAML' | kubectl apply -f -
apiVersion: apps/v1
kind: Deployment
metadata:
  name: web-cka
  namespace: cka-exam
spec:
  replicas: 3
  selector:
    matchLabels:
      tier: frontend
  template:
    metadata:
      labels:
        tier: frontend
    spec:
      containers:
        - name: nginx
          image: nginx:1.27-alpine
          ports:
            - containerPort: 80
          envFrom:
            - configMapRef:
                name: app-cfg
          readinessProbe:
            httpGet:
              path: /
              port: 80
            initialDelaySeconds: 2
            periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: web-cka-svc
  namespace: cka-exam
spec:
  selector:
    tier: frontend
  ports:
    - port: 80
      targetPort: 80
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-frontend
  namespace: cka-exam
spec:
  podSelector:
    matchLabels:
      tier: frontend
  policyTypes:
    - Ingress
  ingress:
    - ports:
        - protocol: TCP
          port: 80
YAML

kubectl -n cka-exam rollout status deploy/web-cka --timeout=120s
kubectl -n cka-exam get pods -l tier=frontend --field-selector=status.phase=Running \
  -o jsonpath='{range .items[*]}{.metadata.name}{"\n"}{end}' > /home/vagrant/cka-pods.txt
chown vagrant:vagrant /home/vagrant/cka-pods.txt
