# Troubleshoot a broken Kubernetes Helm release

A Helm chart (`~/charts/webapi`) was installed into namespace `devlab` on a local **k3s** cluster. None of the pods are Ready and the `webapi` Service has no endpoints.

## Goal

- Fix the three faults in `~/charts/webapi` and apply them with `helm upgrade`.
- Both replicas of `deploy/webapi` in namespace `devlab` are `Ready` (`2/2`).
- `kubectl -n devlab get endpoints webapi` lists both pod IPs.

## Steps

1. Inspect the cluster state:

   ```bash
   kubectl -n devlab get pods,svc,endpoints
   kubectl -n devlab describe pod -l app=webapi
   ```

2. Fix `~/charts/webapi/values.yaml` (image tag `1.27-alpine`, readiness probe port `80`) and `~/charts/webapi/templates/service.yaml` (selector label `app: webapi`).
3. Upgrade the Helm release and watch the rollout:

   ```bash
   helm upgrade webapi ~/charts/webapi -n devlab
   kubectl -n devlab rollout status deploy/webapi
   kubectl -n devlab get endpoints webapi
   ```

4. Press **Check**.

## What you'll learn

- Diagnosing `ImagePullBackOff`, failing readiness probes, and selector mismatches with `kubectl describe`
- Updating and rolling out Helm charts with `helm upgrade`
