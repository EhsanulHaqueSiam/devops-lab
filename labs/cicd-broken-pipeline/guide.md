# Fix a broken Git CI/CD pipeline

Your team set up a Git-triggered CI/CD pipeline on `/srv/git/webapp.git`. Every push to `main` runs `.ci/pipeline.sh`, which executes `pytest` and deploys `app.py` and `VERSION` to `/srv/deploy/webapp/`. Right now, the pipeline is red.

## Goal

- `pytest` passes in `~/webapp`.
- `.ci/pipeline.sh` deploys `app.py` and `VERSION` into `/srv/deploy/webapp/`.
- Your fixes are committed and pushed to `origin main`, and the latest CI run succeeds.

## Steps

1. Read the latest CI log:

   ```bash
   cat /var/log/ci/latest.log
   ```

2. Run tests locally and fix the failing code in `~/webapp/app.py`:

   ```bash
   cd ~/webapp
   pytest
   ```

3. Inspect `.ci/pipeline.sh` and fix the deployment path.
4. Commit and push to trigger CI:

   ```bash
   git add -A
   git commit -m "Fix unit test and deploy path"
   git push origin main
   ```

5. Confirm `/var/log/ci/latest.log` shows `CI PASSED` and press **Check**.

## What you'll learn

- Debugging CI/CD build logs
- Running tests locally before pushing
- How Git hooks and automated deployment pipelines work end to end
