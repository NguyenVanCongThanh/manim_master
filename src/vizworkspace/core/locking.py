"""One writer per artifact profile, with exclusive maintenance locking."""

from contextlib import contextmanager
from functools import wraps


@contextmanager
def lock_output(output_dir, name, profile=None):
    try:
        import fcntl
    except ImportError as exc:
        raise RuntimeError("Artifact writes require POSIX file locks (Linux or WSL2)") from exc
    logs = output_dir / "logs"
    logs.mkdir(parents=True, exist_ok=True)

    def acquire(handle, mode):
        try:
            fcntl.flock(handle, mode | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise ValueError(
                f"Another writer is already active for {name}/{profile or 'clean'}"
            ) from exc

    with (logs / "project.lock").open("a") as maintenance:
        acquire(maintenance, fcntl.LOCK_SH if profile else fcntl.LOCK_EX)
        if profile:
            with (logs / f"{profile}.lock").open("a") as lock:
                acquire(lock, fcntl.LOCK_EX)
                yield
        else:
            yield


@contextmanager
def writing(p, profile=None):
    with lock_output(p.output, p.path.name, profile):
        yield


def writer(fn):
    @wraps(fn)
    def guarded(p, profile, *args, **kwargs):
        with writing(p, profile):
            return fn(p, profile, *args, **kwargs)

    return guarded
