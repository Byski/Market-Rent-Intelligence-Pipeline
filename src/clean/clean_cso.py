import sys
from pathlib import Path

import pandas as pd

# Add the repo root so we can run this file directly.
ROOT_PATH = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT_PATH))

from src.clean.utils import latest_dir, normalize_columns, pick_first_file


def main() -> None:
    """Clean CSO raw CSV into Parquet without changing the data."""
    raw_base = ROOT_PATH / "data" / "raw" / "cso"
    latest_folder = latest_dir(raw_base)
    if latest_folder is None:
        raise SystemExit("No raw CSO data found. Run ingest_cso.py first.")

    raw_file = pick_first_file(latest_folder, extensions={".csv"})
    if raw_file is None:
        raise SystemExit("No CSV found in latest CSO raw folder.")

    # Normalize column names so later steps are consistent.
    df = pd.read_csv(raw_file)
    df.columns = normalize_columns(df.columns)

    value_col = "value" if "value" in df.columns else None
    period_col = (
        "period" if "period" in df.columns else "quarter" if "quarter" in df.columns else None
    )
    area_col = "county" if "county" in df.columns else "area" if "area" in df.columns else None

    if value_col:
        # Coerce value into numeric if possible.
        df[value_col] = pd.to_numeric(df[value_col], errors="coerce")

    out_dir = ROOT_PATH / "data" / "staging" / "cso"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "cso.parquet"
    df.to_parquet(out_path, index=False)

    print(
        "Staging CSO parquet saved to "
        f"{out_path} (area={area_col}, period={period_col}, value={value_col})"
    )


if __name__ == "__main__":
    main()
