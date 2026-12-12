from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_find_term_in_each_language():
    for word in ["fair", "fuar", "معرض"]:
        r = client.get(f"/terms/{word}")
        assert r.status_code == 200
        assert r.json()["en"] == "fair"


def test_unknown_term_returns_404():
    assert client.get("/terms/banana").status_code == 404


def test_add_term_and_reject_duplicate():
    new = {"en": "catalogue", "tr": "katalog", "ar": "كتالوج"}
    assert client.post("/terms", json=new).status_code == 201
    assert client.post("/terms", json=new).status_code == 409


def test_missing_field_is_rejected():
    assert client.post("/terms", json={"en": "price"}).status_code == 422


def test_metrics_endpoint():
    client.get("/health")
    r = client.get("/metrics")
    assert r.status_code == 200
    assert "glossary_requests_total" in r.text


def test_simulated_failure_returns_500(monkeypatch):
    import app.main as main
    monkeypatch.setattr(main, "FAILURE_RATE", 1.0)
    assert client.get("/terms/fair").status_code == 500
