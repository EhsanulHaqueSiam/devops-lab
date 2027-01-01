import re
from pathlib import Path

import pytest

from devlab.config import REPO_ROOT
from devlab.engine.labs import LabCatalog

LABS = REPO_ROOT / "labs"


def test_lab_index_matches_the_catalog():
    catalog = LabCatalog(LABS)
    assert not catalog.errors
    expected = []
    for lab in catalog.ordered():
        ram = lab.resources.get("memory_mb", 1024) / 1024
        row = (f"| [{lab.title}](../../labs/{lab.id}/guide.md) | {lab.difficulty.capitalize()} | "
               f"{lab.estimated_minutes} min | {ram:g} GB | {lab.tier.capitalize()} |")
        expected.append((lab.stage, row))

    stage = None
    actual = []
    for line in (REPO_ROOT / "docs/user/labs.md").read_text(encoding="utf-8").splitlines():
        if match := re.match(r"## Stage (\d+):", line):
            stage = int(match[1])
        elif line.startswith("| ["):
            actual.append((stage, line))
    assert actual == expected, "Sync the stage, order and metadata in docs/user/labs.md with labs/*/meta.yaml"


@pytest.mark.parametrize("folder", sorted(p for p in LABS.iterdir() if p.is_dir() and not p.name.startswith(".")),
                         ids=lambda p: p.name)
def test_lab_distribution(folder: Path):
    assert (folder / "solution/solve.sh").is_file(), f"Add {folder.name}/solution/solve.sh for review"
    vagrantfile = (folder / "Vagrantfile").read_text(encoding="utf-8")
    lines = [line.partition("#")[0].strip().replace("'", '"') for line in vagrantfile.splitlines()]
    mounts = [line for line in lines if ".synced_folder" in line]
    disabled = r'\w+\.vm\.synced_folder\s+"\.",\s*"/vagrant",\s*disabled:\s*true'
    assert len(mounts) == 1 and re.fullmatch(disabled, mounts[0]), (
        "Disable /vagrant and copy learner inputs from files/ instead of sharing the lab folder"
    )
    for line in lines:
        if not re.search(r"\.provision\b", line):
            continue
        if re.fullmatch(r'\w+\.vm\.provision\s+"shell",\s*path:\s*"provision\.sh"', line):
            continue
        source = re.fullmatch(
            r'\w+\.vm\.provision\s+"file",\s*source:\s*"(files(?:/[\w./-]+)?)",\s*destination:\s*"[^"]+"', line
        )
        assert source, f"Use provision.sh or copy an explicit source under files/ instead of {line}"
        path = folder / source[1]
        assert path.exists() and path.resolve().is_relative_to(folder.resolve() / "files"), line
        assert not any(item.is_symlink() for item in path.rglob("*")), "Use regular files for guest assets"


def test_installer_switches_match():
    shell = (REPO_ROOT / "scripts/install.sh").read_text(encoding="utf-8")
    powershell = (REPO_ROOT / "scripts/install.ps1").read_text(encoding="utf-8")
    flags = {name.replace("-", "") for name in re.findall(r"^\s*--([a-z-]+)\)", shell, re.M)}
    switches = {name.lower() for name in re.findall(r"\[switch\]\$(\w+)", powershell, re.I)}
    assert flags and flags == switches, "Expose the same options in install.sh and install.ps1"


def test_launchers_use_the_same_controller():
    shell = (REPO_ROOT / "scripts/run.sh").read_text(encoding="utf-8")
    powershell = (REPO_ROOT / "scripts/run.ps1").read_text(encoding="utf-8")
    for script in (shell, powershell):
        assert "apps/controller" in script.replace("\\", "/") and "-m devlab" in script, (
            "Start the Python controller from apps/controller in both run scripts"
        )


def test_catalog_renders_without_compiled_assets(client, tmp_path, monkeypatch):
    from devlab import main

    monkeypatch.setattr(main, "HERE", tmp_path)
    response = client.get("/labs?q=docker&stage=2")
    assert response.status_code == 200
    assert 'href="/labs/compose-broken-app"' in response.text
    assert "/static/dist/" not in response.text, "Serve the Jinja catalog when the optional bundle is absent"
