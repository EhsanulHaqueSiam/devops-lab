# Architecture

```mermaid
flowchart LR
  B["Browser: guide, xterm.js, htmx"] -- "HTTP / WebSocket" --> C["Controller (FastAPI, on the host)"]
  C -- "vagrant up / halt / snapshot" --> V["VirtualBox VM"]
  C -- "SSH: terminal and check.sh" --> V
  C --> D[("SQLite progress")]
```

The controller is one Python process. It renders the portal on the server and uses htmx for partial updates, so there is no front-end build step.

## Code map

| Path in `apps/controller/devlab` | Holds |
| --- | --- |
| [`main.py`](../../apps/controller/devlab/main.py) | Routes, and `LabService`, which connects the parts below |
| [`engine/`](../../apps/controller/devlab/engine) | Lab discovery, VMs, background jobs, terminal, checks, pre-flight, in-VM tools |
| [`content/`](../../apps/controller/devlab/content) | Roadmap, Linux curriculum, exam tracks and rewards |
| [`db.py`](../../apps/controller/devlab/db.py) | Progress, accounts and sessions in SQLite |
| `templates/`, `static/` | Jinja templates, CSS and JavaScript |

## Constraints

- **The controller runs on the host.** It drives Vagrant and VirtualBox, so it cannot run inside a VM or container.
- **Answers stay out of the VM.** Each Vagrantfile disables the `/vagrant` synced folder. The controller uploads `check.sh` over SSH for each check and deletes it afterward.
- **One job per lab.** `vagrant up` can take minutes, so lifecycle actions run in a background thread. A second action on a busy lab returns 409.
- **Reset depends on a snapshot.** The first start saves a snapshot named `devlab-clean`. Reset restores it, or provisions the VM again if the snapshot is missing.
- **Lab folders must not move.** Vagrant keeps each VM's identity in `labs/<id>/.vagrant`. Renaming a lab folder orphans the VMs that learners already have.
- **VM backends sit behind `Runtime`.** The [`Runtime` protocol](../../apps/controller/devlab/engine/runtime.py) is the place to add libvirt or Multipass.
