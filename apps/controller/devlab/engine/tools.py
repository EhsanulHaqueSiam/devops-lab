from __future__ import annotations

import threading
from dataclasses import asdict, dataclass, field

from .labs import Lab
from .runtime import RUNNING, Runtime
from .vscode import SSHTunnel


@dataclass(frozen=True)
class ToolSpec:
    id: str
    name: str
    category: str
    summary: str
    check_cmd: str
    install_cmd: str
    web_port: int | None = None
    web_path: str = "/"

    def to_dict(self) -> dict:
        return asdict(self)


DEVOPS_TOOLS: tuple[ToolSpec, ...] = (
    ToolSpec(
        id="docker",
        name="Docker & Compose",
        category="DevOps",
        summary="Run containers and start multi-service apps with Docker Compose v2.",
        check_cmd="command -v docker && docker compose version",
        install_cmd=(
            "export DEBIAN_FRONTEND=noninteractive\n"
            "apt-get update -y\n"
            "apt-get install -y docker.io docker-compose-v2 || (curl -fsSL https://get.docker.com | sh)\n"
            "systemctl enable --now docker\n"
            "usermod -aG docker vagrant"
        ),
    ),
    ToolSpec(
        id="opentofu",
        name="OpenTofu (IaC)",
        category="DevOps",
        summary="Plan and apply infrastructure changes with Terraform-compatible configuration files.",
        check_cmd="command -v tofu",
        install_cmd=(
            "curl -fsSL https://get.opentofu.org/install-opentofu.sh -o /tmp/install-opentofu.sh\n"
            "chmod +x /tmp/install-opentofu.sh\n"
            "/tmp/install-opentofu.sh --install-method deb\n"
            "rm -f /tmp/install-opentofu.sh"
        ),
    ),
    ToolSpec(
        id="ansible",
        name="Ansible",
        category="DevOps",
        summary="Configure remote machines with playbooks. Managed hosts need no Ansible agent.",
        check_cmd="command -v ansible-playbook",
        install_cmd="export DEBIAN_FRONTEND=noninteractive\napt-get update -y && apt-get install -y ansible",
    ),
    ToolSpec(
        id="helm",
        name="Helm (Kubernetes)",
        category="DevOps",
        summary="Install, upgrade and roll back Kubernetes releases using Helm charts.",
        check_cmd="command -v helm",
        install_cmd="curl -fsSL https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash",
    ),
    ToolSpec(
        id="trivy",
        name="Trivy (DevSecOps)",
        category="DevOps",
        summary="Check Docker images, filesystems and infrastructure configuration for vulnerabilities.",
        check_cmd="command -v trivy",
        install_cmd=(
            "export DEBIAN_FRONTEND=noninteractive\n"
            "apt-get update -y && apt-get install -y wget apt-transport-https gnupg\n"
            "curl -sfL https://raw.githubusercontent.com/aquasecurity/trivy/main/contrib/install.sh | sh -s -- -b /usr/local/bin"
        ),
    ),
    ToolSpec(
        id="gitea",
        name="Gitea (Git & CI Server)",
        category="DevOps",
        summary="Host Git repositories and inspect CI runs in a browser on port 3000. The server runs in Docker.",
        check_cmd="docker ps --format '{{.Names}}' 2>/dev/null | grep -qx devlab-gitea",
        install_cmd=(
            "command -v docker >/dev/null || (apt-get update -y && apt-get install -y docker.io && systemctl enable --now docker)\n"
            "docker rm -f devlab-gitea 2>/dev/null || true\n"
            "docker run -d --name devlab-gitea --restart unless-stopped -p 3000:3000 gitea/gitea:1.22-rootless"
        ),
        web_port=3000,
    ),
    ToolSpec(
        id="prometheus",
        name="Prometheus",
        category="Monitoring",
        summary="Collect metrics, run PromQL queries and inspect alerts on port 9090.",
        check_cmd="ss -tln 2>/dev/null | grep -q ':9090 '",
        install_cmd=(
            "command -v docker >/dev/null || (apt-get update -y && apt-get install -y docker.io && systemctl enable --now docker)\n"
            "docker rm -f devlab-prometheus 2>/dev/null || true\n"
            "docker run -d --name devlab-prometheus --restart unless-stopped -p 9090:9090 prom/prometheus:v2.55.1"
        ),
        web_port=9090,
        web_path="/graph",
    ),
    ToolSpec(
        id="grafana",
        name="Grafana",
        category="Monitoring",
        summary="View monitoring dashboards on port 3001. Anyone who can reach the port can view them without logging in.",
        check_cmd="ss -tln 2>/dev/null | grep -q ':3001 '",
        install_cmd=(
            "command -v docker >/dev/null || (apt-get update -y && apt-get install -y docker.io && systemctl enable --now docker)\n"
            "docker rm -f devlab-grafana 2>/dev/null || true\n"
            "docker run -d --name devlab-grafana --restart unless-stopped -p 3001:3000 "
            "-e GF_AUTH_ANONYMOUS_ENABLED=true -e GF_AUTH_ANONYMOUS_ORG_ROLE=Admin "
            "-e GF_SECURITY_ALLOW_EMBEDDING=true grafana/grafana-oss:11.3.0"
        ),
        web_port=3001,
    ),
    ToolSpec(
        id="cadvisor",
        name="cAdvisor",
        category="Monitoring",
        summary="Track container CPU, memory and network usage in a browser on port 8086.",
        check_cmd="ss -tln 2>/dev/null | grep -q ':8086 '",
        install_cmd=(
            "command -v docker >/dev/null || (apt-get update -y && apt-get install -y docker.io && systemctl enable --now docker)\n"
            "docker rm -f devlab-cadvisor 2>/dev/null || true\n"
            "docker run -d --name devlab-cadvisor --restart unless-stopped -p 8086:8080 "
            "-v /:/rootfs:ro -v /var/run:/var/run:ro -v /sys:/sys:ro -v /var/lib/docker/:/var/lib/docker:ro "
            "gcr.io/cadvisor/cadvisor:v0.49.1"
        ),
        web_port=8086,
    ),
    ToolSpec(
        id="node-exporter",
        name="Node Exporter",
        category="Monitoring",
        summary="Publish Linux host metrics for Prometheus at /metrics on port 9100.",
        check_cmd="ss -tln 2>/dev/null | grep -q ':9100 '",
        install_cmd=(
            "command -v docker >/dev/null || (apt-get update -y && apt-get install -y docker.io && systemctl enable --now docker)\n"
            "docker rm -f devlab-node-exporter 2>/dev/null || true\n"
            "docker run -d --name devlab-node-exporter --restart unless-stopped -p 9100:9100 prom/node-exporter:v1.8.2"
        ),
        web_port=9100,
        web_path="/metrics",
    ),
    ToolSpec(
        id="cli-monitoring",
        name="CLI Monitoring Suite",
        category="Monitoring",
        summary="Inspect system resources and network traffic with htop, iotop, sysstat, ncdu and tcpdump. The sysstat package includes iostat, mpstat and sar.",
        check_cmd="command -v htop && command -v iostat && command -v ncdu",
        install_cmd="export DEBIAN_FRONTEND=noninteractive\napt-get update -y && apt-get install -y htop iotop sysstat ncdu tcpdump",
    ),
)

TOOLS_BY_ID: dict[str, ToolSpec] = {t.id: t for t in DEVOPS_TOOLS}


@dataclass
class ToolInstallState:
    tool_id: str
    status: str = "idle"
    message: str = ""
    output: str = ""


class ToolManager:
    def __init__(self, runtime: Runtime):
        self.runtime = runtime
        self._lock = threading.Lock()
        self._states: dict[tuple[str, str], ToolInstallState] = {}

    def states_for(self, lab_id: str) -> dict[str, ToolInstallState]:
        with self._lock:
            return {
                t.id: self._states.get((lab_id, t.id), ToolInstallState(t.id))
                for t in DEVOPS_TOOLS
            }

    def install(self, lab: Lab, tool: ToolSpec) -> ToolInstallState:
        if self.runtime.state(lab) != RUNNING:
            return ToolInstallState(tool.id, "error", "Start the lab VM first.")
        key = (lab.id, tool.id)
        with self._lock:
            cur = self._states.get(key)
            if cur and cur.status == "installing":
                return cur
            state = ToolInstallState(tool.id, "installing", f"Installing {tool.name} inside {lab.id}…")
            self._states[key] = state

        threading.Thread(target=self._run_install, args=(lab, tool, state),
                         name=f"tool-{lab.id}-{tool.id}", daemon=True).start()
        return state

    def _run_install(self, lab: Lab, tool: ToolSpec, state: ToolInstallState) -> None:
        script = f"#!/usr/bin/env bash\nset -euo pipefail\n{tool.install_cmd}\n".encode("utf-8")
        remote = f"/tmp/devlab-install-{tool.id}.sh"
        try:
            res = self.runtime.exec(
                lab,
                f"sudo bash {remote}; rc=$?; rm -f {remote}; exit $rc",
                timeout=300,
                upload={remote: script},
            )
            combined = "\n".join(part for part in (res.stdout.strip(), res.stderr.strip()) if part)
            if res.exit_code != 0:
                state.status = "error"
                state.message = f"Install exited with code {res.exit_code}."
                state.output = combined[-1500:]
            else:
                state.status = "installed"
                state.message = f"{tool.name} is installed and ready."
                state.output = combined[-1000:]
        except Exception as exc:
            state.status = "error"
            state.message = str(exc) or exc.__class__.__name__


@dataclass
class BrowserPreview:
    lab_id: str
    vm_port: int
    path: str = "/"
    url: str = ""
    error: str = ""
    tunnel: SSHTunnel | None = field(default=None, repr=False)


class BrowserProxyManager:
    def __init__(self, runtime: Runtime):
        self.runtime = runtime
        self._lock = threading.Lock()
        self._tunnels: dict[tuple[str, int], SSHTunnel] = {}
        self._active: dict[str, BrowserPreview] = {}

    def current(self, lab_id: str) -> BrowserPreview | None:
        with self._lock:
            prev = self._active.get(lab_id)
            if prev and prev.tunnel and not prev.tunnel.alive:
                self._active.pop(lab_id, None)
                self._tunnels.pop((lab_id, prev.vm_port), None)
                return None
            return prev

    def open_port(self, lab: Lab, vm_port: int, path: str = "/") -> BrowserPreview:
        if not (1 <= vm_port <= 65535):
            return BrowserPreview(lab.id, vm_port, path, error="Port must be between 1 and 65535.")
        if self.runtime.state(lab) != RUNNING:
            return BrowserPreview(lab.id, vm_port, path, error="Start the lab VM before opening Browser View.")
        if not path.startswith("/"):
            path = "/" + path

        key = (lab.id, vm_port)
        with self._lock:
            tunnel = self._tunnels.get(key)
            if tunnel is not None and not tunnel.alive:
                tunnel.close()
                tunnel = None
                self._tunnels.pop(key, None)

        if tunnel is None:
            if not hasattr(self.runtime, "_client"):
                return BrowserPreview(lab.id, vm_port, path, error="Current runtime does not support SSH port forwarding.")
            try:
                client = self.runtime._client(lab)
                tunnel = SSHTunnel(client, vm_port)
            except Exception as exc:
                return BrowserPreview(lab.id, vm_port, path, error=f"Could not tunnel to VM port {vm_port}: {exc}")
            with self._lock:
                self._tunnels[key] = tunnel

        preview = BrowserPreview(
            lab_id=lab.id,
            vm_port=vm_port,
            path=path,
            url=f"http://127.0.0.1:{tunnel.local_port}{path}",
            tunnel=tunnel,
        )
        with self._lock:
            self._active[lab.id] = preview
        return preview

    def close_lab(self, lab_id: str) -> None:
        with self._lock:
            self._active.pop(lab_id, None)
            keys = [k for k in self._tunnels if k[0] == lab_id]
            tunnels = [self._tunnels.pop(k) for k in keys]
        for t in tunnels:
            t.close()
