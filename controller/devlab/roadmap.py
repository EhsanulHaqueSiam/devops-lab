"""roadmap.sh/devops-aligned topic tree mapped onto the 11 curriculum stages."""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Topic:
    id: str
    stage: int
    title: str
    summary: str
    side: str = "left"        # "left" | "right" branch off the stage spine
    core: bool = True         # True = recommended core topic (like roadmap.sh)
    skills: tuple[str, ...] = ()

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class StageNode:
    stage: int
    title: str
    subtitle: str
    topics: tuple[Topic, ...]


ROADMAP: tuple[StageNode, ...] = (
    StageNode(
        stage=0,
        title="Linux, Git & Networking",
        subtitle="OS fundamentals, terminal, permissions, systemd, firewalls, and version control.",
        topics=(
            Topic("linux-os", 0, "Linux & Permissions", "Users, groups, chmod/chown, filesystem layout, and process inspection.", "left", True, ("chmod", "chown", "ps / top", "journalctl")),
            Topic("systemd-services", 0, "systemd & Services", "Writing, debugging, enabling, and reloading Linux background services.", "left", True, ("systemctl", "unit files", "logs")),
            Topic("networking-firewalls", 0, "Networking & Firewalls", "TCP/IP, ports, DNS, HTTP/TLS basics, ss/curl, and UFW rules.", "right", True, ("ss -tulpn", "ufw", "DNS", "HTTP/TLS")),
            Topic("git-vcs", 0, "Git & Branching", "Commits, branches, merges, rebasing, and collaborating via remotes.", "right", True, ("git branch", "git merge", "remotes")),
        ),
    ),
    StageNode(
        stage=1,
        title="Bash & Python Automation",
        subtitle="Scripting repetitive ops tasks, parsing logs, and scheduling jobs.",
        topics=(
            Topic("bash-scripting", 1, "Bash & Shell Tools", "Pipelines, exit codes, set -euo pipefail, awk, sed, and jq.", "left", True, ("bash", "awk / sed", "jq")),
            Topic("python-ops", 1, "Python for DevOps", "Automating APIs, JSON/YAML parsing, file I/O, and CLI utilities.", "right", True, ("python3", "json", "pathlib", "subprocess")),
            Topic("cron-timers", 1, "Cron & Scheduled Jobs", "Running recurring health checks, log parsers, and backups reliably.", "right", True, ("crontab", "systemd timers")),
        ),
    ),
    StageNode(
        stage=2,
        title="Containers & Docker Compose",
        subtitle="Packaging apps cleanly, container networking, volumes, and multi-service stacks.",
        topics=(
            Topic("docker-basics", 2, "Dockerfiles & Images", "Layers, caching, multi-stage builds, ENTRYPOINT vs CMD.", "left", True, ("Dockerfile", "docker build", "registries")),
            Topic("docker-networking", 2, "Container Networking", "Port publishing (HOST:CONTAINER), bind addresses, and DNS by service name.", "left", True, ("ports", "0.0.0.0", "bridge DNS")),
            Topic("docker-compose", 2, "Docker Compose Stacks", "Multi-container apps, volumes, depends_on, and reverse proxies.", "right", True, ("docker compose", "nginx proxy", "volumes")),
        ),
    ),
    StageNode(
        stage=3,
        title="CI/CD Pipelines",
        subtitle="Automated testing, linting, building, and deploying on every push.",
        topics=(
            Topic("ci-testing", 3, "Automated Testing & Lint", "Running fast unit tests and linters automatically on every commit.", "left", True, ("pytest", "linters", "fail fast")),
            Topic("cd-pipelines", 3, "Build & Deploy Pipelines", "Git hooks, GitHub Actions/Gitea Runners, artifacts, and rollbacks.", "right", True, ("pipelines", "artifacts", "git hooks")),
            Topic("artifact-registries", 3, "Artifact Registries", "Versioning releases, container registries, and immutable builds.", "right", False, ("OCI registry", "semver")),
        ),
    ),
    StageNode(
        stage=4,
        title="IaC: OpenTofu & Ansible",
        subtitle="Declarative infrastructure provisioning and idempotent configuration management.",
        topics=(
            Topic("opentofu-iac", 4, "OpenTofu / Terraform", "Providers, variables, state files, plan/apply workflows.", "left", True, ("tofu init", "tofu plan", "state")),
            Topic("ansible-config", 4, "Ansible Config Management", "Inventories, playbooks, roles, templates, and idempotency.", "right", True, ("ansible-playbook", "inventory", "handlers")),
            Topic("cloud-concepts", 4, "Cloud Foundations", "VPCs, IAM, object storage, and local cloud emulation.", "right", False, ("IAM", "VPC", "S3")),
        ),
    ),
    StageNode(
        stage=5,
        title="Kubernetes & Helm",
        subtitle="Container orchestration, pods, services, probes, and package management.",
        topics=(
            Topic("k8s-workloads", 5, "Pods, Deployments & Probes", "Declarative workloads, rolling updates, readiness & liveness probes.", "left", True, ("kubectl", "Deployments", "readinessProbe")),
            Topic("k8s-networking", 5, "Services & Ingress", "Label selectors, ClusterIP/NodePort, Endpoints, and DNS.", "left", True, ("Services", "Endpoints", "Ingress")),
            Topic("helm-charts", 5, "Helm Charts & Releases", "Templating manifests, values.yaml overrides, upgrades, and rollbacks.", "right", True, ("helm upgrade", "values.yaml")),
            Topic("service-mesh", 5, "Service Mesh Concepts", "mTLS, traffic shifting, and retries with Istio/Linkerd/Envoy.", "right", False, ("mTLS", "Envoy")),
        ),
    ),
    StageNode(
        stage=6,
        title="Observability & Monitoring",
        subtitle="Metrics, dashboards, centralized logs, and actionable alerts.",
        topics=(
            Topic("prometheus-metrics", 6, "Prometheus & Metrics", "Scrape targets, /metrics exposition format, and PromQL queries.", "left", True, ("Prometheus", "PromQL", "exporters")),
            Topic("alerting-rules", 6, "Alerting & SLOs", "Writing alert rules, severity labels, and avoiding alert fatigue.", "left", True, ("alerts.yml", "Alertmanager", "SLOs")),
            Topic("grafana-logging", 6, "Grafana & Log Aggregation", "Visualizing metrics and centralizing logs with Loki / OpenTelemetry.", "right", True, ("Grafana", "Loki", "OpenTelemetry")),
        ),
    ),
    StageNode(
        stage=7,
        title="GitOps",
        subtitle="Git as the single source of truth with continuous cluster reconciliation.",
        topics=(
            Topic("gitops-principles", 7, "Declarative Desired State", "Storing all cluster manifests in Git and eliminating manual kubectl drift.", "left", True, ("declarative", "drift detection")),
            Topic("argocd-reconcilers", 7, "Sync Loops (Argo CD / Flux)", "Pull-based controllers that continuously reconcile Git to Kubernetes.", "right", True, ("Argo CD", "Flux", "reconciliation")),
        ),
    ),
    StageNode(
        stage=8,
        title="DevSecOps & Secrets",
        subtitle="Container hardening, least privilege, and secret management.",
        topics=(
            Topic("container-hardening", 8, "Container Hardening", "Pinned base images, non-root users, read-only filesystems, image scanning.", "left", True, ("non-root USER", "pinned tags", "Trivy")),
            Topic("secret-management", 8, "Secret Management", "Removing hardcoded secrets, mounted secret files, Vault, and SOPS.", "right", True, ("/run/secrets", "Vault", "SOPS")),
        ),
    ),
    StageNode(
        stage=9,
        title="Reliability, Chaos & SRE",
        subtitle="Incident triage, fault injection, disk/CPU recovery, and blameless postmortems.",
        topics=(
            Topic("incident-triage", 9, "Live Incident Triage", "Diagnosing 502s, runaway processes, and disk exhaustion under pressure.", "left", True, ("502 triage", "disk recovery", "runbooks")),
            Topic("postmortems-chaos", 9, "Postmortems & Chaos", "Root-cause analysis, blameless postmortems, and preventative action items.", "right", True, ("postmortem", "chaos engineering")),
        ),
    ),
    StageNode(
        stage=10,
        title="Production Capstone",
        subtitle="Combine Git, containers, reverse proxy, monitoring, and automated backups.",
        topics=(
            Topic("capstone-architecture", 10, "End-to-End Production Stack", "Operate, monitor, back up, and version-control a complete stack.", "left", True, ("Compose", "Prometheus", "cron", "Git")),
            Topic("capstone-readiness", 10, "Production Readiness Review", "Verify health checks, observability, backups, and clean Git history.", "right", True, ("readiness", "verification")),
        ),
    ),
)

TOPICS_BY_ID: dict[str, Topic] = {
    topic.id: topic
    for stage in ROADMAP
    for topic in stage.topics
}
