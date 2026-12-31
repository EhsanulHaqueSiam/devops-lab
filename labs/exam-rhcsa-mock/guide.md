# RHCSA Practice Lab (Mock Tasks)

*Independent practice tasks aligned with public RHCSA administration objectives.*

## Tasks

1. **Users & sudo:** Create group `sysadmins` and user `sarah` (shell `/bin/bash`, supplementary group `sysadmins`). Give `sarah` passwordless sudo via `/etc/sudoers.d/sarah` (mode `0440`, validated with `visudo -cf`).
2. **SGID Collaboration Folder:** Create `/srv/collab` owned by group `sysadmins` with mode `2770` so new files inherit the group.
3. **Persistent Swap:** Allocate a 256 MB swap file at `/swapfile-rhcsa`, format and activate it (`swapon`), and add it to `/etc/fstab` so it persists across reboots.
4. **Custom systemd Service + Firewall:** Create `/etc/systemd/system/rhcsa-web.service` running `/usr/bin/python3 -m http.server 8095 --directory /srv/collab`, enable and start it, and allow `8095/tcp` in `ufw`.
5. **Backup Archive:** Create `/root/etc-hosts.tar.gz` archiving `/etc/hosts`.

Press **Check my work** when all 5 tasks are complete.
