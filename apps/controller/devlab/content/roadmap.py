from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Topic:
    id: str
    stage: int
    title: str
    summary: str
    side: str = "left"
    core: bool = True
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
        title="Linux, Git and networking",
        subtitle="Find out why a Linux service will not start. Check permissions, network access and the Git history.",
        topics=(
            Topic("linux-os", 0, "Linux permissions", "Check which users can read, change or run a file. Use chmod and chown to correct access, and inspect the processes that use it.", "left", True, ("chmod", "chown", "ps / top", "journalctl")),
            Topic("systemd-services", 0, "systemd services", "Read the service logs, fix the unit file and reload systemd. Check that the service starts after a reboot.", "left", True, ("systemctl", "unit files", "logs")),
            Topic("networking-firewalls", 0, "Networking and firewalls", "Trace a request through DNS, TCP ports and the firewall. Use ss and curl to check where HTTP or TLS fails.", "right", True, ("ss -tulpn", "ufw", "DNS", "HTTP/TLS")),
            Topic("git-vcs", 0, "Git branches", "Inspect commits, merge or rebase a branch and push the result to a shared repository.", "right", True, ("git branch", "git merge", "remotes")),
        ),
    ),
    StageNode(
        stage=1,
        title="Bash and Python automation",
        subtitle="Write a script to count errors in a log and schedule it with cron.",
        topics=(
            Topic("bash-scripting", 1, "Bash and shell tools", "Use exit codes to detect failed commands in a pipeline. Extract fields with awk, edit text with sed and read JSON with jq.", "left", True, ("bash", "awk / sed", "jq")),
            Topic("python-ops", 1, "Python for DevOps", "Write a command-line tool that reads files, calls an API and parses JSON or YAML.", "right", True, ("python3", "json", "pathlib", "subprocess")),
            Topic("cron-timers", 1, "Cron and systemd timers", "Schedule health checks, log reports and backups. Check when a job last ran and whether it succeeded.", "right", True, ("crontab", "systemd timers")),
        ),
    ),
    StageNode(
        stage=2,
        title="Containers and Docker Compose",
        subtitle="Build an image, publish a port and connect services on a Compose network.",
        topics=(
            Topic("docker-basics", 2, "Dockerfiles and images", "Inspect image layers and the build cache. Use a multi-stage build and choose what runs with ENTRYPOINT and CMD.", "left", True, ("Dockerfile", "docker build", "registries")),
            Topic("docker-networking", 2, "Container networking", "Map a host port to a container port. Check the bind address and resolve other services by name.", "left", True, ("ports", "0.0.0.0", "bridge DNS")),
            Topic("docker-compose", 2, "Docker Compose stacks", "Start several services together. Check their volumes, startup dependencies and reverse proxy configuration.", "right", True, ("docker compose", "nginx proxy", "volumes")),
        ),
    ),
    StageNode(
        stage=3,
        title="CI/CD pipelines",
        subtitle="Run tests and lint checks on each push. Deploy the build only if those checks pass.",
        topics=(
            Topic("ci-testing", 3, "Automated tests and lint checks", "Run unit tests and lint checks on each commit. Stop the pipeline if either fails.", "left", True, ("pytest", "linters", "fail fast")),
            Topic("cd-pipelines", 3, "Build and deployment pipelines", "Trigger builds with Git hooks, GitHub Actions or Gitea runners. Keep the previous artifact so you can roll back.", "right", True, ("pipelines", "artifacts", "git hooks")),
            Topic("artifact-registries", 3, "Artifact registries", "Tag releases and store container images in a registry. Use an immutable identifier to deploy the same build again.", "right", False, ("OCI registry", "semver")),
        ),
    ),
    StageNode(
        stage=4,
        title="Infrastructure as code with OpenTofu and Ansible",
        subtitle="Generate configuration with OpenTofu and apply it with Ansible. A second run should leave the server unchanged.",
        topics=(
            Topic("opentofu-iac", 4, "OpenTofu and Terraform", "Configure providers and variables. Review the plan and check how applying it changes the state file.", "left", True, ("tofu init", "tofu plan", "state")),
            Topic("ansible-config", 4, "Ansible configuration", "Use an inventory, roles and templates to configure hosts. Run the playbook twice to check that the second run changes nothing.", "right", True, ("ansible-playbook", "inventory", "handlers")),
            Topic("cloud-concepts", 4, "Cloud basics", "Use a local emulator to explore private networks, access policies and object storage.", "right", False, ("IAM", "VPC", "S3")),
        ),
    ),
    StageNode(
        stage=5,
        title="Kubernetes and Helm",
        subtitle="Find out why a pod cannot start or receive traffic. Fix the chart and roll out a new release.",
        topics=(
            Topic("k8s-workloads", 5, "Pods, Deployments and probes", "Roll out a Kubernetes Deployment. Use readiness probes to control traffic and liveness probes to detect a stalled container.", "left", True, ("kubectl", "Deployments", "readinessProbe")),
            Topic("k8s-networking", 5, "Services and Ingress", "Match a Service selector to pod labels and inspect its endpoints. Check DNS, ClusterIP and NodePort access.", "left", True, ("Services", "Endpoints", "Ingress")),
            Topic("helm-charts", 5, "Helm charts and releases", "Render a chart with overrides in values.yaml. Upgrade a release and roll it back if the change fails.", "right", True, ("helm upgrade", "values.yaml")),
            Topic("service-mesh", 5, "Service meshes", "Explore mutual TLS, traffic splitting and retries with Istio, Linkerd or Envoy.", "right", False, ("mTLS", "Envoy")),
        ),
    ),
    StageNode(
        stage=6,
        title="Monitoring and observability",
        subtitle="Use metrics and logs to diagnose service failures. Set alerts for conditions that need a response.",
        topics=(
            Topic("prometheus-metrics", 6, "Prometheus metrics", "Inspect the metrics endpoint and its scrape target. Query the samples with PromQL.", "left", True, ("Prometheus", "PromQL", "exporters")),
            Topic("alerting-rules", 6, "Alerts and service level objectives", "Set thresholds and severity levels for alerts. Check whether each alert calls for action.", "left", True, ("alerts.yml", "Alertmanager", "SLOs")),
            Topic("grafana-logging", 6, "Grafana and centralized logs", "Build a Grafana dashboard. Use Loki and OpenTelemetry to collect and search service logs.", "right", True, ("Grafana", "Loki", "OpenTelemetry")),
        ),
    ),
    StageNode(
        stage=7,
        title="GitOps",
        subtitle="Change the manifests in Git and check that the cluster matches them after the next sync.",
        topics=(
            Topic("gitops-principles", 7, "Desired state in Git", "Store cluster manifests in Git. Check which manual changes the next sync will overwrite.", "left", True, ("declarative", "drift detection")),
            Topic("argocd-reconcilers", 7, "Argo CD and Flux", "Follow a controller as it pulls a change from Git and applies it to Kubernetes.", "right", True, ("Argo CD", "Flux", "reconciliation")),
        ),
    ),
    StageNode(
        stage=8,
        title="Container security and secrets",
        subtitle="Limit what a container can access and keep credentials out of its image.",
        topics=(
            Topic("container-hardening", 8, "Container hardening", "Pin the base image, run the service as a non-root user and scan the image. Check whether the root filesystem can be read-only.", "left", True, ("non-root USER", "pinned tags", "Trivy")),
            Topic("secret-management", 8, "Secret management", "Replace credentials in source code with mounted files. Explore how Vault and SOPS manage secrets.", "right", True, ("/run/secrets", "Vault", "SOPS")),
        ),
    ),
    StageNode(
        stage=9,
        title="Reliability and incident response",
        subtitle="Restore service during a simulated outage. Record what failed and how to prevent a repeat.",
        topics=(
            Topic("incident-triage", 9, "Incident triage", "Trace a 502 response to its upstream service. Identify runaway processes and free disk space.", "left", True, ("502 triage", "disk recovery", "runbooks")),
            Topic("postmortems-chaos", 9, "Postmortems and fault injection", "Reproduce a fault in a controlled lab. Document its cause, impact and follow-up work without blaming individuals.", "right", True, ("postmortem", "chaos engineering")),
        ),
    ),
    StageNode(
        stage=10,
        title="Production capstone",
        subtitle="Deploy a service behind a reverse proxy. Monitor it, schedule backups and track the configuration in Git.",
        topics=(
            Topic("capstone-architecture", 10, "Operate a production stack", "Deploy a service, monitor it and schedule backups. Keep its configuration in Git.", "left", True, ("Compose", "Prometheus", "cron", "Git")),
            Topic("capstone-readiness", 10, "Production readiness review", "Verify that health checks pass, metrics arrive and backups run. Check for uncommitted changes.", "right", True, ("readiness", "verification")),
        ),
    ),
)

TOPICS_BY_ID: dict[str, Topic] = {
    topic.id: topic
    for stage in ROADMAP
    for topic in stage.topics
}
