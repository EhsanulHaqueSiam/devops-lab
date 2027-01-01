# Install DevOps Lab

## Requirements

| | Minimum | Recommended |
| --- | --- | --- |
| RAM | 4 GB | 8 GB or more |
| CPU | 2 cores with VT-x or AMD-V enabled | 4 or more cores |
| Free disk | 10 GB | 20 GB or more |
| Software | [VirtualBox 7](https://www.virtualbox.org/wiki/Downloads), [Vagrant 2.3+](https://developer.hashicorp.com/vagrant/install), Python 3.10+ | |

Windows, Linux and Intel macOS are supported. The lab boxes are x86_64, so Apple silicon Macs cannot run them yet.

## Run the installer

Run these commands from the repository root.

```bash
# Linux and Intel macOS
bash scripts/install.sh --start
```

```powershell
# Windows PowerShell
.\scripts\install.ps1 -Start
```

On Windows you can also double-click `scripts\install.bat`.

The installer does five things:

1. Checks for Python, VirtualBox and Vagrant.
2. Creates `.venv` and installs the Python dependencies.
3. Downloads htmx and xterm.js so the portal can serve them offline.
4. Downloads the `bento/ubuntu-22.04` Vagrant box, about 1 GB.
5. Runs the pre-flight check.

| Linux and macOS | Windows | What it does |
| --- | --- | --- |
| `--start` | `-Start` | Opens the portal when the install finishes |
| `--skip-box` | `-SkipBox` | Leaves the box download until the first lab start |
| `--dev` | `-Dev` | Also installs the test dependencies |

## Start the portal again

```bash
# Linux and Intel macOS
./scripts/run.sh --open
```

```powershell
# Windows PowerShell
.\scripts\run.ps1 -Open
```

The portal runs at <http://127.0.0.1:8800/>.

Next, [use a lab](./using-labs.md).
