"""Testes unitários do webhook e do health check.

Usamos o TestClient do FastAPI (síncrono) — sem asyncio, sem servidor real.
O TestClient usa httpx por baixo e simula requests HTTP diretamente no app.
"""
import hashlib
import hmac
import json

import pytest
from fastapi.testclient import TestClient

from support_ai.api.webhook import get_processor
from support_ai.config import settings
from support_ai.main import app
from support_ai.processor import MessageProcessor

client = TestClient(app)

TEST_APP_SECRET = "test_meta_app_secret"


def _sign_payload(payload: dict, secret: str = TEST_APP_SECRET) -> tuple[bytes, str]:
    """Serializa o payload e gera o header X-Hub-Signature-256 igual à Meta."""
    raw_body = json.dumps(payload).encode("utf-8")
    digest = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return raw_body, f"sha256={digest}"


@pytest.fixture(autouse=True)
def _isolated_webhook_env(monkeypatch: pytest.MonkeyPatch):
    """Garante secret previsível e processor limpo em cada teste."""
    monkeypatch.setattr(settings, "meta_app_secret", TEST_APP_SECRET)
    fresh_processor = MessageProcessor()
    app.dependency_overrides[get_processor] = lambda: fresh_processor
    yield
    app.dependency_overrides.clear()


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


def test_webhook_post_valid_message(sample_whatsapp_message: dict):
    """POST /webhook com assinatura válida deve extrair e processar a mensagem."""
    raw_body, signature = _sign_payload(sample_whatsapp_message)
    response = client.post(
        "/webhook",
        content=raw_body,
        headers={
            "Content-Type": "application/json",
            "X-Hub-Signature-256": signature,
        },
    )
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "processed": 1, "duplicates": 0}


def test_webhook_post_invalid_signature(sample_whatsapp_message: dict):
    """POST /webhook com assinatura errada deve retornar 403."""
    raw_body = json.dumps(sample_whatsapp_message).encode("utf-8")
    response = client.post(
        "/webhook",
        content=raw_body,
        headers={
            "Content-Type": "application/json",
            "X-Hub-Signature-256": "sha256=assinatura_invalida",
        },
    )
    assert response.status_code == 403


def test_webhook_post_missing_signature(sample_whatsapp_message: dict):
    """POST /webhook sem header X-Hub-Signature-256 deve retornar 403."""
    response = client.post("/webhook", json=sample_whatsapp_message)
    assert response.status_code == 403


def test_webhook_post_ignores_status_event():
    """Eventos de status (entregue/lido) devem retornar 200 sem processar mensagem."""
    payload = {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "id": "WABA_ID",
                "changes": [
                    {
                        "field": "messages",
                        "value": {
                            "messaging_product": "whatsapp",
                            "statuses": [{"id": "wamid.1", "status": "delivered"}],
                        },
                    }
                ],
            }
        ],
    }
    raw_body, signature = _sign_payload(payload)
    response = client.post(
        "/webhook",
        content=raw_body,
        headers={
            "Content-Type": "application/json",
            "X-Hub-Signature-256": signature,
        },
    )
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "processed": 0, "duplicates": 0}


def test_webhook_post_ignores_non_text_message():
    """Mensagens que não são texto (ex.: imagem) devem ser ignoradas com 200 OK."""
    payload = {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "id": "WABA_ID",
                "changes": [
                    {
                        "field": "messages",
                        "value": {
                            "messaging_product": "whatsapp",
                            "messages": [
                                {
                                    "from": "5511999999999",
                                    "id": "wamid.img1",
                                    "timestamp": "1700000000",
                                    "type": "image",
                                    "image": {"id": "media_123"},
                                }
                            ],
                        },
                    }
                ],
            }
        ],
    }
    raw_body, signature = _sign_payload(payload)
    response = client.post(
        "/webhook",
        content=raw_body,
        headers={
            "Content-Type": "application/json",
            "X-Hub-Signature-256": signature,
        },
    )
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "processed": 0, "duplicates": 0}


def test_webhook_post_duplicate_message_is_idempotent(sample_whatsapp_message: dict):
    """Enviar o mesmo message_id duas vezes não deve processar duplicado."""
    raw_body, signature = _sign_payload(sample_whatsapp_message)
    headers = {
        "Content-Type": "application/json",
        "X-Hub-Signature-256": signature,
    }

    first = client.post("/webhook", content=raw_body, headers=headers)
    second = client.post("/webhook", content=raw_body, headers=headers)

    assert first.status_code == 200
    assert first.json() == {"status": "ok", "processed": 1, "duplicates": 0}
    assert second.status_code == 200
    assert second.json() == {"status": "ok", "processed": 0, "duplicates": 1}
