# DevOps Lab

DevOps Lab is a local learning portal. A FastAPI controller on the host drives VirtualBox VMs through Vagrant, and each lab is a VM with something to fix.

## Layout

- `apps/controller/` is the portal, lab engine and CLI (Python package `devlab`).
- `labs/` has one folder per lab. `labs/_template` is the starting point for a new one.
- `boxes/` builds the optional base box.
- `scripts/` has the installers and launchers. Keep the `.sh` and `.ps1` versions in step.
- `docs/` has `user/`, `internals/` and `operations/`. Read the [architecture](docs/internals/01_architecture.md) before you change the engine.

## Rules

- Never rename or move a folder in `labs/`. Vagrant stores VM state inside it, and progress is keyed by its name.
- Never let `check.sh` or `solution/` reach the VM's filesystem before a check. Keep the `/vagrant` synced folder disabled.
- Support Windows, Linux and Intel macOS in every host-side change.
- Put VM work in `engine/` behind the `Runtime` protocol, and learning content in `content/`. Keep routes in `main.py` thin.
- The portal has no front-end build step. Keep it that way.
- Shell scripts start with `#!/usr/bin/env bash` and use LF line endings.
- Do not run `vagrant destroy` or delete `.data/` unless asked. They hold the learner's VMs and progress.

## Verifying

- Run `.venv/bin/python -m pytest`. It needs no VM. See the [development runbook](docs/operations/00_development.md).
- A lab change is not verified until someone follows [Test a lab](docs/operations/00_development.md#test-a-lab) on a real VM. If you cannot, say so.

## Pull requests

Follow [CONTRIBUTING.md](CONTRIBUTING.md) and the [pull request template](.github/pull_request_template.md).

## Documentation

Correct outdated guidance in place. Most changes need no new docs.

- `docs/user/` helps learners finish a task.
- `docs/internals/` records constraints that the code cannot show. Link to source instead of describing it.
- `docs/operations/` has maintainer runbooks.
- `docs/user/labs.md` lists every lab. Update it when you add or change one.
