"""Fixtures e configuração global dos testes."""
import pytest


@pytest.fixture
def sample_whatsapp_message():
    """Payload de mensagem WhatsApp da Meta."""
    return {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",
                "changes": [
                    {
                        "value": {
                            "messaging_product": "whatsapp",
                            "metadata": {
                                "display_phone_number": "15550000000",
                                "phone_number_id": "PHONE_NUMBER_ID",
                            },
                            "messages": [
                                {
                                    "from": "5511999999999",
                                    "id": "wamid.test123",
                                    "timestamp": "1700000000",
                                    "type": "text",
                                    "text": {"body": "Olá, quero saber sobre produtos"},
                                }
                            ],
                        },
                        "field": "messages",
                    }
                ],
            }
        ],
    }

