from __future__ import annotations

import sys
import urllib.request
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    controller = root / "apps" / "controller"
    sys.path.insert(0, str(controller))
    from devlab.main import VENDOR

    target = controller / "devlab" / "static" / "vendor"
    target.mkdir(parents=True, exist_ok=True)
    for name, (filename, url) in VENDOR.items():
        print(f"{name:10} {url}")
        with urllib.request.urlopen(url, timeout=30) as resp:
            (target / filename).write_bytes(resp.read())
    print(f"saved to {target}")


if __name__ == "__main__":
    main()
