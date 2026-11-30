"""Configurações da aplicação via pydantic-settings.

pydantic-settings lê automaticamente variáveis de ambiente e o arquivo .env,
sem precisar de python-dotenv. Basta definir os campos aqui e instanciar Settings().
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  # ignora variáveis de ambiente não declaradas aqui
    )

    # === Meta / WhatsApp ===
    meta_verify_token: str = "dev_verify_token"
    meta_app_secret: str = ""
    meta_access_token: str = ""
    whatsapp_phone_number_id: str = ""

    # === App ===
    environment: str = "development"
    log_level: str = "INFO"


# Instância global — importar como: from support_ai.config import settings
settings = Settings()
