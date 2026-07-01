from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.models import Wallet
from src.repositories.base import BaseRepository

class WalletRepository(BaseRepository[Wallet]):
    def __init__(self, db: AsyncSession):
        # Передаємо модель Wallet в базовий конструктор
        super().__init__(Wallet, db)

    # Додатковий метод, якого немає в базовому репозиторії
    async def get_user_wallets(self, user_id: int) -> Sequence[Wallet]:
        result = await self.db.execute(select(self.model).where(self.model.user_id == user_id))
        return result.scalars().all()