"""Structured JSON logging for the glossary API.

Every log line is printed as one JSON object, for example:
{"time": "...", "level": "INFO", "message": "term found", "owner": "Lilian Alsrayri", "word": "fair"}

JSON logs are easy for tools like Grafana Loki to search and filter by level.
"""
import json
import logging
import os
from datetime import datetime, timezone

# Shown in every log line so the teacher can see whose system it is.
OWNER = os.getenv("STUDENT_NAME", "Lilian Alsrayri")


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "time": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "owner": OWNER,
        }
        # Extra fields passed with logger.info("...", extra={"fields": {...}})
        entry.update(getattr(record, "fields", {}))
        return json.dumps(entry, ensure_ascii=False)


def get_logger(name: str = "glossary") -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JsonFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False
    return logger
