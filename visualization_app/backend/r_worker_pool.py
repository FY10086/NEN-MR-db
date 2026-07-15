"""
Persistent R worker pool for ggplot-based figure rendering.

Each worker is a long-lived Rscript process that loads `ggplot2`, `arrow`, and
`jsonlite` once at startup and then waits for JSON-encoded jobs on stdin.

The bootstrap script (`r_worker_bootstrap.R`) evaluates each job's R script
inside a local environment where `commandArgs` and `read.csv` are shadowed, so
the existing plotting scripts can remain untouched while the worker preloads
data from a feather file and reuses the R runtime across jobs.
"""
from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
import threading
import time
from pathlib import Path
from queue import Empty, Queue
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

_BOOTSTRAP_SCRIPT = str(Path(__file__).resolve().parent / "r_worker_bootstrap.R")
_DEFAULT_RSCRIPT = os.path.join(os.path.dirname(sys.executable), "Rscript")
_RSCRIPT_BIN = os.environ.get("SCMR_RSCRIPT", _DEFAULT_RSCRIPT if os.path.exists(_DEFAULT_RSCRIPT) else "Rscript")
_READY_MARKER = "##WORKER_READY##"
_RESULT_MARKER = "##JOB_RESULT##"


class RWorkerError(RuntimeError):
    pass


class _Worker:
    def __init__(self, worker_id: int, startup_timeout: float = 60.0) -> None:
        self.worker_id = worker_id
        self.process = subprocess.Popen(
            [_RSCRIPT_BIN, "--vanilla", _BOOTSTRAP_SCRIPT],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        self._result_queue: "Queue[Dict[str, Any]]" = Queue()
        self._stdout_thread = threading.Thread(target=self._drain_stdout, daemon=True)
        self._stderr_thread = threading.Thread(target=self._drain_stderr, daemon=True)
        self._stdout_thread.start()
        self._stderr_thread.start()
        self._wait_ready(timeout=startup_timeout)
        self._busy = False

    def _drain_stdout(self) -> None:
        try:
            assert self.process.stdout is not None
            for raw in self.process.stdout:
                line = raw.rstrip("\n")
                if not line:
                    continue
                if _READY_MARKER in line:
                    self._result_queue.put({"__ready__": True})
                    continue
                if line.startswith(_RESULT_MARKER):
                    payload = line[len(_RESULT_MARKER):].strip()
                    try:
                        self._result_queue.put(json.loads(payload))
                    except json.JSONDecodeError:
                        self._result_queue.put({"ok": False, "error": f"bad_result_json: {payload}"})
                    continue
                logger.debug("R worker %d stdout: %s", self.worker_id, line)
        except Exception:
            logger.debug("R worker %d stdout drain ended", self.worker_id, exc_info=True)
            self._result_queue.put({"ok": False, "error": "worker_stdout_closed"})

    def _drain_stderr(self) -> None:
        try:
            assert self.process.stderr is not None
            for raw in self.process.stderr:
                line = raw.rstrip("\n")
                if line:
                    logger.debug("R worker %d stderr: %s", self.worker_id, line)
        except Exception:
            logger.debug("R worker %d stderr drain ended", self.worker_id, exc_info=True)

    def _wait_ready(self, timeout: float) -> None:
        try:
            result = self._result_queue.get(timeout=timeout)
        except Empty as exc:
            self.terminate()
            raise RWorkerError(f"worker {self.worker_id} startup timeout") from exc
        if not result.get("__ready__"):
            self.terminate()
            raise RWorkerError(f"worker {self.worker_id} unexpected startup payload: {result}")

    def is_alive(self) -> bool:
        return self.process.poll() is None

    def submit(self, job: Dict[str, Any], timeout: float) -> Dict[str, Any]:
        if not self.is_alive():
            raise RWorkerError(f"worker {self.worker_id} not alive")
        assert self.process.stdin is not None
        payload = json.dumps(job, ensure_ascii=False) + "\n"
        try:
            self.process.stdin.write(payload)
            self.process.stdin.flush()
        except (BrokenPipeError, OSError) as exc:
            raise RWorkerError(f"worker {self.worker_id} stdin broken: {exc}") from exc
        try:
            result = self._result_queue.get(timeout=timeout)
        except Empty as exc:
            raise RWorkerError(f"worker {self.worker_id} job timeout after {timeout:.1f}s") from exc
        if not result.get("ok"):
            raise RWorkerError(result.get("error") or "unknown R worker error")
        return result

    def terminate(self) -> None:
        try:
            if self.process.poll() is None:
                self.process.kill()
        except Exception:
            pass
        try:
            self.process.wait(timeout=3)
        except Exception:
            pass


class RWorkerPool:
    def __init__(self, size: int, startup_timeout: float = 60.0) -> None:
        self._size = max(1, int(size))
        self._startup_timeout = startup_timeout
        self._idle: "Queue[_Worker]" = Queue()
        self._all: List[_Worker] = []
        self._all_lock = threading.Lock()
        self._closed = False

    @property
    def size(self) -> int:
        return len(self._all)

    def start(self) -> None:
        for i in range(self._size):
            try:
                worker = _Worker(worker_id=i, startup_timeout=self._startup_timeout)
            except Exception:
                logger.exception("Failed to start R worker %d", i)
                continue
            with self._all_lock:
                self._all.append(worker)
            self._idle.put(worker)
            logger.info("R worker %d ready", i)
        if not self._all:
            raise RWorkerError("no R workers started")

    def close(self) -> None:
        self._closed = True
        with self._all_lock:
            workers = list(self._all)
            self._all.clear()
        for worker in workers:
            worker.terminate()
        while True:
            try:
                self._idle.get_nowait()
            except Empty:
                break

    def submit(self, job: Dict[str, Any], timeout: float) -> Dict[str, Any]:
        if self._closed:
            raise RWorkerError("pool closed")
        worker = self._idle.get()
        released = False
        try:
            if not worker.is_alive():
                worker = self._replace_worker(worker)
            start = time.monotonic()
            try:
                result = worker.submit(job, timeout=timeout)
            except RWorkerError:
                replacement = self._replace_worker(worker)
                self._idle.put(replacement)
                released = True
                raise
            elapsed = time.monotonic() - start
            logger.debug("R worker %d finished job in %.2fs", worker.worker_id, elapsed)
            self._idle.put(worker)
            released = True
            return result
        finally:
            if not released:
                # Defensive: ensure the pool never leaks a slot.
                try:
                    self._idle.put(worker)
                except Exception:
                    pass

    def _replace_worker(self, old: _Worker) -> _Worker:
        old.terminate()
        new = _Worker(worker_id=old.worker_id, startup_timeout=self._startup_timeout)
        with self._all_lock:
            for idx, existing in enumerate(self._all):
                if existing is old:
                    self._all[idx] = new
                    break
            else:
                self._all.append(new)
        logger.info("R worker %d respawned", new.worker_id)
        return new


_POOL: Optional[RWorkerPool] = None
_POOL_LOCK = threading.Lock()


def start_pool(size: Optional[int] = None, startup_timeout: float = 60.0) -> Optional[RWorkerPool]:
    """Start the module-level R worker pool. Returns None if startup fails."""
    global _POOL
    with _POOL_LOCK:
        if _POOL is not None:
            return _POOL
        resolved_size = size if size is not None else int(os.environ.get("SCMR_R_WORKER_POOL_SIZE", "3"))
        if resolved_size <= 0:
            logger.info("R worker pool disabled via SCMR_R_WORKER_POOL_SIZE=%d", resolved_size)
            return None
        try:
            pool = RWorkerPool(size=resolved_size, startup_timeout=startup_timeout)
            pool.start()
            _POOL = pool
            logger.info("R worker pool started with %d workers", pool.size)
            return pool
        except Exception:
            logger.exception("R worker pool startup failed; falling back to per-call Rscript")
            return None


def get_pool() -> Optional[RWorkerPool]:
    return _POOL


def stop_pool() -> None:
    global _POOL
    with _POOL_LOCK:
        pool = _POOL
        _POOL = None
    if pool is not None:
        try:
            pool.close()
        except Exception:
            logger.exception("R worker pool shutdown failed")
