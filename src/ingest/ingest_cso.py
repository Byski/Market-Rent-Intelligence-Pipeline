import json
import sys
from datetime import datetime, timezone
from pathlib import Path

# Add the repo root to the import path so we can run this file directly.
ROOT_PATH = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT_PATH))

from src.ingest.utils import download_file, ensure_dir, write_manifest

CONFIG_PATH = ROOT_PATH / "config" / "sources.json"


def build_url(base_url: str, matrix_id: str, fmt: str, version: str, language: str) -> str:
    """Build a CSO PxStat CSV URL for a matrix id."""
    return f"{base_url}/{matrix_id}/{fmt}/{version}/{language}"


def main() -> None:
    """Download one or more CSO PxStat CSV tables."""
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    cso_cfg = config.get("cso", {})
    matrix_ids = cso_cfg.get("matrix_ids", [])
    if not matrix_ids:
        raise SystemExit("No CSO matrix_ids configured in config/sources.json")

    base_url = cso_cfg.get("base_url")
    fmt = cso_cfg.get("format", "CSV")
    version = cso_cfg.get("version", "1.0")
    language = cso_cfg.get("language", "en")

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    base_dir = ROOT_PATH / "data" / "raw" / "cso" / today
    ensure_dir(base_dir)

    for matrix_id in matrix_ids:
        # Save each table as its matrix id.
        url = build_url(base_url, matrix_id, fmt, version, language)
        file_path = base_dir / f"{matrix_id}.csv"
        status_code = download_file(url, file_path)
        manifest_path = base_dir / f"{matrix_id}.manifest.json"
        write_manifest(manifest_path, url, file_path, status_code)

    print(f"CSO downloads saved to {base_dir}")


if __name__ == "__main__":
    main()
