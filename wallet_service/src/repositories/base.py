from typing import Generic, Type, TypeVar, Sequence
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

# Створюємо змінну типу для нашої моделі БД
ModelType = TypeVar("ModelType")

class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], db: AsyncSession):
        self.model = model
        self.db = db

    async def get_by_id(self, id: int, with_for_update: bool = False) -> ModelType | None:
        statement = select(self.model).where(self.model.id == id)
        
        if with_for_update:
            statement = statement.with_for_update()
            
        result = await self.db.execute(statement)
        return result.scalars().first()

    async def get_all(self, skip: int = 0, limit: int = 100) -> Sequence[ModelType]:
        result = await self.db.execute(select(self.model).offset(skip).limit(limit))
        return result.scalars().all()

    async def create(self, obj_in_data: dict) -> ModelType:
        db_obj = self.model(**obj_in_data)
        self.db.add(db_obj)
        # УВАГА: ми НЕ робимо тут commit()! Чому? Бо комітити транзакцію 
        # має право тільки сервіс або Unit of Work, коли вся робота завершена.
        await self.db.flush()  # flush генерує ID об'єкта в БД, але не закриває транзакцію
        return db_obj

    async def delete(self, id: int) -> bool:
        obj = await self.get_by_id(id)
        if obj:
            await self.db.delete(obj)
            await self.db.flush()
            return True
        return False