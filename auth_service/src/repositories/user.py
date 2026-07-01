from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from auth_service.src.models import User
from auth_service.src.repositories.base import BaseRepository

class UserRepository(BaseRepository[User]):
    def __init__(self, db: AsyncSession):
        super().__init__(User, db)

    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(select(self.model).where(self.model.email == email))
        return result.scalars().first()