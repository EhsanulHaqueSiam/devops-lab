# Build an automated log watchdog with Bash and Python

The web app records each request in `/var/log/webapp/access.log`. Write a script that counts all requests and HTTP `5xx` errors. Schedule it with `cron` to write a JSON report every five minutes.

## Log format

Each line has five fields separated by spaces:

```text
2026-10-01T10:00:09Z POST /api/checkout 502 1201ms
```

The fourth field is the HTTP status code. In this example, `502` counts as a server error.

## Goal

1. Write `/home/vagrant/bin/log-report` in Python 3 or Bash and make it executable.
2. Each run must write `/home/vagrant/report.json` in this format:

   ```json
   {
     "total_requests": 10,
     "server_errors": 4
   }
   ```

   Calculate both values from `/var/log/webapp/access.log`. The numbers above are examples.

3. Schedule it in the `vagrant` user's crontab to run every five minutes:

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

5. Press **Check my work** to validate your script and cron entry.

## What you'll learn

- Count requests and HTTP errors with Python or Bash tools such as `awk` and `jq`.
- Use a shebang and file permissions to make a script executable.
- Schedule recurring reports with `crontab`.
