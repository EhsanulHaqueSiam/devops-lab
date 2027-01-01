# Harden an insecure Docker container and remove hardcoded secrets

A review of `~/secapp` found four problems:

1. The `Dockerfile` uses the `:latest` tag, which can point to a different image on the next build.
2. An `ENV` instruction stores `API_SECRET` in the image.
3. The container runs as `root` (UID `0`).
4. The secret is not mounted as a read-only file at `/run/secrets/api_secret`.

## Goal

- Pin `Dockerfile` to `FROM python:3.12-alpine` and remove `ENV API_SECRET`.
- Create a non-root user with `RUN adduser -D appuser` and switch to it with `USER appuser`.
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

4. Press **Check my work**.

## What you'll learn

- Keep secrets out of Docker image layers.
- Run a container as a non-root user.
- Pin a base image so builds use the same version.
