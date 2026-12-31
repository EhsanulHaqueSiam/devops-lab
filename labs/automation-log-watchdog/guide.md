# Build an automated log watchdog with Bash and Python

Your team's web app writes access logs to `/var/log/webapp/access.log`. Operations wants a lightweight script that counts total requests and `5xx` server errors, writes a JSON summary, and runs automatically every 5 minutes via `cron`.

## Log format

Each line has 5 space-separated fields:

```text
2026-10-01T10:00:09Z POST /api/checkout 502 1201ms
```

Field 4 is the HTTP status code (`200`, `404`, `500`, `502`, `503`, etc.).

## Goal

1. Create an executable script at `/home/vagrant/bin/log-report` (using either Python 3 or Bash).
2. When executed, it must write `/home/vagrant/report.json` with this shape:

   ```json
   {
     "total_requests": 10,
     "server_errors": 4
   }
   ```

   *(Don't hardcode the numbers — parse `/var/log/webapp/access.log`!)*

3. Schedule it in the `vagrant` user's crontab to run every 5 minutes:

   ```cron
   */5 * * * * /home/vagrant/bin/log-report
   ```

## Steps

1. Inspect the log file:

   ```bash
   cat /var/log/webapp/access.log
   ```

2. Write `/home/vagrant/bin/log-report` and make it executable:

   ```bash
   chmod +x /home/vagrant/bin/log-report
   ```

3. Run it and verify the JSON output with `jq`:

   ```bash
   /home/vagrant/bin/log-report
   jq . /home/vagrant/report.json
   ```

4. Add the cron schedule and confirm it's installed:

   ```bash
   crontab -e
   crontab -l
   ```

5. Press **Check** to validate your script and cron entry.

## What you'll learn

- Parsing structured log files with Python or Bash (`awk` / `jq`)
- Writing clean, executable automation scripts with proper shebangs and permissions
- Scheduling recurring jobs with `crontab`
