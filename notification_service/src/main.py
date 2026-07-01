import asyncio
from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.config import settings
from src.kafka_consumer import consume_notifications

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 🚀 Створюємо фонову таску для слухача Кафки при старті
    kafka_task = asyncio.create_task(consume_notifications())
    print(f"🚀 {settings.APP_NAME} is starting up...")
    yield
    # 🛑 Скасовуємо таску при зупинці контейнера
    kafka_task.cancel()
    print(f"🛑 {settings.APP_NAME} is shutting down...")

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "ok", "service": settings.APP_NAME}