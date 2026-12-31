# Harden an insecure Docker container and remove hardcoded secrets

A security review flagged `~/secapp` for four classic container vulnerabilities:

1. `Dockerfile` uses an unpinned `:latest` base image.
2. `API_SECRET` is hardcoded as an `ENV` instruction in the `Dockerfile`.
3. The container runs as `root` (UID `0`).
4. The secret is not mounted as a read-only file at `/run/secrets/api_secret`.

## Goal

- Pin `Dockerfile` to `FROM python:3.12-alpine` and remove `ENV API_SECRET`.
- Create and switch to a non-root user (e.g. `RUN adduser -D appuser` + `USER appuser`).
- Mount `./secrets/api_secret:/run/secrets/api_secret:ro` in `docker-compose.yml`.
- Build and run the stack so `curl -s http://localhost:8088/` returns `"ok": true`, `"secret_source": "file"`, and a non-zero `"uid"`.

## Steps

1. Inspect `~/secapp/Dockerfile` and `~/secapp/docker-compose.yml`.
2. Apply the hardening fixes to both files.
3. Rebuild and start the container:

   ```bash
   cd ~/secapp
   docker compose up -d --build
   curl -s http://localhost:8088/
   ```

4. Press **Check**.

## What you'll learn

- Eliminating hardcoded secrets from Docker image layers
- Running containers as non-root users
- Pinning base images for reproducible, auditable builds
