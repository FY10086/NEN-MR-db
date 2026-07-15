"""Persistent job state for asynchronous NEN-MRdb tasks."""
from __future__ import annotations

import gzip
import json
import os
import sqlite3
import tempfile
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional


APP_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_JOB_DB_PATH = APP_ROOT / "var" / "jobs.sqlite3"
DEFAULT_JOB_ARTIFACT_ROOT = APP_ROOT / "var" / "jobs"
DEFAULT_JOB_TTL_HOURS = 24


class JobStoreError(RuntimeError):
    """Base class for job store failures."""


class JobNotFound(JobStoreError):
    """Raised when a job id is unknown or expired."""


class JobResultNotReady(JobStoreError):
    """Raised when a job has no readable result artifact yet."""


@dataclass(frozen=True)
class JobRecord:
    job_id: str
    kind: str
    payload: dict[str, Any]
    cache_key: str
    status: str
    progress: float
    message: str
    result_path: Optional[str]
    error: str
    attempts: int
    worker_id: str
    created_at: str
    started_at: str
    finished_at: str
    expires_at: str
    updated_at: str

    def status_payload(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "job_id": self.job_id,
            "kind": self.kind,
            "status": self.status,
            "progress": self.progress,
            "message": self.message,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "expires_at": self.expires_at,
        }
        if self.error:
            payload["error"] = self.error
        if self.finished_at:
            payload["finished_at"] = self.finished_at
        return payload


@dataclass(frozen=True)
class JobAssetResult:
    content: bytes
    filename: str
    media_type: str
    metadata: dict[str, Any] | None = None


class JobStore:
    def __init__(self, db_path: Path | str, artifact_root: Path | str, ttl_hours: int = DEFAULT_JOB_TTL_HOURS):
        self.db_path = Path(db_path)
        self.artifact_root = Path(artifact_root)
        self.ttl_hours = int(ttl_hours)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.artifact_root.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @classmethod
    def from_env(cls) -> "JobStore":
        return cls(
            Path(os.environ.get("SCMR_JOB_DB_PATH", str(DEFAULT_JOB_DB_PATH))),
            Path(os.environ.get("SCMR_JOB_ARTIFACT_ROOT", str(DEFAULT_JOB_ARTIFACT_ROOT))),
            int(os.environ.get("SCMR_JOB_TTL_HOURS", str(DEFAULT_JOB_TTL_HOURS))),
        )

    def create_job(self, kind: str, payload: dict[str, Any]) -> JobRecord:
        return self._create_job(kind, payload, cache_key="")

    def create_or_reuse_job(
        self,
        kind: str,
        payload: dict[str, Any],
        *,
        cache_key: str,
        require_asset_result: bool = False,
    ) -> JobRecord:
        normalized_cache_key = str(cache_key or "").strip()
        if not normalized_cache_key:
            return self.create_job(kind, payload)

        now = _now()
        expires_at = _iso(_now_dt() + timedelta(hours=self.ttl_hours))
        payload_json = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            rows = conn.execute(
                """
                SELECT * FROM jobs
                WHERE kind = ?
                  AND cache_key = ?
                  AND status IN ('queued', 'running', 'succeeded')
                  AND expires_at > ?
                ORDER BY created_at DESC
                """,
                (kind, normalized_cache_key, now),
            ).fetchall()
            for row in rows:
                record = _record_from_row(row)
                if record.status in {"queued", "running"}:
                    conn.commit()
                    return record
                if not require_asset_result or self._asset_result_exists(record):
                    conn.commit()
                    return record

            job_id = uuid.uuid4().hex
            conn.execute(
                """
                INSERT INTO jobs (
                    job_id, kind, payload_json, cache_key, status, progress, message,
                    error, attempts, worker_id, created_at, started_at,
                    finished_at, expires_at, updated_at
                )
                VALUES (?, ?, ?, ?, 'queued', 0, '', '', 0, '', ?, '', '', ?, ?)
                """,
                (job_id, kind, payload_json, normalized_cache_key, now, expires_at, now),
            )
            conn.commit()
        return self.get_job(job_id)

    def _create_job(self, kind: str, payload: dict[str, Any], *, cache_key: str) -> JobRecord:
        job_id = uuid.uuid4().hex
        now = _now()
        expires_at = _iso(_now_dt() + timedelta(hours=self.ttl_hours))
        payload_json = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO jobs (
                    job_id, kind, payload_json, cache_key, status, progress, message,
                    error, attempts, worker_id, created_at, started_at,
                    finished_at, expires_at, updated_at
                )
                VALUES (?, ?, ?, ?, 'queued', 0, '', '', 0, '', ?, '', '', ?, ?)
                """,
                (job_id, kind, payload_json, str(cache_key or ""), now, expires_at, now),
            )
        return self.get_job(job_id)

    def get_job(self, job_id: str) -> JobRecord:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM jobs WHERE job_id = ?", (job_id,)).fetchone()
        if row is None:
            raise JobNotFound(f"Query job not found: {job_id}")
        record = _record_from_row(row)
        if _parse_iso(record.expires_at) <= _now_dt():
            raise JobNotFound(f"Query job expired: {job_id}")
        return record

    def claim_next_job(self, worker_id: str) -> Optional[JobRecord]:
        now = _now()
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute(
                """
                SELECT * FROM jobs
                WHERE status = 'queued' AND expires_at > ?
                ORDER BY created_at ASC
                LIMIT 1
                """,
                (now,),
            ).fetchone()
            if row is None:
                conn.commit()
                return None
            job_id = str(row["job_id"])
            conn.execute(
                """
                UPDATE jobs
                SET status = 'running',
                    progress = 0.05,
                    message = 'Running',
                    worker_id = ?,
                    started_at = ?,
                    updated_at = ?,
                    attempts = attempts + 1
                WHERE job_id = ? AND status = 'queued'
                """,
                (worker_id, now, now, job_id),
            )
            conn.commit()
        return self.get_job(job_id)

    def mark_running(self, job_id: str, *, progress: float = 0.05, message: str = "Running") -> None:
        self._update_status(job_id, "running", progress=progress, message=message)

    def mark_succeeded(self, job_id: str, result_path: Path | str, *, message: str = "Complete") -> None:
        now = _now()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE jobs
                SET status = 'succeeded',
                    progress = 1,
                    message = ?,
                    result_path = ?,
                    error = '',
                    finished_at = ?,
                    updated_at = ?
                WHERE job_id = ?
                """,
                (message, str(result_path), now, now, job_id),
            )

    def mark_failed(self, job_id: str, error: str, *, message: str = "Failed") -> None:
        now = _now()
        safe_error = str(error or "Unknown job failure")
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE jobs
                SET status = 'failed',
                    progress = 1,
                    message = ?,
                    error = ?,
                    finished_at = ?,
                    updated_at = ?
                WHERE job_id = ?
                """,
                (message, safe_error, now, now, job_id),
            )

    def write_result(self, job_id: str, payload: dict[str, Any]) -> Path:
        artifact_dir = self.artifact_root / job_id
        artifact_dir.mkdir(parents=True, exist_ok=True)
        final_path = artifact_dir / "result.json.gz"
        fd, tmp_name = tempfile.mkstemp(prefix="result.", suffix=".json.gz.tmp", dir=artifact_dir)
        try:
            with os.fdopen(fd, "wb") as raw:
                with gzip.GzipFile(fileobj=raw, mode="wb") as gz:
                    gz.write(json.dumps(payload, ensure_ascii=False, default=str).encode("utf-8"))
            os.replace(tmp_name, final_path)
        except Exception:
            try:
                os.unlink(tmp_name)
            except FileNotFoundError:
                pass
            raise
        return final_path

    def read_result(self, job_id: str) -> dict[str, Any]:
        record = self.get_job(job_id)
        if record.status != "succeeded" or not record.result_path:
            raise JobResultNotReady(f"Query job result is not ready: {job_id}")
        result_path = Path(record.result_path)
        try:
            result_path.relative_to(self.artifact_root)
        except ValueError as exc:
            raise JobResultNotReady("Stored result path is outside the artifact root") from exc
        if not result_path.exists():
            raise JobResultNotReady(f"Query job result artifact is missing: {job_id}")
        with gzip.open(result_path, "rb") as handle:
            return json.loads(handle.read().decode("utf-8"))

    def write_asset_result(
        self,
        job_id: str,
        payload: bytes,
        *,
        filename: str,
        media_type: str,
        metadata: dict[str, Any] | None = None,
    ) -> Path:
        artifact_dir = self.artifact_root / job_id
        artifact_dir.mkdir(parents=True, exist_ok=True)
        safe_filename = _safe_artifact_filename(filename)
        final_asset_path = artifact_dir / safe_filename
        fd, tmp_name = tempfile.mkstemp(prefix=f"{safe_filename}.", suffix=".tmp", dir=artifact_dir)
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(payload)
            os.replace(tmp_name, final_asset_path)
        except Exception:
            try:
                os.unlink(tmp_name)
            except FileNotFoundError:
                pass
            raise

        result_payload = {
            "asset_filename": safe_filename,
            "media_type": media_type,
            "byte_count": len(payload),
        }
        if metadata:
            result_payload.update(metadata)
        return self.write_result(job_id, result_payload)

    def read_asset_result(self, job_id: str) -> tuple[bytes, str, str]:
        metadata = self.read_result(job_id)
        filename = _safe_artifact_filename(str(metadata.get("asset_filename") or ""))
        if not filename:
            raise JobResultNotReady(f"Job asset is not ready: {job_id}")
        artifact_dir = (self.artifact_root / job_id).resolve()
        asset_path = (artifact_dir / filename).resolve()
        try:
            asset_path.relative_to(artifact_dir)
        except ValueError as exc:
            raise JobResultNotReady("Stored asset path is outside the artifact root") from exc
        if not asset_path.exists():
            raise JobResultNotReady(f"Job asset is missing: {job_id}")
        media_type = str(metadata.get("media_type") or "application/octet-stream")
        return asset_path.read_bytes(), media_type, filename

    def _asset_result_exists(self, record: JobRecord) -> bool:
        if record.status != "succeeded" or not record.result_path:
            return False
        result_path = Path(record.result_path)
        try:
            result_path.resolve().relative_to(self.artifact_root.resolve())
        except ValueError:
            return False
        if not result_path.exists():
            return False
        try:
            with gzip.open(result_path, "rb") as handle:
                metadata = json.loads(handle.read().decode("utf-8"))
        except Exception:
            return False
        filename = _safe_artifact_filename(str(metadata.get("asset_filename") or ""))
        if not filename:
            return False
        asset_dir = (self.artifact_root / record.job_id).resolve()
        asset_path = (asset_dir / filename).resolve()
        try:
            asset_path.relative_to(asset_dir)
        except ValueError:
            return False
        return asset_path.exists()

    def cleanup_expired(self) -> int:
        now = _now()
        with self._connect() as conn:
            rows = conn.execute("SELECT job_id FROM jobs WHERE expires_at <= ?", (now,)).fetchall()
            job_ids = [str(row["job_id"]) for row in rows]
            conn.executemany("DELETE FROM jobs WHERE job_id = ?", [(job_id,) for job_id in job_ids])
        for job_id in job_ids:
            _remove_tree(self.artifact_root / job_id)
        return len(job_ids)

    def mark_stale_running_failed(self, stale_after_seconds: int) -> int:
        if stale_after_seconds <= 0:
            return 0
        cutoff = _iso(_now_dt() - timedelta(seconds=stale_after_seconds))
        now = _now()
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT job_id FROM jobs WHERE status = 'running' AND updated_at < ?",
                (cutoff,),
            ).fetchall()
            job_ids = [str(row["job_id"]) for row in rows]
            conn.executemany(
                """
                UPDATE jobs
                SET status = 'failed',
                    progress = 1,
                    message = 'Failed',
                    error = 'Job was running when the worker stopped and exceeded the stale timeout.',
                    finished_at = ?,
                    updated_at = ?
                WHERE job_id = ?
                """,
                [(now, now, job_id) for job_id in job_ids],
            )
        return len(job_ids)

    def _update_status(self, job_id: str, status: str, *, progress: float, message: str) -> None:
        now = _now()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE jobs
                SET status = ?,
                    progress = ?,
                    message = ?,
                    updated_at = ?
                WHERE job_id = ?
                """,
                (status, float(progress), message, now, job_id),
            )

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=30, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=30000")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    kind TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    cache_key TEXT NOT NULL DEFAULT '',
                    status TEXT NOT NULL,
                    progress REAL NOT NULL DEFAULT 0,
                    message TEXT NOT NULL DEFAULT '',
                    result_path TEXT,
                    error TEXT NOT NULL DEFAULT '',
                    attempts INTEGER NOT NULL DEFAULT 0,
                    worker_id TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    started_at TEXT NOT NULL DEFAULT '',
                    finished_at TEXT NOT NULL DEFAULT '',
                    expires_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            columns = {str(row["name"]) for row in conn.execute("PRAGMA table_info(jobs)").fetchall()}
            if "cache_key" not in columns:
                conn.execute("ALTER TABLE jobs ADD COLUMN cache_key TEXT NOT NULL DEFAULT ''")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_jobs_status_created ON jobs(status, created_at)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_jobs_expires_at ON jobs(expires_at)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_jobs_cache_key_status ON jobs(kind, cache_key, status, created_at)")


def _record_from_row(row: sqlite3.Row) -> JobRecord:
    return JobRecord(
        job_id=str(row["job_id"]),
        kind=str(row["kind"]),
        payload=json.loads(str(row["payload_json"])),
        cache_key=str(row["cache_key"] or ""),
        status=str(row["status"]),
        progress=float(row["progress"]),
        message=str(row["message"] or ""),
        result_path=str(row["result_path"]) if row["result_path"] else None,
        error=str(row["error"] or ""),
        attempts=int(row["attempts"]),
        worker_id=str(row["worker_id"] or ""),
        created_at=str(row["created_at"]),
        started_at=str(row["started_at"] or ""),
        finished_at=str(row["finished_at"] or ""),
        expires_at=str(row["expires_at"]),
        updated_at=str(row["updated_at"]),
    )


def _now_dt() -> datetime:
    return datetime.now(timezone.utc)


def _now() -> str:
    return _iso(_now_dt())


def _iso(value: datetime) -> str:
    return value.isoformat(timespec="seconds")


def _parse_iso(value: str) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=timezone.utc)
    return parsed


def _remove_tree(path: Path) -> None:
    if not path.exists():
        return
    for child in path.iterdir():
        if child.is_dir():
            _remove_tree(child)
        else:
            child.unlink()
    path.rmdir()


def _safe_artifact_filename(filename: str) -> str:
    return Path(filename).name.replace("/", "").replace("\\", "")
