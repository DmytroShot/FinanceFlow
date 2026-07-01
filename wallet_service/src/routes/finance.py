from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
# Переконайся, що get_session імпортовано з твого файлу конфігурації бази
from src.database import get_session 
from src.schemas.finance import *
from src.services.finance import FinanceService
from src.repositories.wallet import WalletRepository
from src.routes.deps import get_current_user

import grpc
import src.auth_pb2 as auth_pb2
import src.auth_pb2_grpc as auth_pb2_grpc
# from src.kafka_producer import send_transaction_event

router = APIRouter(tags=["Finance"])


# Функція, яка робить запит до сусіднього мікросервісу через gRPC
async def verify_user_exists_via_grpc(user_id: int) -> bool:
    async with grpc.aio.insecure_channel('auth_service:50051') as channel:
        stub = auth_pb2_grpc.AuthInternalServiceStub(channel)
        try:
            response = await stub.CheckUserStatus(auth_pb2.UserStatusRequest(user_id=user_id))
            return response.is_exists
        except grpc.RpcError:
            # Якщо auth_service вимкнений, гасимо запит з помилкою 500
            raise HTTPException(status_code=500, detail="Сервіс авторизації недоступний")
        

@router.post("/wallets", response_model=WalletResponse, status_code=201)
async def create_wallet(
    payload: WalletCreate,
    db: AsyncSession = Depends(get_session),
    current_user_id: int = Depends(get_current_user)
):
    user_exists = await verify_user_exists_via_grpc(current_user_id)

    if not user_exists:
        raise HTTPException(status_code=404, detail="Користувача з таким ID не існує в системі!")

    wallet_repo = WalletRepository(db)

    wallet_data = payload.model_dump()
    wallet_data["user_id"] = current_user_id

    wallet = await wallet_repo.create(wallet_data)
    await db.commit() 
    return wallet




@router.get("/wallets", response_model=list[WalletResponse])
async def list_wallets(
    db: AsyncSession = Depends(get_session),
    current_user_id: int = Depends(get_current_user) 
):
    wallet_repo = WalletRepository(db)

    wallets = await wallet_repo.get_user_wallets(current_user_id)
    return wallets


@router.post("/transfers")
async def make_transfer(
        payload: TransferRequest,
        db: AsyncSession = Depends(get_session), 
        current_user_id: int = Depends(get_current_user)
    ):
    # Ініціалізуємо сервіс і передаємо йому сесію
    finance_service = FinanceService(db)

    try:
        await finance_service.transfer_money(
            user_id=current_user_id,
            from_wallet_id=payload.from_wallet_id,
            to_wallet_id=payload.to_wallet_id,
            amount=payload.amount
        )

        # await send_transaction_event(
        #     email="test-user@flow.com", # Тимчасовий хардкод для тесту
        #     amount=float(payload.amount),
        #     tx_type="Вихідний переказ"
        # )

    except ValueError as e:
        # Якщо сервіс викине помилку (мало грошей абощо), ми повернемо красивий HTTP 400 Bad Request
        raise HTTPException(status_code=400, detail=str(e))

    return {"status": "success", "message": "Переказ успішно виконано"}



@router.post("/deposit")
async def make_deposit(
        payload: DepositRequest,
        db: AsyncSession = Depends(get_session), 
        current_user_id: int = Depends(get_current_user)
    ):
    finance_service = FinanceService(db)

    try:
        # Викликаємо метод сервісу й отримуємо новий баланс
        new_balance = await finance_service.deposit_money(
            user_id=current_user_id,
            wallet_id=payload.wallet_id,
            amount=payload.amount
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {
        "status": "success", 
        "message": f"Рахунок успішно поповнено. Поточний баланс: {new_balance} USD"
    }