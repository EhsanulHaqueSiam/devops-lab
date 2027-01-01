# Lab format

Every folder in `labs/` whose name does not start with `_` or `.` is a lab. The [loader](../../apps/controller/devlab/engine/labs.py) rejects a folder that is missing a required file.

| File | Required | Purpose |
| --- | --- | --- |
| `meta.yaml` | Yes | ID, title, stage, difficulty, time, resources and hints. `id` must match the folder name. |
| `guide.md` | Yes | What the learner reads: scenario, goal and steps |
| `Vagrantfile` | Yes | The VM. It must disable the `/vagrant` synced folder. |
| `provision.sh` | Yes | Installs tools and creates the broken starting state |
| `check.sh` | Yes | Checks the learner's work |
| `solution/solve.sh` | For review | Reference solution. `check.sh` must pass after it runs. |
| `files/` | No | Files that a Vagrant `file` provisioner copies into the VM |

[`labs/_template`](../../labs/_template) has a starting version of each file except `files/`.

## Checker contract

`check.sh` runs as root inside the VM. It must exit 0 and print one JSON object on the last line of stdout:

```json
{"passed": false, "checks": [{"name": "Port 8080 answers", "passed": false, "message": "Nothing answered", "hint": "Compare the ports mapping with what nginx listens on"}]}
```

The portal ignores the top-level `passed` value. A lab passes only when `checks` has at least one entry and every entry passed.
