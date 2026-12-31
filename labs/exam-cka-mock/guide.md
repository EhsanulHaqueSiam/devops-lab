# CKA Practice Lab (Kubernetes Mock Tasks)

*Independent practice tasks aligned with public CKA cluster administration domains on k3s.*

## Tasks

1. **Namespace & ConfigMap:** Create namespace `cka-exam` and ConfigMap `app-cfg` containing `APP_MODE=exam`.
2. **Deployment:** In `cka-exam`, create Deployment `web-cka` (`nginx:1.27-alpine`, **3 replicas**, pod label `tier: frontend`, `envFrom` referencing `app-cfg`, and an HTTP `readinessProbe` on port `80`).
3. **Service:** Expose `web-cka` with a `ClusterIP` Service named `web-cka-svc` on port `80` so all 3 pods appear in `kubectl -n cka-exam get endpoints web-cka-svc`.
4. **NetworkPolicy:** Create a `NetworkPolicy` named `allow-frontend` in `cka-exam` selecting `tier: frontend` and permitting TCP port `80` ingress.
5. **Query & Export:** Write the names of all Running `web-cka` pods (one per line) into `~/cka-pods.txt`.

Press **Check my work** when all 5 tasks are complete.
