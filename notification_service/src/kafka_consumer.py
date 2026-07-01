import json
from email.mime.text import MIMEText
from aiokafka import AIOKafkaConsumer
import aiosmtplib
from src.config import settings

async def send_email_via_mailpit_async(to_email: str, amount: float, tx_type: str):
    msg = MIMEText(f"Транзакція: {tx_type}, Сума: {amount} USD", 'html', 'utf-8')
    msg['From'] = "no-reply@financeflow.com"
    msg['To'] = to_email
    msg['Subject'] = "🔔 FinanceFlow: Транзакція!"

    try:
        # 🎯 Тепер конект і відправка повністю асинхронні!
        await aiosmtplib.send(
            msg,
            hostname=settings.MAILPIT_HOST,
            port=settings.MAILPIT_PORT
        )
        print(f"📧 [Email] Async mail sent to {to_email}")
    except Exception as e:
        print(f"❌ [Email Error] {e}")

# Наш слухач Кафки, який тепер чекає на транзакції
async def consume_notifications():
    consumer = AIOKafkaConsumer(
        settings.KAFKA_TOPIC,  # 🎯 Замість рядка
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,  # 🎯 Замість рядка
        group_id="notification-group",
        value_deserializer=lambda v: json.loads(v.decode('utf-8'))
    )
    
    await consumer.start()
    print("📥 [Kafka] Notification Service is listening for transactions...")
    
    try:
        async for msg in consumer:
            data = msg.value
            print(f"🔔 [Kafka] Received transaction event: {data}")
            
            # Витягуємо дані з повідомлення Кафки
            user_email = data.get("email")
            amount = data.get("amount")
            tx_type = data.get("type")
            
            # Магія: відправляємо лист!
            await send_email_via_mailpit_async(user_email, amount, tx_type)
            
    except Exception as e:
        print(f"❌ [Kafka Error] {e}")
    finally:
        await consumer.stop()