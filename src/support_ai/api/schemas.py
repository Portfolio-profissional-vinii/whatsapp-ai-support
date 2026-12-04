"""Schemas Pydantic para eventos do webhook da Meta (WhatsApp Cloud API).

extra="ignore" garante que campos adicionais enviados pela Meta (contacts,
context, pricing, etc.) não quebrem a desserialização.
"""
from pydantic import BaseModel, ConfigDict, Field


class MetaText(BaseModel):
    """Conteúdo textual de uma mensagem do WhatsApp."""

    model_config = ConfigDict(extra="ignore")
    body: str


class MetaMessage(BaseModel):
    """Mensagem individual dentro de changes[].value.messages[]."""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)

    sender: str = Field(alias="from")
    id: str
    timestamp: str
    type: str
    text: MetaText | None = None


class MetaChangeValue(BaseModel):
    """Objeto value dentro de changes[]."""

    model_config = ConfigDict(extra="ignore")

    messaging_product: str = ""
    messages: list[MetaMessage] = Field(default_factory=list)


class MetaChange(BaseModel):
    """Evento de mudança enviado pela Meta."""

    model_config = ConfigDict(extra="ignore")

    field: str = ""
    value: MetaChangeValue


class MetaEntry(BaseModel):
    """Entrada individual do payload do webhook."""

    model_config = ConfigDict(extra="ignore")

    id: str = ""
    changes: list[MetaChange] = Field(default_factory=list)


class MetaWebhookPayload(BaseModel):
    """Payload raiz enviado pela Meta no POST /webhook."""

    model_config = ConfigDict(extra="ignore")

    object: str = ""
    entry: list[MetaEntry] = Field(default_factory=list)


class IncomingMessage(BaseModel):
    """Mensagem normalizada de texto pronta para o processor."""

    message_id: str
    sender: str
    text: str
    timestamp: str


def extract_text_messages(payload: MetaWebhookPayload) -> list[IncomingMessage]:
    """Extrai apenas mensagens de texto válidas do payload da Meta.

    Eventos de status (entregue/lido) e outros tipos de mídia (imagem, áudio)
    são ignorados nesta etapa, retornando uma lista vazia.
    """
    extracted: list[IncomingMessage] = []
    for entry in payload.entry:
        for change in entry.changes:
            if change.field != "messages":
                continue
            for msg in change.value.messages:
                if msg.type == "text" and msg.text is not None:
                    extracted.append(
                        IncomingMessage(
                            message_id=msg.id,
                            sender=msg.sender,
                            text=msg.text.body,
                            timestamp=msg.timestamp,
                        )
                    )
    return extracted
