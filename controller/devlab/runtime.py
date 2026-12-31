"""Lab runtimes. The controller only talks to the `Runtime` interface, so a
libvirt or Multipass backend can be added later without touching the portal."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from .jobs import LogFn
from .labs import Lab

# Normalised machine states shown in the UI.
NOT_CREATED, RUNNING, STOPPED, SAVED, ABORTED, UNKNOWN = (
    "not_created", "running", "stopped", "saved", "aborted", "unknown")

_VBOX_STATE_MAP = {
    "running": RUNNING, "poweroff": STOPPED, "saved": SAVED, "aborted": ABORTED,
    "paused": RUNNING, "starting": RUNNING, "stopping": RUNNING, "restoring": RUNNING,
    "saving": RUNNING, "inaccessible": UNKNOWN,
}
_VAGRANT_STATE_MAP = {
    "running": RUNNING, "poweroff": STOPPED, "saved": SAVED, "aborted": ABORTED,
    "not_created": NOT_CREATED, "not created": NOT_CREATED,
}

_NO_WINDOW = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0


@dataclass
class ExecResult:
    exit_code: int
    stdout: str
    stderr: str


@dataclass
class SSHInfo:
    host: str
    port: int
    user: str
    key_file: str


class Runtime(Protocol):
    def state(self, lab: Lab) -> str: ...
    def start(self, lab: Lab, log: LogFn) -> None: ...
    def stop(self, lab: Lab, log: LogFn) -> None: ...
    def reset(self, lab: Lab, log: LogFn) -> None: ...
    def destroy(self, lab: Lab, log: LogFn) -> None: ...
    def exec(self, lab: Lab, command: str, timeout: int, upload: dict[str, bytes] | None = None) -> ExecResult: ...
    def open_shell(self, lab: Lab, cols: int, rows: int): ...


def find_vboxmanage() -> str | None:
    """VirtualBox's installer does not always add VBoxManage to PATH on Windows."""
    found = shutil.which("VBoxManage") or shutil.which("vboxmanage")
    if found:
        return found
    candidates = []
    if sys.platform == "win32":
        for base in (os.environ.get("VBOX_MSI_INSTALL_PATH"), os.environ.get("VBOX_INSTALL_PATH"),
                     r"C:\Program Files\Oracle\VirtualBox"):
            if base:
                candidates.append(Path(base) / "VBoxManage.exe")
    elif sys.platform == "darwin":
        candidates.append(Path("/Applications/VirtualBox.app/Contents/MacOS/VBoxManage"))
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return None


def run_capture(argv: list[str], cwd: Path | None = None, timeout: int = 60) -> subprocess.CompletedProcess:
    return subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                          encoding="utf-8", errors="replace", creationflags=_NO_WINDOW)


def run_streaming(argv: list[str], cwd: Path, log: LogFn, env: dict | None = None) -> int:
    log(f"$ {' '.join(argv)}")
    proc = subprocess.Popen(argv, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, encoding="utf-8", errors="replace", bufsize=1,
                            env={**os.environ, **(env or {})}, creationflags=_NO_WINDOW)
    assert proc.stdout is not None
    for line in proc.stdout:
        log(line)
    return proc.wait()


class VagrantRuntime:
    """Drives `vagrant` in each lab folder (VirtualBox provider)."""

    def __init__(self, vagrant_bin: str = "vagrant", clean_snapshot: str = "devlab-clean"):
        self.vagrant = vagrant_bin
        self.snapshot = clean_snapshot
        self._ssh_cache: dict[str, SSHInfo] = {}
        self._cache_lock = threading.Lock()

    # ---- helpers -------------------------------------------------------
    def _sanitize_box_meta(self, lab: Lab, log: LogFn) -> None:
        """Remove corrupt/NUL-filled box_meta so Vagrant falls back to Vagrantfile cleanly."""
        meta = lab.path / ".vagrant" / "machines" / "default" / "virtualbox" / "box_meta"
        if not meta.is_file():
            return
        try:
            json.loads(meta.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            log("[devlab] removing corrupt Vagrant box_meta file")
            meta.unlink(missing_ok=True)

    def _vagrant(self, lab: Lab, log: LogFn, *args: str) -> None:
        self._sanitize_box_meta(lab, log)
        code = run_streaming([self.vagrant, *args, "--no-color"], lab.path, log,
                             env={"VAGRANT_NO_COLOR": "1"})
        if code != 0:
            raise RuntimeError(f"vagrant {args[0]} exited with code {code}")

    def _machine_id(self, lab: Lab) -> str | None:
        id_file = lab.path / ".vagrant" / "machines" / "default" / "virtualbox" / "id"
        if id_file.is_file():
            value = id_file.read_text(encoding="utf-8").strip()
            return value or None
        return None

    def _forget_ssh(self, lab: Lab) -> None:
        with self._cache_lock:
            self._ssh_cache.pop(lab.id, None)

    # ---- state ---------------------------------------------------------
    def state(self, lab: Lab) -> str:
        machine_id = self._machine_id(lab)
        if machine_id is None:
            return NOT_CREATED
        vbox = find_vboxmanage()
        if vbox:  # fast path: VBoxManage answers in ~100 ms, vagrant takes seconds
            try:
                out = run_capture([vbox, "showvminfo", machine_id, "--machinereadable"], timeout=15)
            except subprocess.TimeoutExpired:
                return UNKNOWN
            if out.returncode != 0:
                return NOT_CREATED  # VM was deleted outside Vagrant
            for line in out.stdout.splitlines():
                if line.startswith("VMState="):
                    return _VBOX_STATE_MAP.get(line.split("=", 1)[1].strip('"'), UNKNOWN)
            return UNKNOWN
        try:
            out = run_capture([self.vagrant, "status", "--machine-readable"], cwd=lab.path, timeout=60)
        except subprocess.TimeoutExpired:
            return UNKNOWN
        for line in out.stdout.splitlines():
            parts = line.split(",")
            if len(parts) >= 4 and parts[2] == "state":
                return _VAGRANT_STATE_MAP.get(parts[3], UNKNOWN)
        return UNKNOWN

    def has_clean_snapshot(self, lab: Lab) -> bool:
        machine_id = self._machine_id(lab)
        vbox = find_vboxmanage()
        if machine_id and vbox:
            try:
                out = run_capture([vbox, "snapshot", machine_id, "list", "--machinereadable"], timeout=15)
                if out.returncode == 0:
                    return f'="{self.snapshot}"' in out.stdout
            except subprocess.TimeoutExpired:
                pass
        out = run_capture([self.vagrant, "snapshot", "list", "--machine-readable"], cwd=lab.path, timeout=60)
        return self.snapshot in re.split(r"[\s,]+", out.stdout)

    # ---- lifecycle -----------------------------------------------------
    def start(self, lab: Lab, log: LogFn) -> None:
        self._forget_ssh(lab)
        self._vagrant(lab, log, "up")
        if not self.has_clean_snapshot(lab):
            log(f"[devlab] saving snapshot '{self.snapshot}' so Reset can restore this starting point")
            self._vagrant(lab, log, "snapshot", "save", self.snapshot)
        log("[devlab] lab is ready")

    def stop(self, lab: Lab, log: LogFn) -> None:
        self._forget_ssh(lab)
        self._vagrant(lab, log, "halt")

    def reset(self, lab: Lab, log: LogFn) -> None:
        if self._machine_id(lab) is None:
            raise RuntimeError("the lab VM does not exist yet; press Start")
        self._forget_ssh(lab)
        if self.has_clean_snapshot(lab):
            self._vagrant(lab, log, "snapshot", "restore", self.snapshot, "--no-provision")
            log("[devlab] lab restored to its starting state")
            return
        log(f"[devlab] no '{self.snapshot}' snapshot found; re-provisioning VM to restore clean state")
        if self.state(lab) != RUNNING:
            self._vagrant(lab, log, "up", "--no-provision")
        self._vagrant(lab, log, "provision")
        log(f"[devlab] saving snapshot '{self.snapshot}' for instant future resets")
        self._vagrant(lab, log, "snapshot", "save", self.snapshot)
        log("[devlab] lab restored to its starting state")

    def destroy(self, lab: Lab, log: LogFn) -> None:
        self._forget_ssh(lab)
        self._vagrant(lab, log, "destroy", "-f")

    # ---- SSH -----------------------------------------------------------
    def ssh_info(self, lab: Lab) -> SSHInfo:
        with self._cache_lock:
            if lab.id in self._ssh_cache:
                return self._ssh_cache[lab.id]
        out = run_capture([self.vagrant, "ssh-config"], cwd=lab.path, timeout=60)
        if out.returncode != 0:
            raise RuntimeError("could not read SSH settings; is the lab running?")
        info = parse_ssh_config(out.stdout)
        with self._cache_lock:
            self._ssh_cache[lab.id] = info
        return info

    def _client(self, lab: Lab):
        import paramiko  # imported lazily so tests don't need it

        info = self.ssh_info(lab)
        client = paramiko.SSHClient()
        # Lab VMs are local, disposable and get new host keys on every rebuild.
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(info.host, port=info.port, username=info.user, key_filename=info.key_file,
                       timeout=10, allow_agent=False, look_for_keys=False)
        return client

    def exec(self, lab: Lab, command: str, timeout: int, upload: dict[str, bytes] | None = None) -> ExecResult:
        client = self._client(lab)
        try:
            if upload:
                with client.open_sftp() as sftp:
                    for remote_path, content in upload.items():
                        with sftp.file(remote_path, "wb") as fh:
                            fh.write(content)
            _, stdout, stderr = client.exec_command(command, timeout=timeout)
            out = stdout.read().decode("utf-8", "replace")
            err = stderr.read().decode("utf-8", "replace")
            return ExecResult(stdout.channel.recv_exit_status(), out, err)
        finally:
            client.close()

    def open_shell(self, lab: Lab, cols: int, rows: int):
        """Return (client, channel) for an interactive PTY session."""
        client = self._client(lab)
        channel = client.invoke_shell(term="xterm-256color", width=cols, height=rows)
        return client, channel


def parse_ssh_config(text: str) -> SSHInfo:
    values: dict[str, str] = {}
    for line in text.splitlines():
        parts = line.strip().split(None, 1)
        if len(parts) == 2 and parts[0] not in values:
            values[parts[0]] = parts[1].strip().strip('"')
    try:
        return SSHInfo(host=values["HostName"], port=int(values.get("Port", "22")),
                       user=values.get("User", "vagrant"), key_file=values["IdentityFile"])
    except KeyError as exc:
        raise RuntimeError(f"ssh-config output is missing {exc}") from exc
