# DevOps Learning Lab

Hands-on DevOps labs that run **on your own machine**. Each lab is a real VM (VirtualBox + Vagrant) with a guide, an in-browser terminal and a **Check** button that tells you what's still broken. No cloud account, no bill.

> The full product plan (vision, curriculum, open-core model, roadmap) is in [DevOps Learning Lab Open-Source Product Plan.md](DevOps%20Learning%20Lab%20Open-Source%20Product%20Plan.md).

## Status

**Phase 1: Open-Source MVP.** What works today:

- Local web portal: roadmap with per-stage progress, resource badges, lab page with guide + terminal + controls
- Lab lifecycle: Start, Stop, Reset (to a snapshot taken after first boot), Destroy, plus concurrent-VM RAM warnings
- In-browser terminal (xterm.js → WebSocket → SSH into the VM)
- Check button: runs the lab's `check.sh` inside the VM and shows pass/fail with hints
- Pre-flight page & CLI: RAM, CPU, disk, Vagrant, VirtualBox, VT-x / Hyper-V, base box
- Progress saved locally in SQLite
- Full 11-stage curriculum (Stages 0–3 `community`, Stages 4–10 `pro`):
  - **Stage 0:** Rescue a broken Linux service and Git repo (`linux-service-rescue`)
  - **Stage 1:** Build an automated log watchdog with Bash and Python (`automation-log-watchdog`)
  - **Stage 2:** Fix a broken Docker Compose app (`compose-broken-app`)
  - **Stage 3:** Fix a broken Git CI/CD pipeline (`cicd-broken-pipeline`)
  - **Stage 4:** Provision and configure a web server with OpenTofu and Ansible (`iac-opentofu-ansible`)
  - **Stage 5:** Troubleshoot a broken Kubernetes Helm release (`k8s-helm-troubleshooting`)
  - **Stage 6:** Fix Prometheus scraping and configure an alert rule (`observability-prometheus-alerts`)
  - **Stage 7:** Manage Kubernetes deployments through a GitOps sync loop (`gitops-argocd-sync`)
  - **Stage 8:** Harden an insecure Docker container and remove hardcoded secrets (`devsecops-container-hardening`)
  - **Stage 9:** Respond to a live production incident and write a postmortem (`sre-incident-response`)
  - **Stage 10:** Capstone — Deploy, monitor, harden, and back up a production stack (`capstone-full-stack-deploy`)
- Pre-built base box builder (`boxes/ubuntu-22.04`) and open-source contribution setup (`CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, GitHub templates, CI)

## Requirements

| | Minimum | Recommended |
|---|---|---|
| RAM | 4 GB | 8 GB+ |
| CPU | 2 cores, VT-x/AMD-V enabled | 4+ cores |
| Disk | 10 GB free | 20 GB+ free |
| Software | [VirtualBox 7](https://www.virtualbox.org/wiki/Downloads), [Vagrant 2.3+](https://developer.hashicorp.com/vagrant/install), Python 3.10+ | |

Windows, Linux and Intel macOS are supported. Apple silicon is not supported yet (lab boxes are x86_64).

## Quick start

### One-step install (recommended first time)

Choose the installer for your platform:

```powershell
# Windows (PowerShell)
.\scripts\install.ps1 -Start
```

```bat
:: Windows (Command Prompt — or double-click scripts\install.bat in Explorer)
scripts\install.bat -Start
```

```bash
# Linux / macOS
chmod +x scripts/install.sh
./scripts/install.sh --start
# Or without chmod:
bash scripts/install.sh --start
```

**What the installer does:**
1. Checks Python 3.10+, VirtualBox, and Vagrant.
2. Creates `.venv` and installs controller Python dependencies.
3. Downloads front-end assets locally (`scripts/vendor_assets.py`) for offline use.
4. Pre-downloads the `bento/ubuntu-22.04` Vagrant base box (~1 GB).
5. Runs `devlab preflight` to verify your machine is ready.

**Installer options:**

| Windows (`install.ps1` / `install.bat`) | Linux / macOS (`install.sh`) | Description |
|---|---|---|
| `-SkipBox` | `--skip-box` | Skip downloading the ~1 GB `bento/ubuntu-22.04` base box for now |
| `-Dev` | `--dev` | Also install `pytest` and development dependencies |
| `-Start` | `--start` | Launch the local web portal automatically when setup finishes |

### Run the portal

```powershell
# Windows (PowerShell)
.\scripts\run.ps1 -Open
```

```bash
# Linux / macOS
./scripts/run.sh --open
```

The script creates `.venv`, installs dependencies and serves the portal at <http://127.0.0.1:8800/>. Open **Pre-flight** first, then pick a lab and press **Start**. The first start downloads the `bento/ubuntu-22.04` box (about 1 GB) and provisions the VM, which takes a few minutes. After that, starts and resets take seconds.

For fully offline use, download the front-end libraries once: `python scripts/vendor_assets.py`. Without them, the portal loads them from a CDN.

## How it works

```mermaid
flowchart LR
  B["Browser: guide, xterm.js, htmx"] -- HTTP / WebSocket --> C["Controller (FastAPI, on the host)"]
  C -- "vagrant up / halt / snapshot" --> V["VirtualBox VM"]
  C -- "SSH: terminal and check.sh" --> V
  C --> D[("SQLite progress")]
```

- The controller must run on the **host**, because it drives Vagrant.
- `check.sh` is **not** synced into the VM. The controller uploads it over SSH when you press Check, so learners can't read the answers from inside the VM.
- Runtimes sit behind a small `Runtime` interface ([runtime.py](controller/devlab/runtime.py)), so libvirt or Multipass backends can be added later.

## Repository layout

```text
boxes/
  ubuntu-22.04/        base box builder (Ubuntu LTS + Docker, git, jq, python3)
controller/            FastAPI portal + lab engine + CLI (Python package "devlab")
  devlab/              app code, templates, static assets
  tests/               pytest suite (no VM needed)
labs/
  _template/           copy this to create a new lab
  linux-service-rescue/      Stage 0: Linux, systemd, UFW, Git
  automation-log-watchdog/   Stage 1: Bash/Python log parsing & cron
  compose-broken-app/        Stage 2: fix a broken Docker Compose app
scripts/               install scripts (install.ps1, install.bat, install.sh), run scripts, asset vendoring
.github/               issue/PR templates and CI workflow
```

## Development & CLI

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r controller\requirements-dev.txt
.\.venv\Scripts\python -m pytest            # run the tests
$env:PYTHONPATH="controller"; .\.venv\Scripts\python -m devlab list
$env:PYTHONPATH="controller"; .\.venv\Scripts\python -m devlab preflight
$env:PYTHONPATH="controller"; .\.venv\Scripts\python -m devlab serve --reload
```

There is also a small JSON API under `/api` (labs, status, actions, job logs, check, preflight) for scripting and a future CLI.

## Creating a lab

See [CONTRIBUTING.md](CONTRIBUTING.md). In short: copy `labs/_template`, rename it, edit `meta.yaml`, `guide.md`, `provision.sh` and `check.sh`, and add a `solution/solve.sh` that makes the checker pass.

## License

Not decided yet: Apache-2.0 or AGPL-3.0 for the platform (see [docs/PLAN.md §4](docs/PLAN.md#4-open-source-strategy)). Until a LICENSE file is added, all rights are reserved.
