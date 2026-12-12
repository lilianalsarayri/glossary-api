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

This starts three containers:

| Service | Address | What it is |
|---|---|---|
| App | http://localhost:8000/docs | The glossary API |
| Prometheus | http://localhost:9090 | Collects metrics from `/metrics` every 5 seconds |
| Grafana | http://localhost:3000/d/glossary-api | Dashboard "Glossary API – Lilian Alsrayri" |
| Loki | (inside Grafana → Explore) | Stores and searches the app's logs |
| Alloy | http://localhost:12345 | Sends the app's logs from Docker to Loki |

Press `Ctrl+C` to stop, or run `docker compose down` to remove the containers.

## Generate traffic

In a second terminal, while the system is running:

```bash
python3 scripts/traffic.py
```

It sends 200 requests, mostly normal ones plus some errors (404, 409, 422),
so the dashboard and logs have something to show.

## Monitoring

- `/metrics` exposes `glossary_requests_total` (requests by endpoint and status code)
  and `glossary_request_duration_seconds` (response time).
- `prometheus/prometheus.yml` tells Prometheus to scrape the app.
- `prometheus/alerts.yml` has two alert rules: the app is down, and too many 404 errors.
  See them at http://localhost:9090/alerts.
- `grafana/provisioning/` sets up the Prometheus data source and the dashboard
  automatically, so no manual clicking is needed.

## Logging (Grafana Loki + Alloy)

- The app writes one JSON log line per event (INFO, WARNING, ERROR).
- In Docker, `FAILURE_RATE=0.05` makes 5% of word lookups fail on purpose (HTTP 500),
  so ERROR logs appear during the traffic test.
- `alloy/config.alloy`: Grafana Alloy reads the `glossary-api` container's logs
  from Docker, copies the JSON `level` field into a label, and sends the lines to Loki.
- Grafana has a Loki data source. The dashboard has a "Log lines per minute (by level)"
  chart and a "Warning and error logs" list.
- To search: Grafana → Explore → Loki, for example
  `{container="glossary-api", level="ERROR"}` (filter by level) or
  `{container="glossary-api"} |= "banana"` (search for a word).

## CI/CD pipeline

`.github/workflows/ci.yml` runs on every push to `main`:
build → test → package (Docker image) → push to GitHub Container Registry.

## Run the tests

```bash
pytest
```

## Logs

The app writes one JSON object per line, with levels INFO (normal requests),
WARNING (4xx errors such as an unknown word) and ERROR (5xx failures).

*More sections (Docker, CI/CD pipeline, monitoring) will be added as the project grows.*
