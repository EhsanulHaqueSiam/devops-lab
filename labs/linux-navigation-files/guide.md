# Linux files, permissions, symlinks, tar and text processing

Practice the core Linux file and text skills from **roadmap.sh/linux** inside `~/ops`.

## Goal

1. Lock down `~/ops/secret.key` to mode `600`.
2. Make `~/ops/run.sh` executable.
3. Point the symlink `~/ops/current` to `~/ops/releases/v2`.
4. Create a gzip tar archive `~/ops/backup.tar.gz` containing `releases/v2` (`app.conf`).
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
