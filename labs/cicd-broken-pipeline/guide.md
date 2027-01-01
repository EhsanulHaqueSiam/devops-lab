# Fix a broken Git CI/CD pipeline

Every push to `main` in `/srv/git/webapp.git` triggers `.ci/pipeline.sh`. The script runs `pytest` before it copies `app.py` and `VERSION` to `/srv/deploy/webapp/`. The last run failed.

## Goal

- `pytest` passes in `~/webapp`.
- `.ci/pipeline.sh` deploys `app.py` and `VERSION` into `/srv/deploy/webapp/`.
- Commit your fixes and push them to `main` on `origin`. Check that the new pipeline run succeeds.

## Steps

1. Read the latest CI log:

   ```bash
   cat /var/log/ci/latest.log
   ```

2. Run the tests in the VM. Use the failure to find the bug in `~/webapp/app.py`:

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

5. Confirm `/var/log/ci/latest.log` shows `CI PASSED` and press **Check my work**.

## What you'll learn

- Find the failed step in a CI log.
- Run the unit tests before you push.
- Trace a deployment from the Git hook to the files it copies.
