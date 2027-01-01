# DevOps Learning Lab — Windows One-Step Installer
# Usage:
#   .\scripts\install.ps1              # Full setup (venv + offline assets + base box + preflight)
#   .\scripts\install.ps1 -SkipBox     # Skip downloading the ~1 GB Vagrant base box for now
#   .\scripts\install.ps1 -Dev         # Also install pytest & dev dependencies
#   .\scripts\install.ps1 -Start       # Launch the portal automatically when finished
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
Write-Host "  DevOps Learning Lab — Installer" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 1. Check Python
Write-Host "[1/5] Checking prerequisites..." -ForegroundColor Yellow
$sysPython = Get-Command python -ErrorAction SilentlyContinue
if (-not $sysPython) {
    Write-Host "ERROR: Python 3.10+ not found on PATH." -ForegroundColor Red
    Write-Host "Install Python from https://www.python.org/downloads/ (or: winget install Python.Python.3.12)"
    exit 1
}
$pyVer = & python --version 2>&1
Write-Host "  OK  Python: $pyVer" -ForegroundColor Green

# Check VirtualBox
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

# Check Vagrant
$vagrant = Get-Command vagrant -ErrorAction SilentlyContinue
if ($vagrant) {
    $vVer = & vagrant --version 2>&1
    Write-Host "  OK  $vVer" -ForegroundColor Green
} else {
    Write-Host "  WARN Vagrant not found. Install from https://developer.hashicorp.com/vagrant/install" -ForegroundColor DarkYellow
    Write-Host "       (or: winget install Hashicorp.Vagrant)"
}

# 2. Create virtualenv and install Python packages
Write-Host ""
Write-Host "[2/5] Setting up Python virtual environment (.venv)..." -ForegroundColor Yellow
if (-not (Test-Path $python)) {
    & python -m venv $venvDir
}
& $python -m pip install --upgrade pip --quiet
$reqFile = if ($Dev) { "apps\controller\requirements-dev.txt" } else { "apps\controller\requirements.txt" }
Write-Host "  Installing $reqFile ..."
& $python -m pip install -r (Join-Path $root $reqFile)
Write-Host "  OK  Python dependencies installed" -ForegroundColor Green

# 3. Vendor front-end assets for offline use
Write-Host ""
Write-Host "[3/5] Downloading front-end assets for offline use (htmx + xterm.js)..." -ForegroundColor Yellow
try {
    & $python (Join-Path $root "scripts\vendor_assets.py")
    Write-Host "  OK  Offline assets saved" -ForegroundColor Green
} catch {
    Write-Host "  WARN Could not download offline assets (portal will use CDN when online)." -ForegroundColor DarkYellow
}

# 4. Pre-pull Vagrant base box (optional)
Write-Host ""
if ($SkipBox) {
    Write-Host "[4/5] Skipping Vagrant base box download (-SkipBox)." -ForegroundColor DarkGray
} elseif (-not $vagrant) {
    Write-Host "[4/5] Skipping base box download (Vagrant is not installed yet)." -ForegroundColor DarkYellow
} else {
    Write-Host "[4/5] Checking Vagrant base box ($baseBox)..." -ForegroundColor Yellow
    $boxes = (& vagrant box list 2>&1) -join "`n"
    if ($boxes -match [regex]::Escape($baseBox)) {
        Write-Host "  OK  $baseBox is already downloaded" -ForegroundColor Green
    } else {
        Write-Host "  Downloading $baseBox (~1 GB, one-time download)..."
        & vagrant box add $baseBox --provider virtualbox
        Write-Host "  OK  $baseBox ready" -ForegroundColor Green
    }
}

# 5. Run pre-flight check
Write-Host ""
Write-Host "[5/5] Running host pre-flight check..." -ForegroundColor Yellow
$env:PYTHONPATH = Join-Path $root "apps\controller"
& $python -m devlab preflight
$pfExit = $LASTEXITCODE

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
if ($pfExit -eq 0) {
    Write-Host "  Installation complete!" -ForegroundColor Green
} else {
    Write-Host "  Installation finished with pre-flight warnings/failures above." -ForegroundColor Yellow
}
Write-Host "  Start the portal anytime with:" -ForegroundColor White
Write-Host "    .\scripts\run.ps1 -Open" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

if ($Start) {
    & (Join-Path $PSScriptRoot "run.ps1") -Open
}
