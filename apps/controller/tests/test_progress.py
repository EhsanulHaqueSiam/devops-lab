import sqlite3
import threading

import pytest
from fastapi.testclient import TestClient

from conftest import PASSING_OUTPUT, wait_for_job
from devlab.main import create_app
from devlab.engine.runtime import ExecResult

LAB = "compose-broken-app"
FAILED = '{"checks": [{"name": "Port", "passed": false, "hint": "Check the port"}]}'


def signup(client, name):
    response = client.post("/signup", data={
        "name": name, "email": f"{name}@example.com", "password": "example", "confirm": "example",
    }, follow_redirects=False)
    assert response.status_code == 303


def lab_state(client):
    return next(row["progress"] for row in client.get("/api/labs").json() if row["id"] == LAB)


def test_local_accounts_have_independent_progress_and_profiles(app, client, runtime):
    runtime.states[LAB] = "running"
    signup(client, "Alice")
    client.post("/account/profile", data={"role": "Infra specialist", "bio": "Building pipelines"})
    client.post("/rewards/profile", data={"name": "Custom Name"})
    client.post("/topics/docker-compose/status/done")
    client.post("/linux/shell-cli-basics/status/done")
    client.post("/exams/rhcsa/objectives/0/0")
    client.post("/exams/cka/domains/workloads-scheduling/status/done")
    client.post(f"/api/labs/{LAB}/check")
    assert client.get("/api/rewards").json()["xp"] == 175

    other = TestClient(app)
    signup(other, "Bob")
    assert other.get("/api/rewards").json()["xp"] == 0
    assert other.get("/api/roadmap").json()["topics_done"] == 0
    assert other.get("/api/linux").json()["done"] == 0
    assert all(t["domains_done"] == 0 for t in other.get("/api/exams").json())
    assert lab_state(other) == "not_started"
    assert "All checks passed" not in other.get(f"/labs/{LAB}").text
    assert "Custom Name" not in other.get("/rewards").text
    profile = other.get("/account").text
    assert "Infra specialist" not in profile and "Building pipelines" not in profile
    assert "+100 XP" in other.post(f"/labs/{LAB}/check").text
    assert other.get("/api/rewards").json()["xp"] == 125

    assert "Custom Name" in client.get("/rewards").text
    assert "Building pipelines" in client.get("/account").text
    client.post("/logout")
    assert client.get("/api/rewards").json()["xp"] == 0
    client.post("/login", data={"email": "Alice@example.com", "password": "example"})
    assert client.get("/api/rewards").json()["xp"] == 175


def test_legacy_guest_history_survives_upgrade_and_reopen(settings, runtime):
    settings.data_dir.mkdir()
    with sqlite3.connect(settings.db_path) as db:
        db.executescript("""
            CREATE TABLE progress (lab_id TEXT PRIMARY KEY, status TEXT, attempts INTEGER,
                last_result TEXT, started_at TEXT, completed_at TEXT, updated_at TEXT);
            INSERT INTO progress VALUES ('compose-broken-app', 'completed', 1, NULL, 'a', 'b', 'b');
            CREATE TABLE topic_progress (topic_id TEXT PRIMARY KEY, status TEXT, updated_at TEXT);
            INSERT INTO topic_progress VALUES ('linux:shell-cli-basics', 'done', 'b');
        """)
    guest = TestClient(create_app(settings, runtime))
    assert guest.get("/api/rewards").json()["xp"] == 150
    guest.post("/linux/shell-cli-basics/status/todo")
    signup(guest, "Alice")
    assert guest.get("/api/rewards").json()["xp"] == 0
    reopened = TestClient(create_app(settings, runtime))
    assert reopened.get("/api/rewards").json()["xp"] == 125


def test_only_successful_starts_mark_the_initiating_learner(app, client, runtime, monkeypatch):
    started = threading.Event()
    release = threading.Event()

    def start(lab, log):
        started.set()
        assert release.wait(5)
        runtime.states[lab.id] = "running"

    monkeypatch.setattr(runtime, "start", start)
    other = TestClient(app)
    signup(client, "Alice")
    cleanup = []
    monkeypatch.setattr(app.state.service.vscode, "stop", cleanup.append)
    monkeypatch.setattr(app.state.service.browser, "close_lab", cleanup.append)
    try:
        assert client.post(f"/api/labs/{LAB}/actions/start").status_code == 202
        assert started.wait(5)
        assert lab_state(client) == "not_started"
        assert other.post(f"/labs/{LAB}/actions/start").status_code == 409
        assert other.post(f"/labs/{LAB}/actions/stop").status_code == 409
        assert not cleanup
        client.post("/logout")
    finally:
        release.set()
    assert wait_for_job(app, LAB).status == "succeeded"
    assert lab_state(other) == "not_started"
    client.post("/login", data={"email": "Alice@example.com", "password": "example"})
    assert lab_state(client) == "in_progress"


def test_failed_start_does_not_count(app, client, runtime, monkeypatch):
    def failed(lab, log):
        raise RuntimeError("Vagrant unavailable")

    monkeypatch.setattr(runtime, "start", failed)
    client.post(f"/labs/{LAB}/actions/start")
    assert wait_for_job(app, LAB).status == "failed"
    assert lab_state(client) == "not_started"


@pytest.mark.parametrize("output", [
    "no result", '{"checks":[]}', '{"checks":[{"name":"A","passed":"false"}]}',
    '{"checks":[{"name":"A","passed":1}]}', '{"checks":[{"name":"A"}]}',
])
def test_invalid_results_do_not_consume_first_try(client, runtime, output):
    runtime.states[LAB] = "running"
    runtime.check_stdout = output
    result = client.post(f"/api/labs/{LAB}/check").json()
    assert result["error"] and not result["passed"]
    assert lab_state(client) == "not_started"
    runtime.check_stdout = PASSING_OUTPUT
    assert "+25 XP" in client.post(f"/labs/{LAB}/check").text


def test_nonzero_exit_does_not_award_points(client, runtime, monkeypatch):
    runtime.states[LAB] = "running"
    monkeypatch.setattr(runtime, "exec", lambda *a, **kw: ExecResult(1, PASSING_OUTPUT, "interrupted"))
    feedback = client.post(f"/labs/{LAB}/check").text
    assert "Check could not complete" in feedback
    assert "did not count as an attempt" in feedback
    assert client.get(f"/api/labs/{LAB}").json()["attempts"] == 0
    assert lab_state(client) == "not_started"


def test_rechecks_keep_bonus_and_do_not_announce_new_xp(client, runtime):
    runtime.states[LAB] = "running"
    assert "+25 XP" in client.post(f"/labs/{LAB}/check").text
    runtime.check_stdout = FAILED
    client.post(f"/api/labs/{LAB}/check")
    assert "Check the port" in client.get(f"/labs/{LAB}").text
    assert client.get("/api/rewards").json()["xp"] == 125
    runtime.check_stdout = PASSING_OUTPUT
    result = client.post(f"/labs/{LAB}/check").text
    assert "All checks passed" in result and "XP earned" not in result
    assert client.get("/api/rewards").json()["xp"] == 125


def test_genuine_failed_attempt_counts(client, runtime):
    runtime.states[LAB] = "running"
    runtime.check_stdout = FAILED
    client.post(f"/labs/{LAB}/check")
    runtime.check_stdout = PASSING_OUTPUT
    client.post(f"/api/labs/{LAB}/check")
    assert client.get("/api/rewards").json()["xp"] == 100


def test_vm_lifecycle_preserves_earned_progress(app, client, runtime):
    runtime.states[LAB] = "running"
    assert client.post(f"/api/labs/{LAB}/check").json()["passed"]
    before = client.get(f"/api/labs/{LAB}").json()
    for action in ("reset", "destroy"):
        assert client.post(f"/api/labs/{LAB}/actions/{action}").status_code == 202
        assert wait_for_job(app, LAB).status == "succeeded"
        assert client.get(f"/api/labs/{LAB}").json() == before
