# Linux users, groups, ACLs, processes and swap storage

Give the deployment account access to shared files and recover resources on the VM. These tasks follow [the Linux roadmap](https://roadmap.sh/linux).

## Goal

1. Create the `ops` group and the `deployer` user. Add `deployer` to `ops`.
2. Use an access control list (ACL) to grant `deployer` `rwx` permissions on `/srv/releases`.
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
