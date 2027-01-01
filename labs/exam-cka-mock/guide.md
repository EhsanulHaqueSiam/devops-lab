# CKA practice lab: Deployments, ConfigMaps, Services and NetworkPolicy

Practice Kubernetes administration on a local k3s cluster. These independent tasks cover public CKA objectives.

## Tasks

1. Create the `cka-exam` namespace. In it, create a ConfigMap named `app-cfg` with `APP_MODE=exam`.
2. Create the `web-cka` Deployment in `cka-exam`. Use `nginx:1.27-alpine`, three replicas and the pod label `tier: frontend`. Load `app-cfg` with `envFrom` and configure an HTTP `readinessProbe` on port `80`.
3. Create a `ClusterIP` Service named `web-cka-svc` on port `80`. Verify that `kubectl -n cka-exam get endpoints web-cka-svc` lists all three pods.
4. Create a NetworkPolicy named `allow-frontend` in `cka-exam`. Select pods with `tier: frontend` and allow inbound TCP traffic on port `80`.
5. Write the names of the running `web-cka` pods to `~/cka-pods.txt`, one per line.

Press **Check my work** when you finish.
