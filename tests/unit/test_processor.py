"""Testes unitários do MessageProcessor e idempotência."""
from support_ai.api.schemas import IncomingMessage
from support_ai.processor import MessageProcessor


def _make_message(message_id: str) -> IncomingMessage:
    return IncomingMessage(
        message_id=message_id,
        sender="5511999999999",
        text="Olá, preciso de ajuda",
        timestamp="1700000000",
    )


def test_processor_accepts_new_message():
    """Primeira ocorrência de um message_id deve ser aceita."""
    processor = MessageProcessor()
    result = processor.process(_make_message("wamid.001"))

    assert result.status == "accepted"
    assert result.message_id == "wamid.001"


def test_processor_rejects_duplicate_message():
    """Segunda ocorrência do mesmo message_id deve ser marcada como duplicada."""
    processor = MessageProcessor()
    first = processor.process(_make_message("wamid.001"))
    second = processor.process(_make_message("wamid.001"))

    assert first.status == "accepted"
    assert second.status == "duplicate"


def test_processor_evicts_oldest_when_max_seen_reached():
    """Quando o cache atinge max_seen, o ID mais antigo sai para evitar uso infinito."""
    processor = MessageProcessor(max_seen=2)

    assert processor.process(_make_message("wamid.1")).status == "accepted"
    assert processor.process(_make_message("wamid.2")).status == "accepted"
    assert processor.process(_make_message("wamid.3")).status == "accepted"

    # wamid.2 ainda está no cache (duplicada); wamid.1 foi removido (aceito de novo)
    assert processor.process(_make_message("wamid.2")).status == "duplicate"
    assert processor.process(_make_message("wamid.1")).status == "accepted"
