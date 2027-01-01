import json

from conftest import wait_for_job

LAB = "compose-broken-app"


def test_roadmap_recommends_unfinished_work(client, app):
    assert client.get("/api/roadmap").json()["next_lab_id"] == "linux-service-rescue"
    client.post(f"/api/labs/{LAB}/actions/start")
    wait_for_job(app, LAB)
    assert client.get("/api/roadmap").json()["next_lab_id"] == LAB
    footer = client.get("/labs").text.partition("<footer")[2]
    assert "Resume lab" in footer and f'href="/labs/{LAB}"' in footer
    assert "Resume lab" in client.get(f"/labs/{LAB}/preview").text.partition("<footer")[0]
    client.post(f"/api/labs/{LAB}/check")
    assert client.get("/api/roadmap").json()["next_lab_id"] == "linux-service-rescue"


def test_previews_show_requirements_without_starting_or_grading(client, runtime):
    assert client.get("/labs/unknown/preview").status_code == 404
    for lab in client.get("/api/labs").json():
        url = f"/labs/{lab['id']}"
        response = client.get(url + "/preview")
        assert response.status_code == 200
        preview = response.text.partition("<main")[2].partition("</main>")[0]
        assert f'href="{url}"' in preview and "Open lab" in preview
        assert f"{lab['estimated_minutes']} min" in preview
        assert "GB RAM" in preview and "GB disk" in preview
        assert "What you'll work on" in preview and 'class="tech-mark ' in preview
        assert ("Practice without a VM" in preview) == (lab["id"] == LAB)
        state = client.get(f"/api{url}").json()
        assert state["progress"] == "not_started" and state["attempts"] == 0
    assert not runtime.states and not runtime.last_command


def test_mock_exams_come_after_regular_labs(client, runtime):
    for lab in client.get("/api/labs").json():
        if lab["stage"] == 0 and not lab["id"].startswith("exam-"):
            runtime.states[lab["id"]] = "running"
            client.post(f"/api/labs/{lab['id']}/check")
    assert client.get("/api/roadmap").json()["next_lab_id"] == "automation-log-watchdog"
    for lab in client.get("/api/labs").json():
        if lab["stage"] != 0:
            runtime.states[lab["id"]] = "running"
            client.post(f"/api/labs/{lab['id']}/check")
    assert client.get("/api/roadmap").json()["next_lab_id"] == "exam-rhcsa-mock"
    runtime.states["exam-rhcsa-mock"] = "running"
    client.post("/api/labs/exam-rhcsa-mock/check")
    assert client.get("/api/roadmap").json()["next_lab_id"] is None


def test_lab_read_needs_no_vm_and_does_not_start_an_attempt(client, runtime):
    assert client.get("/api/labs/unknown").status_code == 404
    response = client.get(f"/api/labs/{LAB}")
    assert response.status_code == 200
    lab = response.json()
    assert lab["progress"] == "not_started" and lab["attempts"] == 0
    assert lab["last_result"] is None and not runtime.states
    assert "docker compose ps" in lab["guide"] and lab["hints"]
    assert lab["forwarded_ports"] == [{"guest": 8080, "host": 18080}]
    runtime.states[LAB] = "running"
    client.post(f"/api/labs/{LAB}/check")
    lab = client.get(f"/api/labs/{LAB}").json()
    assert lab["last_result"]["passed"] and lab["attempts"] == 1
    assert lab["progress"] == "completed"


def test_search_without_client_bundle(client, runtime):
    runtime.states[LAB] = "running"
    client.post(f"/api/labs/{LAB}/check")
    page = client.get("/labs", params={"q": "docker", "stage": "2", "status": "completed", "preview": LAB})
    assert page.status_code == 200
    assert "1 of 17 labs" in page.text and "Last check · 1 of 1 passed" in page.text
    assert "No labs match" in client.get("/labs?stage=2&status=not_started").text
    assert client.get("/labs?stage=invalid").status_code == 400
    assert client.get("/labs?status=invalid").status_code == 400


def test_every_bundled_lab_has_a_readable_service_diagram(client):
    for lab in client.get("/api/labs").json():
        page = client.get(f"/labs/{lab['id']}")
        assert page.status_code == 200
        assert page.text.count('class="diagram-node"') == 3
        assert page.text.count("<h1") == 1
        assert ('id="compose-practice"' in page.text) == (lab["id"] == LAB)


def test_resume_shows_the_next_failed_check_until_passed(client, runtime):
    runtime.states[LAB] = "running"
    passed = runtime.check_stdout
    runtime.check_stdout = json.dumps({"checks": [
        {"name": "Port", "passed": True},
        {"name": "API reachable", "passed": False, "hint": "Inspect Redis"},
        {"name": "Proxy", "passed": False, "message": "Bad mode"},
    ]})
    feedback = client.post(f"/labs/{LAB}/check").text
    assert "Inspect Redis" in feedback and "Bad mode" in feedback
    runtime.states[LAB] = "stopped"
    assert "Last check · 1 of 3 passed" in client.get(f"/labs?preview={LAB}").text
    for path in ("/", f"/labs/{LAB}"):
        assert "Next check <b>API reachable</b>" in client.get(path).text
    runtime.states[LAB] = "running"
    runtime.check_stdout = passed
    client.post(f"/api/labs/{LAB}/check")
    assert "API reachable" not in client.get("/").text
    assert "API reachable" not in client.get(f"/labs/{LAB}").text
