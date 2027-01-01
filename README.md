<p align="center">
  <img src="./assets/logo.svg" width="80" height="80" alt="DevOps Lab logo" />
</p>

<h1 align="center">DevOps Learning Lab</h1>

<p align="center">Hands-on DevOps labs that run on your own machine.</p>

<p align="center">
  <a href="#install"><strong>Install</strong></a> ·
  <a href="./docs/user/labs.md">Labs</a> ·
  <a href="./docs/README.md">Docs</a> ·
  <a href="./CONTRIBUTING.md">Contributing</a> ·
  <a href="./docs/PLAN.md">Plan</a>
</p>

<p align="center">
  <img src="./.github/readme/hero.webp" width="100%" alt="A lab in the DevOps Lab portal, with the lab list on the left, the guide in the middle and the VM terminal on the right" />
</p>

Each lab is a real VM with something broken in it. Read the guide, fix the problem in the browser terminal, then press **Check my work** to see what is still wrong.

There are 17 labs across 11 stages, including practice labs for RHCSA, RHCE and CKA. You need no cloud account.

## Install

You need [VirtualBox 7](https://www.virtualbox.org/wiki/Downloads), [Vagrant 2.3+](https://developer.hashicorp.com/vagrant/install), Python 3.10+, 4 GB of RAM and 10 GB of free disk. Apple silicon Macs cannot run the labs yet. See the [full requirements](./docs/user/install.md#requirements).

```bash
git clone https://github.com/raisulisrahat/devops-lab.git
cd devops-lab
```

### Linux and Intel macOS

```bash
bash scripts/install.sh --start
```

### Windows

In PowerShell:

```powershell
.\scripts\install.ps1 -Start
```

The installer downloads a base box of about 1 GB, checks your machine and opens the portal at <http://127.0.0.1:8800/>.

### Start your first lab

Open **Pre-flight** and fix anything marked as failed. Then open [Rescue a broken Linux service and Git repo](./labs/linux-service-rescue/guide.md) from the roadmap and press **Start lab**.

## Documentation

[Install](./docs/user/install.md) · [Use a lab](./docs/user/using-labs.md) · [All labs](./docs/user/labs.md) · [Command line](./docs/user/cli.md) · [Troubleshooting](./docs/user/troubleshooting.md) · [Contributor docs](./docs/README.md#working-on-devops-lab)

## Contributing

New labs and fixes to existing labs help the most.

- Read [CONTRIBUTING.md](./CONTRIBUTING.md) before you open a pull request.
- Propose a lab with the [new lab form](https://github.com/raisulisrahat/devops-lab/issues/new?template=new_lab.yml).
- Set up the code with the [development runbook](./docs/operations/00_development.md). The [architecture overview](./docs/internals/01_architecture.md) explains how it works.

## License

The license is not decided yet. All rights are reserved until a LICENSE file is added. The [plan](./docs/PLAN.md#4-open-source-strategy) lists the options.
