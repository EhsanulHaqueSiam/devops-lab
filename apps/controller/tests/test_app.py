from conftest import wait_for_job

LAB = "compose-broken-app"


def test_roadmap_page(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "Fix a broken Docker Compose app" in r.text
    assert "Rescue a broken Linux service and Git repo" in r.text
    assert "Build an automated log watchdog" in r.text
    assert "Capstone" in r.text
    assert "coming soon" not in r.text
    assert "GB RAM" in r.text


def test_lab_page_renders_guide(client):
    r = client.get(f"/labs/{LAB}")
    assert r.status_code == 200
    assert "<table>" in r.text  # markdown tables are enabled
    assert "/static/lab.js" in r.text
    assert "http://127.0.0.1:18080/" in r.text  # auto-detected forwarded_port link
    assert "Reveal next hint" in r.text
    assert "/labs/automation-log-watchdog" in r.text  # prev lab link
    assert "/labs/cicd-broken-pipeline" in r.text     # next lab link


def test_unknown_lab_is_404(client):
    assert client.get("/labs/nope").status_code == 404
    assert client.post("/labs/nope/actions/start").status_code == 404


def test_status_partial_reflects_state(client, runtime):
    r = client.get(f"/labs/{LAB}/status")
    assert 'data-state="not_created"' in r.text and 'data-terminal="0"' in r.text
    runtime.states[LAB] = "running"
    r = client.get(f"/labs/{LAB}/status")
    assert 'data-state="running"' in r.text and 'data-terminal="1"' in r.text


def test_start_job_runs_and_triggers_refresh(client, app, runtime):
    r = client.post(f"/labs/{LAB}/actions/start")
    assert r.status_code == 200
    assert r.headers["HX-Trigger"] == "lab-status-changed"
    job = wait_for_job(app, LAB)
    assert job.status == "succeeded" and "fake vagrant up" in job.tail()
    assert runtime.states[LAB] == "running"

    r = client.get(f"/labs/{LAB}/job")
    assert "succeeded" in r.text and r.headers["HX-Trigger"] == "lab-status-changed"
    labs_by_id = {item["id"]: item for item in client.get("/api/labs").json()}
    assert labs_by_id[LAB]["progress"] == "in_progress"


def test_failed_job_reports_error(client, app):
    client.post(f"/labs/{LAB}/actions/reset")  # VM doesn't exist yet
    job = wait_for_job(app, LAB)
    assert job.status == "failed" and "press Start" in job.error


def test_unknown_action_is_400(client):
    assert client.post(f"/labs/{LAB}/actions/explode").status_code == 400


def test_check_requires_running_vm(client):
    r = client.post(f"/api/labs/{LAB}/check")
    assert r.json()["passed"] is False and "not running" in r.json()["error"]


def test_check_passes_and_completes_lab(client, runtime):
    runtime.states[LAB] = "running"
    r = client.post(f"/labs/{LAB}/check")
    assert "All checks passed" in r.text
    # the checker is uploaded with LF endings and run with sudo
    (remote, script), = runtime.last_upload.items()
    assert remote.startswith("/tmp/") and b"\r\n" not in script
    assert runtime.last_command.startswith(f"sudo bash {remote}")
    labs_by_id = {item["id"]: item for item in client.get("/api/labs").json()}
    assert labs_by_id[LAB]["progress"] == "completed"


def test_check_failure_shows_hints(client, runtime):
    runtime.states[LAB] = "running"
    runtime.check_stdout = '{"passed": false, "checks": [{"name": "Port", "passed": false, "message": "m", "hint": "look at ports"}]}'
    r = client.post(f"/labs/{LAB}/check")
    assert "Not yet" in r.text and "look at ports" in r.text


def test_status_warns_when_another_vm_is_running(client, runtime):
    runtime.states["linux-service-rescue"] = "running"
    r = client.get(f"/labs/{LAB}/status")
    assert "Another lab VM is currently running" in r.text
    assert "linux-service-rescue" in r.text
    assert client.get(f"/api/labs/{LAB}/status").json()["other_running"] == ["linux-service-rescue"]


def test_api_health(client):
    body = client.get("/api/health").json()
    assert body["status"] == "ok" and body["labs"] == 17 and body["lab_errors"] == []


def test_terminal_reports_connection_errors(client, runtime):
    runtime.states[LAB] = "running"
    with client.websocket_connect(f"/ws/labs/{LAB}/terminal") as ws:
        assert b"connecting" in ws.receive_bytes()
        assert b"cannot open a shell" in ws.receive_bytes()


def test_linux_learn_pages_and_api(client):
    rm = client.get("/roadmaps/linux")
    assert rm.status_code == 200 and "Linux System Administrator roadmap" in rm.text and "Phase 1" in rm.text

    r = client.get("/linux")
    assert r.status_code == 200 and "Shell &amp; Command Line Basics" in r.text and "Linux Sysadmin (0/13)" in r.text
    assert "Linux Command Reference" in r.text and "cmd-search" in r.text

    r = client.post("/linux/shell-cli-basics/status/done")
    assert r.status_code == 200 and "Linux Sysadmin (1/13)" in r.text

    api = client.get("/api/linux").json()
    assert api["total"] == 13 and api["done"] == 1

    cmds = client.get("/api/linux/commands").json()
    assert cmds["total"] >= 70 and len(cmds["categories"]) == 12
    assert client.get("/linux/nonexistent").status_code == 404


def test_home_page(client):
    r = client.get("/home")
    assert r.status_code == 200
    assert "DevOps labs in your browser" in r.text
    assert "Start room" in r.text


def test_vscode_endpoints(client, runtime):
    # Stopped VM -> launch button disabled, starting returns error
    r = client.get(f"/labs/{LAB}/vscode")
    assert r.status_code == 200 and "In-Browser VS Code" in r.text
    r = client.post(f"/labs/{LAB}/vscode/start")
    assert "Start the lab VM" in r.text
    assert client.get(f"/api/labs/{LAB}/vscode").json()["status"] == "stopped"

    # Running VM -> stop endpoint resets cleanly
    runtime.states[LAB] = "running"
    r = client.get(f"/labs/{LAB}/vscode")
    assert "Launch VS Code" in r.text and "disabled" not in r.text
    r = client.post(f"/labs/{LAB}/vscode/stop")
    assert r.status_code == 200 and "In-Browser VS Code" in r.text


def test_tools_and_browser_view_endpoints(client, runtime):
    api_tools = client.get("/api/tools").json()
    names = {t["id"] for t in api_tools}
    assert {"docker", "opentofu", "ansible", "prometheus", "grafana", "cadvisor"}.issubset(names)

    r = client.get(f"/labs/{LAB}/tools")
    assert r.status_code == 200 and "Prometheus" in r.text and "Grafana" in r.text

    assert client.post(f"/labs/{LAB}/tools/nope/install").status_code == 404

    r = client.get(f"/labs/{LAB}/browser")
    assert r.status_code == 200 and "VM Browser Run View" in r.text and "Prometheus :9090" in r.text

    r = client.post(f"/labs/{LAB}/browser/open", data={"port": 9090, "path": "/graph"})
    assert r.status_code == 200 and "Start the lab VM" in r.text


def test_rewards_xp_badges_and_certificates(client, runtime):
    guest_rewards = client.get("/rewards")
    assert guest_rewards.status_code == 200
    assert 'id="learner-name"' not in guest_rewards.text
    assert "Certificate name:" not in guest_rewards.text
    assert client.get("/api/rewards").json()["xp"] == 0

    # Guest cannot set certificate name -> redirected to login
    r = client.post("/rewards/profile", data={"name": "Alex DevOps"}, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/login"

    # Complete compose-broken-app on first try -> 100 XP + 25 First-Try bonus = 125 XP
    runtime.states[LAB] = "running"
    r = client.post(f"/labs/{LAB}/check")
    assert "+100 XP earned!" in r.text and "+25 XP First-Try Ace bonus!" in r.text

    rew = client.get("/api/rewards").json()
    assert rew["xp"] == 125 and rew["level"] == 1
    unlocked = {b["id"] for b in rew["badges"] if b["unlocked"]}
    assert {"first-lab", "first-try", "docker-tamer"}.issubset(unlocked)

    # Signed-in user sees certificate name form and can save display name
    r = client.post(
        "/signup",
        data={"name": "Alex", "email": "alex@example.com", "password": "secret1", "confirm": "secret1"},
        follow_redirects=True,
    )
    assert r.status_code == 200 and 'id="learner-name"' in r.text and 'value="Alex"' in r.text

    r = client.post("/rewards/profile", data={"name": "Alex DevOps"}, follow_redirects=True)
    assert r.status_code == 200 and "Alex DevOps" in r.text
    assert client.get("/rewards/certificate/linux-sysadmin").status_code == 200
    assert client.get("/rewards/certificate/nope").status_code == 404

    # After logging out, certificate name bar is hidden and previous name is not shown
    client.post("/logout", follow_redirects=False)
    after_logout = client.get("/rewards")
    assert after_logout.status_code == 200
    assert 'id="learner-name"' not in after_logout.text
    assert "Alex DevOps" not in after_logout.text


def test_signup_login_logout_and_account(client):
    assert client.get("/api/me").json() == {"authenticated": False, "user": None}
    assert client.get("/signup").status_code == 200
    assert client.get("/login").status_code == 200

    # Password mismatch rejected
    r = client.post("/signup", data={"name": "Sam", "email": "sam@example.com", "password": "secret1", "confirm": "wrong"})
    assert r.status_code == 200 and "do not match" in r.text

    # Valid signup sets session cookie and logs in
    r = client.post("/signup", data={"name": "Sam", "email": "sam@example.com", "password": "secret1", "confirm": "secret1"}, follow_redirects=False)
    assert r.status_code == 303 and "devlab_session" in r.cookies
    me = client.get("/api/me").json()
    assert me["authenticated"] is True and me["user"]["email"] == "sam@example.com"
    acc = client.get("/account").text
    assert "Sam" in acc and "DevOps Laptop Sticker Wall" in acc
    assert "Exams &amp; Certification Labs" in acc and "RHCSA" in acc and "RHCE" in acc and "CKA" in acc
    assert "/exams/rhcsa" in acc and "/certifications/cka" in acc

    # Customize role & bio on profile page
    r = client.post("/account/profile", data={"role": "Platform SRE", "bio": "Building local labs"}, follow_redirects=True)
    assert r.status_code == 200 and "Platform SRE" in r.text and "Building local labs" in r.text

    # Logout clears session
    r = client.post("/logout", follow_redirects=False)
    assert r.status_code == 303
    assert client.get("/api/me").json()["authenticated"] is False

    # Wrong password rejected, right password logs back in
    r = client.post("/login", data={"email": "sam@example.com", "password": "bad"})
    assert r.status_code == 200 and "Invalid email or password" in r.text
    r = client.post("/login", data={"email": "sam@example.com", "password": "secret1"}, follow_redirects=False)
    assert r.status_code == 303 and client.get("/api/me").json()["authenticated"] is True


def test_exams_and_certification_tracks(client):
    for code, slug in (("RHCSA", "rhcsa"), ("RHCE", "rhce"), ("CKA", "cka")):
        c = client.get(f"/certifications/{slug}")
        assert c.status_code == 200 and code in c.text and "Objectives and practice checklist" in c.text
        r = client.get(f"/exams/{slug}")
        assert r.status_code == 200 and code in r.text and "Mock Exam Lab" in r.text

    # Toggle an individual checklist objective via htmx
    t = client.post("/exams/rhcsa/objectives/0/0")
    assert t.status_code == 200 and "<strong>1</strong> of" in t.text

    r = client.post("/exams/cka/domains/workloads-scheduling/status/done")
    assert r.status_code == 200 and "✓ Mastered" in r.text

    api = client.get("/api/exams").json()
    by_id = {e["id"]: e for e in api}
    assert set(by_id) == {"rhcsa", "rhce", "cka"}
    assert by_id["cka"]["domains_done"] == 1
    assert client.get("/exams/nonexistent").status_code == 404
    assert client.get("/certifications/nonexistent").status_code == 404


def test_topic_drawer_and_status_toggle(client):
    r = client.get("/topics/docker-compose")
    assert r.status_code == 200
    assert "Docker Compose Stacks" in r.text
    assert "Fix a broken Docker Compose app" in r.text

    r = client.post("/topics/docker-compose/status/done")
    assert r.status_code == 200
    assert 'hx-swap-oob="outerHTML"' in r.text
    assert "1 / " in r.text  # topics learned counter incremented

    api = client.get("/api/roadmap").json()
    assert api["topics_done"] == 1
    assert len(api["stages"]) == 11

    assert client.get("/topics/does-not-exist").status_code == 404
    assert client.post("/topics/docker-compose/status/invalid").status_code == 400
