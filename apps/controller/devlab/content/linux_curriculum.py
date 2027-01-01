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
    (1, "Phase 1: Linux administration basics"),
    (2, "Phase 2: Networking, security and operations"),
    (3, "Phase 3: Automation and troubleshooting"),
)

LINUX_CHAPTERS: tuple[LinuxChapter, ...] = (
    LinuxChapter(
        id="shell-cli-basics",
        num=1,
        phase=1,
        phase_name="Phase 1: Linux administration basics",
        title="Shell and command line basics",
        summary="Navigate directories, manage files and read manual pages. Redirect output to a file or another command.",
        topics=("ls, cd, pwd", "cp, mv, mkdir, rm", "FHS (/etc, /var, /opt)", "man & --help", "PATH & Redirects (>, >>, |)"),
        lab_id="linux-navigation-files",
        concepts=(
            ("Linux directories", "Paths start at `/`. Look in `/etc` for configuration, `/var` for logs and state, `/home` for user files, `/opt` for third-party software and `/tmp` for temporary files."),
            ("Command lookup and redirection", "The shell searches `$PATH` for executables. Check what it finds with `command -v`. Use `>` to overwrite a file, `>>` to append and `2>&1` to merge standard error into standard output. A pipe (`|`) sends output to the next command."),
            ("Editing files in Nano and Vim", "In `nano`, press `Ctrl+O` to save and `Ctrl+X` to exit. In `vim`, press `i` to type and `Esc` to return to normal mode. Use `:wq` to save and quit or `:q!` to discard changes."),
        ),
        commands=(
            CommandRef("pwd && ls -lah", "Show current path and list all files with sizes and modes"),
            CommandRef("mkdir -p a/b/c", "Create nested directories"),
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
        phase_name="Phase 1: Linux administration basics",
        title="File permissions and ownership",
        summary="Set file permissions with numbers or symbols. Check ownership, special permission bits, symbolic links and access control lists.",
        topics=("chmod (octal & symbolic)", "chown & chgrp", "SUID, SGID, Sticky Bit", "Soft & Hard Links (ln -s)", "umask"),
        lab_id="linux-navigation-files",
        concepts=(
            ("Numeric permissions", "Each digit sets permissions for the owner, group or others. Add 4 for read, 2 for write and 1 for execute. Common modes include `0644` for configuration files, `0755` for scripts and directories, and `0600` for private keys."),
            ("Special permission bits", "The setuid bit (`4xxx`) lets an executable such as `passwd` run with its owner's privileges. Setgid (`2xxx`) on a directory makes new files inherit the directory's group. The sticky bit (`1xxx`) restricts who can delete files in a shared directory such as `/tmp`."),
            ("Symbolic and hard links", "A symbolic link points to a path. Use `ln -sfn target link` to point `current` at `releases/v2` or to enable an nginx site. A hard link gives the same file another name."),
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
        phase_name="Phase 1: Linux administration basics",
        title="Users and groups",
        summary="Create user and service accounts. Control access through group membership, sudo rules and access control lists.",
        topics=("useradd, usermod, userdel", "groupadd & /etc/group", "passwd & chage", "sudoers & visudo", "ACLs (getfacl, setfacl)"),
        lab_id="linux-users-processes-storage",
        concepts=(
            ("Supplementary groups", "Use `usermod -aG group user` to add a group. Without `-a`, the new list replaces existing supplementary groups. The user could lose `sudo` access."),
            ("Service accounts and sudo", "Give a daemon a non-login account with `useradd -r -s /usr/sbin/nologin app`. Use `visudo` to check syntax when editing sudo rules, including files in `/etc/sudoers.d/`."),
            ("POSIX access control lists", "Use `setfacl -m u:deployer:rwx /srv/releases` to give `deployer` access to a shared directory without changing its owner."),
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
        phase_name="Phase 1: Linux administration basics",
        title="Package management",
        summary="Install and inspect packages with apt and dpkg on Debian or Ubuntu, or dnf and rpm on RHEL or Rocky Linux.",
        topics=("apt update/install/remove", "dpkg -L / dpkg -S", "Repositories & GPG keys", "dnf / rpm equivalents"),
        lab_id="linux-navigation-files",
        concepts=(
            ("Package formats", "Debian and Ubuntu use `apt` and `dpkg` for `.deb` packages. Refresh the index with `apt-get update` before installing. RHEL and Rocky Linux use `dnf` and `rpm` for `.rpm` packages."),
            ("Unattended installation", "In Debian-based provisioning scripts, set `DEBIAN_FRONTEND=noninteractive` and use `-y` to avoid prompts. In a Dockerfile, clear `/var/lib/apt/lists/*` in the same layer to reduce image size."),
            ("Which package owns a file?", "Run `dpkg -S /path/to/binary` to find the package that installed a file. Use `apt-cache policy <pkg>` to check available versions and their repositories."),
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
        phase_name="Phase 1: Linux administration basics",
        title="Storage, filesystems, swap and LVM",
        summary="Inspect disks, format filesystems and configure mounts that survive a reboot. Set up swap and explore logical volumes.",
        topics=("lsblk & blkid", "ext4 / XFS & inodes", "mount / umount & /etc/fstab", "Swap files", "LVM (PV, VG, LV)"),
        lab_id="linux-users-processes-storage",
        concepts=(
            ("Persistent mounts", "Find device identifiers with `lsblk -f`. Use `UUID=` in `/etc/fstab` so the mount still works if the device name changes. Check your edits with `sudo mount -a` before rebooting."),
            ("Swap space", "Swap gives a small VM extra room during a memory spike. Allocate a file with `fallocate`, restrict it with `chmod 600`, format it with `mkswap` and activate it with `swapon`."),
            ("Logical Volume Manager (LVM)", "LVM combines physical volumes into a volume group. Allocate logical volumes from that group and resize them as storage needs change."),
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
        phase_name="Phase 1: Linux administration basics",
        title="Processes and systemd services",
        summary="Send signals to processes. Write a systemd unit, enable it at boot and diagnose startup failures.",
        topics=("ps, pgrep, top, htop", "Signals (SIGTERM, SIGKILL, SIGHUP)", "nice & renice", "systemd .service units", "systemctl & targets"),
        lab_id="linux-service-rescue",
        concepts=(
            ("Process signals", "Send `SIGTERM` with `kill PID` to let a process shut down. Use `SIGKILL` with `kill -9 PID` only as a last resort. Some daemons reload their configuration on `SIGHUP`."),
            ("Editing a systemd unit", "Put custom units in `/etc/systemd/system/<name>.service`. After an edit, run `sudo systemctl daemon-reload` before `restart` or `enable --now`."),
            ("Failed services", "Run `systemctl --failed` to list failed units. Use `systemctl status <svc>` to see the exit code and recent log entries."),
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
    LinuxChapter(
        id="networking-fundamentals",
        num=7,
        phase=2,
        phase_name="Phase 2: Networking, security and operations",
        title="Networking basics",
        summary="Check interface addresses and routes. Look up a hostname and find out which process listens on a port.",
        topics=("ip addr & ip route", "TCP/IP & CIDR subnetting", "DNS (dig, /etc/hosts, resolv.conf)", "ss -tulpn", "ping & traceroute"),
        lab_id="linux-networking-ssh-troubleshoot",
        concepts=(
            ("Interfaces and routes", "Run `ip -br a` to list interfaces and addresses. Use `ip route` to find the default gateway and subnet routes."),
            ("Hostname resolution", "Check the system lookup with `getent hosts <name>`. The lookup order depends on `/etc/nsswitch.conf` and can include `/etc/hosts` and DNS. Check the DNS servers in `/etc/resolv.conf` and use `dig +short` for a DNS query."),
            ("Listening addresses", "Run `ss -tulpn` to inspect TCP and UDP sockets. A service bound to `127.0.0.1` accepts local connections only. Binding to `0.0.0.0` makes it listen on all IPv4 interfaces."),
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
        phase_name="Phase 2: Networking, security and operations",
        title="Boot and kernel startup",
        summary="Follow the boot sequence through the firmware, GRUB, the kernel and systemd. Read the boot logs to find delays.",
        topics=("UEFI, GRUB, the kernel and systemd", "dmesg kernel logs", "GRUB (/etc/default/grub)", "systemd-analyze"),
        lab_id="linux-service-rescue",
        concepts=(
            ("Boot sequence", "The firmware starts GRUB, which loads the kernel (`vmlinuz`) and `initramfs`. Once the root filesystem is mounted, `systemd` runs as process 1 and starts the default target, often `multi-user.target`."),
            ("Boot diagnostics", "Run `dmesg -T --level=err,warn` to find hardware, disk and memory errors. Use `systemd-analyze blame` to see how long each unit took to start."),
            ("Editing GRUB", "On Ubuntu, edit `/etc/default/grub` and run `sudo update-grub`. Never edit the generated `/boot/grub/grub.cfg` directly."),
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
        phase_name="Phase 2: Networking, security and operations",
        title="Logs and system monitoring",
        summary="Read the system journal and files in /var/log. Configure log rotation and check CPU, memory and disk usage.",
        topics=("/var/log/ & journalctl", "logrotate", "uptime & load average", "free -h & vmstat", "du -sh / disk hogs"),
        lab_id="sre-incident-response",
        concepts=(
            ("Service logs", "Use `journalctl -u <service> --since '15 min ago'` for a systemd service. Check `/var/log/auth.log` for sign-in events and `/var/log/nginx/` for web requests and errors."),
            ("Log rotation", "Configure rotation and compression in `/etc/logrotate.d/`. Removing a log with `rm` may leave disk space in use until the writer closes it. In the lab, `sudo truncate -s 0 <logfile>` empties an open log. Save any evidence you need first."),
            ("Available memory", "In `free -h`, read the `available` column to estimate how much memory applications can use. The `free` column excludes memory Linux can reclaim from disk caches."),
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
        phase_name="Phase 2: Networking, security and operations",
        title="System security",
        summary="Limit network access with a firewall. Set up SSH keys and restrict service permissions with AppArmor or SELinux.",
        topics=("ufw / firewalld / iptables", "SSH key auth & sshd_config", "Disabling root login", "AppArmor / SELinux", "Least privilege"),
        lab_id="linux-networking-ssh-troubleshoot",
        concepts=(
            ("Firewall rules", "Set `default deny incoming` and allow SSH on `22/tcp` before enabling `ufw`. Open only the ports your services need."),
            ("SSH access", "Create an Ed25519 key pair with `ssh-keygen -t ed25519` and confirm you can log in with it. Disable password authentication and root login in `/etc/ssh/sshd_config`. Run `sudo sshd -t` before reloading SSH."),
            ("Mandatory access control", "Check AppArmor on Ubuntu with `aa-status` or SELinux on RHEL with `getenforce`. These policies limit which resources a process can access."),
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
        phase_name="Phase 2: Networking, security and operations",
        title="Backup, recovery and maintenance",
        summary="Back up files with tar and rsync. Check the archive contents and restore files to a separate directory.",
        topics=("tar & gzip archives", "rsync incremental sync", "scp & sftp", "Restore verification", "dd & snapshots"),
        lab_id="linux-networking-ssh-troubleshoot",
        concepts=(
            ("Checking a backup", "List the archive contents with `tar -tzf backup.tar.gz`. Periodically restore files to a separate directory in `/tmp` and verify their contents."),
            ("Incremental copies with rsync", "Use `rsync -avz` to copy changes locally or over SSH while preserving permissions and timestamps."),
            ("Backup copies and snapshots", "Keep three copies on two types of media, with one copy offsite. A VM snapshot lets you roll back changes, but you still need a separate backup if the host fails."),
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
    LinuxChapter(
        id="shell-scripting-automation",
        num=12,
        phase=3,
        phase_name="Phase 3: Automation and troubleshooting",
        title="Shell scripts and automation",
        summary="Handle errors in Bash, extract log fields with grep, sed and awk, and run reports on a schedule with cron.",
        topics=("Bash strict mode (set -euo pipefail)", "Variables, loops & conditionals", "grep, sed, awk, jq", "crontab & systemd timers", "bash -n / bash -x"),
        lab_id="automation-log-watchdog",
        concepts=(
            ("Bash options and quoting", "Start a Bash script with `#!/usr/bin/env bash`. Use `set -euo pipefail` to catch common failures and unset variables. Quote variable expansions such as `\"$path\"`. Check syntax with `bash -n`."),
            ("Log reports", "Filter lines with `grep`, select fields with `awk` and replace text with `sed`. Count repeated values with `sort | uniq -c` and process JSON with `jq`."),
            ("Cron schedules", "Cron entries use `min hour dom month dow command`. Use absolute paths because cron jobs usually have a limited `$PATH`."),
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
        phase_name="Phase 3: Automation and troubleshooting",
        title="Troubleshooting and incident response",
        summary="Diagnose a failed service, a 502 response, a lost network connection or a full disk. Check that users can reach the service again.",
        topics=("Service outage triage", "Network & 502 debugging", "Disk & inode recovery", "Packet capture (tcpdump)", "Blameless postmortems"),
        lab_id="sre-incident-response",
        concepts=(
            ("Troubleshooting order", "Reproduce the problem with `curl -sv`. Check the service and logs with `systemctl status` and `journalctl`. Inspect sockets and firewall rules with `ss -tulpn` and `ufw status`. Check disk, memory and CPU usage with `df -h`, `df -i`, `free -h` and `top`."),
            ("Restoring service", "In a severity 1 incident, restore traffic and stop processes that consume too many resources. Preserve evidence for the postmortem. Explain what happened and which changes could prevent a repeat."),
            ("Checking network traffic", "If the logs show no requests, run `sudo tcpdump -i any -nn port 8080 -c 10` on the lab VM. Look for packets reaching port 8080."),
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
