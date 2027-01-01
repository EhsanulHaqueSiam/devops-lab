# Pre-built Base Box (`devlab/ubuntu-22.04`)

Labs start faster when common tools (Docker, Docker Compose, git, curl, jq, python3, vim, ufw) are pre-installed in a reusable base box instead of downloaded on every `vagrant up`.

## Build locally

```bash
cd boxes/ubuntu-22.04
vagrant up
vagrant package --output devlab-ubuntu-22.04.box
vagrant box add --force devlab/ubuntu-22.04 devlab-ubuntu-22.04.box
vagrant destroy -f
```

Once added, any lab's `Vagrantfile` can set `config.vm.box = "devlab/ubuntu-22.04"`.

> Note on redistribution: check Ubuntu and Docker redistribution terms before hosting `.box` files publicly (see [section 7 of the plan](../../docs/PLAN.md#7-legal-and-licensing-checks-do-these-early)).
