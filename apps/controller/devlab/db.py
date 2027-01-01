from __future__ import annotations

import hashlib
import hmac
import json
import secrets
import sqlite3
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .engine.checks import CheckResult

SCHEMA = """
CREATE TABLE IF NOT EXISTS learner_labs (
    learner_id    INTEGER NOT NULL,
    lab_id        TEXT NOT NULL,
    status        TEXT NOT NULL DEFAULT 'not_started',
    attempts      INTEGER NOT NULL DEFAULT 0,
    last_result   TEXT,
    started_at    TEXT,
    completed_at  TEXT,
    completed_on_attempt INTEGER,
    updated_at    TEXT NOT NULL,
    PRIMARY KEY (learner_id, lab_id)
);

CREATE TABLE IF NOT EXISTS learner_topics (
    learner_id    INTEGER NOT NULL,
    topic_id      TEXT NOT NULL,
    status        TEXT NOT NULL DEFAULT 'todo',
    updated_at    TEXT NOT NULL,
    PRIMARY KEY (learner_id, topic_id)
);

CREATE TABLE IF NOT EXISTS learner_profile (
    key           TEXT PRIMARY KEY,
    value         TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    email         TEXT UNIQUE NOT NULL,
    name          TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    tier          TEXT NOT NULL DEFAULT 'community',
    created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    token         TEXT PRIMARY KEY,
    user_id       INTEGER NOT NULL,
    created_at    TEXT NOT NULL,
    expires_at    TEXT NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
);
"""


def _hash_password(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    dk = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1, dklen=32)
    return f"scrypt${salt.hex()}${dk.hex()}"


def _verify_password(password: str, stored: str) -> bool:
    try:
        scheme, salt_hex, hash_hex = stored.split("$", 2)
        if scheme != "scrypt":
            return False
        expected = hashlib.scrypt(
            password.encode("utf-8"), salt=bytes.fromhex(salt_hex), n=2**14, r=8, p=1, dklen=32
        )
        return hmac.compare_digest(expected.hex(), hash_hex)
    except Exception:
        return False

VALID_TOPIC_STATUSES = ("todo", "learning", "done", "skip")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class LearnerProgress:
    """A view of one learner's data. ID 0 is the local guest, also used by the CLI."""

    def __init__(self, conn: sqlite3.Connection, lock: threading.Lock, user: dict | None):
        self._conn = conn
        self._lock = lock
        self.user = user
        self._id = user["id"] if user else 0

    @staticmethod
    def _lab_data(row: sqlite3.Row) -> dict:
        data = dict(row)
        data.pop("learner_id")
        data["last_result"] = json.loads(data["last_result"]) if data["last_result"] else None
        return data

    def get(self, lab_id: str) -> dict:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM learner_labs WHERE learner_id = ? AND lab_id = ?", (self._id, lab_id)
            ).fetchone()
        if row is None:
            return {"lab_id": lab_id, "status": "not_started", "attempts": 0, "last_result": None}
        return self._lab_data(row)

    def all(self) -> dict[str, dict]:
        with self._lock:
            rows = self._conn.execute("SELECT * FROM learner_labs WHERE learner_id = ?", (self._id,)).fetchall()
        return {row["lab_id"]: self._lab_data(row) for row in rows}

    def mark_started(self, lab_id: str) -> None:
        now = _now()
        with self._lock, self._conn:
            self._conn.execute(
                """INSERT INTO learner_labs (learner_id, lab_id, status, started_at, updated_at)
                   VALUES (?, ?, 'in_progress', ?, ?)
                   ON CONFLICT(learner_id, lab_id) DO UPDATE SET
                     status = CASE WHEN status = 'completed' THEN status ELSE 'in_progress' END,
                     started_at = COALESCE(started_at, excluded.started_at),
                     updated_at = excluded.updated_at""",
                (self._id, lab_id, now, now),
            )

    def record_check(self, lab_id: str, result: CheckResult) -> int | None:
        """Return the attempt number only for a newly earned completion."""
        if result.error or not result.checks:
            return None
        now = _now()
        payload = json.dumps({"passed": result.passed, "checks": [c.__dict__ for c in result.checks], "error": result.error})
        status = "completed" if result.passed else "in_progress"
        with self._lock, self._conn:
            self._conn.execute(
                """INSERT INTO learner_labs (learner_id, lab_id, status, attempts, last_result,
                                             started_at, completed_at, completed_on_attempt, updated_at)
                   VALUES (?, ?, ?, 1, ?, ?, ?, ?, ?)
                   ON CONFLICT(learner_id, lab_id) DO UPDATE SET
                     status = CASE WHEN status = 'completed' THEN 'completed' ELSE excluded.status END,
                     attempts = attempts + 1,
                     last_result = excluded.last_result,
                     completed_at = COALESCE(completed_at, excluded.completed_at),
                     completed_on_attempt = CASE
                       WHEN completed_on_attempt IS NULL AND excluded.status = 'completed' THEN attempts + 1
                       ELSE completed_on_attempt END,
                     updated_at = excluded.updated_at""",
                (self._id, lab_id, status, payload, now, now if result.passed else None,
                 1 if result.passed else None, now),
            )
            if result.passed:
                row = self._conn.execute(
                    """SELECT attempts FROM learner_labs
                       WHERE learner_id = ? AND lab_id = ? AND attempts = completed_on_attempt""",
                    (self._id, lab_id),
                ).fetchone()
                if row:
                    return row["attempts"]
        return None

    def reset(self, lab_id: str) -> None:
        with self._lock, self._conn:
            self._conn.execute("DELETE FROM learner_labs WHERE learner_id = ? AND lab_id = ?", (self._id, lab_id))

    def get_topic(self, topic_id: str) -> str:
        with self._lock:
            row = self._conn.execute(
                "SELECT status FROM learner_topics WHERE learner_id = ? AND topic_id = ?", (self._id, topic_id)
            ).fetchone()
        return row["status"] if row else "todo"

    def all_topics(self) -> dict[str, str]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT topic_id, status FROM learner_topics WHERE learner_id = ?", (self._id,)
            ).fetchall()
        return {row["topic_id"]: row["status"] for row in rows}

    def set_topic(self, topic_id: str, status: str) -> str:
        if status not in VALID_TOPIC_STATUSES:
            raise ValueError(f"invalid topic status: {status}")
        with self._lock, self._conn:
            if status == "todo":
                self._conn.execute(
                    "DELETE FROM learner_topics WHERE learner_id = ? AND topic_id = ?", (self._id, topic_id)
                )
            else:
                self._conn.execute(
                    """INSERT INTO learner_topics (learner_id, topic_id, status, updated_at)
                       VALUES (?, ?, ?, ?)
                       ON CONFLICT(learner_id, topic_id) DO UPDATE SET
                         status = excluded.status,
                         updated_at = excluded.updated_at""",
                    (self._id, topic_id, status, _now()),
                )
        return status

    def get_setting(self, key: str, default: str = "") -> str:
        with self._lock:
            row = self._conn.execute(
                "SELECT value FROM learner_profile WHERE key = ?", (f"user:{self._id}:{key}",)
            ).fetchone()
        return row["value"] if row else default

    def set_setting(self, key: str, value: str) -> None:
        with self._lock, self._conn:
            self._conn.execute(
                """INSERT INTO learner_profile (key, value) VALUES (?, ?)
                   ON CONFLICT(key) DO UPDATE SET value = excluded.value""",
                (f"user:{self._id}:{key}", value.strip()),
            )


class ProgressStore(LearnerProgress):
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        super().__init__(conn, threading.Lock(), None)
        with conn:
            conn.executescript("BEGIN IMMEDIATE;\n" + SCHEMA)
            if conn.execute("PRAGMA user_version").fetchone()[0] == 0:
                tables = {r["name"] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                if "progress" in tables:
                    conn.execute("""INSERT INTO learner_labs (learner_id, lab_id, status, attempts, last_result,
                                      started_at, completed_at, completed_on_attempt, updated_at)
                                    SELECT 0, lab_id, status, attempts, last_result, started_at, completed_at,
                                           CASE WHEN status = 'completed' THEN attempts END, updated_at
                                    FROM progress""")
                if "topic_progress" in tables:
                    conn.execute("""INSERT INTO learner_topics (learner_id, topic_id, status, updated_at)
                                    SELECT 0, topic_id, status, updated_at FROM topic_progress""")
                conn.execute("PRAGMA user_version = 1")

    def for_session(self, token: str | None) -> LearnerProgress:
        return LearnerProgress(self._conn, self._lock, self.get_user_by_token(token))

    def create_user(self, email: str, name: str, password: str, tier: str = "community") -> dict:
        norm_email = email.strip().lower()
        clean_name = name.strip()
        if not norm_email or "@" not in norm_email:
            raise ValueError("Enter a valid email address.")
        if not clean_name:
            raise ValueError("Name is required.")
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters.")
        now = _now()
        pw_hash = _hash_password(password)
        try:
            with self._lock, self._conn:
                cur = self._conn.execute(
                    "INSERT INTO users (email, name, password_hash, tier, created_at) VALUES (?, ?, ?, ?, ?)",
                    (norm_email, clean_name, pw_hash, tier, now),
                )
                uid = cur.lastrowid
        except sqlite3.IntegrityError as exc:
            raise ValueError("An account with that email already exists.") from exc
        return {"id": uid, "email": norm_email, "name": clean_name, "tier": tier, "created_at": now}

    def authenticate(self, email: str, password: str) -> dict | None:
        norm_email = email.strip().lower()
        with self._lock:
            row = self._conn.execute("SELECT * FROM users WHERE email = ?", (norm_email,)).fetchone()
        if row is None or not _verify_password(password, row["password_hash"]):
            return None
        return {"id": row["id"], "email": row["email"], "name": row["name"], "tier": row["tier"], "created_at": row["created_at"]}

    def create_session(self, user_id: int, days: int = 30) -> str:
        token = secrets.token_urlsafe(32)
        now = datetime.now(timezone.utc)
        expires = (now + timedelta(days=days)).isoformat(timespec="seconds")
        with self._lock, self._conn:
            self._conn.execute(
                "INSERT INTO sessions (token, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
                (token, user_id, now.isoformat(timespec="seconds"), expires),
            )
        return token

    def get_user_by_token(self, token: str | None) -> dict | None:
        if not token:
            return None
        now = _now()
        with self._lock:
            row = self._conn.execute(
                """SELECT u.id, u.email, u.name, u.tier, u.created_at
                   FROM sessions s JOIN users u ON u.id = s.user_id
                   WHERE s.token = ? AND s.expires_at > ?""",
                (token, now),
            ).fetchone()
        return dict(row) if row else None

    def delete_session(self, token: str | None) -> None:
        if not token:
            return
        with self._lock, self._conn:
            self._conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
