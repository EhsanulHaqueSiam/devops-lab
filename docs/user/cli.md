# Command line

On Linux and macOS, `scripts/run.sh` passes its arguments to the `devlab` command.

```bash
./scripts/run.sh --open          # start the portal and open a browser
./scripts/run.sh --port 9000     # use another port
./scripts/run.sh list            # list labs and your progress
./scripts/run.sh preflight       # check this machine
```

On Windows, `run.ps1` starts the portal and takes `-Port`, `-Open` and `-Reload`. For the other commands, call `devlab` directly:

```powershell
$env:PYTHONPATH = "apps\controller"
.\.venv\Scripts\python -m devlab list
.\.venv\Scripts\python -m devlab preflight
```

`preflight` exits with code 1 when a check fails.

## Environment variables

| Variable | Default | Purpose |
| --- | --- | --- |
| `DEVLAB_LABS_DIR` | `labs/` | Folder to load labs from |
| `DEVLAB_DATA_DIR` | `.data/` | Folder for the progress database |
| `DEVLAB_VAGRANT` | `vagrant` | Vagrant command to run |
| `DEVLAB_ALLOWED_HOSTS` | none | Extra host names to open the portal by, separated by commas. `localhost` and IP addresses always work. |

## JSON API

The running portal serves JSON under `/api`, such as `/api/labs`, `/api/labs/<id>/status` and `/api/preflight`. The full list is at <http://127.0.0.1:8800/docs>.
