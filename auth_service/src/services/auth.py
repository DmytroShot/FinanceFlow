from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from sqlalchemy.ext.asyncio import AsyncSession
from auth_service.src.repositories.user import UserRepository
from auth_service.src.config import settings

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Use SECRET_KEY from config
SECRET_KEY = settings.secret_key

class AuthService:
    def __init__(self, db: AsyncSession):
        self.user_repo = UserRepository(db)
        self.db = db

    def hash_password(self, password: str) -> str:
        """Хешує пароль за допомогою bcrypt."""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Перевіряє, чи збігається введений пароль з хешем."""
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

    def create_access_token(self, data: dict) -> str:
        """Генерує JWT токен."""
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        to_encode.update({"exp": expire})
        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    async def register_user(self, user_data: dict) -> object:
        """Реєстрація нового користувача зі створенням дефолтного гаманця."""
        existing_user = await self.user_repo.get_by_email(user_data["email"])
        if existing_user:
            raise ValueError("Користувач з таким email вже існує")

        # Хешуємо пароль перед збереженням!
        user_data["hashed_password"] = self.hash_password(user_data.pop("password"))
        
        user = await self.user_repo.create(user_data)
        await self.db.commit()
        return user

    async def authenticate_user(self, email: str, password: str) -> str:
        """Перевіряє логін/пароль та повертає JWT-токен."""
        user = await self.user_repo.get_by_email(email)
        if not user or not self.verify_password(password, user.hashed_password):
            raise ValueError("Неправильний email або пароль")

        # В токен зашиваємо id користувача
        token = self.create_access_token({"sub": str(user.id)})
        return token