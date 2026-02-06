import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import certifi
import requests


def ensure_dir(path: Path) -> None:
    """Create a folder if it does not exist."""
    path.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    """Return the SHA256 checksum for a file."""
    checksum = hashlib.sha256()
    with path.open("rb") as file_handle:
        for chunk in iter(lambda: file_handle.read(1024 * 1024), b""):
            checksum.update(chunk)
    return checksum.hexdigest()


def write_manifest(
    manifest_path: Path,
    url: str,
    file_path: Path,
    status_code: Optional[int],
) -> None:
    """Write a small JSON manifest so we know where a file came from."""
    manifest = {
        "url": url,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "status_code": status_code,
        "path": str(file_path),
        "bytes": file_path.stat().st_size if file_path.exists() else 0,
        "sha256": sha256_file(file_path) if file_path.exists() else None,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def resolve_verify() -> str | bool:
    """
    Return a CA bundle path, or True if truststore is available.

    Some macOS installs fail SSL verification without truststore. This keeps
    downloads simple without disabling verification.
    """
    try:
        import truststore

        truststore.inject_into_ssl()
        return True
    except Exception:
        return certifi.where()


def download_file(url: str, out_path: Path, timeout: int = 60) -> int:
    """Download a URL to disk and return the HTTP status code."""
    ensure_dir(out_path.parent)
    with requests.get(url, stream=True, timeout=timeout, verify=resolve_verify()) as resp:
        resp.raise_for_status()
        with out_path.open("wb") as file_handle:
            for chunk in resp.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    file_handle.write(chunk)
    return resp.status_code
