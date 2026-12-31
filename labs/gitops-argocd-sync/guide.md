# Manage Kubernetes deployments through a GitOps sync loop

A GitOps reconciler (`gitops-sync.service`) watches `/srv/git/gitops.git` (`main` branch) and continuously applies `manifests/` into the `gitops-app` namespace on **k3s**. If someone edits the cluster directly with `kubectl`, the reconciler overwrites the drift from Git.

## Goal

- Update `~/gitops-repo/manifests/deployment.yaml` to run **3 replicas** of `storefront`.
- Update `~/gitops-repo/manifests/configmap.yaml` to set `APP_ENV: "production"`.
- Commit and push to `origin main`, and wait for the reconciler to sync the cluster.

## Steps

1. Inspect the current cluster state and GitOps repo:

   ```bash
   kubectl -n gitops-app get deploy,pods,cm
   ls -la ~/gitops-repo/manifests/
   ```

2. Edit `deployment.yaml` (`replicas: 3`) and `configmap.yaml` (`APP_ENV: "production"`).
3. Commit and push to `origin main`:

   ```bash
   cd ~/gitops-repo
   git add manifests/
   git commit -m "Promote storefront to production with 3 replicas"
   git push origin main
   ```

4. Watch the reconciler apply the change:

   ```bash
   kubectl -n gitops-app get deploy storefront -w
   ```

5. Press **Check**.

## What you'll learn

- Declarative GitOps workflows (Git as the single source of truth)
- Why imperative cluster edits cause drift and how reconciliation loops enforce desired state
