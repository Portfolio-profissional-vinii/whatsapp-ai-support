"""Testes unitários do webhook e do health check.

Usamos o TestClient do FastAPI (síncrono) — sem asyncio, sem servidor real.
O TestClient usa httpx por baixo e simula requests HTTP diretamente no app.
"""
from fastapi.testclient import TestClient

from support_ai.config import settings
from support_ai.main import app

client = TestClient(app)


def test_health_ok():
    """GET /health deve retornar 200 e {"status": "ok"}."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_webhook_verify_ok():
    """GET /webhook com token correto deve retornar 200 e o challenge em texto puro."""
    response = client.get(
        "/webhook",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": settings.meta_verify_token,
            "hub.challenge": "meu_challenge_123",
        },
    )
    assert response.status_code == 200
    assert response.text == "meu_challenge_123"


def test_webhook_verify_wrong_token():
    """GET /webhook com token errado deve retornar 403."""
    response = client.get(
        "/webhook",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": "token_errado",
            "hub.challenge": "qualquer_coisa",
        },
    )
    assert response.status_code == 403
