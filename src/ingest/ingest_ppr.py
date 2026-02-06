import json
import sys
from datetime import datetime, timezone
from pathlib import Path

# Add the repo root to the import path so we can run this file directly.
ROOT_PATH = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT_PATH))

from src.ingest.utils import download_file, ensure_dir, write_manifest

CONFIG_PATH = ROOT_PATH / "config" / "sources.json"


def main() -> None:
    """Download the PPR CSV/ZIP from the configured URL."""
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    url = config.get("ppr", {}).get("download_url")
    if not url:
        raise SystemExit("No PPR download_url configured in config/sources.json")

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    base_dir = ROOT_PATH / "data" / "raw" / "ppr" / today
    ensure_dir(base_dir)

    # Keep a stable name so later steps do not need to guess.
    file_path = base_dir / "ppr_latest.csv"
    status_code = download_file(url, file_path)
    manifest_path = base_dir / "ppr_latest.manifest.json"
    write_manifest(manifest_path, url, file_path, status_code)

    print(f"PPR download saved to {base_dir}")


if __name__ == "__main__":
    main()
