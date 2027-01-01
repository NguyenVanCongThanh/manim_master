"""Lightweight in-memory background job manager for local viewer actions."""

from __future__ import annotations

import threading
import uuid
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from typing import Any


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


class DuplicateJobError(ValueError):
    """Raised when an active job already exists for the same target key."""


class JobManager:
    """Runs background push/pull operations without blocking HTTP requests."""

    def __init__(self, max_workers: int = 2, max_history: int = 50) -> None:
        self._executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="viz-job")
        self._max_history = max(1, max_history)
        self._lock = threading.Lock()
        self._jobs: dict[str, dict[str, Any]] = {}
        self._order: list[str] = []
        self._active_targets: set[str] = set()

    def _trim_history_locked(self) -> None:
        if len(self._order) <= self._max_history:
            return
        keep: list[str] = []
        removable = len(self._order) - self._max_history
        for job_id in self._order:
            job = self._jobs[job_id]
            if removable > 0 and job["status"] in ("done", "error"):
                del self._jobs[job_id]
                removable -= 1
            else:
                keep.append(job_id)
        self._order = keep

    def submit(
        self,
        action: str,
        target_key: str,
        fn: Callable[[], dict[str, Any]],
    ) -> dict[str, Any]:
        """Queue a background callable, preventing duplicate concurrent jobs per target."""
        with self._lock:
            if target_key in self._active_targets:
                raise DuplicateJobError(f"A job is already running for {target_key}")
            job_id = uuid.uuid4().hex[:12]
            record: dict[str, Any] = {
                "id": job_id,
                "action": action,
                "target": target_key,
                "status": "queued",
                "created_at": _now_iso(),
                "started_at": None,
                "finished_at": None,
                "result": None,
                "error": None,
            }
            self._jobs[job_id] = record
            self._order.append(job_id)
            self._active_targets.add(target_key)
            snapshot = dict(record)

        def _runner() -> None:
            with self._lock:
                job = self._jobs.get(job_id)
                if job is not None:
                    job["status"] = "running"
                    job["started_at"] = _now_iso()
            try:
                result = fn()
            except Exception as exc:  # noqa: BLE001
                with self._lock:
                    job = self._jobs.get(job_id)
                    if job is not None:
                        job["status"] = "error"
                        job["error"] = str(exc)
                        job["finished_at"] = _now_iso()
                    self._active_targets.discard(target_key)
                    self._trim_history_locked()
                return
            with self._lock:
                job = self._jobs.get(job_id)
                if job is not None:
                    job["status"] = "done"
                    job["result"] = result
                    job["finished_at"] = _now_iso()
                self._active_targets.discard(target_key)
                self._trim_history_locked()

        self._executor.submit(_runner)
        return snapshot

    def get(self, job_id: str) -> dict[str, Any] | None:
        with self._lock:
            record = self._jobs.get(job_id)
            return dict(record) if record is not None else None

    def list_jobs(self) -> list[dict[str, Any]]:
        with self._lock:
            return [dict(self._jobs[job_id]) for job_id in reversed(self._order)]

    def shutdown(self, wait: bool = False) -> None:
        self._executor.shutdown(wait=wait)
