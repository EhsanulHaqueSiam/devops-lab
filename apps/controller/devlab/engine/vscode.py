"""In-browser VS Code (code-server) manager with automatic SSH TCP port forwarding.

Runs `code-server` inside the lab VM on 127.0.0.1:8443 and forwards a local
ephemeral port on the host (127.0.0.1:<port>) to it over the lab's SSH
connection. This works on all 11 labs immediately — even already-booted VMs —
without requiring extra VirtualBox forwarded_port rules.
"""
from __future__ import annotations

import select
import shlex
import socket
import threading
from dataclasses import dataclass, field

from .labs import Lab
from .runtime import RUNNING, Runtime

REMOTE_PORT = 8443

# Preferred workspace folder per lab inside the VM (falls back to /home/vagrant).
LAB_WORKDIRS: dict[str, str] = {
    "linux-service-rescue": "/home/vagrant/statuspage-config",
    "automation-log-watchdog": "/home/vagrant/bin",
    "compose-broken-app": "/home/vagrant/app",
    "cicd-broken-pipeline": "/home/vagrant/webapp",
    "iac-opentofu-ansible": "/home/vagrant/iac",
    "k8s-helm-troubleshooting": "/home/vagrant/charts/webapi",
    "observability-prometheus-alerts": "/home/vagrant/obs",
    "gitops-argocd-sync": "/home/vagrant/gitops-repo",
    "devsecops-container-hardening": "/home/vagrant/secapp",
    "sre-incident-response": "/home/vagrant",
    "capstone-full-stack-deploy": "/home/vagrant/capstone",
}


class SSHTunnel:
    """Forwards 127.0.0.1:<local_port> -> remote 127.0.0.1:<remote_port> over Paramiko."""

    def __init__(self, client, remote_port: int = REMOTE_PORT):
        self.client = client
        self.transport = client.get_transport()
        self.remote_port = remote_port
        self._stop = threading.Event()
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(("127.0.0.1", 0))
        self.local_port: int = self._sock.getsockname()[1]
        self._sock.listen(64)
        self._sock.settimeout(0.5)
        self._thread = threading.Thread(target=self._accept_loop, name=f"vscode-tunnel-{self.local_port}", daemon=True)
        self._thread.start()

    @property
    def alive(self) -> bool:
        return not self._stop.is_set() and self.transport is not None and self.transport.is_active()

    def _accept_loop(self) -> None:
        while not self._stop.is_set():
            try:
                conn, addr = self._sock.accept()
            except socket.timeout:
                if not self.alive:
                    break
                continue
            except OSError:
                break
            threading.Thread(target=self._relay, args=(conn, addr), daemon=True).start()

    def _relay(self, conn: socket.socket, addr) -> None:
        chan = None
        try:
            chan = self.transport.open_channel("direct-tcpip", ("127.0.0.1", self.remote_port), addr)
            while not self._stop.is_set():
                r, _, _ = select.select([conn, chan], [], [], 1.0)
                if conn in r:
                    data = conn.recv(32768)
                    if not data:
                        break
                    chan.sendall(data)
                if chan in r:
                    data = chan.recv(32768)
                    if not data:
                        break
                    conn.sendall(data)
        except Exception:
            pass
        finally:
            if chan is not None:
                try:
                    chan.close()
                except Exception:
                    pass
            try:
                conn.close()
            except Exception:
                pass

    def close(self) -> None:
        self._stop.set()
        try:
            self._sock.close()
        except Exception:
            pass
        try:
            self.client.close()
        except Exception:
            pass


@dataclass
class VSCodeSession:
    lab_id: str
    status: str = "stopped"  # stopped | starting | running | error
    url: str = ""
    message: str = ""
    error: str = ""
    tunnel: SSHTunnel | None = field(default=None, repr=False)

    def to_dict(self) -> dict:
        return {
            "lab_id": self.lab_id,
            "status": self.status,
            "url": self.url,
            "message": self.message,
            "error": self.error,
        }


class VSCodeManager:
    """Installs/starts code-server inside a running lab VM and manages its SSH tunnel."""

    def __init__(self, runtime: Runtime):
        self.runtime = runtime
        self._lock = threading.Lock()
        self._sessions: dict[str, VSCodeSession] = {}

    def status(self, lab: Lab) -> VSCodeSession:
        with self._lock:
            sess = self._sessions.get(lab.id)
            if sess is None:
                return VSCodeSession(lab_id=lab.id)
            if sess.status == "running" and (sess.tunnel is None or not sess.tunnel.alive):
                sess.status = "stopped"
                sess.url = ""
                sess.tunnel = None
            return sess

    def start(self, lab: Lab) -> VSCodeSession:
        if self.runtime.state(lab) != RUNNING:
            return VSCodeSession(lab_id=lab.id, status="error", error="Start the lab VM before launching VS Code.")

        with self._lock:
            existing = self._sessions.get(lab.id)
            if existing and existing.status == "starting":
                return existing
            if existing and existing.status == "running" and existing.tunnel and existing.tunnel.alive:
                return existing
            if existing and existing.tunnel:
                existing.tunnel.close()
            sess = VSCodeSession(lab_id=lab.id, status="starting", message="Checking code-server inside the VM…")
            self._sessions[lab.id] = sess

        threading.Thread(target=self._launch, args=(lab, sess), name=f"vscode-start-{lab.id}", daemon=True).start()
        return sess

    def stop(self, lab_id: str) -> VSCodeSession:
        with self._lock:
            sess = self._sessions.pop(lab_id, None)
        if sess and sess.tunnel:
            sess.tunnel.close()
        return VSCodeSession(lab_id=lab_id, status="stopped")

    def _launch(self, lab: Lab, sess: VSCodeSession) -> None:
        workdir = LAB_WORKDIRS.get(lab.id, "/home/vagrant")
        try:
            # 1. Install code-server if not already present in the VM.
            check = self.runtime.exec(lab, "command -v code-server", timeout=20)
            if check.exit_code != 0:
                sess.message = "Installing code-server in the VM (first time only, ~30–60s)…"
                inst = self.runtime.exec(
                    lab,
                    "curl -fsSL https://code-server.dev/install.sh | sh",
                    timeout=300,
                )
                if inst.exit_code != 0:
                    raise RuntimeError(f"code-server install failed: {(inst.stderr or inst.stdout).strip()[-300:]}")

            # 2. Ensure code-server is running on 127.0.0.1:8443 inside the VM.
            sess.message = "Starting code-server inside the VM…"
            q_dir = shlex.quote(workdir)
            start_cmd = (
                f"DIR={q_dir}; [ -d \"$DIR\" ] || DIR=/home/vagrant; "
                f"if ! ss -tln 2>/dev/null | grep -q ':{REMOTE_PORT} '; then "
                f"  nohup code-server --bind-addr 127.0.0.1:{REMOTE_PORT} --auth none "
                f"    --disable-telemetry --disable-update-check \"$DIR\" >/tmp/code-server.log 2>&1 </dev/null & "
                f"  for i in $(seq 1 30); do "
                f"    curl -sf http://127.0.0.1:{REMOTE_PORT}/healthz >/dev/null 2>&1 && break; "
                f"    sleep 1; "
                f"  done; "
                f"fi; "
                f"curl -sf http://127.0.0.1:{REMOTE_PORT}/healthz >/dev/null 2>&1 && echo \"$DIR\""
            )
            res = self.runtime.exec(lab, start_cmd, timeout=60)
            if res.exit_code != 0:
                raise RuntimeError("code-server did not become ready on port 8443 (check /tmp/code-server.log in VM)")
            resolved_dir = (res.stdout.strip().splitlines()[-1] if res.stdout.strip() else workdir)

            # 3. Open local SSH port forward to VM's 127.0.0.1:8443.
            sess.message = "Opening local SSH tunnel…"
            if not hasattr(self.runtime, "_client"):
                raise RuntimeError("current runtime does not support SSH tunneling")
            client = self.runtime._client(lab)
            tunnel = SSHTunnel(client, REMOTE_PORT)
            sess.tunnel = tunnel
            sess.url = f"http://127.0.0.1:{tunnel.local_port}/?folder={resolved_dir}"
            sess.message = ""
            sess.status = "running"
        except Exception as exc:
            sess.status = "error"
            sess.error = str(exc) or exc.__class__.__name__
            sess.message = ""
