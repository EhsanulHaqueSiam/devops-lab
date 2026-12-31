"""Content tests for the first lab: catch broken lab files before a VM is ever started."""
import json
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.request

import pytest

from devlab.config import REPO_ROOT

LAB_DIR = REPO_ROOT / "labs" / "compose-broken-app"
APP_DIR = LAB_DIR / "files" / "app"


def test_shell_scripts_have_shebang_and_lf():
    for pattern in ("labs/**/*.sh", "boxes/**/*.sh", "scripts/*.sh"):
        for script in REPO_ROOT.glob(pattern):
            data = script.read_bytes()
            assert data.startswith(b"#!/usr/bin/env bash"), script
            assert b"\r\n" not in data, f"{script} has CRLF line endings"


def test_solution_targets_every_fault():
    """Each sed in solve.sh must match the broken compose file, and the fixed file must look right."""
    compose = (APP_DIR / "docker-compose.yml").read_text()
    solve = (LAB_DIR / "solution" / "solve.sh").read_text()
    subs = re.findall(r"sed -i 's/(.+?)/(.+?)/' docker-compose.yml", solve)
    assert len(subs) == 3
    for old, new in subs:
        assert old in compose, f"solution pattern {old!r} not found in docker-compose.yml"
        compose = compose.replace(old, new)
    assert '"8080:80"' in compose and 'REDIS_HOST: "redis"' in compose and 'BIND_ADDR: "0.0.0.0"' in compose


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def fake_redis():
    """Answers every command with an incrementing integer, like INCR."""
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen()
    counter = {"n": 0}

    def serve():
        while True:
            try:
                conn, _ = srv.accept()
            except OSError:
                return
            with conn:
                conn.recv(1024)
                counter["n"] += 1
                conn.sendall(f":{counter['n']}\r\n".encode())

    threading.Thread(target=serve, daemon=True).start()
    yield srv.getsockname()[1]
    srv.close()


def test_api_counts_hits(fake_redis):
    port = _free_port()
    env = {"PORT": str(port), "BIND_ADDR": "127.0.0.1", "REDIS_HOST": "127.0.0.1",
           "REDIS_PORT": str(fake_redis), "SYSTEMROOT": __import__("os").environ.get("SYSTEMROOT", "")}
    proc = subprocess.Popen([sys.executable, str(APP_DIR / "api" / "app.py")], env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        url = f"http://127.0.0.1:{port}/"
        for _ in range(50):
            try:
                first = json.load(urllib.request.urlopen(url, timeout=2))
                break
            except OSError:
                time.sleep(0.1)
        else:
            pytest.fail("api did not start")
        second = json.load(urllib.request.urlopen(url, timeout=2))
        assert second["hits"] == first["hits"] + 1
        health = json.load(urllib.request.urlopen(url + "health", timeout=2))
        assert health == {"status": "ok"}
    finally:
        proc.terminate()
        proc.wait(timeout=5)
