from pathlib import Path
from typing import Optional

import duckdb
from fastapi import FastAPI, HTTPException

# API reads from the DuckDB marts built by the pipeline.
ROOT_PATH = Path(__file__).resolve().parents[2]
DB_PATH = ROOT_PATH / "warehouse" / "irish_housing.duckdb"

app = FastAPI(title="Irish Housing Intelligence API", version="0.1.0")


def get_conn() -> duckdb.DuckDBPyConnection:
    """Open a read-only DuckDB connection or return 503 if missing."""
    if not DB_PATH.exists():
        raise HTTPException(status_code=503, detail="Warehouse not built")
    return duckdb.connect(str(DB_PATH), read_only=True)


@app.get("/health")
def health() -> dict:
    """Simple health check."""
    return {"status": "ok"}


@app.get("/meta/sources")
def sources() -> dict:
    """List data sources and a short compliance note."""
    return {
        "sources": ["RTB Data Hub", "Property Price Register", "CSO PxStat"],
        "note": "Aggregated market insights only. No personal data processed.",
    }


@app.get("/prices")
def prices(area: Optional[str] = None, limit: int = 5000) -> list[dict]:
    """Return monthly median prices by county."""
    conn = get_conn()
    try:
        if area:
            rows = conn.execute(
                """
                SELECT county, period_month, sales_volume, median_price
                FROM mart_prices_county_month
                WHERE lower(county) = lower(?)
                ORDER BY period_month
                LIMIT ?;
                """,
                [area, limit],
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT county, period_month, sales_volume, median_price
                FROM mart_prices_county_month
                ORDER BY county, period_month
                LIMIT ?;
                """,
                [limit],
            ).fetchall()
    finally:
        conn.close()

    return [
        {
            "county": r[0],
            "period_month": r[1],
            "sales_volume": r[2],
            "median_price": r[3],
        }
        for r in rows
    ]
