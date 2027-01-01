# Contributing

Search open issues and pull requests before you start. If someone has reported the same problem, add your findings there.

## Rules for a pull request

### One problem per pull request

Fix one problem or add one lab. Put cleanup and a second fix in their own pull requests.

### Show that it works

List the checks you ran and their results. CI cannot boot a VM. For lab changes, follow [Test a lab](docs/operations/00_development.md#test-a-lab) and report what happened at each step.

If you change the portal's appearance, attach before and after screenshots to the pull request. Keep screenshots out of Git.

### Write it yourself

Do not copy vendor docs, exam questions or exam dumps.

### Sign off your commits

Use `git commit -s` to certify the [Developer Certificate of Origin](https://developercertificate.org/).

### Use a plain title

Use a conventional commit title, such as `fix(labs): compose checker no longer passes with redis stopped`.

## Add a lab

1. Propose it with the [new lab form](https://github.com/raisulisrahat/devops-lab/issues/new?template=new_lab.yml).
2. Copy the template with `cp -r labs/_template labs/<your-lab-id>`.
3. Adapt the [lab files](docs/internals/02_lab-format.md) to the scenario.
4. Run the [development checks](docs/operations/00_development.md#checks).
5. [Test the lab](docs/operations/00_development.md#test-a-lab) in the portal.

Teach one concept per lab. Aim for 15 to 45 minutes and use the least RAM the lab needs.

## Setup

See the [development runbook](docs/operations/00_development.md#first-checkout).

## Conduct

Everyone taking part follows the [code of conduct](CODE_OF_CONDUCT.md).
