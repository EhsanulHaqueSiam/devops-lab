from __future__ import annotations

import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from devlab.config import REPO_ROOT, Settings
from devlab.main import create_app
from devlab.engine.runtime import NOT_CREATED, RUNNING, STOPPED, ExecResult

PASSING_OUTPUT = (
    "some noise from the checker\n"
    '{"passed": true, "checks": [{"name": "A", "passed": true, "message": "ok", "hint": ""}]}\n'
)


class FakeRuntime:
    """In-memory stand-in for VagrantRuntime."""

    def __init__(self) -> None:
        self.states: dict[str, str] = {}
        self.check_stdout = PASSING_OUTPUT
        self.last_command = ""
        self.last_upload: dict[str, bytes] | None = None

    def state(self, lab):
        return self.states.get(lab.id, NOT_CREATED)

    def start(self, lab, log):
        log("fake vagrant up")
        self.states[lab.id] = RUNNING

    def stop(self, lab, log):
        self.states[lab.id] = STOPPED

    def reset(self, lab, log):
        if self.state(lab) == NOT_CREATED:
            raise RuntimeError("the lab VM does not exist yet; press Start")
        log("restored")

    def destroy(self, lab, log):
        self.states[lab.id] = NOT_CREATED

    def exec(self, lab, command, timeout, upload=None):
        self.last_command, self.last_upload = command, upload
        return ExecResult(0, self.check_stdout, "")

    def open_shell(self, lab, cols, rows):
        raise RuntimeError("no VM in tests")


@pytest.fixture
def runtime() -> FakeRuntime:
    return FakeRuntime()


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(labs_dir=REPO_ROOT / "labs", data_dir=tmp_path / "data",
                    allowed_hosts=("testserver",))  # the name TestClient sends


@pytest.fixture
def app(settings, runtime):
    return create_app(settings, runtime)


@pytest.fixture
def client(app) -> TestClient:
    return TestClient(app)


def wait_for_job(app, lab_id: str, timeout: float = 5.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        job = app.state.service.jobs.latest(lab_id)
        if job and job.done:
            return job
        time.sleep(0.02)
    raise AssertionError("job did not finish")
