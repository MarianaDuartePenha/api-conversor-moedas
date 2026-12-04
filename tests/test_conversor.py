import pytest
from fastapi.testclient import TestClient
from app.main import app, FALLBACK_RATES


client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_moedas():
    r = client.get("/moedas")
    assert r.status_code == 200
    assert "USD" in r.json()["moedas"]


def test_conversao_mesma_moeda():
    r = client.post("/converter", json={"valor": 10, "de": "USD", "para": "USD"})
    assert r.status_code == 200
    body = r.json()
    assert body["valor_convertido"] == 10.0
    assert body["taxa"] == 1.0


def test_conversao_fallback(monkeypatch):
    async def fake_obter_taxa(de, para):
        return FALLBACK_RATES["BRL"] / FALLBACK_RATES["USD"], "fallback-local"

    monkeypatch.setattr("app.main.obter_taxa", fake_obter_taxa)
    r = client.post("/converter", json={"valor": 100, "de": "USD", "para": "BRL"})
    assert r.status_code == 200
    body = r.json()
    assert body["moeda_destino"] == "BRL"
    assert body["valor_convertido"] == 510.0
    assert body["fonte"] == "fallback-local"


def test_valor_invalido():
    r = client.post("/converter", json={"valor": -5, "de": "USD", "para": "BRL"})
    assert r.status_code == 422
