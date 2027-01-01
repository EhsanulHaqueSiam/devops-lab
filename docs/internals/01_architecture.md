# Architecture

Run the [controller](../../apps/controller/devlab/main.py) on the host with access to the learner's Vagrant and VirtualBox installation. A controller in a container cannot assume access to that user's VM registry or SSH keys.

Keep VM operations behind [Runtime](../../apps/controller/devlab/engine/runtime.py). Keep [learning content](../../apps/controller/devlab/content/) independent of HTTP handlers. The browser and CLI share the same local installation.

Local accounts share VMs. Stopping or resetting a VM affects every learner on the host. Treat the controller port as privileged even when sign-in is enabled. See [Security](../../SECURITY.md).
