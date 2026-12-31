# Fix a broken Docker Compose app

A teammate "deployed" a small web app with Docker Compose and went on holiday. It doesn't work. Your job is to make it work **without changing the application code**. Only change the Compose setup.

## The app

```text
 you ──► web (nginx, :80) ──► api (Python, :5000) ──► redis (:6379)
```

- **web**: nginx reverse proxy. It should be published on port **8080** of the VM.
- **api**: a tiny Python service that counts hits in Redis.
- **redis**: stores the counter.

Everything lives in `~/app`:

```text
~/app
├── docker-compose.yml
├── nginx/default.conf
└── api/app.py
```

## Goal

From inside the VM, this command should return JSON with a `hits` counter that goes up every time you run it:

```bash
curl -s http://localhost:8080/
# {"message": "Hello from the DevOps Lab!", "hits": 3}
```

From your host browser, the same app is at http://localhost:18080/ (Vagrant forwards the port).

## Steps

1. Open the terminal on the right (it's an SSH session into the lab VM) and look around:

   ```bash
   cd ~/app
   docker compose ps
   docker compose logs --tail 20
   cat docker-compose.yml
   ```

2. Try the app and read the errors carefully:

   ```bash
   curl -sv http://localhost:8080/
   ```

3. Fix the faults one at a time. After each change, apply it:

   ```bash
   docker compose up -d
   ```

4. Press **Check** at any time. Each failed check comes with a hint.

> There are **three** faults. All of them are in `docker-compose.yml`.

## Useful commands

| Command | What it tells you |
|---|---|
| `docker compose ps` | Which containers are running and which ports are published |
| `docker compose logs <service>` | A service's output and errors |
| `docker compose exec web sh` | A shell inside a running container |
| `docker compose exec web wget -qO- http://api:5000/health` | Whether one container can reach another |
| `docker compose config` | The final config after Compose parsed your file |

## What you'll learn

- How `ports: "HOST:CONTAINER"` publishing works
- Why a server bound to `127.0.0.1` can't be reached from another container
- How Compose service names act as DNS names on the project network

## Stuck?

- Press **Reset** to put the VM back to its starting state.
- Read the hints that **Check** gives you. They point at each fault in turn.
