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
    """Download RTB files listed in config/sources.json."""
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    downloads = config.get("rtb", {}).get("downloads", [])
    if not downloads:
        raise SystemExit("No RTB downloads configured in config/sources.json")

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    base_dir = ROOT_PATH / "data" / "raw" / "rtb" / today
    ensure_dir(base_dir)

    for item in downloads:
        # Save each file under a date folder with a manifest.
        file_name = item["name"]
        url = item["url"]
        file_path = base_dir / f"{file_name}.csv"
        status_code = download_file(url, file_path)
        manifest_path = base_dir / f"{file_name}.manifest.json"
        write_manifest(manifest_path, url, file_path, status_code)

    print(f"RTB downloads saved to {base_dir}")


if __name__ == "__main__":
    main()
