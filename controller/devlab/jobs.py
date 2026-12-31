"""Background jobs for slow lab operations (vagrant up can take minutes)."""
from __future__ import annotations

import threading
import time
import traceback
import uuid
from collections import deque
from dataclasses import dataclass, field
from typing import Callable

LogFn = Callable[[str], None]
MAX_LOG_LINES = 2000


class LabBusyError(RuntimeError):
    pass


@dataclass
class Job:
    id: str
    lab_id: str
    action: str
    status: str = "running"  # running | succeeded | failed
    error: str = ""
    started_at: float = field(default_factory=time.time)
    finished_at: float | None = None
    lines: deque = field(default_factory=lambda: deque(maxlen=MAX_LOG_LINES))

    @property
    def done(self) -> bool:
        return self.status != "running"

    def log(self, line: str) -> None:
        self.lines.append(line.rstrip("\r\n"))

    def tail(self, n: int = 200) -> list[str]:
        return list(self.lines)[-n:]

    def to_dict(self, tail: int = 200) -> dict:
        return {
            "id": self.id,
            "lab_id": self.lab_id,
            "action": self.action,
            "status": self.status,
            "error": self.error,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "log": self.tail(tail),
        }


class JobManager:
    """Runs at most one job per lab, each in its own thread."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._jobs: dict[str, Job] = {}
        self._latest: dict[str, str] = {}

    def submit(self, lab_id: str, action: str, fn: Callable[[LogFn], None],
               on_success: Callable[[], None] | None = None) -> Job:
        with self._lock:
            current = self.latest(lab_id)
            if current and not current.done:
                raise LabBusyError(f"'{current.action}' is still running for {lab_id}")
            job = Job(id=uuid.uuid4().hex[:12], lab_id=lab_id, action=action)
            self._jobs[job.id] = job
            self._latest[lab_id] = job.id

        def run() -> None:
            try:
                fn(job.log)
                job.status = "succeeded"
                if on_success:
                    on_success()
            except Exception as exc:  # report every failure in the job log
                job.status = "failed"
                job.error = str(exc) or exc.__class__.__name__
                job.log(f"[devlab] {action} failed: {job.error}")
                if not isinstance(exc, RuntimeError):
                    job.log(traceback.format_exc())
            finally:
                job.finished_at = time.time()

        threading.Thread(target=run, name=f"job-{lab_id}-{action}", daemon=True).start()
        return job

    def get(self, job_id: str) -> Job | None:
        return self._jobs.get(job_id)

    def latest(self, lab_id: str) -> Job | None:
        job_id = self._latest.get(lab_id)
        return self._jobs.get(job_id) if job_id else None

    def is_busy(self, lab_id: str) -> bool:
        job = self.latest(lab_id)
        return bool(job and not job.done)
