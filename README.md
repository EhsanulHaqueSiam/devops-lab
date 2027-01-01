<p align="center">
  <img src="./apps/controller/devlab/static/logo.svg" width="88" height="88" alt="DevOps Lab logo" />
</p>

<h1 align="center">DevOps Lab</h1>

<p align="center">
  <strong>Learn DevOps by repairing services on your computer.</strong><br />
  Run 17 labs in local Ubuntu virtual machines without a cloud account.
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

Open a lab to read its guide and check how much memory it needs. Select **Start lab** to boot the virtual machine (VM), then use the browser terminal to diagnose the problem.

Select **Check my work** to see which tasks passed and get hints for the rest. **Reset lab** discards your changes inside the VM and keeps your saved progress.

## Install

To run a VM, use Windows, Linux or Intel macOS with [VirtualBox 7](https://www.virtualbox.org/wiki/Downloads), [Vagrant 2.3 or later](https://developer.hashicorp.com/vagrant/install) and Python 3.10 or later. You need at least 4 GB of RAM and 10 GB of free disk space. See the [full requirements](./docs/user/install.md#requirements).

On Apple silicon or another computer without VM support, [start the portal directly](./docs/user/install.md#start-the-portal-without-a-vm). You can read the guides and [practice Docker Compose in your browser](./docs/user/using-labs.md#practice-without-a-vm).

```bash
git clone https://github.com/raisulisrahat/devops-lab.git
cd devops-lab
```

### Linux and Intel macOS

```bash
bash scripts/install.sh --start
```

### Windows

Run the installer in PowerShell.

```powershell
.\scripts\install.ps1 -Start
```

The installer checks your computer, downloads the base box (about 1 GB) and opens <http://127.0.0.1:8800/>.

### Start your first lab

Open **System check** in the navigation menu and resolve any failures. On the roadmap, choose [Rescue a broken Linux service and Git repo](./labs/linux-service-rescue/guide.md). Select **Preview** to see the tools and hardware requirements, or **Open lab** to read the guide.

## What you will work on

| Stage | Topic | Lab |
| :---: | --- | --- |
| 0 | Linux, Git and networking | [Restart a service, open its firewall port and merge a Git fix](./labs/linux-service-rescue/guide.md) |
| 1 | Bash and Python | [Build a watchdog that scans logs on a schedule](./labs/automation-log-watchdog/guide.md) |
| 2 | Docker and Compose | [Restore a hit counter that uses nginx, Python and Redis](./labs/compose-broken-app/guide.md) |
| 3 | CI/CD | [Fix a failing test and a deployment path](./labs/cicd-broken-pipeline/guide.md) |
| 4 | OpenTofu and Ansible | [Generate a configuration file and serve it with nginx](./labs/iac-opentofu-ansible/guide.md) |
| 5 | Kubernetes and Helm | [Get both replicas ready and restore the Service endpoints](./labs/k8s-helm-troubleshooting/guide.md) |
| 6 | Observability | [Restore a Prometheus scrape target and load an alert rule](./labs/observability-prometheus-alerts/guide.md) |
| 7 | GitOps | [Deploy to Kubernetes through a sync loop](./labs/gitops-argocd-sync/guide.md) |
| 8 | DevSecOps | [Move a secret out of a Docker image and run the container as a non-root user](./labs/devsecops-container-hardening/guide.md) |
| 9 | Incident response | [Restore checkout traffic and write a postmortem](./labs/sre-incident-response/guide.md) |
| 10 | Capstone | [Deploy, monitor, harden and back up a full stack](./labs/capstone-full-stack-deploy/guide.md) |

The [full catalog](./docs/user/labs.md) lists the time and memory each lab needs. You can run every lab in this repository, including those marked Pro.

<table>
  <tr>
    <td width="50%" valign="top">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./.github/readme/roadmap-dark.webp" />
      <img src="./.github/readme/roadmap-light.webp" width="100%" alt="The DevOps roadmap page, with stages joined to their topics" />
    </picture>
    <br />Track your progress through 31 DevOps topics or 13 Linux administration chapters.
    </td>
    <td width="50%" valign="top">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./.github/readme/exams-dark.webp" />
      <img src="./.github/readme/exams-light.webp" width="100%" alt="The exams page, with cards for RHCSA, RHCE and CKA above the CKA details" />
    </picture>
    <br />Use the objective checklists and practice labs to prepare for RHCSA, RHCE or CKA.
    </td>
  </tr>
</table>

## Documentation

[Install](./docs/user/install.md) · [Use a lab](./docs/user/using-labs.md) · [All labs](./docs/user/labs.md) · [Command line](./docs/user/cli.md) · [Troubleshooting](./docs/user/troubleshooting.md) · [Contributor docs](./docs/README.md#working-on-devops-lab)

## Contributing

- Read [CONTRIBUTING.md](./CONTRIBUTING.md) before you open a pull request.
- Propose a lab with the [new lab form](https://github.com/raisulisrahat/devops-lab/issues/new?template=new_lab.yml).
- Set up the code with the [development runbook](./docs/operations/00_development.md). The [architecture overview](./docs/internals/01_architecture.md) explains how it works.

## License

The maintainers have not chosen a license. All rights remain reserved until they add a LICENSE file. The [plan](./docs/PLAN.md#open-source-strategy) lists the options.
