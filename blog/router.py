from typing import List
from django.shortcuts import get_object_or_404
from ninja import Router
from movies.auth import JWTAuth
from .models import Post, Tag, Comment
from .schemas import (
    PostCreateSchema, PostOutSchema,
    CommentCreateSchema, CommentOutSchema
)


blog_router = Router(tags=["Blog Platform"])


@blog_router.post("/posts", response={201: PostOutSchema}, auth=JWTAuth())
async def create_post(request, payload: PostCreateSchema):
    """
    Створює нову публікацію в блозі.

    Асинхронно зберігає пост, прив'язує автентифікованого автора та додає теги.
    Якщо тегів з указаними назвами немає в базі, вони створюються автоматично.

    Args:
        request: Об'єкт запиту з даними автентифікації користувача (request.auth).
        payload (PostCreateSchema): Схема з даними для створення поста (заголовок, вміст, теги).

    Returns:
        Post: Об'єкт створеної публікації з підвантаженими зв'язками.
    """
    post = await Post.objects.acreate(
        title=payload.title,
        content=payload.content,
        author=request.auth
    )

    if payload.tag_names:
        tags_list = []
        for name in payload.tag_names:
            tag, _ = await Tag.objects.aget_or_create(name=name.strip().lower())
            tags_list.append(tag)
        await post.tags.aset(tags_list)

    return await Post.objects.prefetch_related('tags', 'author').aget(
        id=post.post_id if hasattr(post, 'post_id') else post.id)


@blog_router.get("/posts", response=List[PostOutSchema])
async def list_posts(request):
    """
    Повертає список усіх публікацій.

    Асинхронно отримує пости, сортує їх від найновіших до найстаріших
    та оптимізує запити до бази даних за допомогою select_related і prefetch_related.

    Args:
        request: Об'єкт HTTP-запиту.

    Returns:
        list[Post]: Список об'єктів публікацій.
    """
    posts = Post.objects.all().select_related('author').prefetch_related('tags').order_by('-created_at')
    return [p async for p in posts.aiter()]


@blog_router.get("/posts/{post_id}", response=PostOutSchema)
async def get_post(request, post_id: int):
    """
    Повертає детальну інформацію про конкретну публікацію за її ID.

    Args:
        request: Об'єкт HTTP-запиту.
        post_id (int): Унікальний ідентифікатор публікації.

    Returns:
        Post: Об'єкт публікації, якщо її знайдено.
        tuple: Код помилки 404 та повідомлення, якщо пост відсутній.
    """
    try:
        return await Post.objects.select_related('author').prefetch_related('tags').aget(id=post_id)
    except Post.DoesNotExist:
        return 404, {"detail": "Пост не знайдено"}


@blog_router.put("/posts/{post_id}", response=PostOutSchema, auth=JWTAuth())
async def update_post(request, post_id: int, payload: PostCreateSchema):
    """
    Оновлює вміст та теги існуючої публікації.

    Дозволяє редагувати пост лише його безпосередньому автору.

    Args:
        request: Об'єкт запиту з даними автентифікації користувача.
        post_id (int): Унікальний ідентифікатор публікації.
        payload (PostCreateSchema): Нові дані для оновлення публікації.

    Returns:
        Post: Оновлений об'єкт публікації.
        tuple: Код 403 (якщо редагує не автор) або 404 (якщо пост не знайдено).
    """
    try:
        post = await Post.objects.aget(id=post_id)

        if post.author_id != request.auth.id:
            return 403, {"detail": "Ви не є автором цієї публікації"}

        post.title = payload.title
        post.content = payload.content
        await post.asave()

        if payload.tag_names:
            tags_list = []
            for name in payload.tag_names:
                tag, _ = await Tag.objects.aget_or_create(name=name.strip().lower())
                tags_list.append(tag)
            await post.tags.aset(tags_list)

        return await Post.objects.select_related('author').prefetch_related('tags').aget(id=post.id)
    except Post.DoesNotExist:
        return 404, {"detail": "Пост не знайдено"}


@blog_router.delete("/posts/{post_id}", response={204: None}, auth=JWTAuth())
async def delete_post(request, post_id: int):
    """
    Видаляє публікацію за її ID.

    Видалити пост може тільки користувач, який його створив.

    Args:
        request: Об'єкт запиту з даними автентифікації користувача.
        post_id (int): Унікальний ідентифікатор публікації.

    Returns:
        tuple: Код 204 при успішному видаленні, 403 при спробі видалити чужий пост, 404 якщо пост не знайдено.
    """
    try:
        post = await Post.objects.aget(id=post_id)
        if post.author_id != request.auth.id:
            return 403, {"detail": "Ви не можете видалити чужу публікацію"}
        await post.adelete()
        return 204, None
    except Post.DoesNotExist:
        return 404, {"detail": "Пост не знайдено"}


@blog_router.post("/posts/{post_id}/comments", response={201: CommentOutSchema}, auth=JWTAuth())
async def create_comment(request, post_id: int, payload: CommentCreateSchema):
    """
    Створює новий коментар до вказаної публікації.

    Args:
        request: Об'єкт запиту з даними автентифікації автора коментаря.
        post_id (int): Унікальний ідентифікатор публікації, до якої створюється коментар.
        payload (CommentCreateSchema): Текстовий вміст коментаря.

    Returns:
        Comment: Об'єкт створеного коментаря.
        tuple: Код помилки 404, якщо публікації не існує.
    """
    try:
        post = await Post.objects.aget(id=post_id)
    except Post.DoesNotExist:
        return 404, {"detail": "Пост не знайдено"}

    comment = await Comment.objects.acreate(
        post=post,
        author=request.auth,
        text=payload.text
    )
    return await Comment.objects.select_related('author').aget(id=comment.id)


@blog_router.get("/posts/{post_id}/comments", response=List[CommentOutSchema])
async def list_comments(request, post_id: int):
    """
    Повертає список усіх коментарів, залишених під конкретною публікацією.

    Коментарі сортуються в хронологічному порядку (від найстаріших до найновіших).

    Args:
        request: Об'єкт HTTP-запиту.
        post_id (int): Унікальний ідентифікатор публікації.

    Returns:
        list[Comment]: Список об'єктів коментарів для вказаного поста.
    """
    comments = Comment.objects.filter(post_id=post_id).select_related('author').order_by('created_at')
    return [c async for c in comments.aiter()]
