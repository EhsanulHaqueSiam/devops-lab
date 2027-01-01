"""Linux System Administrator Roadmap (3 Phases, 13 Stages) for DevOps Lab."""
from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class CommandRef:
    cmd: str
    desc: str


@dataclass(frozen=True)
class LinuxChapter:
    id: str
    num: int
    phase: int
    phase_name: str
    title: str
    summary: str
    topics: tuple[str, ...]
    lab_id: str
    concepts: tuple[tuple[str, str], ...]
    commands: tuple[CommandRef, ...]
    examples: tuple[str, ...]

    def to_dict(self) -> dict:
        return asdict(self)


LINUX_PHASES: tuple[tuple[int, str], ...] = (
    (1, "Phase 1: Foundations & Core Admin"),
    (2, "Phase 2: Networking, Security & Ops"),
    (3, "Phase 3: Automation & Troubleshooting"),
)

LINUX_CHAPTERS: tuple[LinuxChapter, ...] = (
    # ---- Phase 1: Foundations & Core Admin -----------------------------
    LinuxChapter(
        id="shell-cli-basics",
        num=1,
        phase=1,
        phase_name="Phase 1: Foundations & Core Admin",
        title="Shell & Command Line Basics",
        summary="Navigate the Linux filesystem, manipulate files and directories, read manual pages, and master shell I/O redirection.",
        topics=("ls, cd, pwd", "cp, mv, mkdir, rm", "FHS (/etc, /var, /opt)", "man & --help", "PATH & Redirects (>, >>, |)"),
        lab_id="linux-navigation-files",
        concepts=(
            ("Filesystem Hierarchy (FHS)", "Linux uses a single root tree `/`. Configs live in `/etc`, logs and state in `/var`, user homes in `/home`, third-party software in `/opt`, and temporary files in `/tmp`."),
            ("Shell Lookup & Redirection", "The shell locates binaries via `$PATH` (`command -v`). Redirect stdout with `>` (overwrite) or `>>` (append), merge stderr with `2>&1`, and chain commands with `|`."),
            ("Terminal Editors (Vim & Nano)", "Use `nano` for quick edits (`Ctrl+O` save, `Ctrl+X` exit) or `vim` (`i` insert, `Esc`, `:wq` save & quit, `:q!` discard)."),
        ),
        commands=(
            CommandRef("pwd && ls -lah", "Show current path and list all files with sizes and modes"),
            CommandRef("mkdir -p a/b/c", "Create nested directories cleanly"),
            CommandRef("cp -a src dst", "Copy preserving ownership, permissions, and symlinks"),
            CommandRef("man 5 fstab", "Open manual page section 5 (file formats)"),
            CommandRef("cmd > out.log 2>&1", "Capture both stdout and stderr into a file"),
        ),
        examples=(
            "pwd && ls -lah /etc /var/log",
            "echo \"$PATH\" | tr ':' '\\n'",
        ),
    ),
    LinuxChapter(
        id="file-permissions-ownership",
        num=2,
        phase=1,
        phase_name="Phase 1: Foundations & Core Admin",
        title="File Permissions & Ownership",
        summary="Control access with numeric/symbolic permissions, ownership, special bits (SUID/SGID/sticky), symlinks, and ACLs.",
        topics=("chmod (octal & symbolic)", "chown & chgrp", "SUID, SGID, Sticky Bit", "Soft & Hard Links (ln -s)", "umask"),
        lab_id="linux-navigation-files",
        concepts=(
            ("Octal Permission Modes", "Owner (`u`), Group (`g`), Others (`o`): read=4, write=2, execute=1. Standard modes: `0644` for configs, `0755` for scripts/dirs, `0600` for SSH keys and secrets."),
            ("Special Permission Bits", "`SUID` (4xxx) runs a binary as its owner (e.g. `passwd`), `SGID` (2xxx) inherits group ownership on new files in shared dirs, and the `Sticky Bit` (1xxx, e.g. `/tmp`) prevents users from deleting others' files."),
            ("Symbolic vs Hard Links", "Symlinks (`ln -sfn target link`) point to paths and are used for zero-downtime release switching (`current -> releases/v2`) and nginx `sites-enabled`."),
        ),
        commands=(
            CommandRef("chmod 600 secret.key", "Restrict file to owner read/write only"),
            CommandRef("chmod +x script.sh", "Mark a script executable"),
            CommandRef("chown -R vagrant:vagrant ~/ops", "Recursively set owner and group"),
            CommandRef("ln -sfn /opt/releases/v2 /opt/current", "Atomically update a symlink"),
            CommandRef("stat -c '%a %U:%G %n' file", "Inspect numeric mode and ownership"),
        ),
        examples=(
            "stat -c '%a %U:%G %n' /etc/hosts /tmp",
            "ls -ld /tmp /usr/bin/passwd",
        ),
    ),
    LinuxChapter(
        id="user-group-management",
        num=3,
        phase=1,
        phase_name="Phase 1: Foundations & Core Admin",
        title="User & Group Management",
        summary="Create and manage users, service accounts, supplementary groups, sudoers policies, and fine-grained POSIX ACLs.",
        topics=("useradd, usermod, userdel", "groupadd & /etc/group", "passwd & chage", "sudoers & visudo", "ACLs (getfacl, setfacl)"),
        lab_id="linux-users-processes-storage",
        concepts=(
            ("Appending Secondary Groups", "Always use `usermod -aG group user` (`-a` appends). Omitting `-a` strips the user from all other groups, including `sudo`!"),
            ("Service Accounts & sudoers", "Run daemons under non-login accounts (`useradd -r -s /usr/sbin/nologin app`). Always edit sudo rules with `visudo` or drop-ins in `/etc/sudoers.d/` so syntax errors can't lock out root access."),
            ("POSIX ACLs", "Grant a specific user or group access to a shared directory without changing its owner using `setfacl -m u:deployer:rwx /srv/releases`."),
        ),
        commands=(
            CommandRef("id && getent group sudo", "Check current UID/GID and sudo group members"),
            CommandRef("sudo useradd -m -s /bin/bash deployer", "Create a user with home directory and Bash"),
            CommandRef("sudo usermod -aG ops deployer", "Add user to supplementary group ops"),
            CommandRef("sudo setfacl -m u:deployer:rwx /srv/releases", "Grant fine-grained ACL permission"),
            CommandRef("getfacl /srv/releases", "Inspect ACL entries on a directory"),
        ),
        examples=(
            "id && getent passwd vagrant",
            "sudo -l",
        ),
    ),
    LinuxChapter(
        id="package-management",
        num=4,
        phase=1,
        phase_name="Phase 1: Foundations & Core Admin",
        title="Package Management",
        summary="Manage OS repositories and software packages across Debian/Ubuntu (apt/dpkg) and RHEL/Rocky (dnf/rpm).",
        topics=("apt update/install/remove", "dpkg -L / dpkg -S", "Repositories & GPG keys", "dnf / rpm equivalents"),
        lab_id="linux-navigation-files",
        concepts=(
            ("Debian/Ubuntu vs RHEL", "Ubuntu uses `apt`/`dpkg` (`.deb`); RHEL/Rocky uses `dnf`/`rpm` (`.rpm`). Refresh metadata (`apt-get update`) before installing packages."),
            ("Non-Interactive Provisioning", "In Vagrantfiles and Dockerfiles, set `DEBIAN_FRONTEND=noninteractive`, use `-y`, and clean `/var/lib/apt/lists/*` to keep images lean."),
            ("Auditing Package Ownership", "Use `dpkg -S /path/to/binary` to see which package installed a file and `apt-cache policy <pkg>` to inspect available versions and repos."),
        ),
        commands=(
            CommandRef("sudo apt-get update && sudo apt-get install -y jq", "Update index and install a package"),
            CommandRef("apt-cache policy nginx", "Inspect installed and candidate versions"),
            CommandRef("dpkg -L curl", "List all files owned by a package"),
            CommandRef("dpkg -S $(which curl)", "Find which package provides a binary"),
            CommandRef("sudo apt-get autoremove -y", "Clean up orphaned dependencies"),
        ),
        examples=(
            "apt-cache policy curl && dpkg -S $(which curl)",
        ),
    ),
    LinuxChapter(
        id="storage-filesystems",
        num=5,
        phase=1,
        phase_name="Phase 1: Foundations & Core Admin",
        title="Storage, Filesystems, Swap & LVM",
        summary="Inspect block devices, format and mount filesystems persistently via /etc/fstab, configure swap, and understand LVM.",
        topics=("lsblk & blkid", "ext4 / XFS & inodes", "mount / umount & /etc/fstab", "Swap files", "LVM (PV, VG, LV)"),
        lab_id="linux-users-processes-storage",
        concepts=(
            ("Block Devices & Persistent Mounts", "Identify disks and UUIDs with `lsblk -f`. Always use `UUID=` in `/etc/fstab` and test edits with `sudo mount -a` before rebooting."),
            ("Swap Space", "A swap file (`fallocate` -> `chmod 600` -> `mkswap` -> `swapon`) cushions memory spikes and avoids sudden OOM kills on small VMs."),
            ("Logical Volume Manager (LVM)", "LVM pools physical disks (`PV`) into Volume Groups (`VG`) and carves resizable Logical Volumes (`LV`) so you can grow filesystems online."),
        ),
        commands=(
            CommandRef("lsblk -f", "List block devices, filesystems, UUIDs, and mount points"),
            CommandRef("df -hT && df -i", "Check disk usage and free inodes"),
            CommandRef("swapon --show", "Show active swap devices and files"),
            CommandRef("sudo fallocate -l 256M /swapfile && sudo chmod 600 /swapfile", "Create a 256 MB swap file"),
            CommandRef("sudo mkswap /swapfile && sudo swapon /swapfile", "Format and enable swap"),
        ),
        examples=(
            "lsblk -f && df -hT / && swapon --show",
        ),
    ),
    LinuxChapter(
        id="processes-systemd",
        num=6,
        phase=1,
        phase_name="Phase 1: Foundations & Core Admin",
        title="Processes & Service Management (systemd)",
        summary="Monitor and control processes with POSIX signals, and write, enable, and debug systemd services.",
        topics=("ps, pgrep, top, htop", "Signals (SIGTERM, SIGKILL, SIGHUP)", "nice & renice", "systemd .service units", "systemctl & targets"),
        lab_id="linux-service-rescue",
        concepts=(
            ("Process Signals", "Send `SIGTERM` (`kill PID`) first so processes shut down cleanly; use `SIGKILL` (`kill -9 PID`) only as a last resort. Send `SIGHUP` to reload daemon configs."),
            ("systemd Unit Lifecycle", "Custom unit files live in `/etc/systemd/system/<name>.service`. After any edit, run `sudo systemctl daemon-reload` before `restart` or `enable --now`."),
            ("Checking Failures Fast", "`systemctl --failed` lists broken units immediately; `systemctl status <svc>` shows exit codes and the last log lines."),
        ),
        commands=(
            CommandRef("ps aux --sort=-%mem | head -n 10", "Top memory-using processes"),
            CommandRef("pgrep -af python", "Find PIDs matching a pattern"),
            CommandRef("systemctl status statuspage", "Inspect service state and recent logs"),
            CommandRef("sudo systemctl daemon-reload && sudo systemctl enable --now app", "Reload units and start/enable service"),
            CommandRef("systemctl --failed", "List all failed systemd units"),
        ),
        examples=(
            "systemctl --failed && ps aux --sort=-%cpu | head -n 8",
        ),
    ),
    # ---- Phase 2: Networking, Security & Ops ---------------------------
    LinuxChapter(
        id="networking-fundamentals",
        num=7,
        phase=2,
        phase_name="Phase 2: Networking, Security & Ops",
        title="Networking Fundamentals",
        summary="Inspect interfaces, IP addressing, routing tables, DNS resolution, and listening sockets.",
        topics=("ip addr & ip route", "TCP/IP & CIDR subnetting", "DNS (dig, /etc/hosts, resolv.conf)", "ss -tulpn", "ping & traceroute"),
        lab_id="linux-networking-ssh-troubleshoot",
        concepts=(
            ("Interfaces & Routing", "`ip -br a` lists interfaces and IPs cleanly; `ip route` displays the default gateway and subnet routes."),
            ("DNS Resolution Path", "Linux resolves hostnames via `/etc/hosts` first and then DNS servers in `/etc/resolv.conf`. Test with `getent hosts <name>` or `dig +short`."),
            ("Listening Sockets & Bind Address", "`ss -tulpn` reveals every open TCP/UDP port and its process. A service bound to `127.0.0.1` only accepts local requests; bind to `0.0.0.0` for network access."),
        ),
        commands=(
            CommandRef("ip -br a && ip route", "Show network interfaces, IPs, and default gateway"),
            CommandRef("ss -tulpn", "List all listening TCP/UDP sockets and owning processes"),
            CommandRef("getent hosts api.internal", "Resolve hostname via OS resolver (/etc/hosts + DNS)"),
            CommandRef("dig +short example.com", "Query DNS directly"),
            CommandRef("curl -sv --max-time 3 http://127.0.0.1:8080/", "Trace TCP connect, HTTP headers, and status code"),
        ),
        examples=(
            "ip -br a && ip route",
            "ss -tulpn",
        ),
    ),
    LinuxChapter(
        id="boot-kernel-init",
        num=8,
        phase=2,
        phase_name="Phase 2: Networking, Security & Ops",
        title="Boot Process & Kernel Initialization",
        summary="Understand the Linux boot chain from UEFI and GRUB to kernel initramfs and systemd, and read kernel logs.",
        topics=("UEFI -> GRUB -> Kernel -> systemd", "dmesg kernel logs", "GRUB (/etc/default/grub)", "systemd-analyze"),
        lab_id="linux-service-rescue",
        concepts=(
            ("Boot Sequence", "Firmware (BIOS/UEFI) -> GRUB bootloader -> Linux kernel (`vmlinuz`) + `initramfs` -> root `/` mount -> PID 1 (`systemd`) -> default target (`multi-user.target`)."),
            ("Kernel & Boot Diagnostics", "`dmesg -T --level=err,warn` surfaces hardware, disk, and OOM killer errors. `systemd-analyze blame` pinpoints slow boot services."),
            ("Safe GRUB Edits", "Edit `/etc/default/grub` and regenerate with `sudo update-grub` — never hand-edit `/boot/grub/grub.cfg`."),
        ),
        commands=(
            CommandRef("uname -a", "Show kernel version and CPU architecture"),
            CommandRef("dmesg -T --level=err,warn | tail -n 20", "Read timestamped kernel warnings and errors"),
            CommandRef("systemd-analyze && systemd-analyze blame | head", "Measure boot time and slowest units"),
            CommandRef("systemctl get-default", "Show default systemd boot target"),
        ),
        examples=(
            "uname -a && systemd-analyze && systemctl get-default",
        ),
    ),
    LinuxChapter(
        id="logs-monitoring",
        num=9,
        phase=2,
        phase_name="Phase 2: Networking, Security & Ops",
        title="Log Management & System Monitoring",
        summary="Inspect /var/log and journald, configure logrotate, and run rapid CPU, memory, and disk health checks.",
        topics=("/var/log/ & journalctl", "logrotate", "uptime & load average", "free -h & vmstat", "du -sh / disk hogs"),
        lab_id="sre-incident-response",
        concepts=(
            ("journalctl & /var/log", "Use `journalctl -u <service> --since '15 min ago'` for systemd services and `/var/log/auth.log` or `/var/log/nginx/` for daemon logs."),
            ("Preventing Disk Exhaustion", "Unbounded logs crash production servers. Configure `/etc/logrotate.d/` for rotation and compression, and reclaim space safely on open files with `sudo truncate -s 0 <logfile>` (rather than `rm`, which doesn't free space until the process closes the handle)."),
            ("Reading Memory Correctly", "In `free -h`, check `available` (not `free`) — Linux caches disk reads in unused RAM and releases it on demand."),
        ),
        commands=(
            CommandRef("journalctl -u ssh -n 25 --no-pager", "Read the last 25 log entries for SSH"),
            CommandRef("uptime && free -h && df -h /", "60-second CPU load, RAM, and disk check"),
            CommandRef("du -sh /var/log/* 2>/dev/null | sort -h | tail", "Find largest log files"),
            CommandRef("sudo truncate -s 0 /var/log/app.log", "Safely zero out a bloated log file in place"),
        ),
        examples=(
            "uptime; free -h; df -h /",
            "du -sh /var/log/* 2>/dev/null | sort -h | tail -n 10",
        ),
    ),
    LinuxChapter(
        id="security-hardening",
        num=10,
        phase=2,
        phase_name="Phase 2: Networking, Security & Ops",
        title="Security & System Hardening",
        summary="Lock down hosts with firewalls (ufw/iptables), key-only SSH authentication, least privilege, and MAC (AppArmor/SELinux).",
        topics=("ufw / firewalld / iptables", "SSH key auth & sshd_config", "Disabling root login", "AppArmor / SELinux", "Least privilege"),
        lab_id="linux-networking-ssh-troubleshoot",
        concepts=(
            ("Firewall-First Discipline", "Set `default deny incoming`, explicitly allow SSH (`22/tcp`) BEFORE enabling `ufw`, and open only the exact service ports needed."),
            ("SSH Hardening", "Use Ed25519 keys (`ssh-keygen -t ed25519`), disable password & root login in `/etc/ssh/sshd_config`, and always validate with `sudo sshd -t` before reloading SSH."),
            ("Mandatory Access Control", "Ubuntu ships with AppArmor (`aa-status`); RHEL ships with SELinux (`getenforce`). Both confine processes even if an attacker exploits a service."),
        ),
        commands=(
            CommandRef("sudo ufw status verbose", "Inspect active firewall rules and default policies"),
            CommandRef("sudo ufw allow 8085/tcp", "Allow inbound TCP traffic on port 8085"),
            CommandRef("ssh-keygen -t ed25519 -N '' -f ~/.ssh/id_ed25519", "Generate an Ed25519 SSH key pair"),
            CommandRef("sudo sshd -t", "Validate SSH daemon config before restarting"),
            CommandRef("sudo aa-status 2>/dev/null || getenforce 2>/dev/null", "Check AppArmor or SELinux status"),
        ),
        examples=(
            "sudo ufw status verbose && sudo sshd -t",
        ),
    ),
    LinuxChapter(
        id="backup-recovery",
        num=11,
        phase=2,
        phase_name="Phase 2: Networking, Security & Ops",
        title="Backup, Recovery & Maintenance",
        summary="Build reliable backup workflows with tar and rsync, verify archive integrity, and practice clean restores.",
        topics=("tar & gzip archives", "rsync incremental sync", "scp & sftp", "Restore verification", "dd & snapshots"),
        lab_id="linux-networking-ssh-troubleshoot",
        concepts=(
            ("Untested Backups Aren't Backups", "Always verify archives with `tar -tzf backup.tar.gz` and periodically test restoring into `/tmp`."),
            ("Incremental Sync with rsync", "`rsync -avz` transfers only changed data, preserves permissions/timestamps, and works both locally and over SSH."),
            ("3-2-1 Rule & Snapshots", "Keep 3 copies on 2 media types with 1 offsite. Remember VM snapshots are great for quick rollbacks, not a substitute for real backups."),
        ),
        commands=(
            CommandRef("tar -czf backup.tar.gz /etc/nginx", "Create a compressed tar archive"),
            CommandRef("tar -tzf backup.tar.gz", "Verify contents of an archive without extracting"),
            CommandRef("rsync -av ~/sync-src/ ~/sync-dst/", "Incrementally sync two directories"),
            CommandRef("scp backup.tar.gz user@host:/backups/", "Copy a backup archive over SSH"),
        ),
        examples=(
            "tar -czf /tmp/hosts-backup.tar.gz /etc/hosts && tar -tzf /tmp/hosts-backup.tar.gz",
        ),
    ),
    # ---- Phase 3: Automation & Troubleshooting -------------------------
    LinuxChapter(
        id="shell-scripting-automation",
        num=12,
        phase=3,
        phase_name="Phase 3: Automation & Troubleshooting",
        title="Shell Scripting & Automation",
        summary="Write defensive Bash scripts, process logs with grep/sed/awk, and schedule recurring jobs with cron.",
        topics=("Bash strict mode (set -euo pipefail)", "Variables, loops & conditionals", "grep, sed, awk, jq", "crontab & systemd timers", "bash -n / bash -x"),
        lab_id="automation-log-watchdog",
        concepts=(
            ("Strict Mode & Quoting", "Begin every script with `#!/usr/bin/env bash` and `set -euo pipefail`. Always double-quote variables (`\"$path\"`) and validate syntax with `bash -n`."),
            ("Text Processing Pipelines", "Combine `grep` (filter), `awk` (columns/counts), `sed` (replace), `sort | uniq -c` (frequency), and `jq` (JSON) to automate ops reporting."),
            ("Cron Scheduling", "Cron fields are `min hour dom month dow command`. Always use absolute paths inside cron jobs because cron runs with a minimal `$PATH`."),
        ),
        commands=(
            CommandRef("bash -n script.sh && bash -x script.sh", "Syntax-check and trace-execute a Bash script"),
            CommandRef("grep -c 'ERROR' server.log", "Count lines matching a pattern"),
            CommandRef("awk '$4 ~ /^5/' access.log | wc -l", "Count HTTP 5xx lines using column 4"),
            CommandRef("crontab -l", "List scheduled cron jobs for the current user"),
        ),
        examples=(
            "for f in /etc/hosts /etc/resolv.conf; do [[ -f \"$f\" ]] && echo \"OK: $f\"; done",
        ),
    ),
    LinuxChapter(
        id="troubleshooting-incidents",
        num=13,
        phase=3,
        phase_name="Phase 3: Automation & Troubleshooting",
        title="Troubleshooting & Incident Resolution",
        summary="Apply a repeatable sysadmin triage methodology to fix broken services, 502 gateways, network loss, and disk exhaustion.",
        topics=("Service outage triage", "Network & 502 debugging", "Disk & inode recovery", "Packet capture (tcpdump)", "Blameless postmortems"),
        lab_id="sre-incident-response",
        concepts=(
            ("Repeatable Triage Order", "1. Reproduce the symptom (`curl -sv`). 2. Check service & logs (`systemctl status`, `journalctl`). 3. Check sockets & firewall (`ss -tulpn`, `ufw status`). 4. Check resources (`df -h`, `df -i`, `free -h`, `top`)."),
            ("Stop the Bleeding First", "During a live SEV-1 incident, stabilize customer traffic and stop runaway resource consumers first — then collect evidence and write a blameless postmortem with preventative action items."),
            ("Packet-Level Proof", "When logs are silent, `sudo tcpdump -i any -nn port 8080 -c 10` proves whether traffic is reaching the host or being dropped."),
        ),
        commands=(
            CommandRef("curl -i --max-time 3 http://127.0.0.1:8089/", "Reproduce HTTP status and headers"),
            CommandRef("ss -tulpn && sudo ufw status", "Verify listening ports and firewall rules"),
            CommandRef("df -h && df -i && free -h", "Check disk, inode, and memory exhaustion"),
            CommandRef("sudo tcpdump -i any -nn port 80 -c 10", "Inspect live network packets"),
        ),
        examples=(
            "ss -tulpn && df -h / && free -h",
        ),
    ),
)

LINUX_BY_ID: dict[str, LinuxChapter] = {c.id: c for c in LINUX_CHAPTERS}
