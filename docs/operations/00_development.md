# Development

## First checkout

You need Python 3.10+. You need VirtualBox and Vagrant only to run a lab, not to run the portal or the tests.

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

The tests use a fake runtime, so they start no VM. They also check the lab files. [CI](../../.github/workflows/ci.yml) runs the same tests and a `bash -n` syntax check on the shell scripts.

### Lint the browser scripts

CI runs Oxlint with the Cloudflare preset. To run the same check, use Node.js 24 and the pnpm version in [package.json](../../package.json) from the repository root.

```bash
pnpm install --frozen-lockfile
pnpm lint
```

The portal runs without Node.js or a front-end build.

## Test a lab

CI cannot boot a VM, so test lab changes by hand:

1. Press **Start lab**, then **Check my work**. The check must fail.
2. Run the commands from `solution/solve.sh` in the terminal.
3. Press **Check my work** again. Every check must pass.
4. Press **Reset lab**, then check once more. It must fail again.

## Front-end libraries

`python scripts/vendor_assets.py` downloads htmx and xterm.js into `static/vendor/`, which git ignores. Without them, the portal loads the same versions from a CDN. Versions are pinned in `VENDOR` in [`main.py`](../../apps/controller/devlab/main.py).
