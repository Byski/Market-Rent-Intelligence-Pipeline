import sys
from pathlib import Path

import duckdb

# Add the repo root so we can run this file directly.
ROOT_PATH = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT_PATH))


def build_prices_mart(conn: duckdb.DuckDBPyConnection, ppr_path: Path) -> None:
    """Build a monthly county price mart from the PPR staging data."""
    if not ppr_path.exists():
        print("PPR staging parquet not found. Skipping price marts.")
        return

    # Keep a staging table for DuckDB so we can reuse it in queries.
    conn.execute("CREATE OR REPLACE TABLE stg_ppr AS SELECT * FROM read_parquet(?);", [str(ppr_path)])
    conn.execute(
        """
        CREATE OR REPLACE TABLE mart_prices_county_month AS
        SELECT
          county,
          period_month,
          COUNT(*) AS sales_volume,
          MEDIAN(price_eur) AS median_price
        FROM stg_ppr
        WHERE county IS NOT NULL AND period_month IS NOT NULL
        GROUP BY 1, 2
        ORDER BY 1, 2;
        """
    )


def main() -> None:
    """Create or rebuild DuckDB marts."""
    warehouse_dir = ROOT_PATH / "warehouse"
    warehouse_dir.mkdir(parents=True, exist_ok=True)
    db_path = warehouse_dir / "irish_housing.duckdb"

    conn = duckdb.connect(str(db_path))
    try:
        build_prices_mart(conn, ROOT_PATH / "data" / "staging" / "ppr" / "ppr.parquet")
    finally:
        conn.close()

    print(f"DuckDB marts built at {db_path}")


if __name__ == "__main__":
    main()
