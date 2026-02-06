import sys
from pathlib import Path

import pandas as pd

# Add the repo root so we can run this file directly.
ROOT_PATH = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT_PATH))

from src.clean.utils import latest_dir, normalize_columns, pick_first_file


def find_column(columns: list[str], contains: list[str]) -> str | None:
    """Find the first column that contains all tokens."""
    for col in columns:
        if all(token in col for token in contains):
            return col
    return None


def derive_county_from_address(address: str) -> str | None:
    """Try to pull the county from the last comma-separated part."""
    if not isinstance(address, str) or not address.strip():
        return None
    parts = [p.strip() for p in address.split(",") if p.strip()]
    if not parts:
        return None
    return parts[-1].title()


def main() -> None:
    """Clean raw PPR data into a small, consistent Parquet file."""
    raw_base = ROOT_PATH / "data" / "raw" / "ppr"
    latest_folder = latest_dir(raw_base)
    if latest_folder is None:
        raise SystemExit("No raw PPR data found. Run ingest_ppr.py first.")

    raw_file = pick_first_file(latest_folder, extensions={".csv", ".zip"})
    if raw_file is None:
        raise SystemExit("No CSV/ZIP found in latest PPR raw folder.")

    try:
        # The file is usually UTF-8, but some exports are Windows-encoded.
        df = pd.read_csv(raw_file, compression="infer", encoding="utf-8", low_memory=False)
    except UnicodeDecodeError:
        df = pd.read_csv(raw_file, compression="infer", encoding="cp1252", low_memory=False)
    df.columns = normalize_columns(df.columns)

    price_col = find_column(list(df.columns), ["price"]) or "price"
    date_col = (
        find_column(list(df.columns), ["date", "sale"])
        or find_column(list(df.columns), ["date"])
        or "date_of_sale"
    )
    county_col = find_column(list(df.columns), ["county"])
    address_col = find_column(list(df.columns), ["address"]) or "property_address"

    if price_col not in df.columns or date_col not in df.columns:
        raise SystemExit("PPR columns not found. Check CSV headers.")

    # Prices come with currency symbols and commas, so clean first.
    price_text = df[price_col].astype(str)
    price_text = price_text.str.replace(r"[^\d.]", "", regex=True)
    df["price_eur"] = pd.to_numeric(price_text, errors="coerce")

    # Sale dates are in day/month/year format in the register.
    df["sale_date"] = pd.to_datetime(df[date_col], dayfirst=True, errors="coerce")
    if county_col and county_col in df.columns:
        df["county"] = df[county_col].astype(str).str.title()
    elif address_col in df.columns:
        df["county"] = df[address_col].apply(derive_county_from_address)
    else:
        df["county"] = None

    # Keep a simple monthly period for charts and grouping.
    df["period_month"] = df["sale_date"].dt.to_period("M").dt.to_timestamp()
    df["address_raw"] = df[address_col] if address_col in df.columns else None

    # Drop rows that cannot be priced or dated.
    df = df.dropna(subset=["price_eur", "sale_date"])

    out_dir = ROOT_PATH / "data" / "staging" / "ppr"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "ppr.parquet"
    # Keep only the fields we need for marts.
    df[["price_eur", "sale_date", "county", "period_month", "address_raw"]].to_parquet(
        out_path, index=False
    )

    print(f"Staging PPR parquet saved to {out_path}")


if __name__ == "__main__":
    main()
