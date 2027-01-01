# Development

## First checkout

Install Python 3.10 or later. You can run the portal and the tests with Python alone. To boot lab VMs, install VirtualBox and Vagrant.

```bash
# Linux and macOS
python3 -m venv .venv
.venv/bin/python -m pip install -r apps/controller/requirements-dev.txt
./scripts/run.sh --reload
```

```powershell
# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r apps\controller\requirements-dev.txt
.\scripts\run.ps1 -Reload
```

Open <http://127.0.0.1:8800/>. `--reload` restarts the server when Python code changes.

To keep test data away from your own progress, set `DEVLAB_DATA_DIR` to another folder.

## Checks

```bash
.venv/bin/python -m pytest
```

These checks use a fake VM runtime. See [CI](../../.github/workflows/ci.yml) for the full sequence.

### Lint the browser scripts and web client

Use Node.js 24 and the pnpm version in [package.json](../../package.json). Run these commands in the repository root:

```bash
pnpm install --frozen-lockfile
pnpm --dir web install --frozen-lockfile
pnpm lint
```

## Test a lab

CI uses a simulated VM. Verify lab changes on a real VM:

1. Select **Start lab**, then **Check my work**. Confirm the checker reports the intended faults.
2. Run the commands from `solution/solve.sh` in the terminal.
3. Press **Check my work** again. Every check must pass.
4. Select **Reset lab** and run the checks again. Confirm the original faults return.

## Front-end libraries

`python scripts/vendor_assets.py` downloads htmx, Motion and xterm.js into `apps/controller/devlab/static/vendor/`, which git ignores. Without them, the portal loads the same versions from a CDN. Versions are pinned in `VENDOR` in [`main.py`](../../apps/controller/devlab/main.py).

### Optional lab library client

For [instant filtering](../../web/src/catalog.tsx), activate the development virtual environment and follow the lint setup above.

```bash
python scripts/vendor_assets.py
cd web
pnpm typecheck
pnpm test
pnpm build
pnpm exec playwright install chromium
pnpm e2e
```

Leave port 18923 free for [Playwright](../../web/playwright.config.ts).
