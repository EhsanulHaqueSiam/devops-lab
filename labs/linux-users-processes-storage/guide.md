# Linux users, groups, ACLs, processes and swap storage

Practice Linux user management, ACLs, process signals, and swap storage from **roadmap.sh/linux**.

## Goal

1. Create group `ops` and user `deployer` (member of `ops`).
2. Grant `deployer` `rwx` ACL permissions on `/srv/releases`.
3. Find and terminate the running `rogue-worker.sh` background process.
4. Allocate, format, and enable a 256 MB swap file at `/swapfile-lab`.

## Steps

```bash
sudo groupadd -f ops
sudo useradd -m -s /bin/bash -G ops deployer
sudo setfacl -m u:deployer:rwx /srv/releases
pgrep -af rogue-worker
sudo pkill -f rogue-worker.sh
sudo fallocate -l 256M /swapfile-lab
sudo chmod 600 /swapfile-lab
sudo mkswap /swapfile-lab
sudo swapon /swapfile-lab
swapon --show
```

Press **Check my work** when ready.
