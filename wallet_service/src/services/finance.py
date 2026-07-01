from datetime import datetime
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession
from src.repositories.wallet import WalletRepository
from src.repositories.transaction import TransactionRepository
from src.models import OutboxEvent

class FinanceService:
    def __init__(self, db: AsyncSession):
        self.db = db
        # Ініціалізуємо потрібні репозиторії всередині сервісу
        self.wallet_repo = WalletRepository(db)
        self.transaction_repo = TransactionRepository(db)

    # async def transfer_money(self, user_id: int, from_wallet_id: int, to_wallet_id: int, amount: float) -> bool:
    #     """
    #     БЕЗПЕЧНИЙ ПЕРЕКАЗ ГРОШЕЙ (Паттерн Unit of Work в дії).
    #     Або виконуються всі кроки разом, або база відкочується до початкового стану.
    #     """
    #     if amount <= 0:
    #         raise ValueError("Сума переказу повинна бути більшою за нуль")

    #     # 1. Знаходимо обидва гаманці через репозиторій
    #     from_wallet = await self.wallet_repo.get_by_id(from_wallet_id, with_for_update=True)
    #     to_wallet = await self.wallet_repo.get_by_id(to_wallet_id, with_for_update=True)

    #     if not from_wallet or not to_wallet:
    #         raise ValueError("Один із гаманців не знайдено")
        
    #     if from_wallet.user_id != user_id:
    #         raise ValueError("Ви можете переказувати гроші тільки з власних гаманців")

    #     # 2. Перевіряємо, чи достатньо коштів на гаманці-відправнику
    #     if from_wallet.balance < amount:
    #         raise ValueError(f"Недостатньо коштів на гаманці '{from_wallet.name}'")

    #     # 3. Змінюємо баланси об'єктів (поки що тільки в пам'яті Python/SQLAlchemy)
    #     from_wallet.balance -= amount
    #     to_wallet.balance += amount

    #     # 4. Фіксуємо фінансові транзакції в історію
    #     expense_data = {
    #         "wallet_id": from_wallet_id,
    #         "amount": -amount,
    #         "type": "expense",
    #         "category": "Transfer",
    #         "description": f"Переказ на гаманець {to_wallet.name}"
    #     }
    #     income_data = {
    #         "wallet_id": to_wallet_id,
    #         "amount": amount,
    #         "type": "income",
    #         "category": "Transfer",
    #         "description": f"Переказ з гаманця {from_wallet.name}"
    #     }

    #     await self.transaction_repo.create(expense_data)
    #     await self.transaction_repo.create(income_data)
        
    #     # 5. 🔥 КРИТИЧНИЙ КРОК: Робимо один єдиний commit на всю операцію!
    #     # Якщо будь-який рядок вище впав би з помилкою, комміт би не викликався,
    #     # і база даних повернула б баланси назад (Rollback).
    #     await self.db.commit()
    #     return True


    async def transfer_money(self, user_id: int, from_wallet_id: int, to_wallet_id: int, amount: Decimal) -> bool:
        """
        БЕЗПЕЧНИЙ ПЕРЕКАЗ ГРОШЕЙ (Unit of Work + Pessimistic Locking + Transactional Outbox).
        Повністю захищений від Race Condition під час навантажувальних тестів.
        """
        if amount <= Decimal("0.00"):
            raise ValueError("Сума переказу повинна бути більшою за нуль")

        # 1. 🔥 КРИТИЧНО ДЛЯ HIGHLOAD: Блокуємо рядки в БД через with_for_update=True
        # Тепер паралельні запити вишикуються в чергу на рівні бази даних
        from_wallet = await self.wallet_repo.get_by_id(from_wallet_id, with_for_update=True)
        to_wallet = await self.wallet_repo.get_by_id(to_wallet_id, with_for_update=True)

        if not from_wallet or not to_wallet:
            raise ValueError("Один із гаманців не знайдено")
        
        if from_wallet.user_id != user_id:
            raise ValueError("Ви можете переказувати гроші тільки з власних гаманців")

        # 2. Перевірка балансу тепер залізобетонна, бо дані ніхто паралельно не змінить
        if from_wallet.balance < amount:
            raise ValueError(f"Недостатньо коштів на гаманці '{from_wallet.name}'")

        # 3. Змінюємо баланси
        from_wallet.balance -= amount
        to_wallet.balance += amount

        # 4. Фіксуємо фінансові транзакції в історію
        expense_data = {
            "wallet_id": from_wallet_id,
            "amount": -amount,
            "type": "expense",
            "category": "Transfer",
            "description": f"Переказ на гаманець {to_wallet.name}"
        }
        income_data = {
            "wallet_id": to_wallet_id,
            "amount": amount,
            "type": "income",
            "category": "Transfer",
            "description": f"Переказ з гаманця {from_wallet.name}"
        }

        await self.transaction_repo.create(expense_data)
        await self.transaction_repo.create(income_data)
        
        # 5. 🔥 ДОДАЄМО В ТРАНЗАКЦІЮ TRANSACTIONAL OUTBOX
        outbox_event = OutboxEvent(
            event_type="wallet_transfer_completed",
            payload={
                "amount": float(amount), # Конвертуємо в float суто для JSON
                "from_wallet_id": from_wallet_id,
                "to_wallet_id": to_wallet_id,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
        self.db.add(outbox_event) # Додаємо об'єкт прямо в сесію Unit of Work
        
        # 6. Робимо один єдиний commit на ВСІ операції (Баланси + Транзакції + Outbox)
        await self.db.commit()
        return True
    


    async def deposit_money(self, user_id: int, wallet_id: int, amount: float) -> float:
        """
        ПОПОВНЕННЯ ГАМАНЦЯ.
        Знаходить гаманець, перевіряє власника, збільшує баланс і створює запис про транзакцію.
        Повертає оновлений баланс гаманця.
        """
        if amount <= 0:
            raise ValueError("Сума поповнення повинна бути більшою за нуль")

        # 1. Знаходимо гаманець через репозиторій
        wallet = await self.wallet_repo.get_by_id(wallet_id, with_for_update=True)

        if not wallet:
            raise ValueError("Гаманець не знайдено")
        
        if wallet.user_id != user_id:
            raise ValueError("Ви можете поповнювати тільки власні гаманці")

        # 2. Збільшуємо баланс (поки що в пам'яті Python)
        wallet.balance += amount

        # 3. Фіксуємо фінансову транзакцію в історію
        income_data = {
            "wallet_id": wallet_id,
            "amount": amount,
            "type": "income",
            "category": "Deposit",
            "description": "Поповнення рахунку (Top-up)"
        }
        await self.transaction_repo.create(income_data)

        # 4. Зберігаємо зміни в базу даних
        await self.db.commit()
        
        # Повертаємо новий баланс, щоб роутер міг віддати його користувачу
        return float(wallet.balance)