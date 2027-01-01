import pytest
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect

from conftest import wait_for_job
from devlab.main import create_app

LAB = "compose-broken-app"
EVIL = {"origin": "https://evil.example"}
OWN = {"origin": "http://testserver"}


@pytest.mark.parametrize("origin", ["https://evil.example", "http://127.0.0.1:9999", "null"])
def test_other_sites_cannot_destroy_a_lab(client, app, runtime, origin):
    runtime.states[LAB] = "running"
    for url in (f"/labs/{LAB}/actions/destroy", f"/api/labs/{LAB}/actions/destroy"):
        assert client.post(url, headers={"origin": origin}).status_code == 403
    assert app.state.service.jobs.latest(LAB) is None


@pytest.mark.parametrize("headers", [OWN, {}])
def test_portal_and_scripts_can_start_a_lab(client, app, headers):
    assert client.post(f"/api/labs/{LAB}/actions/start", headers=headers).status_code == 202
    assert wait_for_job(app, LAB).status == "succeeded"


@pytest.mark.parametrize("url", [f"/labs/{LAB}/browser/open", "/rewards/profile"])
def test_other_sites_cannot_open_a_tunnel_or_rename_the_learner(client, url):
    assert client.post(url, headers=EVIL).status_code == 403
    assert client.get(url).status_code == 405


def test_other_sites_cannot_open_the_terminal(client):
    with pytest.raises(WebSocketDisconnect) as exc:
        with client.websocket_connect(f"/ws/labs/{LAB}/terminal", headers=EVIL):
            pass
    assert exc.value.code == 4403


def test_portal_can_open_the_terminal(client):
    with client.websocket_connect(f"/ws/labs/{LAB}/terminal", headers=OWN) as ws:
        assert b"connecting" in ws.receive_bytes()


@pytest.mark.parametrize("host, status", [
    ("localhost:8800", 200), ("192.168.1.20:8800", 200), ("[::1]:8800", 200), ("lab.lan", 200),
    ("rebind.evil.example:8800", 403),
])
def test_host_names(settings, runtime, host, status):
    settings.allowed_hosts = ("lab.lan",)
    client = TestClient(create_app(settings, runtime))
    assert client.get("/api/health", headers={"host": host}).status_code == status
