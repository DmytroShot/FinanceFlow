from fastapi import FastAPI
from auth_service.src.routes.auth import router as auth_router
from auth_service.src.database import init_db

app = FastAPI(
    title="FinanceFlow - Auth Service",
    version="1.0.0",
    root_path="/auth",
    # Перенаправляємо документацію на унікальний шлях, якщо захочемо зв'язати через Gateway
    docs_url="/docs", 
)

@app.on_event("startup")
async def startup_event():
    # Створюємо таблицю users у базі financeflow_auth
    await init_db()

# Підключаємо ТІЛЬКИ роутер авторизації
app.include_router(auth_router)

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "auth-service"}