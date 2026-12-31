"""WebSocket <-> SSH PTY bridge for the in-browser terminal.

Client -> server messages are JSON text frames:
  {"type": "input", "data": "ls\\r"}   {"type": "resize", "cols": 120, "rows": 30}
Server -> client: raw terminal bytes as binary frames.
"""
from __future__ import annotations

import asyncio
import json

from fastapi import WebSocket, WebSocketDisconnect
from starlette.concurrency import run_in_threadpool

from .labs import Lab
from .runtime import Runtime


async def bridge(ws: WebSocket, lab: Lab, runtime: Runtime, cols: int = 100, rows: int = 30) -> None:
    await ws.accept()
    await ws.send_bytes(f"\x1b[90m[devlab] connecting to {lab.id}...\x1b[0m\r\n".encode())
    try:
        client, channel = await run_in_threadpool(runtime.open_shell, lab, cols, rows)
    except Exception as exc:
        await ws.send_bytes(f"\x1b[31m[devlab] cannot open a shell: {exc}\x1b[0m\r\n".encode())
        await ws.close(code=1011)
        return

    loop = asyncio.get_running_loop()

    async def vm_to_browser() -> None:
        while True:
            data = await loop.run_in_executor(None, channel.recv, 32768)
            if not data:  # shell exited
                break
            await ws.send_bytes(data)

    async def browser_to_vm() -> None:
        while True:
            message = json.loads(await ws.receive_text())
            if message.get("type") == "input":
                await run_in_threadpool(channel.sendall, message.get("data", "").encode())
            elif message.get("type") == "resize":
                channel.resize_pty(width=int(message.get("cols", cols)), height=int(message.get("rows", rows)))

    tasks = [asyncio.create_task(vm_to_browser()), asyncio.create_task(browser_to_vm())]
    try:
        done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        for task in pending:
            task.cancel()
        for task in done:
            exc = task.exception()
            if exc and not isinstance(exc, WebSocketDisconnect):
                raise exc
    except WebSocketDisconnect:
        pass
    finally:
        channel.close()
        client.close()
        try:
            await ws.send_bytes(b"\r\n\x1b[90m[devlab] session closed\x1b[0m\r\n")
            await ws.close()
        except Exception:
            pass
