# import json
# from aiokafka import AIOKafkaProducer

# kafka_producer: AIOKafkaProducer = None

# async def init_kafka_producer():
#     global kafka_producer
#     kafka_producer = AIOKafkaProducer(
#         bootstrap_servers="kafka:9092",
#         value_serializer=lambda v: json.dumps(v).encode('utf-8')
#     )
#     await kafka_producer.start()
#     print("🚀 [Wallet Kafka Producer] Connected to Kafka")

# async def stop_kafka_producer():
#     global kafka_producer
#     if kafka_producer:
#         await kafka_producer.stop()
#         print("🛑 [Wallet Kafka Producer] Disconnected")

# async def send_transaction_event(email: str, amount: float, tx_type: str):
#     global kafka_producer
#     if kafka_producer:
#         event_data = {"email": email, "amount": amount, "type": tx_type}
#         # Шлемо в топік wallet_transactions
#         await kafka_producer.send_and_wait("wallet_transactions", event_data)
#         print(f"📤 [Wallet Kafka] Sent to Kafka: {event_data}")