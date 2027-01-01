from typing import NamedTuple


class Node(NamedTuple):
    icon: str
    name: str
    detail: str
    description: str
    service: str = ""


DIAGRAMS = {
    "linux-service-rescue": (
        Node("network", "Firewall", "UFW", "Inbound requests must reach TCP port 8081 on the VM."),
        Node("server", "Status page", ":8081", "systemd starts the Python service and records its startup errors."),
        Node("git", "Config", "Git", "The application reads its operating mode from the local configuration repository."),
    ),
    "linux-navigation-files": (
        Node("folder", "Release", "v2", "The new release contains the configuration you need to package."),
        Node("network", "Link", "current", "A symbolic link selects the release without copying its contents."),
        Node("store", "Backup", "tar.gz", "The archive should contain the release directory and its configuration."),
    ),
    "linux-users-processes-storage": (
        Node("user", "User", "deployer", "The deployment account needs access to the releases directory."),
        Node("network", "Access", "ACL", "An access control list grants permissions for specific users and groups."),
        Node("folder", "Releases", "/srv", "Check the effective permissions on the directory as the deployment user."),
    ),
    "linux-networking-ssh-troubleshoot": (
        Node("server", "Host", "localbox", "SSH resolves the host alias using your local configuration."),
        Node("network", "Transfer", "rsync", "Compare the source and destination after synchronizing files."),
        Node("folder", "Destination", "sync-dst", "The destination should contain the same files as the source."),
    ),
    "automation-log-watchdog": (
        Node("folder", "Access log", "HTTP", "Each line records a request and the server response code."),
        Node("server", "Watchdog", "cron", "The scheduled job counts requests and server errors every five minutes."),
        Node("store", "Report", "JSON", "The summary records totals that monitoring tools can read."),
    ),
    "compose-broken-app": (
        Node("nginx", "nginx", ":80", "The web container accepts requests on port 80 and forwards them to the API.", "web"),
        Node("python", "Python API", ":5000", "The API needs to accept requests from other containers on the Compose network.", "api"),
        Node("redis", "Redis", ":6379", "Redis stores the hit counter. Each successful request should increase it.", "redis"),
    ),
    "cicd-broken-pipeline": (
        Node("git", "Push", "main", "A push to the main branch triggers the pipeline on the Git server."),
        Node("server", "Tests", "pytest", "A failing test stops the deployment."),
        Node("folder", "Deploy", "webapp", "A successful run publishes the application and its version file."),
    ),
    "iac-opentofu-ansible": (
        Node("folder", "OpenTofu", "app.json", "OpenTofu generates the configuration using project variables."),
        Node("server", "Ansible", "playbook", "The playbook installs nginx and copies the generated configuration."),
        Node("nginx", "nginx", ":8082", "The HTTP response should match the generated JSON."),
    ),
    "k8s-helm-troubleshooting": (
        Node("folder", "Chart", "Helm", "The chart sets the deployment image, probe and service selector."),
        Node("network", "Service", "webapi", "The service sends traffic to ready pods that match its selector."),
        Node("server", "Pods", "2 replicas", "Both replicas need to pass their readiness probes."),
    ),
    "observability-prometheus-alerts": (
        Node("server", "Metrics API", ":8000", "The Python app publishes counters at /metrics."),
        Node("prometheus", "Prometheus", ":9090", "The scraper needs to resolve the app on the Compose network."),
        Node("network", "Alert", "rules", "Prometheus evaluates the alert expression against the collected samples."),
    ),
    "gitops-argocd-sync": (
        Node("git", "Git", "main", "The main branch holds the desired Kubernetes manifests."),
        Node("network", "Reconciler", "systemd", "The sync service applies the manifests and corrects drift."),
        Node("server", "Cluster", "k3s", "Inspect the live deployment and ConfigMap in the gitops-app namespace."),
    ),
    "devsecops-container-hardening": (
        Node("folder", "Dockerfile", "build", "Inspect how the base image and user are selected."),
        Node("store", "Image", "layers", "Check the built image for embedded configuration and credentials."),
        Node("server", "Container", "runtime", "Verify the running user and the read-only secret mount."),
    ),
    "sre-incident-response": (
        Node("network", "Request", ":8089", "Customers receive a gateway error when the proxy cannot reach checkout."),
        Node("nginx", "nginx", "proxy", "Compare the proxy destination with the service listening address."),
        Node("server", "Checkout", ":9001", "Confirm that the upstream application responds before testing the proxy again."),
    ),
    "capstone-full-stack-deploy": (
        Node("nginx", "nginx", ":80", "The reverse proxy receives requests published on VM port 8090."),
        Node("python", "Python API", ":5000", "The API reads and updates the counter and exports metrics for Prometheus."),
        Node("redis", "Redis", ":6379", "Redis stores the counter between requests."),
    ),
    "exam-rhcsa-mock": (
        Node("user", "Account", "sarah", "Verify the user and supplementary group membership."),
        Node("network", "Group", "sysadmins", "The collaboration directory should inherit this group on new files."),
        Node("folder", "Directory", "collab", "Check the directory permissions and group ownership."),
    ),
    "exam-rhce-mock": (
        Node("folder", "Playbook", "site.yml", "The playbook selects hosts from the inventory and applies the webapp role."),
        Node("server", "Role", "webapp", "The role renders the page template and configures the HTTP service."),
        Node("nginx", "nginx", ":8096", "Request the page to check the deployed banner."),
    ),
    "exam-cka-mock": (
        Node("network", "Service", "ClusterIP", "The service should route traffic to each ready replica."),
        Node("server", "Pods", "web-cka", "The deployment owns three pods with a shared configuration."),
        Node("folder", "ConfigMap", "app-cfg", "The pods load their environment settings from this ConfigMap."),
    ),
}
