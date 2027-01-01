# Install DevOps Lab

## Requirements

| | Minimum | Recommended |
| --- | --- | --- |
| RAM | 4 GB | 8 GB or more |
| CPU | 2 cores with VT-x or AMD-V enabled | 4 or more cores |
| Free disk | 10 GB | 20 GB or more |
| Software | [VirtualBox 7](https://www.virtualbox.org/wiki/Downloads), [Vagrant 2.3+](https://developer.hashicorp.com/vagrant/install), Python 3.10+ | |

The lab boxes require an x86_64 computer running Windows, Linux or Intel macOS. On Apple silicon, [start the portal without a VM](#start-the-portal-without-a-vm).

## Run the installer

Run the command for your operating system in the repository root.

```bash
# Linux and Intel macOS
bash scripts/install.sh --start
```

```powershell
# Windows PowerShell
.\scripts\install.ps1 -Start
```

On Windows you can also double-click `scripts\install.bat`.

The installer checks for Python, VirtualBox and Vagrant. It creates `.venv`, installs the Python dependencies and downloads htmx, Motion and xterm.js for offline use.

On a supported computer with Vagrant installed, the installer downloads the `bento/ubuntu-22.04` box unless you skip it. The download is about 1 GB. The final system check reports any problems that could prevent a VM from starting.

| Linux and macOS | Windows | What it does |
| --- | --- | --- |
| `--start` | `-Start` | Opens the portal when the install finishes |
| `--skip-box` | `-SkipBox` | Leaves the box download until the first lab start |
| `--dev` | `-Dev` | Also installs the test dependencies |

## Start the portal without a VM

With Python 3.10 or later, you can skip the installer and use the [launcher](#launch-the-portal) below. It installs the Python dependencies on first use. You can then read guides, track study goals and [practice Docker Compose](./using-labs.md#practice-without-a-vm).

To use the portal offline after skipping the installer, activate the virtual environment and run `python scripts/vendor_assets.py` while connected to the internet.

## Launch the portal

```bash
# Linux and macOS
./scripts/run.sh --open
```

```powershell
# Windows PowerShell
.\scripts\run.ps1 -Open
```

The portal runs at <http://127.0.0.1:8800/>.

[Open your first lab](./using-labs.md).
