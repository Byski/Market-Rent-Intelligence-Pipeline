# Irish Housing Intelligence

Read-only pipeline and dashboard for Irish housing data (RTB, PPR, CSO).

## How to run

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Update `config/sources.json` with valid download URLs, then run:

```
python src/ingest/ingest_rtb.py
python src/ingest/ingest_ppr.py
python src/ingest/ingest_cso.py
python src/clean/clean_rtb.py
python src/clean/clean_ppr.py
python src/clean/clean_cso.py
python src/marts/build_marts.py
```

Dashboard:

```
streamlit run src/app/app.py
```

API:

```
uvicorn src.api.main:app --reload
```

## Example usage

- Open the dashboard in your browser after starting Streamlit
- Call the `/prices` endpoint after starting the API (for example: `/prices?area=Dublin`)

## Dependencies

See `requirements.txt`.

## License

No license specified.
