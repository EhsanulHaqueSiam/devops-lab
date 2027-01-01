#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if [ ! -x "$ROOT/.venv/bin/python" ]; then
  if ! python3 -c "import sys; sys.exit(sys.version_info < (3, 10))" 2>/dev/null; then
    echo "Install Python 3.10 or newer to run the portal." >&2
    exit 1
  fi
  echo "Creating virtual environment in .venv ..."
  python3 -m venv "$ROOT/.venv"
  "$ROOT/.venv/bin/python" -m pip install --upgrade pip
  "$ROOT/.venv/bin/python" -m pip install -r "$ROOT/apps/controller/requirements.txt"
fi

PYTHONPATH="$ROOT/apps/controller" exec "$ROOT/.venv/bin/python" -m devlab "$@"
