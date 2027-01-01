"""Runtime settings, overridable with DEVLAB_* environment variables."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]


@dataclass
class Settings:
    labs_dir: Path = field(default_factory=lambda: Path(os.environ.get("DEVLAB_LABS_DIR", REPO_ROOT / "labs")))
    data_dir: Path = field(default_factory=lambda: Path(os.environ.get("DEVLAB_DATA_DIR", REPO_ROOT / ".data")))
    vagrant_bin: str = field(default_factory=lambda: os.environ.get("DEVLAB_VAGRANT", "vagrant"))
    # Extra host names the portal answers to; localhost and IP addresses always work.
    allowed_hosts: tuple[str, ...] = field(default_factory=lambda: tuple(
        h.strip().lower() for h in os.environ.get("DEVLAB_ALLOWED_HOSTS", "").split(",") if h.strip()))
    # Name of the snapshot taken after the first successful `vagrant up`; used by Reset.
    clean_snapshot: str = "devlab-clean"

    @property
    def db_path(self) -> Path:
        return self.data_dir / "progress.sqlite3"
