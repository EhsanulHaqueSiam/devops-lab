# Contributing

New labs and fixes to existing labs help the most.

Search the open issues and pull requests first. If one covers your problem, comment there with what you saw.

## Rules for a pull request

### One problem per pull request

Fix one problem or add one lab. Put cleanup and a second fix in their own pull requests.

### Show that it works

Say what you ran and what you saw. "Tests pass" is not enough for a lab change, because CI cannot boot a VM. Follow [Test a lab](docs/operations/00_development.md#test-a-lab) and report each result.

Changes to the portal's look need before and after screenshots. Upload them to the pull request and do not commit them.

### Write it yourself

Do not copy vendor docs, exam questions or exam dumps.

### Sign off your commits

Use `git commit -s` to certify the [Developer Certificate of Origin](https://developercertificate.org/).

### Use a plain title

Use a conventional commit title, such as `fix(labs): compose checker no longer passes with redis stopped`.

## Add a lab

1. Propose it with the [new lab form](https://github.com/raisulisrahat/devops-lab/issues/new?template=new_lab.yml).
2. Copy the template with `cp -r labs/_template labs/<your-lab-id>`.
3. Set `id` in `meta.yaml` to the folder name.
4. Write the guide, provisioning, checker and solution. The [lab format](docs/internals/02_lab-format.md) describes each file.
5. Run `python -m pytest`.
6. [Test the lab](docs/operations/00_development.md#test-a-lab) in the portal.

Keep a lab to one concept, 15 to 45 minutes, and the lowest RAM that works. Write hints that point at the problem without giving the answer.

Shell scripts start with `#!/usr/bin/env bash` and use LF line endings. The tests enforce both.

## Setup

See the [development runbook](docs/operations/00_development.md#first-checkout).

## Conduct

Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md).
