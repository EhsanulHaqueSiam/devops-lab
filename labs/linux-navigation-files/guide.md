# Linux files, permissions, symlinks, tar and text processing

Prepare release `v2` in `~/ops`. This exercise covers file and text tasks from [the Linux roadmap](https://roadmap.sh/linux).

## Goal

1. Set `~/ops/secret.key` to mode `600` so only its owner can read and write it.
2. Make `~/ops/run.sh` executable.
3. Point the symlink `~/ops/current` to `~/ops/releases/v2`.
4. Create `~/ops/backup.tar.gz`. Include the `releases/v2` directory and its `app.conf` file.
5. Count how many lines in `~/ops/server.log` contain `ERROR` and write that number into `~/ops/error_count.txt`.

## Steps

```bash
cd ~/ops
ls -la
chmod 600 secret.key
chmod +x run.sh
ln -sfn ~/ops/releases/v2 ~/ops/current
tar -czf ~/ops/backup.tar.gz -C ~/ops/releases v2
grep -c 'ERROR' ~/ops/server.log > ~/ops/error_count.txt
```

Press **Check my work** when ready.
