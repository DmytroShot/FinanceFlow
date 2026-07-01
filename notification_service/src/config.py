from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "FinanceFlow - Notification Service"
    
    # Pydantic сам візьме значення з ENV, якщо вони там є
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    KAFKA_TOPIC: str = "wallet_transactions"
    MAILPIT_HOST: str = "localhost"
    MAILPIT_PORT: int = 1025

    # Налаштування для читання .env файлу
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()