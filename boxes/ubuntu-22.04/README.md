# Build the `devlab/ubuntu-22.04` base box

The base box includes Docker, Docker Compose, Git, curl, jq, Python 3, Vim and UFW. Labs that use this box can skip installing those tools during setup.

## Build locally

```bash
cd boxes/ubuntu-22.04
vagrant up
vagrant package --output devlab-ubuntu-22.04.box
vagrant box add --force devlab/ubuntu-22.04 devlab-ubuntu-22.04.box
vagrant destroy -f
```

Once added, any lab's `Vagrantfile` can set `config.vm.box = "devlab/ubuntu-22.04"`.

> Before you publish a `.box` file, check the [redistribution terms for Ubuntu and Docker](../../docs/PLAN.md#legal-and-licensing-checks).
