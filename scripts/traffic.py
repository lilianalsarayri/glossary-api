"""Send test traffic to the glossary API so the dashboard has something to show.

It mixes normal requests with a few errors (unknown words, duplicates, bad input).

Run it while the system is up:
    python3 scripts/traffic.py            # 200 requests
    python3 scripts/traffic.py 500        # 500 requests
"""
import json
import random
import sys
import time
import urllib.error
import urllib.request

BASE = "http://localhost:8000"
GOOD_WORDS = ["fair", "fuar", "معرض", "booth", "stant", "visitor", "ziyaretçi", "contract", "عقد"]
BAD_WORDS = ["banana", "keyboard", "xyz"]


def call(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        BASE + urllib.request.quote(path), data=data, method=method,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def main(total: int):
    counts = {}
    for i in range(total):
        roll = random.random()
        if roll < 0.10:
            status = call("GET", "/health")
        elif roll < 0.25:
            status = call("GET", "/terms")
        elif roll < 0.75:
            status = call("GET", f"/terms/{random.choice(GOOD_WORDS)}")
        elif roll < 0.90:
            status = call("GET", f"/terms/{random.choice(BAD_WORDS)}")       # 404
        elif roll < 0.95:
            status = call("POST", "/terms", {"en": "fair", "tr": "fuar", "ar": "معرض"})  # 409
        else:
            status = call("POST", "/terms", {"en": "price"})                 # 422
        counts[status] = counts.get(status, 0) + 1
        time.sleep(random.uniform(0.05, 0.3))
    print("Done. Status codes:", dict(sorted(counts.items())))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 200)
