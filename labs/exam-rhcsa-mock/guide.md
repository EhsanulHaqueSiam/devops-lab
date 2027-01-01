# RHCSA practice lab: users, SGID, swap, systemd and backups

Practice Linux administration on the lab VM. These independent tasks cover public RHCSA objectives.

## Tasks

1. Create the `sysadmins` group and the user `sarah`. Set the shell to `/bin/bash` and add `sysadmins` as a supplementary group. Give `sarah` passwordless sudo through `/etc/sudoers.d/sarah`. Set mode `0440` and check the file with `visudo -cf`.
2. Create `/srv/collab` with group `sysadmins` and mode `2770`. New files should inherit the directory's group.
3. Create a 256 MB swap file at `/swapfile-rhcsa`. Format it, activate it with `swapon` and add it to `/etc/fstab` so it stays active after reboot.
4. Create `/etc/systemd/system/rhcsa-web.service` to run `/usr/bin/python3 -m http.server 8095 --directory /srv/collab`. Enable and start the service. Allow `8095/tcp` in `ufw`.
5. Archive `/etc/hosts` as `/root/etc-hosts.tar.gz`.

Press **Check my work** when you finish.
