"""Background worker for persistent NEN-MRdb jobs."""
from __future__ import annotations

import argparse
import logging
import os
import socket
import time
from typing import Any, Callable

from .job_store import JobAssetResult, JobStore


logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

TaskRunner = Callable[[dict[str, Any]], dict[str, Any] | JobAssetResult]


def _task_registry() -> dict[str, TaskRunner]:
    from . import api

    return {
        "mr_query": lambda payload: api._run_mr_query(api.MRQueryRequest(**payload)),
        "browse_query": lambda payload: api._run_browse_query(api.BrowseMRQueryRequest(**payload)),
        "trait_mr_query": lambda payload: api._run_trait_mr_query(api.TraitMRQueryRequest(**payload)),
        "plot_render": api._run_plot_render_job,
    }


def run_once(store: JobStore | None = None, worker_id: str | None = None) -> bool:
    store = store or JobStore.from_env()
    worker_id = worker_id or default_worker_id()
    job = store.claim_next_job(worker_id)
    if job is None:
        return False

    logger.info("Running job %s kind=%s", job.job_id, job.kind)
    try:
        registry = _task_registry()
        if job.kind not in registry:
            raise ValueError(f"Unsupported job kind: {job.kind}")
        store.mark_running(job.job_id, progress=0.1, message="Running")
        result = registry[job.kind](job.payload)
        if isinstance(result, JobAssetResult):
            result_path = store.write_asset_result(
                job.job_id,
                result.content,
                filename=result.filename,
                media_type=result.media_type,
                metadata=result.metadata,
            )
        else:
            result_path = store.write_result(job.job_id, result)
        store.mark_succeeded(job.job_id, result_path)
        logger.info("Completed job %s", job.job_id)
    except Exception as exc:
        logger.exception("Job failed: %s", job.job_id)
        store.mark_failed(job.job_id, str(exc))
    return True


def run_forever(
    *,
    store: JobStore | None = None,
    poll_seconds: float | None = None,
    stale_after_seconds: int | None = None,
    worker_id: str | None = None,
) -> None:
    store = store or JobStore.from_env()
    worker_id = worker_id or default_worker_id()
    poll_seconds = poll_seconds if poll_seconds is not None else float(os.environ.get("SCMR_WORKER_POLL_SECONDS", "1"))
    stale_after_seconds = (
        stale_after_seconds
        if stale_after_seconds is not None
        else int(os.environ.get("SCMR_JOB_RUNNING_TIMEOUT_SECONDS", "3600"))
    )
    if stale_after_seconds > 0:
        failed = store.mark_stale_running_failed(stale_after_seconds)
        if failed:
            logger.warning("Marked %d stale running job(s) as failed", failed)

    logger.info("Starting NEN-MRdb worker id=%s poll_seconds=%s", worker_id, poll_seconds)
    while True:
        store.cleanup_expired()
        processed = run_once(store=store, worker_id=worker_id)
        if not processed:
            time.sleep(poll_seconds)


def default_worker_id() -> str:
    return f"{socket.gethostname()}:{os.getpid()}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run NEN-MRdb async job worker")
    parser.add_argument("--once", action="store_true", help="Run at most one queued job and exit")
    parser.add_argument("--worker-id", default="", help="Worker id stored in the job table")
    args = parser.parse_args(argv)

    store = JobStore.from_env()
    worker_id = args.worker_id or default_worker_id()
    if args.once:
        return 0 if run_once(store=store, worker_id=worker_id) else 1
    run_forever(store=store, worker_id=worker_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
