# Trilingual Glossary API

A small web API for trade-fair terms in **English, Turkish and Arabic**.
Built for the ESOF401 Software Deployment and Maintenance final assignment
by Lilian Alsrayri.

## Endpoints

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | Shows that the app is running |
| GET | `/terms` | Lists all terms |
| GET | `/terms/{word}` | Finds a term by its English, Turkish or Arabic word |
| POST | `/terms` | Adds a new term (`{"en": "...", "tr": "...", "ar": "..."}`) |

## Run it locally

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open http://localhost:8000/docs to try the endpoints in the browser.

## Run it with Docker

Requires Docker Desktop.

```bash
docker compose up --build
```

Then open http://localhost:8000/docs. Press `Ctrl+C` to stop, or run
`docker compose down` to remove the container.

## Run the tests

```bash
pytest
```

## Logs

The app writes one JSON object per line, with levels INFO (normal requests),
WARNING (4xx errors such as an unknown word) and ERROR (5xx failures).

*More sections (Docker, CI/CD pipeline, monitoring) will be added as the project grows.*
