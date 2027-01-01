#!/usr/bin/env bash
# DevOps Learning Lab — Linux & macOS One-Step Installer
# Usage:
#   ./scripts/install.sh              # Full setup (venv + offline assets + base box + preflight)
#   ./scripts/install.sh --skip-box   # Skip downloading the ~1 GB Vagrant base box for now
#   ./scripts/install.sh --dev        # Also install pytest & dev dependencies
#   ./scripts/install.sh --start      # Launch the portal automatically when finished
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VENV="$ROOT/.venv"
PYTHON="$VENV/bin/python"
BASE_BOX="bento/ubuntu-22.04"

SKIP_BOX=0
DEV=0
START=0
for arg in "$@"; do
  case "$arg" in
    --skip-box) SKIP_BOX=1 ;;
    --dev)      DEV=1 ;;
    --start)    START=1 ;;
    -h|--help)
      echo "Usage: $0 [--skip-box] [--dev] [--start]"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      exit 2
      ;;
  esac
done

echo ""
echo "========================================"
echo "  DevOps Learning Lab — Installer"
echo "========================================"
echo ""

echo "[1/5] Checking prerequisites..."
if ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: python3 (3.10+) not found. Install Python 3 and retry." >&2
  exit 1
fi
echo "  OK  $(python3 --version)"

if command -v VBoxManage >/dev/null 2>&1 || [ -x "/Applications/VirtualBox.app/Contents/MacOS/VBoxManage" ]; then
  echo "  OK  VirtualBox found"
else
  echo "  WARN VirtualBox not found. Install from https://www.virtualbox.org/wiki/Downloads"
fi

HAS_VAGRANT=0
if command -v vagrant >/dev/null 2>&1; then
  HAS_VAGRANT=1
  echo "  OK  $(vagrant --version)"
else
  echo "  WARN Vagrant not found. Install from https://developer.hashicorp.com/vagrant/install"
fi

echo ""
echo "[2/5] Setting up Python virtual environment (.venv)..."
if [ ! -x "$PYTHON" ]; then
  python3 -m venv "$VENV"
fi
"$PYTHON" -m pip install --upgrade pip --quiet
REQ_FILE="apps/controller/requirements.txt"
[ "$DEV" -eq 1 ] && REQ_FILE="apps/controller/requirements-dev.txt"
echo "  Installing $REQ_FILE ..."
"$PYTHON" -m pip install -r "$ROOT/$REQ_FILE"
echo "  OK  Python dependencies installed"

echo ""
echo "[3/5] Downloading front-end assets for offline use (htmx + xterm.js)..."
if "$PYTHON" "$ROOT/scripts/vendor_assets.py"; then
  echo "  OK  Offline assets saved"
else
  echo "  WARN Could not download offline assets (portal will use CDN when online)."
fi

echo ""
if [ "$SKIP_BOX" -eq 1 ]; then
  echo "[4/5] Skipping Vagrant base box download (--skip-box)."
elif [ "$HAS_VAGRANT" -eq 0 ]; then
  echo "[4/5] Skipping base box download (Vagrant is not installed yet)."
else
  echo "[4/5] Checking Vagrant base box ($BASE_BOX)..."
  if vagrant box list 2>/dev/null | grep -q "$BASE_BOX"; then
    echo "  OK  $BASE_BOX is already downloaded"
  else
    echo "  Downloading $BASE_BOX (~1 GB, one-time download)..."
    vagrant box add "$BASE_BOX" --provider virtualbox
    echo "  OK  $BASE_BOX ready"
  fi
fi

echo ""
echo "[5/5] Running host pre-flight check..."
set +e
PYTHONPATH="$ROOT/apps/controller" "$PYTHON" -m devlab preflight
PF_EXIT=$?
set -e

echo ""
echo "========================================"
if [ "$PF_EXIT" -eq 0 ]; then
  echo "  Installation complete!"
else
  echo "  Installation finished with pre-flight warnings/failures above."
fi
echo "  Start the portal anytime with:"
echo "    ./scripts/run.sh --open"
echo "========================================"
echo ""

if [ "$START" -eq 1 ]; then
  exec "$ROOT/scripts/run.sh" --open
fi
