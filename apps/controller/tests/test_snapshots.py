import pytest

from devlab.engine.labs import Lab
from devlab.engine.runtime import STOPPED, VagrantRuntime


@pytest.mark.parametrize("action, has_snapshot, expected", [
    ("start", False, [("up",), ("snapshot", "save", "baseline")]),
    ("start", True, [("up",)]),
    ("reset", True, [("snapshot", "restore", "baseline", "--no-provision")]),
    ("reset", False, [("up", "--no-provision"), ("provision",), ("snapshot", "save", "baseline")]),
])
def test_clean_snapshot_lifecycle(tmp_path, monkeypatch, action, has_snapshot, expected):
    lab = Lab("demo", "Demo", 0, tmp_path)
    runtime = VagrantRuntime(clean_snapshot="baseline")
    commands = []
    monkeypatch.setattr(runtime, "_machine_id", lambda lab: "demo")
    monkeypatch.setattr(runtime, "state", lambda lab: STOPPED)
    monkeypatch.setattr(runtime, "has_clean_snapshot", lambda lab: has_snapshot)
    monkeypatch.setattr(runtime, "_vagrant", lambda lab, log, *args: commands.append(args))
    getattr(runtime, action)(lab, lambda line: None)
    assert commands == expected
