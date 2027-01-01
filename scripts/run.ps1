# Start the DevOps Learning Lab portal on Windows.
#   .\scripts\run.ps1            -> http://127.0.0.1:8800/
#   .\scripts\run.ps1 -Port 9000 -Reload
param([int]$Port = 8800, [switch]$Open, [switch]$Reload)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$python = Join-Path $root ".venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    Write-Host "Creating virtual environment in .venv ..."
    python -m venv (Join-Path $root ".venv")
    & $python -m pip install --upgrade pip
    & $python -m pip install -r (Join-Path $root "apps\controller\requirements.txt")
}

# Stop any stale portal process already bound to this port so new routes take effect.
$existing = Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort $Port -State Listen -ErrorAction SilentlyContinue |
    Select-Object -ExpandProperty OwningProcess -Unique
foreach ($procId in $existing) {
    $proc = Get-Process -Id $procId -ErrorAction SilentlyContinue
    if ($proc -and $proc.ProcessName -like "python*") {
        Write-Host "Stopping previous portal process (PID $procId) on port $Port ..."
        Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
        Start-Sleep -Milliseconds 500
    }
}

$env:PYTHONPATH = Join-Path $root "apps\controller"
$extra = @()
if ($Open) { $extra += "--open" }
if ($Reload) { $extra += "--reload" }
& $python -m devlab --port $Port @extra
