from fastapi import HTTPException
from datetime import datetime, timezone, timedelta
import jwt
from passlib.context import CryptContext

from src.config import settings


class AuthService:
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    @staticmethod
    def create_access_token(data: dict) -> str:
        to_encode = data.copy()  # копируем словарь, чтобы не трогать основной
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)  # задаем время жизни токена
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)  # создаем jwt-токен
        return encoded_jwt

    @staticmethod
    def decode_token(token: str) -> dict:
        # Декодирует JWT-токен в словарь с данными
        try:
            return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        except jwt.exceptions.DecodeError:
            raise HTTPException(status_code=401, detail="Неверный токен")

    def verify_password(self, plain_password, hashed_password):
        # Проверяет пароль сырой и хэшированный на соответствие
        return self.pwd_context.verify(plain_password, hashed_password)

    def hash_password(self, password: str) -> str:
        # Хэширует пароль
        return self.pwd_context.hash(password)
