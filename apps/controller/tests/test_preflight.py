import subprocess

import pytest

from devlab.engine import preflight, runtime
from devlab.engine.labs import Lab


def test_arm_mac_cannot_run_x86_labs(monkeypatch):
    monkeypatch.setattr(preflight.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(preflight.platform, "machine", lambda: "arm64")
    assert preflight.check_os().status == preflight.FAIL


@pytest.mark.parametrize("tool,output,code,expected", [
    ("vagrant", "Vagrant 2.4.1", 0, "ok"),
    ("vagrant", "Vagrant 2.2.0", 0, "fail"),
    ("vagrant", "Vagrant 2.4.1", 1, "fail"),
    ("vagrant", "", 0, "fail"),
    ("vbox", "7.1.4r165100", 0, "ok"),
    ("vbox", "6.1.0r123", 0, "fail"),
    ("vbox", "7.1.4r165100", 1, "fail"),
    ("vbox", "", 0, "fail"),
])
def test_required_tools(monkeypatch, tool, output, code, expected):
    monkeypatch.setattr(preflight.shutil, "which", lambda name: name)
    monkeypatch.setattr(preflight, "run_capture", lambda args, timeout: subprocess.CompletedProcess(
        args, code, output, "failed to load plugin" if code else ""))
    item = preflight.check_vagrant("vagrant") if tool == "vagrant" else preflight.check_virtualbox()
    assert item.status == expected
    if expected == "fail":
        assert item.fix


@pytest.mark.parametrize("box,expected", [
    ("bento/ubuntu-22.04 (virtualbox, 2024.01.01, amd64)", "ok"),
    ("bento/ubuntu-22.04 (libvirt, 2024.01.01)", "warn"),
    ("bento/ubuntu-22.04-custom (virtualbox, 1.0)", "warn"),
])
def test_base_box_matches_provider_and_name(monkeypatch, box, expected):
    monkeypatch.setattr(preflight.shutil, "which", lambda name: name)
    monkeypatch.setattr(preflight, "run_capture", lambda args, timeout: subprocess.CompletedProcess(
        args, 0, box, ""))
    assert preflight.check_base_box("vagrant").status == expected


def test_existing_lab_with_missing_runtime_still_has_a_status(tmp_path, monkeypatch):
    lab = Lab("example", "Example", 0, tmp_path)
    machine = tmp_path / ".vagrant/machines/default/virtualbox"
    machine.mkdir(parents=True)
    (machine / "id").write_text("example")
    monkeypatch.setattr(runtime, "find_vboxmanage", lambda: None)
    engine = runtime.VagrantRuntime(str(tmp_path / "missing-vagrant"))
    assert engine.state(lab) == runtime.UNKNOWN
    with pytest.raises(RuntimeError, match="preflight"):
        engine.start(lab, print)
