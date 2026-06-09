import jwt
import datetime
from django.conf import settings
from django.contrib.auth.models import User
from django.core.cache import cache
from ninja.security import HttpBearer
from asgiref.sync import sync_to_async


class JWTAuth(HttpBearer):
    """
    Клас автентифікації на основі JWT токенів для Django Ninja.

    Перевіряє наявність токена в чорному списку кешу, декодує його
    та асинхронно отримує користувача з бази даних.
    """

    async def authenticate(self, request, token):
        """
        Перевіряє JWT токен та автентифікує користувача.

        Метод є асинхронним (async def) для коректної та ефективної
        роботи з асинхронними ендпоїнтами в архітектурі Django Ninja.

        Args:
            request: Об'єкт HTTP-запиту Django.
            token (str): Рядок JWT токена, отриманий із заголовка Authorization.

        Returns:
            User: Об'єкт автентифікованого користувача Django в разі успіху.
            None: Якщо токен недійсний, прострочений або знаходиться в чорному списку.
        """
        try:
            if cache.get(f"token_blacklist_{token}"):
                return None

            payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
            user_id = payload.get("user_id")

            if user_id:
                return await User.objects.aget(id=user_id)

        except (jwt.PyJWTError, User.DoesNotExist):
            return None


def create_jwt_token(user: User) -> str:
    """
    Генерує новий JWT токен для вказаного користувача.

    Використовує актуальний синтаксис часових поясів (timezone-aware datetime)
    для уникнення попереджень Django про "naive" об'єкти часу.

    Args:
        user (User): Об'єкт користувача Django, для якого створюється токен.

    Returns:
        str: Закодований JWT токен у вигляді рядка.
    """
    now = datetime.datetime.now(datetime.timezone.utc)

    payload = {
        "user_id": user.id,
        "username": user.username,
        "exp": now + datetime.timedelta(minutes=settings.JWT_EXP_MINUTES)
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
