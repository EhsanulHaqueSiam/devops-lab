# Linux networking, DNS, SSH keys, rsync and firewall troubleshooting

Practice Linux networking, `/etc/hosts`, SSH key/config setup, `rsync`, and `ufw` from **roadmap.sh/linux**.

## Goal

1. Map `api.internal` to `127.0.0.1` in `/etc/hosts`.
2. Generate an Ed25519 SSH key pair at `~/.ssh/id_ed25519`.
3. Add a `Host localbox` entry in `~/.ssh/config` pointing to `127.0.0.1`.
4. Sync `~/sync-src/` to `~/sync-dst/` using `rsync`.
5. Allow inbound `8085/tcp` in `ufw`.

## Steps

```bash
echo '127.0.0.1 api.internal' | sudo tee -a /etc/hosts
getent hosts api.internal
ssh-keygen -t ed25519 -N '' -f ~/.ssh/id_ed25519
cat > ~/.ssh/config <<'EOF'
Host localbox
  HostName 127.0.0.1
  User vagrant
  IdentityFile ~/.ssh/id_ed25519
EOF
chmod 600 ~/.ssh/config
rsync -av ~/sync-src/ ~/sync-dst/
sudo ufw allow 8085/tcp
sudo ufw status
```

Press **Check my work** when ready.
