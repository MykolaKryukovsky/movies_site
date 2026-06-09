from typing import List, Optional
from django.shortcuts import get_object_or_404
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db.models import Avg
from django.db.models.functions import Round
from django.core.cache import cache
from ninja import Router

from .models import Movie, Genre, Review
from .schemas import (
    AuthRequest, TokenResponse, MovieCreateSchema, MovieOutSchema,
    GenreSchema, GenreCreateSchema, ReviewCreateSchema, ReviewOutSchema
)
from .auth import JWTAuth, create_jwt_token


auth_router = Router(tags=["Authentication"])
movie_router = Router(tags=["Movies & Content"])


@auth_router.post("/register", response={201: str, 400: str})
async def register(request, data: AuthRequest):
    if await User.objects.filter(username=data.username).aexists():
        return 400, "Пользователь уже существует"
    await User.objects.acreate_user(username=data.username, password=data.password)
    return 201, "Успешная регистрация"


@auth_router.post("/login", response={200: TokenResponse, 401: str})
def login(request, data: AuthRequest):
    user = authenticate(username=data.username, password=data.password)
    if not user:
        return 401, "Неверные учетные данные"
    token = create_jwt_token(user)
    return 200, {"access_token": token}


@movie_router.post("/movies", response={201: MovieOutSchema}, auth=JWTAuth())
async def create_movie(request, payload: MovieCreateSchema):
    movie = await Movie.objects.acreate(
        title=payload.title,
        description=payload.description,
        release_date=payload.release_date,
        is_current_release=payload.is_current_release
    )
    if payload.genre_ids:
        genres = list(Genre.objects.filter(id__in=payload.genre_ids))
        await movie.genres.aset(genres)

    cache.clear()

    return await Movie.objects.annotate(average_rating=Round(Avg('reviews__rating'), 1)).aget(id=movie.id)


@movie_router.get("/movies", response=List[MovieOutSchema])
def list_movies(
        request,
        genre_id: Optional[int] = None,
        min_rating: Optional[float] = None,
        is_current: Optional[bool] = None
):
    cache_key = f"movies_cache_g{genre_id}_r{min_rating}_c{is_current}"
    cached_data = cache.get(cache_key)
    if cached_data:
        return cached_data

    movies = Movie.objects.annotate(
        average_rating=Round(Avg('reviews__rating'), 1)
    ).prefetch_related('genres')

    if genre_id:
        movies = movies.filter(genres__id=genre_id)
    if is_current is not None:
        movies = movies.filter(is_current_release=is_current)
    if min_rating:
        movies = movies.filter(average_rating__gte=min_rating)

    result = list(movies)
    cache.set(cache_key, result, timeout=300)  # Кэшируем результат в Redis на 5 минут
    return result


@movie_router.get("/movies/search", response=List[MovieOutSchema])
async def search_movies(request, title: str):
    movies = Movie.objects.filter(title__icontains=title).annotate(
        average_rating=Round(Avg('reviews__rating'), 1)
    ).prefetch_related('genres')

    return [m async for m in movies.aiter()]


@movie_router.get("/movies/{movie_id}", response=MovieOutSchema)
async def get_movie(request, movie_id: int):
    try:
        return await Movie.objects.annotate(
            average_rating=Round(Avg('reviews__rating'), 1)
        ).prefetch_related('genres').aget(id=movie_id)
    except Movie.DoesNotExist:
        return 404, {"detail": "Фильм не найден"}


@movie_router.put("/movies/{movie_id}", response=MovieOutSchema, auth=JWTAuth())
async def update_movie(request, movie_id: int, payload: MovieCreateSchema):
    try:
        movie = await Movie.objects.aget(id=movie_id)

        for attr, value in payload.model_dump(exclude={'genre_ids'}).items():
            setattr(movie, attr, value)

        if payload.genre_ids:
            genres = list(Genre.objects.filter(id__in=payload.genre_ids))
            await movie.genres.aset(genres)

        await movie.asave()
        cache.clear()

        return await Movie.objects.annotate(average_rating=Round(Avg('reviews__rating'), 1)).aget(id=movie.id)
    except Movie.DoesNotExist:
        return 404, {"detail": "Фильм не найден"}


@movie_router.delete("/movies/{movie_id}", response={204: None}, auth=JWTAuth())
async def delete_movie(request, movie_id: int):
    try:
        movie = await Movie.objects.aget(id=movie_id)
        await movie.adelete()
        cache.clear()
        return 204, None
    except Movie.DoesNotExist:
        return 404, {"detail": "Фильм не найден"}


@movie_router.post("/genres", response={201: GenreSchema}, auth=JWTAuth())
async def create_genre(request, payload: GenreCreateSchema):
    genre = await Genre.objects.acreate(name=payload.name)
    return 201, genre


@movie_router.get("/genres", response=List[GenreSchema])
async def list_genres(request):
    return [g async for g in Genre.objects.all().aiter()]


@movie_router.post("/movies/{movie_id}/reviews", response={201: ReviewOutSchema}, auth=JWTAuth())
async def create_review(request, movie_id: int, payload: ReviewCreateSchema):
    try:
        movie = await Movie.objects.aget(id=movie_id)
    except Movie.DoesNotExist:
        return 404, {"detail": "Фильм не найден"}

    review = await Review.objects.acreate(
        movie=movie,
        author=request.auth,
        rating=payload.rating,
        text=payload.text
    )
    cache.clear()

    return await Review.objects.select_related('author').aget(id=review.id)
