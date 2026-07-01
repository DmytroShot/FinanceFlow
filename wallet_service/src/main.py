from fastapi import FastAPI
from src.routes.finance import router as finance_router
from src.database import init_db

app = FastAPI(
    title="FinanceFlow - Wallet Service",
    version="1.0.0",
    root_path="/finance",
    docs_url="/docs",
)


@app.on_event("startup")
async def startup_event():
    # 1. Створюємо таблиці в базі даних (OutboxEvent тепер теж тут створиться)
    await init_db()
    print("✅ [Wallet Service] Database initialized")
    
    # ❌ Kafka Producer звідси прибрали! Тепер сервіс стартує миттєво.


@app.on_event("shutdown")
async def shutdown_event():
    # ❌ Більше не треба закривати Кафку, бо ми до неї не підключалися
    print("🛑 [Wallet Service] Service stopped")


# Підключаємо фінансові роутери
app.include_router(finance_router)

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "wallet-service"}