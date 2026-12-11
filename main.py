"""Trilingual Glossary API (English - Turkish - Arabic).

Endpoints:
  GET  /health        -> is the application running?
  GET  /terms         -> list all terms
  GET  /terms/{word}  -> find a term in any of the three languages
  POST /terms         -> add a new term
"""
import time

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from app.logger import OWNER, get_logger

app = FastAPI(title="Trilingual Glossary API", version="1.0.0")
log = get_logger()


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
    duration_ms = round((time.perf_counter() - start) * 1000, 2)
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


@app.get("/health")
def health():
    return {"status": "ok", "terms": len(GLOSSARY), "owner": OWNER}


@app.get("/terms")
def list_terms():
    return GLOSSARY


@app.get("/terms/{word}")
def get_term(word: str):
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
