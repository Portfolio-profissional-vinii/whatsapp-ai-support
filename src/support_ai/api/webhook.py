"""Webhook da Meta Platform.

GET /webhook  — verificação do endpoint (desafio da Meta).
POST /webhook — recebimento de eventos de mensagens com validação HMAC-SHA256.
"""
import hashlib
import hmac

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse
from pydantic import ValidationError

from support_ai.api.schemas import MetaWebhookPayload, extract_text_messages
from support_ai.config import settings
from support_ai.processor import MessageProcessor

router = APIRouter(prefix="/webhook", tags=["webhook"])

_default_processor = MessageProcessor()


def get_processor() -> MessageProcessor:
    """Dependência FastAPI que fornece o MessageProcessor ativo."""
    return _default_processor


def verify_signature(
    raw_body: bytes,
    signature_header: str | None,
    app_secret: str,
) -> bool:
    """Valida o header X-Hub-Signature-256 enviado pela Meta.

    Usa hmac.compare_digest (tempo constante) para evitar timing attacks
    e falha fechada (retorna False) se app_secret não estiver configurado.
    """
    if (
        not app_secret
        or not signature_header
        or not signature_header.startswith("sha256=")
    ):
        return False

    digest = hmac.new(
        app_secret.encode("utf-8"),
        raw_body,
        hashlib.sha256,
    ).hexdigest()
    expected = f"sha256={digest}"
    return hmac.compare_digest(signature_header, expected)


@router.get("", response_class=PlainTextResponse)
def verify_webhook(
    hub_mode: str = Query(alias="hub.mode", default=""),
    hub_verify_token: str = Query(alias="hub.verify_token", default=""),
    hub_challenge: str = Query(alias="hub.challenge", default=""),
) -> PlainTextResponse:
    """Verificação do webhook pela Meta (GET /webhook)."""
    if hub_mode == "subscribe" and hub_verify_token == settings.meta_verify_token:
        return PlainTextResponse(content=hub_challenge, status_code=200)
    return PlainTextResponse(content="Forbidden", status_code=403)


@router.post("")
async def receive_webhook(
    request: Request,
    x_hub_signature_256: str | None = Header(default=None),
    processor: MessageProcessor = Depends(get_processor),
) -> dict[str, object]:
    """Recebe eventos do WhatsApp via Meta, valida assinatura e aplica idempotência."""
    raw_body = await request.body()
    if not verify_signature(raw_body, x_hub_signature_256, settings.meta_app_secret):
        raise HTTPException(status_code=403, detail="Invalid signature")

    try:
        payload = MetaWebhookPayload.model_validate_json(raw_body)
    except ValidationError as exc:
        raise HTTPException(status_code=422, detail=exc.errors()) from exc

    messages = extract_text_messages(payload)
    processed = 0
    duplicates = 0

    for msg in messages:
        result = processor.process(msg)
        if result.status == "accepted":
            processed += 1
        else:
            duplicates += 1

    return {"status": "ok", "processed": processed, "duplicates": duplicates}
