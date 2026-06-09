from pydantic import BaseModel, model_validator
from datetime import datetime
from typing import List


class TagSchema(BaseModel):
    """
    Схема для повного відображення інформації про тег.

    Використовується для серіалізації існуючих тегів у базі даних.
    """
    id: int
    name: str

    class Config:
        from_attributes = True


class TagCreateSchema(BaseModel):
    """
    Схема для валідації даних при створенні нового тегу.
    """
    name: str


class CommentCreateSchema(BaseModel):
    """
    Схема для валідації вхідних даних під час написання нового коментаря.
    """
    text: str


class CommentOutSchema(BaseModel):
    """
    Схема для вихідних даних коментаря.

    Автоматично трансформує вкладений об'єкт автора (User) у плаский рядок
    із його іменем користувача (username).
    """
    id: int
    author_username: str
    text: str
    created_at: datetime

    class Config:
        from_attributes = True

    @model_validator(mode='before')
    @classmethod
    def get_comment_author(cls, data):
        """
        Перед-валідатор для витягування юзернейму автора коментаря.

        Додає динамічний атрибут 'author_username' до об'єкта, якщо у нього є
        зв'язок із моделлю автора, для коректної подальшої серіалізації.
        """
        if hasattr(data, 'author'):
            data.author_username = data.author.username
        return data


class PostCreateSchema(BaseModel):
    """
    Схема для валідації вхідних даних при створенні або оновленні публікації.

    Attributes:
        title (str): Заголовок майбутньої публікації.
        content (str): Текстовий вміст публікації.
        tag_names (List[str]): Список назв тегів, наприклад: ["python", "django"].
    """
    title: str
    content: str
    tag_names: List[str] = []  # Передаємо масив рядків


class PostOutSchema(BaseModel):
    """
    Схема для повного та розгорнутого відображення публікації у відповідях API.

    Включає список пов'язаних тегів та ім'я автора замість його ID.
    """
    id: int
    title: str
    content: str
    author_username: str
    tags: List[TagSchema]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

    @model_validator(mode='before')
    @classmethod
    def get_post_author(cls, data):
        """
        Перед-валідатор для витягування юзернейму автора публікації.

        Отримує значення 'username' з об'єкта зв'язаного користувача Django
        та записує його в поле 'author_username' до того, як Pydantic почне збірку схеми.
        """
        if hasattr(data, 'author'):
            data.author_username = data.author.username
        return data
