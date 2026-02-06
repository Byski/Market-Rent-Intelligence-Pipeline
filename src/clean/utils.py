import re
from pathlib import Path
from typing import Iterable, Optional


def latest_dir(path: Path) -> Optional[Path]:
    """Return the newest sub-folder, or None if there are no folders."""
    if not path.exists():
        return None
    candidates = [p for p in path.iterdir() if p.is_dir()]
    if not candidates:
        return None
    return sorted(candidates)[-1]


def pick_first_file(path: Path, extensions: Iterable[str]) -> Optional[Path]:
    """Pick the first file with a matching extension."""
    files = [p for p in path.iterdir() if p.is_file() and p.suffix.lower() in extensions]
    return sorted(files)[0] if files else None


def normalize_columns(columns: Iterable[str]) -> list[str]:
    """Make column names easier to work with in Python."""
    normalized = []
    for col in columns:
        col = col.strip().lower()
        col = re.sub(r"[()]", "", col)
        col = re.sub(r"[\\s/]+", "_", col)
        col = re.sub(r"__+", "_", col)
        normalized.append(col)
    return normalized
