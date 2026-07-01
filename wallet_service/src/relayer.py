import asyncio
import logging
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

from .models import OutboxEvent
from .config import settings

import json
from aiokafka import AIOKafkaProducer

kafka_producer: AIOKafkaProducer = None

async def init_kafka_producer():
    global kafka_producer
    kafka_producer = AIOKafkaProducer(
        bootstrap_servers=settings.kafka_bootstrap_servers, 
        value_serializer=lambda v: json.dumps(v).encode('utf-8')
    )
    await kafka_producer.start()
    print("🚀 [Wallet Kafka Producer] Connected to Kafka")

async def stop_kafka_producer():
    global kafka_producer
    if kafka_producer:
        await kafka_producer.stop()
        print("🛑 [Wallet Kafka Producer] Disconnected")

# Твоя функція відправки, яка ідеально підходить під консюмер нотифікацій
async def send_transaction_event(email: str, amount: float, tx_type: str):
    global kafka_producer
    if kafka_producer:
        event_data = {"email": email, "amount": amount, "type": tx_type}
        await kafka_producer.send_and_wait(settings.kafka_topic, event_data)
        print(f"📤 [Wallet Kafka] Sent to Kafka: {event_data}")


# --- Налаштування бази даних для Релаєра ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("OutboxRelayer")

# З'єднання з БД гаманців читається з конфігурації середовища
DATABASE_URL = settings.database_url
engine = create_async_engine(DATABASE_URL)


async def run_relayer():
    # 1. Стартуємо твій продюсер Кафки при запуску релаєра
    await init_kafka_producer()
    logger.info("Слухач таблиці Outbox активовано.")

    try:
        while True:
            async with AsyncSession(engine) as session:
                try:
                    # 2. Вигрібаємо пачку необроблених івентів
                    stmt = (
                        select(OutboxEvent)
                        .where(OutboxEvent.processed == False)
                        .order_by(OutboxEvent.created_at.asc())
                        .limit(100)
                        .with_for_update(skip_locked=True)
                    )
                    result = await session.execute(stmt)
                    events = result.scalars().all()

                    if not events:
                        await asyncio.sleep(0.2)  # Якщо подій немає, відпочиваємо 200мс
                        continue

                    logger.info(f"Знайдено {len(events)} нових подій для обробки.")
                    processed_ids = []

                    # 3. Проходимо по кожній події та викликаємо ТВОЮ функцію відправки
                    for event in events:
                        payload = event.payload
                        
                        await send_transaction_event(
                            email=payload.get("email", "test-user@flow.com"),
                            amount=payload.get("amount", 0.0),
                            tx_type=payload.get("tx_type", "Переказ")
                        )
                        processed_ids.append(event.id)

                    # 4. Міняємо статус processed на True для всієї пачки одним махом
                    if processed_ids:
                        update_stmt = (
                            update(OutboxEvent)
                            .where(OutboxEvent.id.in_(processed_ids))
                            .values(processed=True)
                        )
                        await session.execute(update_stmt)
                        await session.commit()
                        logger.info(f"✅ Статус {len(processed_ids)} подій оновлено в true.")

                except Exception as e:
                    logger.error(f"❌ Помилка в ітерації релаєра: {e}")
                    await session.rollback()
                    await asyncio.sleep(2)  # При помилці мережі чекаємо довше
                    
    finally:
        # Якщо релаєр зупиняють (Ctrl+C), коректно закриваємо твій продюсер
        await stop_kafka_producer()

if __name__ == "__main__":
    try:
        asyncio.run(run_relayer())
    except KeyboardInterrupt:
        print("\n🛑 Релаєр зупинено вручну.")