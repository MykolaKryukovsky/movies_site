from pydantic import BaseModel, Field, model_validator
from datetime import date, datetime
from typing import List, Optional


class AuthRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str


class GenreSchema(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


class GenreCreateSchema(BaseModel):
    name: str


class ReviewCreateSchema(BaseModel):
    rating: int = Field(..., ge=1, le=10)
    text: str


class ReviewOutSchema(BaseModel):
    id: int
    author_username: str
    rating: int
    text: str
    created_at: datetime

    class Config:
        from_attributes = True

    @model_validator(mode='before')
    @classmethod
    def get_author_username(cls, data):
        if hasattr(data, 'author'):
            # Если это объект модели Django
            data.author_username = data.author.username
        elif isinstance(data, dict) and 'author' in data:
            # Если это словарь (на случай ручного тестирования)
            data['author_username'] = data['author'].username
        return data


class MovieCreateSchema(BaseModel):
    title: str
    description: str
    release_date: date
    is_current_release: bool = False
    genre_ids: List[int] = []


class MovieOutSchema(BaseModel):
    id: int
    title: str
    description: str
    release_date: date
    is_current_release: bool
    genres: List[GenreSchema]
    average_rating: Optional[float] = None

    class Config:
        from_attributes = True
