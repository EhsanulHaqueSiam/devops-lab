from pathlib import Path

import pytest

from devlab.config import REPO_ROOT
from devlab.engine.labs import LabCatalog, LabError, load_lab

LAB_ID = "compose-broken-app"


def test_repo_labs_load_without_errors():
    catalog = LabCatalog(REPO_ROOT / "labs")
    assert catalog.errors == []
    assert len(catalog.labs) == 17
    assert "_template" not in catalog.labs
    lab = catalog.get(LAB_ID)
    assert lab.stage == 2 and lab.check_timeout == 60 and lab.hints


def test_template_is_a_valid_lab_apart_from_its_id(tmp_path: Path):
    import shutil

    dest = tmp_path / "my-new-lab"
    shutil.copytree(REPO_ROOT / "labs" / "_template", dest)
    assert load_lab(dest).id == "my-new-lab"


def test_by_stage_covers_all_stages():
    grouped = LabCatalog(REPO_ROOT / "labs").by_stage()
    assert sorted(grouped) == list(range(11))
    # Every stage 0-10 has at least one playable lab
    for stage in range(11):
        assert grouped[stage], f"stage {stage} has no labs"
    assert [lab.id for lab in grouped[2]] == [LAB_ID]


def _make_lab(root: Path, name: str, meta: str, skip: tuple[str, ...] = ()) -> Path:
    path = root / name
    path.mkdir()
    for f in ("guide.md", "Vagrantfile", "provision.sh", "check.sh"):
        if f not in skip:
            (path / f).write_text("x")
    (path / "meta.yaml").write_text(meta)
    return path


@pytest.mark.parametrize(
    "meta, skip, message",
    [
        ("id: lab-a\ntitle: A\nstage: 1\n", ("check.sh",), "missing check.sh"),
        ("id: other\ntitle: A\nstage: 1\n", (), "must match the folder name"),
        ("id: lab-a\ntitle: A\nstage: 42\n", (), "stage must be"),
        ("id: lab-a\nstage: 1\n", (), "missing 'title'"),
        ("- not a mapping\n", (), "must be a mapping"),
    ],
)
def test_malformed_labs_are_rejected(tmp_path, meta, skip, message):
    path = _make_lab(tmp_path, "lab-a", meta, skip)
    with pytest.raises(LabError, match=message):
        load_lab(path)


def test_catalog_collects_errors_and_keeps_good_labs(tmp_path):
    _make_lab(tmp_path, "good", "id: good\ntitle: Good\nstage: 0\n")
    _make_lab(tmp_path, "bad", "id: nope\ntitle: Bad\nstage: 0\n")
    catalog = LabCatalog(tmp_path)
    assert list(catalog.labs) == ["good"]
    assert len(catalog.errors) == 1 and "bad" in catalog.errors[0]
