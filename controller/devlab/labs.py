"""Lab discovery: every folder under labs/ (not starting with "_" or ".") is a lab."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

REQUIRED_FILES = ("meta.yaml", "guide.md", "Vagrantfile", "provision.sh", "check.sh")

STAGES: dict[int, str] = {
    0: "Linux, Git and networking",
    1: "Bash and Python automation",
    2: "Docker and Compose",
    3: "CI/CD",
    4: "Terraform/OpenTofu and Ansible",
    5: "Kubernetes and Helm",
    6: "Observability",
    7: "GitOps",
    8: "DevSecOps",
    9: "Reliability, chaos and incident response",
    10: "Capstone",
}


class LabError(ValueError):
    """A lab folder is malformed."""


@dataclass
class Lab:
    id: str
    title: str
    stage: int
    path: Path
    order: int = 0
    summary: str = ""
    difficulty: str = "beginner"
    estimated_minutes: int = 30
    tier: str = "community"
    tags: list[str] = field(default_factory=list)
    resources: dict[str, Any] = field(default_factory=dict)
    hints: list[str] = field(default_factory=list)
    check_script: str = "check.sh"
    check_timeout: int = 60

    @property
    def guide_path(self) -> Path:
        return self.path / "guide.md"

    @property
    def check_path(self) -> Path:
        return self.path / self.check_script

    @property
    def stage_name(self) -> str:
        return STAGES.get(self.stage, f"Stage {self.stage}")

    @property
    def forwarded_ports(self) -> list[dict[str, int]]:
        """Extract Vagrantfile forwarded_port guest/host pairs for quick-open links."""
        vf = self.path / "Vagrantfile"
        if not vf.is_file():
            return []
        ports: list[dict[str, int]] = []
        for line in vf.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "forwarded_port" not in line or line.lstrip().startswith("#"):
                continue
            g = re.search(r"guest:\s*(\d+)", line)
            h = re.search(r"host:\s*(\d+)", line)
            if g and h:
                ports.append({"guest": int(g.group(1)), "host": int(h.group(1))})
        return ports

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "stage": self.stage,
            "stage_name": self.stage_name,
            "order": self.order,
            "summary": self.summary,
            "difficulty": self.difficulty,
            "estimated_minutes": self.estimated_minutes,
            "tier": self.tier,
            "tags": self.tags,
            "resources": self.resources,
        }


def load_lab(path: Path) -> Lab:
    missing = [name for name in REQUIRED_FILES if not (path / name).is_file()]
    if missing:
        raise LabError(f"{path.name}: missing {', '.join(missing)}")
    try:
        meta = yaml.safe_load((path / "meta.yaml").read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        raise LabError(f"{path.name}: invalid meta.yaml: {exc}") from exc
    if not isinstance(meta, dict):
        raise LabError(f"{path.name}: meta.yaml must be a mapping")

    for key in ("id", "title", "stage"):
        if key not in meta:
            raise LabError(f"{path.name}: meta.yaml is missing '{key}'")
    if meta["id"] != path.name:
        raise LabError(f"{path.name}: meta id '{meta['id']}' must match the folder name")
    stage = meta["stage"]
    if not isinstance(stage, int) or stage not in STAGES:
        raise LabError(f"{path.name}: stage must be an integer 0-10")

    check = meta.get("check") or {}
    lab = Lab(
        id=meta["id"],
        title=str(meta["title"]),
        stage=stage,
        path=path,
        order=int(meta.get("order", 0)),
        summary=str(meta.get("summary", "")).strip(),
        difficulty=str(meta.get("difficulty", "beginner")),
        estimated_minutes=int(meta.get("estimated_minutes", 30)),
        tier=str(meta.get("tier", "community")),
        tags=list(meta.get("tags") or []),
        resources=dict(meta.get("resources") or {}),
        hints=list(meta.get("hints") or []),
        check_script=str(check.get("script", "check.sh")),
        check_timeout=int(check.get("timeout_seconds", 60)),
    )
    if not lab.check_path.is_file():
        raise LabError(f"{path.name}: check script '{lab.check_script}' not found")
    return lab


class LabCatalog:
    def __init__(self, labs_dir: Path):
        self.labs_dir = labs_dir
        self.labs: dict[str, Lab] = {}
        self.errors: list[str] = []
        self.reload()

    def reload(self) -> None:
        self.labs, self.errors = {}, []
        if not self.labs_dir.is_dir():
            self.errors.append(f"labs directory not found: {self.labs_dir}")
            return
        for path in sorted(self.labs_dir.iterdir()):
            if not path.is_dir() or path.name.startswith(("_", ".")):
                continue
            try:
                lab = load_lab(path)
            except LabError as exc:
                self.errors.append(str(exc))
                continue
            self.labs[lab.id] = lab

    def get(self, lab_id: str) -> Lab | None:
        return self.labs.get(lab_id)

    def ordered(self) -> list[Lab]:
        return sorted(self.labs.values(), key=lambda lab: (lab.stage, lab.order, lab.title))

    def neighbors(self, lab_id: str) -> tuple[Lab | None, Lab | None]:
        items = self.ordered()
        for idx, lab in enumerate(items):
            if lab.id == lab_id:
                prev_lab = items[idx - 1] if idx > 0 else None
                next_lab = items[idx + 1] if idx + 1 < len(items) else None
                return prev_lab, next_lab
        return None, None

    def by_stage(self) -> dict[int, list[Lab]]:
        grouped: dict[int, list[Lab]] = {stage: [] for stage in STAGES}
        for lab in self.labs.values():
            grouped[lab.stage].append(lab)
        for labs in grouped.values():
            labs.sort(key=lambda lab: (lab.order, lab.title))
        return grouped
