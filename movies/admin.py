from django.contrib import admin
from django.utils.safestring import mark_safe

from .models import Genre, Movie, Review


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    """
    Налаштування інтерфейсу адміністрування для моделі жанрів (Genre).

    Атрибути:
        list_display (tuple): Поля, що відображаються у списку жанрів.
        search_fields (tuple): Поля, за якими доступний пошук.
    """
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    """
    Налаштування інтерфейсу адміністрування для моделі фільмів (Movie).

    Включає відображення мініатюр постерів, фільтрацію за жанрами та датами,
    а також велике прев'ю постера на сторінці редагування фільму.

    Attributes:
        list_display (tuple): Поля для відображення у загальному списку фільмів.
        search_fields (tuple): Поля для текстового пошуку фільмів.
        list_filter (tuple): Поля, за якими можна фільтрувати список.
        filter_horizontal (tuple): Зручний інтерфейс вибору зв'язків Many-to-Many.
        readonly_fields (tuple): Поля, доступні лише для читання.
    """
    list_display = ('id', 'get_poster_preview', 'title', 'release_date', 'is_current_release')
    search_fields = ('title', 'description')
    list_filter = ('is_current_release', 'genres', 'release_date')
    filter_horizontal = ('genres',)
    readonly_fields = ('get_poster_preview_large',)

    @admin.display(description='Постер')
    def get_poster_preview(self, obj):
        """
        Генерує невелику мініатюру постера для загального списку фільмів.

        Args:
            obj (Movie): Екземпляр моделі фільму.

        Returns:
            SafeString/str: HTML-тег зображення або текст-заглушка.
        """
        if obj.poster:
            return mark_safe(f'<img src="{obj.poster.url}" width="50" style="border-radius: 4px;" />')
        return "Немає постера"

    @admin.display(description='Поточний постер')
    def get_poster_preview_large(self, obj):
        """
        Генерує велике прев'ю постера для форми редагування фільму.

        Args:
            obj (Movie): Екземпляр моделі фільму.

        Returns:
            SafeString/str: HTML-тег зображення або текст-заглушка.
        """
        if obj.poster:
            return mark_safe(f'<img src="{obj.poster.url}" width="200" style="border-radius: 8px;" />')
        return "Постер ще не завантажено"


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """
    Налаштування інтерфейсу адміністрування для моделі відгуків (Review).

    Дозволяє модераторам шукати відгуки за текстом, назвою фільму або автором,
    а також фільтрувати їх за оцінкою та датою створення.

    Attributes:
        list_display (tuple): Поля для відображення у списку відгуків.
        list_filter (tuple): Поля для швидкої фільтрації відгуків.
        search_fields (tuple): Поля, за якими працює глобальний пошук.
        readonly_fields (tuple): Поля, закриті від редагування.
    """
    list_display = ('id', 'movie', 'author', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('text', 'movie__title', 'author__username')
    readonly_fields = ('created_at',)
