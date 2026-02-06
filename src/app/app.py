from pathlib import Path

import duckdb
import streamlit as st

# This app reads pre-built marts from DuckDB and plots them.
ROOT_PATH = Path(__file__).resolve().parents[2]
DB_PATH = ROOT_PATH / "warehouse" / "irish_housing.duckdb"

st.set_page_config(page_title="Irish Housing Intelligence", layout="wide")
st.title("Irish Housing Intelligence")

if not DB_PATH.exists():
    st.info("DuckDB not found. Run the pipeline to build marts.")
    st.stop()

conn = duckdb.connect(str(DB_PATH), read_only=True)

tables = [t[0] for t in conn.execute("SHOW TABLES;").fetchall()]
if not tables:
    st.info("No tables found. Run the marts build.")
    st.stop()

selected = st.selectbox("Select a table", tables)
st.subheader(selected)

if selected == "mart_prices_county_month":
    # We fetch the full list of counties from DuckDB so the dropdown is complete.
    counties_df = conn.execute(
        "SELECT DISTINCT county FROM mart_prices_county_month WHERE county IS NOT NULL ORDER BY county"
    ).df()
    counties = counties_df["county"].tolist()
    county = st.selectbox("County", counties)
    # Pull all rows for the chosen county to plot the full history.
    chart_df = conn.execute(
        """
        SELECT county, period_month, sales_volume, median_price
        FROM mart_prices_county_month
        WHERE county = ?
        ORDER BY period_month;
        """,
        [county],
    ).df()
    st.line_chart(chart_df.set_index("period_month")["median_price"])
    st.dataframe(chart_df, use_container_width=True)
else:
    # For other tables, just show a preview with a simple row limit.
    limit = st.slider("Row limit", min_value=100, max_value=5000, value=500, step=100)
    df = conn.execute(f"SELECT * FROM {selected} LIMIT {limit};").df()
    st.dataframe(df, use_container_width=True)

conn.close()
