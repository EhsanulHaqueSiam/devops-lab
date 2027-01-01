<p align="center">
  <img src="./apps/controller/devlab/static/logo.svg" width="88" height="88" alt="DevOps Lab logo" />
</p>

<h1 align="center">DevOps Learning Lab</h1>

<p align="center">
  <strong>Learn DevOps by fixing broken servers on your own machine.</strong><br />
  17 labs. Real VMs. No cloud account.
</p>

<p align="center">
  <a href="#install"><strong>Install</strong></a> ·
  <a href="#what-you-will-work-on">Labs</a> ·
  <a href="./docs/README.md">Docs</a> ·
  <a href="./CONTRIBUTING.md">Contributing</a> ·
  <a href="./docs/PLAN.md">Plan</a>
</p>

<p align="center">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./.github/readme/hero-dark.webp" />
      <img src="./.github/readme/hero-light.webp" width="100%" alt="A lab in the DevOps Lab portal, with the lab list on the left, the guide in the middle and the VM terminal on the right" />
    </picture>
</p>

Each lab starts a real Ubuntu VM with something to fix or build.

1. **Start** the lab. The portal builds the VM for you.
2. **Work** in the browser terminal with the guide beside it.
3. **Check** your work. Each check shows what passed, what failed and a hint.

Made a mess? **Reset lab** puts the VM back to its starting state.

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

## What you will work on

| Stage | Topic | Lab |
| :---: | --- | --- |
| 0 | **Linux, Git and networking** | [A service that will not start, a closed firewall port and an unmerged Git fix](./labs/linux-service-rescue/guide.md) |
| 1 | **Bash and Python** | [Build a watchdog that scans logs on a schedule](./labs/automation-log-watchdog/guide.md) |
| 2 | **Docker and Compose** | [A Compose app that does not answer](./labs/compose-broken-app/guide.md) |
| 3 | **CI/CD** | [A Git pipeline that fails](./labs/cicd-broken-pipeline/guide.md) |
| 4 | **OpenTofu and Ansible** | [An OpenTofu project and an Ansible playbook that are both broken](./labs/iac-opentofu-ansible/guide.md) |
| 5 | **Kubernetes and Helm** | [A broken Helm release](./labs/k8s-helm-troubleshooting/guide.md) |
| 6 | **Observability** | [Prometheus scraping that fails and a missing alert](./labs/observability-prometheus-alerts/guide.md) |
| 7 | **GitOps** | [Deploy to Kubernetes through a sync loop](./labs/gitops-argocd-sync/guide.md) |
| 8 | **DevSecOps** | [An insecure container with hardcoded secrets](./labs/devsecops-container-hardening/guide.md) |
| 9 | **Incident response** | [A live incident and its postmortem](./labs/sre-incident-response/guide.md) |
| 10 | **Capstone** | [Deploy, monitor, harden and back up a full stack](./labs/capstone-full-stack-deploy/guide.md) |

These are 11 of the 17 labs. [See all of them](./docs/user/labs.md) with their time and RAM. The portal marks later stages and exam labs as Pro, but none are locked.

<table>
  <tr>
    <td width="50%" valign="top">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./.github/readme/roadmap-dark.webp" />
      <img src="./.github/readme/roadmap-light.webp" width="100%" alt="The DevOps roadmap page, with stages joined to their topics" />
    </picture>
    <br /><strong>Follow a roadmap.</strong> Track 31 DevOps topics, or take the 13-chapter Linux administrator path.
    </td>
    <td width="50%" valign="top">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./.github/readme/exams-dark.webp" />
      <img src="./.github/readme/exams-light.webp" width="100%" alt="The exams page, with cards for RHCSA, RHCE and CKA above the CKA details" />
    </picture>
    <br /><strong>Practice for an exam.</strong> RHCSA, RHCE and CKA each have a topic checklist and a practice lab.
    </td>
  </tr>
</table>

## Documentation

[Install](./docs/user/install.md) · [Use a lab](./docs/user/using-labs.md) · [All labs](./docs/user/labs.md) · [Command line](./docs/user/cli.md) · [Troubleshooting](./docs/user/troubleshooting.md) · [Contributor docs](./docs/README.md#working-on-devops-lab)

## Contributing

New labs and fixes to existing labs help the most.

- Read [CONTRIBUTING.md](./CONTRIBUTING.md) before you open a pull request.
- Propose a lab with the [new lab form](https://github.com/raisulisrahat/devops-lab/issues/new?template=new_lab.yml).
- Set up the code with the [development runbook](./docs/operations/00_development.md). The [architecture overview](./docs/internals/01_architecture.md) explains how it works.

## License

The license is not decided yet. All rights are reserved until a LICENSE file is added. The [plan](./docs/PLAN.md#4-open-source-strategy) lists the options.
