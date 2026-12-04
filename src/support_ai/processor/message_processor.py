"""Message processor — garante idempotência no processamento de mensagens.

Por que idempotência é obrigatória em webhooks?
  A Meta Platform opera com entrega "at-least-once": se houver atraso ou falha
  de rede, ela reenvia o mesmo evento com o mesmo `message_id`. Sem controle
  de idempotência, o usuário receberia duas respostas para a mesma pergunta.
"""
from collections import OrderedDict
from dataclasses import dataclass
from typing import Literal

from support_ai.api.schemas import IncomingMessage


@dataclass(frozen=True, slots=True)
class ProcessResult:
    """Resultado do processamento de uma mensagem pelo MessageProcessor."""

    status: Literal["accepted", "duplicate"]
    message_id: str


class MessageProcessor:
    """Processa mensagens recebidas evitando execuções duplicadas em memória.

    Usa um OrderedDict com capacidade máxima (`max_seen`) para funcionar como
    cache FIFO limitado e impedir crescimento infinito de memória.
    Em etapas futuras, essa verificação migrará para Redis ou PostgreSQL.
    """

    def __init__(self, max_seen: int = 10_000) -> None:
        if max_seen <= 0:
            raise ValueError("max_seen deve ser maior que zero.")
        self._max_seen = max_seen
        self._seen: OrderedDict[str, None] = OrderedDict()

    def process(self, message: IncomingMessage) -> ProcessResult:
        """Registra a mensagem se for inédita; caso contrário sinaliza duplicata."""
        if message.message_id in self._seen:
            return ProcessResult(status="duplicate", message_id=message.message_id)

        if len(self._seen) >= self._max_seen:
            self._seen.popitem(last=False)

        self._seen[message.message_id] = None
        return ProcessResult(status="accepted", message_id=message.message_id)
