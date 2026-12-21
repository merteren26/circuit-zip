"""Local progress, one-time imports and concurrent saves."""
import json
import os
import time
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4
from hashlib import sha256

from levels import LEVELS
from logic import can_move


def user_save():
    root = Path(os.getenv("LOCALAPPDATA") or Path.home() / ".local" / "share")
    return root / "CircuitZip" / "save.json"


def legacy_files():
    here = Path(__file__).resolve().parent
    paths = [here / "save.json"]
    try:
        extra = json.loads((here / "legacy_paths.json").read_text(encoding="utf-8-sig"))
        if isinstance(extra, list):
            for name in extra:
                if isinstance(name, str) and Path(name).name == "save.json" and Path(name).is_absolute():
                    paths.append(Path(name))
    except (OSError, ValueError):
        pass
    return list(dict.fromkeys(paths))


def valid(data):
    if not isinstance(data, dict):
        return False
    index, done = data.get("index"), data.get("done")
    return (type(index) is int and type(done) is int and 0 <= done <= len(LEVELS)
            and 0 <= index <= min(done, len(LEVELS)-1))


def read(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        if valid(data):
            return data
    except (FileNotFoundError, ValueError):
        pass
    return {}


def combine(dest, other):
    dest["done"] = max(dest.get("done", 0), other.get("done", 0))
    best = {}
    for source in (dest, other):
        records = source.get("best")
        if isinstance(records, dict):
            for key, ms in records.items():
                if key in LEVEL_KEYS and type(ms) is int and ms > 0:
                    best[key] = min(ms, best.get(key, ms))
    dest["best"] = best


LEVEL_KEYS = {str(i+1) for i in range(len(LEVELS))}


def import_old(target, files):
    """Back up each source byte-for-byte before reading any progress."""
    sources = []
    for path in dict.fromkeys(map(Path, files)):
        if path.is_file() and path != target:
            backup = target.parent / "backups"
            backup.mkdir(exist_ok=True, parents=True)
            content = path.read_bytes()
            key = sha256(str(path).encode() + content).hexdigest()[:16]
            copy = backup / ("save-" + key + ".json")
            if not copy.exists() or copy.read_bytes() != content:
                copy.write_bytes(content)
            sources.append((path.stat().st_mtime_ns, copy))

    result = {}
    choices = []
    for _, copy in sorted(sources, reverse=True):
        data = read(copy)
        if not data:
            continue
        if not result:
            result = data.copy()
        combine(result, data)
        index = data["index"]
        level = LEVELS[index]
        path = []
        for pair in data.get("path", []) if isinstance(data.get("path"), list) else []:
            if not isinstance(pair, list) or len(pair)!=2 or any(type(n)!=int for n in pair):
                break
            if not can_move(path, tuple(pair), level):
                break
            path.append(tuple(pair))
        if path and len(path)<level["size"]**2 and not any(
                p["index"] == index and p["path"] == path for p in choices):
            choices.append(dict(index=index, path=path, run=data.get("run")))
    if choices:
        result.update(choices[0])
    return result, choices


@contextmanager
def exclusive(target):
    # Lock a separate, stable file. The JSON itself is replaced atomically.
    with target.with_suffix(".lock").open("a+b") as lock:
        lock.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def publish(target, data, revision):
    target.parent.mkdir(exist_ok=True, parents=True)
    with exclusive(target):
        current = read(target)
        stale = current.get("revision") != revision
        if stale:
            # An older window may contribute records but cannot replace a newer run.
            combine(current, data)
            data = current
        else:
            combine(data, current)
            revision = data["revision"] = uuid4().hex
        with NamedTemporaryFile("w", encoding="utf8", dir=target.parent, delete=False) as temp:
            json.dump(data, temp)
        pending = Path(temp.name)
        try:
            for attempt in range(6):
                try:
                    pending.replace(target)
                    break
                except PermissionError:
                    if attempt == 5:
                        raise
                    time.sleep(.025)
        finally:
            pending.unlink(missing_ok=True)
        return revision
