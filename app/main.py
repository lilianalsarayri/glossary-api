"""Trilingual Glossary API (English - Turkish - Arabic).

Endpoints:
  GET  /health        -> is the application running?
  GET  /terms         -> list all terms
  GET  /terms/{word}  -> find a term in any of the three languages
  POST /terms         -> add a new term
  GET  /metrics       -> numbers for Prometheus (requests, errors, response time)
"""
import os
import random
import time

from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from pydantic import BaseModel, Field

from app.logger import OWNER, get_logger

app = FastAPI(title="Trilingual Glossary API", version="1.0.0")
log = get_logger()

# Share of word lookups that fail on purpose (0.05 = 5%). 0 = never (the default).
FAILURE_RATE = float(os.getenv("FAILURE_RATE", "0"))

# ---- Metrics (the scoreboard numbers that Prometheus collects) ----
# Counter: a number that only goes up, like a tally of requests.
REQUESTS = Counter(
    "glossary_requests_total",
    "Total number of HTTP requests",
    ["method", "path", "status"],
)
# Histogram: records how long each request took, so we can see response time.
LATENCY = Histogram(
    "glossary_request_duration_seconds",
    "How long requests take, in seconds",
    ["method", "path"],
)


class Term(BaseModel):
    en: str = Field(min_length=1)
    tr: str = Field(min_length=1)
    ar: str = Field(min_length=1)


# Data is kept in memory: simple, and enough for this assignment.
GLOSSARY: list[Term] = [
    Term(en="fair", tr="fuar", ar="معرض"),
    Term(en="booth", tr="stant", ar="جناح"),
    Term(en="exhibitor", tr="katılımcı", ar="عارض"),
    Term(en="visitor", tr="ziyaretçi", ar="زائر"),
    Term(en="contract", tr="sözleşme", ar="عقد"),
]


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log every request with its status code and duration."""
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        log.exception("unhandled error", extra={"fields": {"path": request.url.path}})
        raise
    duration = time.perf_counter() - start
    duration_ms = round(duration * 1000, 2)

    # Use the route pattern (/terms/{word}) instead of the real URL (/terms/fuar),
    # so every word does not become a separate line on the dashboard.
    route = request.scope.get("route")
    path = route.path if route else "unknown"

    # Prometheus calls /metrics every 5 seconds: don't count or log those visits.
    if path == "/metrics":
        return response

    REQUESTS.labels(request.method, path, str(response.status_code)).inc()
    LATENCY.labels(request.method, path).observe(duration)

    fields = {
        "method": request.method,
        "path": request.url.path,
        "status": response.status_code,
        "duration_ms": duration_ms,
    }
    if response.status_code >= 500:
        log.error("request failed", extra={"fields": fields})
    elif response.status_code >= 400:
        log.warning("bad request", extra={"fields": fields})
    else:
        log.info("request completed", extra={"fields": fields})
    return response


@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/health")
def health():
    return {"status": "ok", "terms": len(GLOSSARY), "owner": OWNER}


@app.get("/terms")
def list_terms():
    return GLOSSARY


@app.get("/terms/{word}")
def get_term(word: str):
    # Fault injection: when FAILURE_RATE is above 0, some lookups fail on purpose,
    # so we can see real ERROR logs and 500 errors in the monitoring tools.
    if random.random() < FAILURE_RATE:
        log.error("simulated storage failure", extra={"fields": {"word": word}})
        raise HTTPException(status_code=500, detail="Simulated storage failure")
    w = word.strip().lower()
    for term in GLOSSARY:
        if w in (term.en.lower(), term.tr.lower(), term.ar):
            log.info("term found", extra={"fields": {"word": word}})
            return term
    log.warning("term not found", extra={"fields": {"word": word}})
    raise HTTPException(status_code=404, detail=f"'{word}' is not in the glossary")


@app.post("/terms", status_code=201)
def add_term(term: Term):
    if any(t.en.lower() == term.en.lower() for t in GLOSSARY):
        log.warning("duplicate term", extra={"fields": {"word": term.en}})
        raise HTTPException(status_code=409, detail=f"'{term.en}' already exists")
    GLOSSARY.append(term)
    log.info("term added", extra={"fields": {"word": term.en}})
    return term
