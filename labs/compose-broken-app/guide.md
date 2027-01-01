# Fix a broken Docker Compose app

The hit counter is down. All three faults are in `~/app/docker-compose.yml`. Fix that file and leave the application code unchanged.

## The services

- `web` runs nginx. Publish its HTTP port on port 8080 of the VM.
- `api` runs the Python service that increments the counter.
- `redis` stores the count between requests.

You can find the files in `~/app`:

```text
~/app
├── docker-compose.yml
├── nginx/default.conf
└── api/app.py
```

## Goal

Run this command twice inside the VM. The second response should show a higher `hits` count:

```bash
curl -s http://localhost:8080/
# {"message": "Hello from the DevOps Lab!", "hits": 3}
```

Vagrant forwards port 8080 to your computer. Open http://localhost:18080/ in your browser.

## Steps

1. Open **Terminal**. It connects to the lab VM over SSH. Inspect the containers, logs and configuration:

   ```bash
   cd ~/app
   docker compose ps
   docker compose logs --tail 20
   cat docker-compose.yml
   ```

2. Send a request and check where it fails:

   ```bash
   curl -sv http://localhost:8080/
   ```

3. Fix one fault at a time. Apply each change with this command:

   ```bash
   docker compose up -d
   ```

4. Press **Check my work** to see which connections still fail.

## Useful commands

| Command | What it tells you |
|---|---|
| `docker compose ps` | Which containers are running and which ports are published |
| `docker compose logs <service>` | A service's output and errors |
| `docker compose exec web sh` | Whether you can open a shell inside the web container |
| `docker compose exec web wget -qO- http://api:5000/health` | Whether one container can reach another |
| `docker compose config` | The configuration Compose will use |

## What you'll learn

- Read a `HOST:CONTAINER` port mapping.
- Explain why a service bound to `127.0.0.1` cannot accept connections from another container.
- Use Compose service names to reach containers on the project network.

## If you get stuck

Open **Checks** and read the hint for the first failure. To start over, choose **Reset lab**. This discards your edits inside the VM.
