# boltIQ Web Scraping & Data Enrichment (DataShake)

Exploration tooling for [DataShake](https://www.datashake.com/) APIs: Social Search, Review Scraper, and Ecommerce Search.

> **Branch:** Use `clean` for the current tree (single commit, no smoke notebook). Legacy `main` may still exist until an org admin sets `clean` as the default branch.

## Contents

| Path | Description |
|------|-------------|
| `notebooks/Datashake API.ipynb` | Full API walkthrough (social, reviews, ecommerce) |
| `notebooks/datashake_api_smoke.ipynb` | Shorter smoke tests per API |
| `scripts/streamlit_datashake.py` | Streamlit dashboard for GLP-1 / Bolt Intelligence exploration |

## Setup

```bash
uv sync
cp .env.example .env
# Edit .env and set DATASHAKE_API_KEY
```

## Run the dashboard

```bash
uv run streamlit run scripts/streamlit_datashake.py
```

Open [http://localhost:8501](http://localhost:8501) and enter your API key in the sidebar (or rely on `.env` if the notebook loaders are used).

## Notebooks

```bash
uv sync --group dev
uv run jupyter notebook notebooks/
```

Credentials are read from `DATASHAKE_API_KEY` in `.env` — never commit `.env` or paste keys into notebooks.

## APIs covered

- **Social Search** — `platform.datashake.com/social-search/api/v2` (`x-api-key`)
- **Review Scraper** — `app.datashake.com/api/v2` (`spiderman-token`)
- **Ecommerce Search** — `ecommerce-api.datashake.com` (`x-api-key`, webhook callback)
