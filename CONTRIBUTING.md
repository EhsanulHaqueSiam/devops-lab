# Contributing

Thanks for helping! The most valuable contributions are **new labs** and **fixes to existing labs**.

## Lab anatomy

Every folder in `labs/` whose name doesn't start with `_` is a lab:

| File | Purpose |
|---|---|
| `meta.yaml` | id (= folder name), title, stage (0-10), difficulty, time, resources, hints |
| `guide.md` | What the learner reads. Scenario, goal, steps, what they'll learn |
| `Vagrantfile` | The VM(s). Disable the default `/vagrant` synced folder so answers stay hidden |
| `provision.sh` | Installs tools and creates the starting (usually broken) state |
| `check.sh` | Validates the learner's work (see the contract below) |
| `solution/solve.sh` | Reference solution. After it runs, `check.sh` must pass |
| `files/` | Optional files copied into the VM by a `file` provisioner |

## Checker contract

`check.sh` runs as root inside the VM. It must print **one JSON object on the last line of stdout** and always exit 0:

```json
{"passed": false, "checks": [{"name": "Port 8080 answers", "passed": false, "message": "Nothing answered", "hint": "Compare the ports mapping with what nginx listens on"}]}
```

The portal treats a lab as passed only if every check passes. Write hints that nudge, not answers.

## Creating a lab

1. `cp -r labs/_template labs/<your-lab-id>` and set `id` in `meta.yaml` to the folder name.
2. Write the guide, provisioning, checker and solution.
3. Run `python -m pytest` (validates lab structure and line endings).
4. Test it end to end in the portal: Start, then check that it **fails**, then run the solution and check that it **passes**, then Reset.
5. Open a pull request. Label it `new lab`.

## Rules

- Shell scripts use LF line endings and start with `#!/usr/bin/env bash` (enforced by tests and `.gitattributes`).
- Write all content yourself. Don't copy vendor docs, exam questions or exam dumps.
- Keep labs small: one concept, about 15-45 minutes, and the lowest RAM that works.
- Sign off your commits (`git commit -s`) to certify the [Developer Certificate of Origin](https://developercertificate.org/).
