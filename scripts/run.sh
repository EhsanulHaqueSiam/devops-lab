#!/usr/bin/env bash
# Start the DevOps Learning Lab portal on Linux/macOS.
#   ./scripts/run.sh [--port 8800] [--open]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if [ ! -x "$ROOT/.venv/bin/python" ]; then
  echo "Creating virtual environment in .venv ..."
  python3 -m venv "$ROOT/.venv"
  "$ROOT/.venv/bin/python" -m pip install --upgrade pip
  "$ROOT/.venv/bin/python" -m pip install -r "$ROOT/apps/controller/requirements.txt"
fi

PYTHONPATH="$ROOT/apps/controller" exec "$ROOT/.venv/bin/python" -m devlab "$@"
