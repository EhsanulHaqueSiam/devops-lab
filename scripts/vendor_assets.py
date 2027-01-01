"""Download the portal's front-end libraries into apps/controller/devlab/static/vendor
so the portal works fully offline. Run once after cloning (needs internet):

    python scripts/vendor_assets.py
"""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "apps" / "controller"))

from devlab.main import VENDOR  # noqa: E402

target = ROOT / "apps" / "controller" / "devlab" / "static" / "vendor"
target.mkdir(parents=True, exist_ok=True)
for name, (filename, url) in VENDOR.items():
    print(f"{name:10} {url}")
    with urllib.request.urlopen(url, timeout=30) as resp:
        (target / filename).write_bytes(resp.read())
print(f"saved to {target}")
