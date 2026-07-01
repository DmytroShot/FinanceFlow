import os

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    database_url: str
    database_echo: bool = False
    secret_key: str  # 💡 Має бути ТОЧНО ТАКИМ ЖЕ, як і в auth_service
    algorithm: str = "HS256"
    kafka_bootstrap_servers: str = "kafka:9092"  # Kafka сервери для реляєра
    kafka_topic: str = "wallet_transactions"  # Kafka топік для подій
    
    # Вказуємо явно читати .env з папки wallet_service
    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"),
        env_file_encoding="utf-8",
        env_case_sensitive=False,  # 👈 СУПЕР-ВАЖЛИВО! Каже Pydantic ігнорувати регістр (SECRET_KEY == secret_key)
        extra="ignore"  # ігнорувати інші змінні, якщо вони є в .env
    )

settings = Settings()