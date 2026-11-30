"""Webhook da Meta Platform.

GET /webhook  — verificação do endpoint (desafio da Meta).
POST /webhook — recebimento de eventos (implementado em etapa futura).

Fluxo de verificação (GET):
  A Meta envia hub.mode="subscribe", hub.verify_token e hub.challenge.
  Se o token bater com META_VERIFY_TOKEN, devolvemos hub.challenge em texto puro.
  Caso contrário, retornamos 403 Forbidden.
"""
from fastapi import APIRouter, Query
from fastapi.responses import PlainTextResponse

from support_ai.config import settings

router = APIRouter(prefix="/webhook", tags=["webhook"])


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
