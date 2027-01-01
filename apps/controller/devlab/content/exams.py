"""Unified Exam & Certification Learning Guides and Practice Tracks (RHCSA, RHCE, CKA)."""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class ExamDomain:
    id: str
    title: str
    weight: str
    summary: str
    objectives: tuple[str, ...]
    commands: tuple[tuple[str, str], ...]

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class ExamTrack:
    id: str
    code: str
    title: str
    vendor_area: str
    duration: str
    format_note: str
    summary: str
    lab_id: str
    related_labs: tuple[str, ...]
    tips: tuple[str, ...]
    domains: tuple[ExamDomain, ...]
    facts: tuple[tuple[str, str], ...] = ()
    note: str = ""
    lab_advice: str = ""
    study_plan: tuple[tuple[str, str], ...] = ()

    @property
    def total_objectives(self) -> int:
        return sum(len(d.objectives) for d in self.domains)

    def to_dict(self) -> dict:
        return asdict(self)


EXAM_TRACKS: tuple[ExamTrack, ...] = (
    # ---- RHCSA (EX200) — 10 Domains ------------------------------------
    ExamTrack(
        id="rhcsa",
        code="RHCSA",
        title="Red Hat Certified System Administrator",
        vendor_area="Linux System Administration · EX200",
        duration="3 hours (real exam) · 45 min mock lab",
        format_note="100% hands-on performance-based tasks on live Linux hosts.",
        summary="A hands-on exam on Red Hat Enterprise Linux. Complete real admin tasks on live machines: essential tools, software, shell scripts, systemd, storage, filesystems, networking, users, and security.",
        lab_id="exam-rhcsa-mock",
        related_labs=("linux-navigation-files", "linux-users-processes-storage", "linux-networking-ssh-troubleshoot", "linux-service-rescue"),
        tips=(
            "Always verify persistence: every mount in `/etc/fstab` (test with `mount -a`), every service with `systemctl enable --now`, and every firewall rule saved permanently.",
            "Validate `/etc/sudoers.d/*` with `visudo -cf` and SSH configs with `sshd -t` before restarting.",
            "Remember SGID (`2770`) on shared team directories so newly created files automatically inherit the team group.",
        ),
        facts=(
            ("Exam code", "EX200"),
            ("Format", "Hands-on, proctored"),
            ("Length", "About 3 hours (confirm when booking)"),
            ("Pass mark", "210 of 300 (70%)"),
            ("Reference", "Built-in docs only: man, info, /usr/share/doc"),
        ),
        note="The current exam is based on RHEL 10. Containers and Podman were part of the RHEL 9 version but are not in the RHEL 10 objectives.",
        lab_advice="Practice on our local Linux mock VM until every task takes minutes from memory, and also drill Rocky/AlmaLinux 10 with extra disks and NFS.",
        study_plan=(
            ("Learn", "Work through the ten domains in order, using man pages instead of the web."),
            ("Lab", "Repeat each task from memory on a fresh VM until it takes minutes."),
            ("Mock", "Do timed practice exams, then reboot and verify that everything persisted."),
            ("Exam day", "Make every change permanent: fstab, firewall rules, enabled services."),
        ),
        domains=(
            ExamDomain(
                id="essential-tools",
                title="1. Essential tools",
                weight="",
                summary="Navigate the shell, redirect I/O, search files/logs with grep and regex, manage SSH, tar archives, links, and man pages.",
                objectives=("Shell, redirection and pipes", "grep and regular expressions", "SSH and remote access", "Archives with tar and compression", "Links, and finding help in man pages"),
                commands=(("tar -czf /tmp/backup.tar.gz /etc/hosts", "Create gzip tar archive"), ("grep -rnE 'root|vagrant' /etc/passwd", "Search with extended regex")),
            ),
            ExamDomain(
                id="software",
                title="2. Software",
                weight="",
                summary="Configure package repositories and install, update, inspect, or remove software packages.",
                objectives=("Repositories and packages with dnf / apt and rpm / dpkg", "Flatpak applications"),
                commands=(("apt-cache policy curl", "Inspect installed and candidate versions"), ("dpkg -S /bin/bash", "Find which package owns a file")),
            ),
            ExamDomain(
                id="shell-scripts",
                title="3. Shell scripts",
                weight="",
                summary="Write defensive Bash scripts using conditionals, loops, positional arguments, and exit codes.",
                objectives=("Conditionals and loops", "Script arguments and exit codes"),
                commands=(("bash -n script.sh", "Validate Bash syntax without running"),),
            ),
            ExamDomain(
                id="operate-running-systems",
                title="4. Operate running systems",
                weight="",
                summary="Manage boot targets, process priorities, systemd services, cron/timers, journald logs, and tuned profiles.",
                objectives=("Boot targets and recovery", "Processes and priorities", "Services with systemd", "Cron jobs and systemd timers", "Logs with journald", "Tuned profiles"),
                commands=(("sudo systemctl daemon-reload && sudo systemctl enable --now rhcsa-web", "Reload and enable a custom unit"), ("journalctl -u ssh -n 20 --no-pager", "Inspect service logs")),
            ),
            ExamDomain(
                id="local-storage",
                title="5. Local storage",
                weight="",
                summary="Partition disks, create and extend LVM volumes, and configure persistent swap space.",
                objectives=("Partitions with fdisk and parted", "LVM: create and extend", "Swap space"),
                commands=(("lsblk -f && swapon --show", "Inspect block devices and active swap"), ("sudo fallocate -l 256M /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile", "Create and activate swap file")),
            ),
            ExamDomain(
                id="file-systems",
                title="6. File systems",
                weight="",
                summary="Format and mount filesystems persistently in /etc/fstab, configure NFS/autofs, and apply permissions, ACLs, and special bits.",
                objectives=("Create, mount and persist with fstab", "NFS and autofs", "Permissions, ACLs and special bits (SUID/SGID/sticky)"),
                commands=(("sudo chmod 2770 /srv/collab && sudo chgrp sysadmins /srv/collab", "Configure SGID shared directory"), ("sudo mount -a && findmnt --real", "Validate /etc/fstab mounts")),
            ),
            ExamDomain(
                id="deploy-maintain",
                title="7. Deploy and maintain systems",
                weight="",
                summary="Keep system clocks synchronized with chrony, manage kernel boot parameters, and apply system updates.",
                objectives=("Time sync with chrony", "Kernel and boot parameters", "Install and update systems"),
                commands=(("timedatectl status && uname -a", "Check time sync and kernel version"),),
            ),
            ExamDomain(
                id="networking",
                title="8. Networking",
                weight="",
                summary="Configure static IPs, hostnames, DNS resolution, and persistent firewall rules.",
                objectives=("Static IP with nmcli / ip", "Hostname and name resolution", "Firewall rules with firewalld / ufw"),
                commands=(("ip -br a && ip route", "Inspect interfaces and routing"), ("sudo ufw allow 8095/tcp && ss -tulpn", "Open firewall port and verify listener")),
            ),
            ExamDomain(
                id="users-groups",
                title="9. Users and groups",
                weight="",
                summary="Create and modify local users and groups, enforce password aging, and configure sudoers safely.",
                objectives=("Create users and groups", "Password aging", "sudo access"),
                commands=(("sudo useradd -m -s /bin/bash -G sysadmins sarah", "Create user in supplementary group"), ("sudo visudo -cf /etc/sudoers", "Validate sudoers syntax")),
            ),
            ExamDomain(
                id="security",
                title="10. Security",
                weight="",
                summary="Configure SELinux/AppArmor modes, file contexts, booleans, and key-based SSH authentication.",
                objectives=("SELinux modes and booleans", "File contexts", "SSH key authentication"),
                commands=(("sudo sshd -t", "Validate SSH daemon config before reload"), ("ssh-keygen -t ed25519 -N '' -f ~/.ssh/id_ed25519", "Generate Ed25519 SSH key pair")),
            ),
        ),
    ),
    # ---- RHCE (EX294) — 6 Domains --------------------------------------
    ExamTrack(
        id="rhce",
        code="RHCE",
        title="Red Hat Certified Engineer (Ansible automation)",
        vendor_area="Ansible Automation · EX294",
        duration="4 hours (real exam) · 45 min mock lab",
        format_note="100% hands-on Ansible playbooks, inventories, roles, templates, and vault.",
        summary="A hands-on exam on automating Red Hat Enterprise Linux with Ansible. Write idempotent playbooks, roles, and Jinja2 templates that configure managed nodes.",
        lab_id="exam-rhce-mock",
        related_labs=("iac-opentofu-ansible", "automation-log-watchdog", "cicd-broken-pipeline"),
        tips=(
            "Use `ansible-doc <module>` (e.g. `ansible-doc ansible.builtin.template`) offline during the exam — it includes copy-pasteable YAML examples!",
            "Always run `ansible-playbook --syntax-check site.yml` and test idempotency by running your playbook twice (`changed=0` on the second run).",
            "Keep `ansible.cfg` clean in the project root with `inventory` and `roles_path` explicitly set.",
        ),
        facts=(
            ("Exam code", "EX294"),
            ("Format", "Hands-on, proctored"),
            ("Length", "About 4 hours (confirm when booking)"),
            ("Pass mark", "210 of 300 (70%)"),
            ("Builds on", "RHCSA skills"),
        ),
        note="EX294 has been offered for RHEL 8.4 and RHEL 9 versions. Check whether a RHEL 10 version is available when you book.",
        lab_advice="Start in the local RHCE mock lab below, then practice with 3 VMs: one control node with Ansible and two managed nodes.",
        study_plan=(
            ("Learn", "Refresh RHCSA tasks first, then learn inventory, playbooks and roles."),
            ("Lab", "Automate every RHCSA task with an idempotent Ansible playbook."),
            ("Mock", "Write playbooks from scratch, using ansible-doc as your only reference."),
            ("Exam day", "Run each playbook twice to confirm it is idempotent."),
        ),
        domains=(
            ExamDomain(
                id="ansible-foundations",
                title="1. Ansible foundations",
                weight="",
                summary="Install and configure Ansible, write ansible.cfg and inventories, and run ad-hoc verification commands.",
                objectives=("Install and configure Ansible", "Inventories and ansible.cfg", "Run playbooks with ansible-navigator", "Ad hoc commands"),
                commands=(("ansible all -i inventory.ini -m ping", "Test connectivity to all hosts"), ("ansible-inventory --list", "Inspect parsed inventory groups and vars")),
            ),
            ExamDomain(
                id="playbooks",
                title="2. Playbooks",
                weight="",
                summary="Write clean YAML plays with tasks, handlers, conditionals, loops, error handling, and Jinja2 templates.",
                objectives=("Plays, tasks and handlers", "Conditionals and loops", "Error handling", "Templates with Jinja2"),
                commands=(("ansible-playbook --syntax-check site.yml", "Validate playbook syntax"), ("ansible-doc ansible.builtin.template", "Read built-in module docs")),
            ),
            ExamDomain(
                id="variables-facts",
                title="3. Variables and facts",
                weight="",
                summary="Manage variable precedence, gather Ansible facts, define custom facts, and organize group_vars / host_vars.",
                objectives=("Variables and precedence", "Facts and custom facts", "group_vars and host_vars"),
                commands=(("ansible localhost -m ansible.builtin.setup", "Inspect gathered Ansible facts"),),
            ),
            ExamDomain(
                id="roles-collections",
                title="4. Roles and collections",
                weight="",
                summary="Build reusable roles, install collections from Ansible Galaxy, and use RHEL system roles.",
                objectives=("Create and use roles", "Collections and Galaxy", "RHEL system roles"),
                commands=(("ansible-galaxy role init roles/webapp", "Scaffold a standard Ansible role"),),
            ),
            ExamDomain(
                id="manage-systems",
                title="5. Manage systems",
                weight="",
                summary="Automate packages, repositories, users/groups, storage/LVM, systemd services, firewalls, SELinux, and cron jobs.",
                objectives=("Packages and repositories", "Users, groups and sudo", "Storage with LVM and file systems", "Services, firewall and SELinux", "Cron jobs"),
                commands=(("ansible-playbook site.yml --check --diff", "Dry-run playbook and preview changes"),),
            ),
            ExamDomain(
                id="vault-git",
                title="6. Vault and Git",
                weight="",
                summary="Encrypt secrets with Ansible Vault and keep playbooks, inventories, and roles versioned in Git.",
                objectives=("Encrypt files and variables with Vault", "Keep playbooks in Git"),
                commands=(("ansible-vault encrypt secrets.yml", "Encrypt sensitive variable files"),),
            ),
        ),
    ),
    # ---- CKA — 5 Weighted Domains (100%) -------------------------------
    ExamTrack(
        id="cka",
        code="CKA",
        title="Certified Kubernetes Administrator",
        vendor_area="Kubernetes Cluster Administration · CNCF",
        duration="2 hours (real exam) · 50 min mock lab",
        format_note="Online, proctored, performance-based kubectl & YAML tasks.",
        summary="An online, hands-on exam where you solve live Kubernetes cluster tasks with kubectl. Speed, imperative commands, and troubleshooting matter most.",
        lab_id="exam-cka-mock",
        related_labs=("k8s-helm-troubleshooting", "gitops-argocd-sync", "observability-prometheus-alerts"),
        tips=(
            "Save huge time with imperative YAML generators: `kubectl create deploy web --image=nginx --replicas=3 --dry-run=client -o yaml > deploy.yaml`.",
            "Always check the active namespace (`-n cka-exam`) and verify Service selectors match Pod labels via `kubectl get endpoints`.",
            "Use `kubectl explain networkpolicy.spec.ingress` whenever you forget exact YAML field names.",
        ),
        facts=(
            ("Provider", "CNCF and The Linux Foundation"),
            ("Format", "Online, proctored, performance-based"),
            ("Length", "2 hours, 15 to 20 tasks"),
            ("Pass mark", "66%"),
            ("Reference", "Kubernetes docs allowed"),
        ),
        note="The exam moves to a newer Kubernetes version a few weeks after each release. Check the active version on the Linux Foundation page when you book.",
        lab_advice="Drill pods, Deployments, Services, probes, and troubleshooting in our local CKA mock lab below, and practice multi-node kubeadm upgrades with 6–8 GB RAM.",
        study_plan=(
            ("Learn", "Study by weight. Troubleshooting and cluster setup are over half the exam."),
            ("Lab", "Build the cluster, deploy workloads, break them, and fix them."),
            ("Mock", "Practice timed using kubectl aliases and the official kubernetes.io docs."),
            ("Exam day", "Set the right kubectl context for every task, and do the quick tasks first."),
        ),
        domains=(
            ExamDomain(
                id="cluster-architecture",
                title="1. Cluster architecture, installation and configuration",
                weight="25%",
                summary="Install and upgrade clusters with kubeadm, back up/restore etcd, manage RBAC, Helm/Kustomize, and CRDs.",
                objectives=("Install and upgrade a cluster with kubeadm", "etcd backup and restore", "RBAC", "Helm and Kustomize", "CRDs and operators"),
                commands=(("kubectl auth can-i list pods --as=system:serviceaccount:default:app", "Test RBAC permissions"), ("helm list -A", "List deployed Helm releases")),
            ),
            ExamDomain(
                id="workloads-scheduling",
                title="2. Workloads and scheduling",
                weight="15%",
                summary="Manage Deployments, rolling updates, ConfigMaps, Secrets, probes, autoscaling, taints, tolerations, and affinity.",
                objectives=("Deployments and rolling updates", "ConfigMaps and Secrets", "Probes and scaling", "Taints, tolerations and affinity"),
                commands=(("kubectl -n cka-exam rollout status deploy/web-cka", "Watch Deployment rollout"), ("kubectl -n cka-exam create cm app-cfg --from-literal=APP_MODE=exam", "Create ConfigMap imperatively")),
            ),
            ExamDomain(
                id="services-networking",
                title="3. Services and networking",
                weight="20%",
                summary="Expose workloads with Services and Ingress/Gateway API, debug CoreDNS and Endpoints, and isolate pods with NetworkPolicies.",
                objectives=("Services", "Ingress and Gateway API", "Network policies", "CoreDNS"),
                commands=(("kubectl -n cka-exam get svc,endpoints,networkpolicy", "Verify Service endpoints and policies"),),
            ),
            ExamDomain(
                id="storage",
                title="4. Storage",
                weight="10%",
                summary="Provision and bind PersistentVolumes, PersistentVolumeClaims, StorageClasses, and volume types.",
                objectives=("PersistentVolumes and claims", "StorageClasses", "Volume types"),
                commands=(("kubectl get pv,pvc,sc -A", "Inspect cluster storage objects"),),
            ),
            ExamDomain(
                id="troubleshooting",
                title="5. Troubleshooting",
                weight="30%",
                summary="Diagnose node and control-plane failures, CrashLoopBackOff/ImagePullBackOff pods, logs, events, and networking issues.",
                objectives=("Node and control-plane failures", "Failing pods and containers", "Cluster and application logs", "Networking problems"),
                commands=(("kubectl -n cka-exam describe pod -l tier=frontend", "Inspect scheduling and probe events"), ("kubectl -n cka-exam get events --sort-by=.lastTimestamp", "Read cluster events in order")),
            ),
        ),
    ),
)

EXAMS_BY_ID: dict[str, ExamTrack] = {e.id: e for e in EXAM_TRACKS}
