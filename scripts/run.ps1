param([int]$Port = 8800, [switch]$Open, [switch]$Reload)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    Write-Host "Creating virtual environment in .venv ..."
    python -c "import sys; sys.exit(sys.version_info < (3, 10))"
    if ($LASTEXITCODE -ne 0) { throw "Install Python 3.10 or newer to run the portal." }
    python -m venv (Join-Path $root ".venv")
    if ($LASTEXITCODE -ne 0) { throw "Could not create the Python environment." }
    & $python -m pip install --upgrade pip
    & $python -m pip install -r (Join-Path $root "apps\controller\requirements.txt")
    if ($LASTEXITCODE -ne 0) { throw "Could not install the controller dependencies." }
}

if (Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort $Port -State Listen -ErrorAction SilentlyContinue) {
    throw "Port $Port is already in use. Choose another port with -Port or stop the existing server."
}

$env:PYTHONPATH = Join-Path $root "apps\controller"
$extra = @()
if ($Open) { $extra += "--open" }
if ($Reload) { $extra += "--reload" }
& $python -m devlab --port $Port @extra
