"""Tiny hit-counter API. Standard library only, so no image build is needed."""
import json
import os
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REDIS_HOST = os.environ.get("REDIS_HOST", "redis")
REDIS_PORT = int(os.environ.get("REDIS_PORT", "6379"))
BIND_ADDR = os.environ.get("BIND_ADDR", "0.0.0.0")
PORT = int(os.environ.get("PORT", "5000"))


def redis_incr(key: str) -> int:
    """Send INCR using the raw Redis protocol (RESP)."""
    cmd = f"*2\r\n$4\r\nINCR\r\n${len(key)}\r\n{key}\r\n".encode()
    with socket.create_connection((REDIS_HOST, REDIS_PORT), timeout=2) as sock:
        sock.sendall(cmd)
        reply = sock.recv(64).decode()
    if not reply.startswith(":"):
        raise RuntimeError(f"unexpected reply from redis: {reply.strip()}")
    return int(reply[1:].strip())


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: dict) -> None:
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self) -> None:  # noqa: N802
        if self.path == "/health":
            self._send(200, {"status": "ok"})
            return
        try:
            hits = redis_incr("hits")
        except Exception as exc:  # report the failure instead of crashing
            self._send(500, {"error": f"cannot reach redis at {REDIS_HOST}:{REDIS_PORT}: {exc}"})
            return
        self._send(200, {"message": "Hello from the DevOps Lab!", "hits": hits})


if __name__ == "__main__":
    print(f"api listening on {BIND_ADDR}:{PORT}, redis at {REDIS_HOST}:{REDIS_PORT}")
    ThreadingHTTPServer((BIND_ADDR, PORT), Handler).serve_forever()
