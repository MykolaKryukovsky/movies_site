from django.db import models
from django.contrib.auth.models import User


class Tag(models.Model):
    """
    Модель для представлення тегів (хештегов) до публікацій.

    Attributes:
        name (CharField): Унікальна назва тегу (наприклад, "програмування").
    """
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        """Повертає рядкове представлення тегу у форматі хештегу."""
        return f"#{self.name}"


class Post(models.Model):
    """
    Модель для представлення публікації (поста) у блозі.

    Attributes:
        title (CharField): Заголовок публікації.
        content (TextField): Повний текстовий вміст публікації.
        author (ForeignKey): Зв'язок із користувачем, який створив пост.
        tags (ManyToManyField): Теги, пов'язані з цією публікацією.
        created_at (DateTimeField): Дата та час автоматичного створення поста.
        updated_at (DateTimeField): Дата та час автоматичного оновлення поста.
    """
    title = models.CharField(max_length=255)
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
    tags = models.ManyToManyField(Tag, related_name="posts", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        """Повертає заголовок публікації як її рядкове представлення."""
        return self.title


class Comment(models.Model):
    """
    Модель для представлення коментаря до публікації.

    Attributes:
        post (ForeignKey): Публікація, до якої залишено коментар.
        author (ForeignKey): Користувач, який написав коментар.
        text (TextField): Текстовий вміст коментаря.
        created_at (DateTimeField): Дата та час автоматичного створення коментаря.
    """
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="blog_comments")
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        """Повертає інформацію про автора коментаря та уривок заголовка поста."""
        return f"Коментар від {self.author.username} до поста {self.post.title[:20]}"
