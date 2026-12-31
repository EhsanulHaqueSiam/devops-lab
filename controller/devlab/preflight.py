"""Pre-flight checks: can this machine run the labs?"""
from __future__ import annotations

import os
import platform
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

from .runtime import find_vboxmanage, run_capture

OK, WARN, FAIL = "ok", "warn", "fail"
BASE_BOX = "bento/ubuntu-22.04"
MIN_VAGRANT = (2, 3)
MIN_VBOX = (7, 0)


@dataclass
class PreflightItem:
    name: str
    status: str
    detail: str
    fix: str = ""


def _version(text: str) -> tuple[int, ...]:
    match = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", text)
    return tuple(int(g) for g in match.groups() if g is not None) if match else ()


def check_os() -> PreflightItem:
    system, machine = platform.system(), platform.machine().lower()
    detail = f"{system} {platform.release()} ({machine})"
    if system == "Darwin" and machine in ("arm64", "aarch64"):
        return PreflightItem("Operating system", WARN, detail,
                             "VirtualBox on Apple silicon only runs ARM guests; lab boxes are x86_64 for now.")
    return PreflightItem("Operating system", OK, detail)


def check_memory() -> PreflightItem:
    import psutil

    mem = psutil.virtual_memory()
    total_gb, free_gb = mem.total / 2**30, mem.available / 2**30
    detail = f"{total_gb:.1f} GB total, {free_gb:.1f} GB available"
    if total_gb < 4:
        return PreflightItem("Memory", FAIL, detail, "Labs need at least 4 GB of RAM (8 GB recommended).")
    if total_gb < 8 or free_gb < 2.5:
        return PreflightItem("Memory", WARN, detail, "Close other apps; run one lab at a time.")
    return PreflightItem("Memory", OK, detail)


def check_cpu() -> PreflightItem:
    cores = os.cpu_count() or 1
    detail = f"{cores} logical CPUs"
    if cores < 2:
        return PreflightItem("CPU", FAIL, detail, "Labs need at least 2 CPU cores.")
    if cores < 4:
        return PreflightItem("CPU", WARN, detail, "Multi-VM labs will be slow with fewer than 4 cores.")
    return PreflightItem("CPU", OK, detail)


def check_disk(path: Path) -> PreflightItem:
    target = path if path.exists() else Path.home()
    free_gb = shutil.disk_usage(target).free / 2**30
    detail = f"{free_gb:.0f} GB free on {target.anchor or target}"
    if free_gb < 10:
        return PreflightItem("Disk space", FAIL, detail, "Free at least 10 GB (20 GB recommended).")
    if free_gb < 20:
        return PreflightItem("Disk space", WARN, detail, "20 GB free is recommended for several labs.")
    return PreflightItem("Disk space", OK, detail)


def check_vagrant(vagrant_bin: str) -> PreflightItem:
    if not shutil.which(vagrant_bin):
        return PreflightItem("Vagrant", FAIL, "not found on PATH",
                             "Install Vagrant from https://developer.hashicorp.com/vagrant/install")
    try:
        out = run_capture([vagrant_bin, "--version"], timeout=60)
    except subprocess.TimeoutExpired:
        return PreflightItem("Vagrant", WARN, "vagrant --version timed out")
    version = _version(out.stdout)
    detail = out.stdout.strip() or out.stderr.strip()
    if version and version[:2] < MIN_VAGRANT:
        return PreflightItem("Vagrant", WARN, detail, f"Upgrade to Vagrant {'.'.join(map(str, MIN_VAGRANT))} or newer.")
    return PreflightItem("Vagrant", OK, detail)


def check_virtualbox() -> PreflightItem:
    vbox = find_vboxmanage()
    if not vbox:
        return PreflightItem("VirtualBox", FAIL, "VBoxManage not found",
                             "Install VirtualBox 7 from https://www.virtualbox.org/wiki/Downloads")
    try:
        out = run_capture([vbox, "--version"], timeout=30)
    except subprocess.TimeoutExpired:
        return PreflightItem("VirtualBox", WARN, "VBoxManage --version timed out")
    raw = out.stdout.strip().splitlines()[-1] if out.stdout.strip() else out.stderr.strip()
    version = _version(raw)
    detail = f"{raw} ({vbox})"
    if version and version[:2] < MIN_VBOX:
        return PreflightItem("VirtualBox", WARN, detail, "Upgrade to VirtualBox 7.0 or newer.")
    if not shutil.which("VBoxManage") and not shutil.which("vboxmanage"):
        return PreflightItem("VirtualBox", OK, detail + "; not on PATH, the portal finds it anyway")
    return PreflightItem("VirtualBox", OK, detail)


def check_virtualization() -> PreflightItem:
    name = "Hardware virtualization"
    if sys.platform == "win32":
        script = ("$cs = Get-CimInstance Win32_ComputerSystem; $p = Get-CimInstance Win32_Processor | "
                  "Select-Object -First 1; \"$($cs.HypervisorPresent)|$($p.VirtualizationFirmwareEnabled)\"")
        try:
            out = run_capture(["powershell", "-NoProfile", "-NonInteractive", "-Command", script], timeout=30)
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return PreflightItem(name, WARN, "could not query Windows")
        hypervisor, firmware = (out.stdout.strip().split("|") + ["", ""])[:2]
        if hypervisor.lower() == "true":
            return PreflightItem(
                name, WARN, "Hyper-V (or WSL2 / Virtual Machine Platform) is active",
                "VirtualBox 7 still works on top of Hyper-V but is slower and sometimes unstable. "
                "If VMs fail to boot, run `bcdedit /set hypervisorlaunchtype off` as admin and reboot "
                "(this disables WSL2 and Docker Desktop until you turn it back on).")
        if firmware.lower() == "false":
            return PreflightItem(name, FAIL, "VT-x/AMD-V is disabled in firmware",
                                 "Enable Intel VT-x or AMD-V (SVM) in your BIOS/UEFI settings.")
        return PreflightItem(name, OK, "enabled, no Hyper-V conflict")
    if sys.platform.startswith("linux"):
        try:
            flags = Path("/proc/cpuinfo").read_text()
        except OSError:
            return PreflightItem(name, WARN, "could not read /proc/cpuinfo")
        if re.search(r"\b(vmx|svm)\b", flags):
            return PreflightItem(name, OK, "VT-x/AMD-V available")
        return PreflightItem(name, FAIL, "no vmx/svm CPU flag", "Enable VT-x/AMD-V in your BIOS/UEFI settings.")
    return PreflightItem(name, OK, "assumed available on macOS")


def check_base_box(vagrant_bin: str) -> PreflightItem:
    name = "Base box"
    if not shutil.which(vagrant_bin):
        return PreflightItem(name, WARN, "skipped: Vagrant not installed")
    try:
        out = run_capture([vagrant_bin, "box", "list"], timeout=60)
    except subprocess.TimeoutExpired:
        return PreflightItem(name, WARN, "vagrant box list timed out")
    if BASE_BOX in out.stdout:
        return PreflightItem(name, OK, f"{BASE_BOX} is downloaded")
    return PreflightItem(name, WARN, f"{BASE_BOX} not downloaded yet",
                         f"The first lab start downloads it (about 1 GB). To do it now: vagrant box add {BASE_BOX} --provider virtualbox")


def run_preflight(data_dir: Path, vagrant_bin: str = "vagrant") -> dict:
    checks = [check_os, check_memory, check_cpu, lambda: check_disk(data_dir),
              lambda: check_vagrant(vagrant_bin), check_virtualbox, check_virtualization,
              lambda: check_base_box(vagrant_bin)]
    with ThreadPoolExecutor(max_workers=len(checks)) as pool:
        futures = [pool.submit(fn) for fn in checks]
    items = []
    for future in futures:
        try:
            items.append(future.result())
        except Exception as exc:  # one broken probe must not hide the others
            items.append(PreflightItem("Check error", WARN, str(exc)))
    overall = FAIL if any(i.status == FAIL for i in items) else WARN if any(i.status == WARN for i in items) else OK
    return {"status": overall, "items": [asdict(i) for i in items]}
