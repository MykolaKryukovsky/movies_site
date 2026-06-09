"""
Django settings for movie_project project.
Optimized for Movie Portal Development with Django-Ninja.
"""

import os
from pathlib import Path
import environ  # Инициализируем django-environ

# Путь к корневой папке проекта
BASE_DIR = Path(__file__).resolve().parent.parent

# Чтение переменных из .env файла
env = environ.Env(
    DEBUG=(bool, False)  # По умолчанию DEBUG выключен
)
# Читаем файл .env, если он существует в корне проекта
environ.Env.read_env(os.path.join(BASE_DIR, '.env'))

# 🚨 БЕЗОПАСНОСТЬ: Ключ теперь берется из скрытого файла .env
SECRET_KEY = env('SECRET_KEY', default='django-insecure-fallback-change-this-in-prod')

# Переключатель режима отладки (True для разработки, False для продакшена)
DEBUG = env('DEBUG', default=True)

# Разрешенные хосты (настраиваются через .env)
ALLOWED_HOSTS = env.list('ALLOWED_HOSTS', default=['127.0.0.1', 'localhost', '*'])


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Сторонние библиотеки
    'corsheaders',      # Обработка CORS для внешнего фронтенда (React/Vue/Next.js)
    'imagekit',         # Оптимизация и нарезка постеров

    'movies',
    'blog',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # Должно быть в самом вверху для CORS запросов
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'movie_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',  # ДОБАВЛЕНО: Исправляет ошибку проверки системы admin.E403
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'movie_project.wsgi.application'
ASGI_APPLICATION = 'movie_project.asgi.application'  # Добавлено для работы Django-Ninja через Uvicorn


# База данных (в .env можно переключить на PostgreSQL одной строкой)
DATABASES = {
    'default': env.db('DATABASE_URL', default='postgres://movie_user:movie_password@127.0.0.1:5432/movie_db')
}


# Высокопроизводительное кэширование через django-redis (для списков фильмов в router.py)
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": env('REDIS_URL', default='redis://127.0.0.1:6379/0'),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        }
    }
}


# ==============================================================================
# НАСТРОЙКИ АУТЕНТИФИКАЦИИ JWT (Критично для auth.py)
# ==============================================================================
JWT_SECRET = SECRET_KEY
JWT_ALGORITHM = "HS256"
JWT_EXP_MINUTES = 60


# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# Настройки локализации под кинопортал
LANGUAGE_CODE = 'ru'  # Изменено на русский для удобства админки
TIME_ZONE = 'Europe/Kyiv'  # Настройте ваш часовой пояс
USE_I18N = True
USE_TZ = True


# ==============================================================================
# СТАТИКА И МЕДИАФАЙЛЫ (Критично для постеров и интерфейса)
# ==============================================================================
# Статические файлы (CSS, JS, иконки интерфейса)
STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'  # Сюда собирается статика для продакшена

# Медиафайлы (Постеры фильмов, скриншоты, аватарки пользователей)
MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'  # Папка, куда физически будут падать картинки


# ==============================================================================
# НАСТРОЙКИ CORS (Для доступа фронтенда к Django-Ninja API)
# ==============================================================================
# Если фронтенд на локальном хосте (например, Next.js на порту 3000)
CORS_ALLOWED_ORIGINS = env.list('CORS_ALLOWED_ORIGINS', default=[
    'http://localhost:3000',
    'http://127.0.0.1:3000',
])
CORS_ALLOW_ALL_ORIGINS = True  # Разрешаем все подключения для удобного тестирования в Postman без ошибок CORS

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
