param(
    [switch]$SkipBox,
    [switch]$Dev,
    [switch]$Start
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$venvDir = Join-Path $root ".venv"
$python = Join-Path $venvDir "Scripts\python.exe"
$baseBox = "bento/ubuntu-22.04"

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  DevOps Lab installer" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "[1/5] Checking prerequisites..." -ForegroundColor Yellow
$sysPython = Get-Command python -ErrorAction SilentlyContinue
if (-not $sysPython) {
    Write-Host "ERROR: Python 3.10+ not found on PATH." -ForegroundColor Red
    Write-Host "Install Python from https://www.python.org/downloads/ (or: winget install Python.Python.3.12)"
    exit 1
}
& python -c "import sys; sys.exit(sys.version_info < (3, 10))"
if ($LASTEXITCODE -ne 0) { throw "Install Python 3.10 or newer to run the portal." }
$pyVer = & python --version 2>&1
Write-Host "  OK  Python: $pyVer" -ForegroundColor Green

$vbox = Get-Command VBoxManage -ErrorAction SilentlyContinue
if (-not $vbox -and (Test-Path "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe")) {
    $vbox = "C:\Program Files\Oracle\VirtualBox\VBoxManage.exe"
}
if ($vbox) {
    Write-Host "  OK  VirtualBox found" -ForegroundColor Green
} else {
    Write-Host "  WARN VirtualBox not found. Install from https://www.virtualbox.org/wiki/Downloads" -ForegroundColor DarkYellow
    Write-Host "       (or: winget install Oracle.VirtualBox)"
}

$vagrant = Get-Command vagrant -ErrorAction SilentlyContinue
if ($vagrant) {
    $vVer = & vagrant --version 2>&1
    Write-Host "  OK  $vVer" -ForegroundColor Green
} else {
    Write-Host "  WARN Vagrant not found. Install from https://developer.hashicorp.com/vagrant/install" -ForegroundColor DarkYellow
    Write-Host "       (or: winget install Hashicorp.Vagrant)"
}

Write-Host ""
Write-Host "[2/5] Setting up Python virtual environment (.venv)..." -ForegroundColor Yellow
if (-not (Test-Path $python)) {
    & python -m venv $venvDir
    if ($LASTEXITCODE -ne 0) { throw "Could not create the Python environment." }
}
& $python -m pip install --upgrade pip --quiet
$reqFile = if ($Dev) { "apps\controller\requirements-dev.txt" } else { "apps\controller\requirements.txt" }
Write-Host "  Installing $reqFile ..."
& $python -m pip install -r (Join-Path $root $reqFile)
if ($LASTEXITCODE -ne 0) { throw "Could not install the controller dependencies." }
Write-Host "  OK  Python dependencies installed" -ForegroundColor Green

Write-Host ""
Write-Host "[3/5] Downloading front-end assets for offline use (htmx, Motion and xterm.js)..." -ForegroundColor Yellow
try {
    & $python (Join-Path $root "scripts\vendor_assets.py")
    if ($LASTEXITCODE -ne 0) { throw "Could not download offline assets." }
    Write-Host "  OK  Offline assets saved" -ForegroundColor Green
} catch {
    Write-Host "  WARN Could not download offline assets (portal will use CDN when online)." -ForegroundColor DarkYellow
}

Write-Host ""
if ($SkipBox) {
    Write-Host "[4/5] Skipping Vagrant base box download (-SkipBox)." -ForegroundColor DarkGray
} elseif ($env:PROCESSOR_ARCHITECTURE -eq "ARM64" -or $env:PROCESSOR_ARCHITEW6432 -eq "ARM64") {
    Write-Host "[4/5] Skipping x86_64 VM download on ARM. Guides and checklists are available."
} elseif (-not $vagrant) {
    Write-Host "[4/5] Skipping base box download (Vagrant is not installed yet)." -ForegroundColor DarkYellow
} else {
    Write-Host "[4/5] Checking Vagrant base box ($baseBox)..." -ForegroundColor Yellow
    $boxes = (& vagrant box list 2>&1) -join "`n"
    if ($boxes -match ("(?m)^" + [regex]::Escape($baseBox) + '\s+\(virtualbox[,)]')) {
        Write-Host "  OK  $baseBox is already downloaded" -ForegroundColor Green
    } else {
        Write-Host "  Downloading $baseBox (~1 GB, one-time download)..."
        & vagrant box add $baseBox --provider virtualbox
        if ($LASTEXITCODE -ne 0) { throw "Could not download the VirtualBox base box." }
        Write-Host "  OK  $baseBox ready" -ForegroundColor Green
    }
}

Write-Host ""
Write-Host "[5/5] Checking system requirements..." -ForegroundColor Yellow
$env:PYTHONPATH = Join-Path $root "apps\controller"
& $python -m devlab preflight
$pfExit = $LASTEXITCODE

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
if ($pfExit -eq 0) {
    Write-Host "  Installation complete!" -ForegroundColor Green
} else {
    Write-Host "  Installation finished. Review the system check results above." -ForegroundColor Yellow
}
Write-Host "  Start the portal anytime with:" -ForegroundColor White
Write-Host "    .\scripts\run.ps1 -Open" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

if ($Start) {
    & (Join-Path $PSScriptRoot "run.ps1") -Open
}
