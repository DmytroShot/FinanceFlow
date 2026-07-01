from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.models import Transaction
from src.repositories.base import BaseRepository


class TransactionRepository(BaseRepository[Transaction]):
    def __init__(self, db: AsyncSession):
        super().__init__(Transaction, db)

    async def get_wallet_transactions(self, wallet_id: int):
        result = await self.db.execute(
            select(self.model).where(self.model.wallet_id == wallet_id).order_by(self.model.created_at.desc())
        )
        return result.scalars().all()

    