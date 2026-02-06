import sys
from pathlib import Path

import pandas as pd

# Add the repo root so we can run this file directly.
ROOT_PATH = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT_PATH))

from src.clean.utils import latest_dir, normalize_columns, pick_first_file


def main() -> None:
    """Clean RTB raw CSV into Parquet without changing the data."""
    raw_base = ROOT_PATH / "data" / "raw" / "rtb"
    latest_folder = latest_dir(raw_base)
    if latest_folder is None:
        raise SystemExit("No raw RTB data found. Run ingest_rtb.py first.")

    raw_file = pick_first_file(latest_folder, extensions={".csv"})
    if raw_file is None:
        raise SystemExit("No CSV found in latest RTB raw folder.")

    # Keep all columns but normalize the names for easier use.
    df = pd.read_csv(raw_file, low_memory=False)
    df.columns = normalize_columns(df.columns)
    for col in df.columns:
        if df[col].dtype == "object":
            df[col] = df[col].astype(str)

    out_dir = ROOT_PATH / "data" / "staging" / "rtb"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "rtb.parquet"
    df.to_parquet(out_path, index=False)

    print(f"Staging RTB parquet saved to {out_path}")


if __name__ == "__main__":
    main()
