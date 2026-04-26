# SOCIALLYTICS BI Dashboard

Streamlit app — SOCIALLYTICS · Friendly+ · Business Intelligence

## Files

| File | Role |
|------|------|
| `app.py` | Streamlit dashboard (Q1–Q4) |
| `db.py` | SQLite schema + seed data |
| `requirements.txt` | Python dependencies |

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Cloud (GitHub)

1. Push this folder to a GitHub repository (public or private).
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**.
3. Select your repo, branch `main`, main file `app.py`.
4. Click **Deploy** — done.

> The SQLite database is created automatically on first run.
