"""Retención acotada de artefactos generados por el comparador."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import time

RETENTION_DAYS = 7
RESUME_MINUTES = 48 * 60
DIR_PATTERN = re.compile(r"amazon-search\.[A-Za-z0-9]{6}")
FLAT_PATTERN = re.compile(r"(busqueda-\d{8}-\d{6})\.(json|md|partial\.json|partial\.tmp)")
MANAGED_FILES = {"result.json", "result.md", "result.partial.json", "result.partial.tmp", "log", "exit"}

def expiry_fields(start, now=None):
    now = now or datetime.now(timezone.utc)
    return {
        "catalogo_reutilizable_hasta_utc": (datetime.fromisoformat(start) + timedelta(minutes=RESUME_MINUTES)).isoformat(),
        "retencion_hasta_utc": (now + timedelta(days=RETENTION_DAYS)).isoformat(),
    }

def expired_groups(root, now=None, protected=()):
    """Solo grupos reconocidos dentro de reports, sin enlaces ni archivos ajenos."""
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        return []
    cutoff = (time.time() if now is None else now) - RETENTION_DAYS * 86400
    protected = {Path(p).absolute() for p in protected}
    groups = []
    flat = {}
    unsafe_flat = set()
    for entry in root.iterdir():
        if entry.is_symlink():
            match = FLAT_PATTERN.fullmatch(entry.name)
            if match:
                unsafe_flat.add(match[1])
            continue
        if entry.is_dir() and DIR_PATTERN.fullmatch(entry.name):
            files = list(entry.iterdir())
            if files and all(p.name in MANAGED_FILES and p.is_file() and not p.is_symlink() for p in files):
                groups.append((entry, files))
        elif entry.is_file():
            match = FLAT_PATTERN.fullmatch(entry.name)
            if match:
                flat.setdefault(match[1], []).append(entry)
    groups.extend((None, files) for key, files in flat.items() if key not in unsafe_flat)
    result = []
    for directory, files in groups:
        paths = files + ([directory] if directory else [])
        if any(p.absolute() in protected for p in paths):
            continue
        if all(p.stat().st_mtime <= cutoff for p in paths):
            result.append((directory, files))
    return result

def purge_expired(root, now=None, protected=(), *, apply=False):
    """Previsualización por defecto; borrar únicamente grupos caducados."""
    removed = []
    for directory, files in expired_groups(root, now, protected):
        if apply:
            # No seguir enlaces ni borrar directorios recursivamente.
            if any(p.is_symlink() or not p.is_file() for p in files):
                continue
            if directory and (directory.is_symlink() or set(directory.iterdir()) != set(files)):
                continue
            for path in files:
                path.unlink()
            if directory:
                directory.rmdir()
        removed.extend(str(path) for path in files)
    return removed

