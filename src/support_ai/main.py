"""Ponto de entrada da aplicação FastAPI."""
from fastapi import FastAPI

from support_ai.api.webhook import router as webhook_router

app = FastAPI(
    title="WhatsApp AI Support",
    description="Sistema multiagentes de atendimento via WhatsApp.",
    version="0.1.0",
)

app.include_router(webhook_router)


@app.get("/health", tags=["infra"])
def health() -> dict[str, str]:
    """Health check — usado pelo CI e pelo load balancer."""
    return {"status": "ok"}
