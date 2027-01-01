# Lab format

Start from [the template](../../labs/_template/). See the [loader](../../apps/controller/devlab/engine/labs.py) for discovery and metadata, and the [example checker](../../labs/_template/check.sh) for the JSON format.

Keep learner inputs in `files/`. Treat everything copied into the guest as readable by the learner. Review provisioning for indirect copies too.

The controller runs the checker as root. Reserve nonzero exits for checker failures. Avoid giving away the solution in hints.

[Check the lab on a VM](../operations/00_development.md#test-a-lab) before calling it verified.
