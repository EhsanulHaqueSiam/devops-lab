# Troubleshoot a broken Kubernetes Helm release

The `webapi` release runs in the `devlab` namespace on a local k3s cluster. Neither pod is ready, and the `webapi` Service has no endpoints. Check the Helm chart in `~/charts/webapi`.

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

2. In `~/charts/webapi/values.yaml`, set the image tag to `1.27-alpine` and the readiness probe port to `80`. In `~/charts/webapi/templates/service.yaml`, set the selector to `app: webapi`.
3. Upgrade the Helm release and watch the rollout:

   ```bash
   helm upgrade webapi ~/charts/webapi -n devlab
   kubectl -n devlab rollout status deploy/webapi
   kubectl -n devlab get endpoints webapi
   ```

4. Press **Check my work**.

## What you'll learn

- Use `kubectl describe` to distinguish an image pull error from a failed readiness probe.
- Match a Service selector to pod labels and deploy the fix with `helm upgrade`.
