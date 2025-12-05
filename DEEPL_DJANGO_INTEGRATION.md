# 🌍 Интеграция DeepL с Django + django-modeltranslation

Полное руководство по добавлению автоматического перевода в Django-проект с использованием DeepL API и django-modeltranslation.

---

## 📋 Содержание

1. [Установка зависимостей](#1-установка-зависимостей)
2. [Настройка django-modeltranslation](#2-настройка-django-modeltranslation)
3. [Регистрация моделей для перевода](#3-регистрация-моделей-для-перевода)
4. [Создание утилиты для DeepL](#4-создание-утилиты-для-deepl)
5. [Интеграция в Django Admin](#5-интеграция-в-django-admin)
6. [Настройка API для фронтенда](#6-настройка-api-для-фронтенда)
7. [Миграции базы данных](#7-миграции-базы-данных)
8. [Тестирование](#8-тестирование)

---

## 1. Установка зависимостей

### Шаг 1.1: Установите пакеты

```bash
pip install django-modeltranslation deepl
```

### Шаг 1.2: Добавьте в requirements.txt

```txt
django-modeltranslation==0.18.12
deepl==1.18.0
```

### Шаг 1.3: Получите API ключ DeepL

1. Зарегистрируйтесь на [DeepL API](https://www.deepl.com/pro-api)
2. Получите API ключ (Free или Pro)
3. Добавьте в `.env` файл:

```env
DEEPL_AUTH_KEY=your-api-key-here
```

---

## 2. Настройка django-modeltranslation

### Шаг 2.1: Обновите `settings.py`

```python
# settings.py

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Мультиязычность - ВАЖНО: modeltranslation должен быть ПЕРЕД вашими приложениями
    'modeltranslation',
    
    # Ваши приложения
    'apps.posts',
    'apps.common',
]

# Языковые настройки
LANGUAGE_CODE = 'ru'  # Основной язык
USE_I18N = True

# Поддерживаемые языки
LANGUAGES = (
    ('ru', 'Русский'),
    ('kk', 'Қазақша'),
    ('en', 'English'),
)

# Настройки django-modeltranslation
MODELTRANSLATION_DEFAULT_LANGUAGE = 'ru'  # Основной язык
MODELTRANSLATION_LANGUAGES = ('ru', 'kk', 'en')  # Все поддерживаемые языки
MODELTRANSLATION_FALLBACK_LANGUAGES = ('ru', 'en')  # Резервные языки

# DeepL API ключ
DEEPL_AUTH_KEY = os.getenv('DEEPL_AUTH_KEY')
```

### Шаг 2.2: Обновите `MIDDLEWARE` (опционально)

Если нужна поддержка языковых префиксов в URL:

```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',  # Для i18n
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]
```

---

## 3. Регистрация моделей для перевода

### Шаг 3.1: Создайте файл `translation.py` в вашем приложении

Создайте файл `apps/posts/translation.py`:

```python
from modeltranslation.translator import register, TranslationOptions
from .models import Post, Author


@register(Post)
class PostTranslationOptions(TranslationOptions):
    """
    Регистрация полей модели Post для перевода.
    Для каждого поля будут созданы: field_ru, field_kk, field_en
    """
    fields = ('title', 'subtitle', 'content')
    required_languages = ('ru',)  # Только русский обязателен


@register(Author)
class AuthorTranslationOptions(TranslationOptions):
    """
    Регистрация полей модели Author для перевода.
    """
    fields = ('name', 'bio')
    required_languages = ('ru',)
```

### Шаг 3.2: Пример модели

```python
# models.py
from django.db import models


class Author(models.Model):
    name = models.CharField(max_length=200)
    bio = models.TextField(blank=True)
    email = models.EmailField()
    
    def __str__(self):
        return self.name


class Post(models.Model):
    title = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=300, blank=True)
    content = models.TextField()
    author = models.ForeignKey(Author, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.title
```

---

## 4. Создание утилиты для DeepL

### Шаг 4.1: Создайте структуру директорий

```bash
mkdir -p apps/common/utils
touch apps/common/utils/__init__.py
touch apps/common/utils/deepl_translator.py
```

### Шаг 4.2: Создайте класс DeepLTranslator

Файл `apps/common/utils/deepl_translator.py`:

```python
"""
Утилита для автоматического перевода текста с использованием DeepL API.
Поддерживает бета-языки (например, казахский).
"""

import deepl
from django.conf import settings
from typing import Optional


class DeepLTranslator:
    """
    Класс для работы с DeepL API.

    Особенности:
    - Поддержка бета-языков (KK - казахский)
    - Автоматическое определение исходного языка
    - Обработка ошибок
    """

    # Языки в бета-тестировании (требуют специального флага)
    BETA_LANGUAGES = {'KK'}

    # Маппинг кодов языков Django -> DeepL
    LANGUAGE_MAP = {
        'ru': 'RU',
        'kk': 'KK',
        'en': 'EN-US',
    }

    def __init__(self):
        """Инициализация клиента DeepL."""
        auth_key = settings.DEEPL_AUTH_KEY
        if not auth_key:
            raise ValueError("DEEPL_AUTH_KEY не найден в настройках")

        self.translator = deepl.Translator(auth_key)

    def translate(
        self,
        text: str,
        target_lang: str,
        source_lang: Optional[str] = None
    ) -> Optional[str]:
        """
        Переводит текст на целевой язык.

        Args:
            text: Текст для перевода
            target_lang: Код целевого языка ('ru', 'kk', 'en')
            source_lang: Код исходного языка (опционально, определяется автоматически)

        Returns:
            Переведенный текст или None в случае ошибки

        Example:
            >>> translator = DeepLTranslator()
            >>> result = translator.translate("Hello", "ru")
            >>> print(result)  # "Привет"
        """
        if not text or not text.strip():
            return None

        try:
            # Конвертируем коды языков
            target_lang_code = self.LANGUAGE_MAP.get(target_lang, target_lang.upper())
            source_lang_code = None
            if source_lang:
                source_lang_code = self.LANGUAGE_MAP.get(source_lang, source_lang.upper())

            # Параметры для перевода
            translate_params = {
                'text': text,
                'target_lang': target_lang_code,
            }

            if source_lang_code:
                translate_params['source_lang'] = source_lang_code

            # Если целевой язык - бета-язык, добавляем специальный параметр
            if target_lang_code in self.BETA_LANGUAGES:
                translate_params['extra_body_parameters'] = {
                    'enable_beta_languages': True
                }

            # Выполняем перевод
            result = self.translator.translate_text(**translate_params)

            return result.text

        except deepl.DeepLException as e:
            print(f"Ошибка DeepL API: {e}")
            return None
        except Exception as e:
            print(f"Неожиданная ошибка при переводе: {e}")
            return None

    def translate_fields(
        self,
        instance,
        fields: list,
        source_lang: str = 'ru',
        target_langs: list = None
    ) -> dict:
        """
        Переводит несколько полей модели на целевые языки.

        Args:
            instance: Экземпляр модели Django
            fields: Список имен полей для перевода
            source_lang: Исходный язык (по умолчанию 'ru')
            target_langs: Список целевых языков (по умолчанию ['kk', 'en'])

        Returns:
            Словарь с переведенными значениями: {field_lang: translated_text}

        Example:
            >>> translator = DeepLTranslator()
            >>> post = Post.objects.get(id=1)
            >>> translations = translator.translate_fields(
            ...     post,
            ...     fields=['title', 'content'],
            ...     source_lang='ru',
            ...     target_langs=['kk', 'en']
            ... )
            >>> # Результат: {'title_kk': '...', 'title_en': '...', 'content_kk': '...', ...}
        """
        if target_langs is None:
            target_langs = ['kk', 'en']

        translations = {}

        for field_name in fields:
            # Получаем значение поля на исходном языке
            source_field = f"{field_name}_{source_lang}"
            source_value = getattr(instance, source_field, None)

            if not source_value:
                continue

            # Переводим на каждый целевой язык
            for target_lang in target_langs:
                target_field = f"{field_name}_{target_lang}"

                # Проверяем, не заполнено ли уже поле (не перезаписываем ручные правки)
                current_value = getattr(instance, target_field, None)
                if current_value:
                    continue

                # Выполняем перевод
                translated = self.translate(source_value, target_lang, source_lang)
                if translated:
                    translations[target_field] = translated

        return translations


# Singleton instance
_translator_instance = None


def get_translator() -> DeepLTranslator:
    """
    Возвращает singleton экземпляр DeepLTranslator.

    Returns:
        DeepLTranslator: Экземпляр переводчика
    """
    global _translator_instance
    if _translator_instance is None:
        _translator_instance = DeepLTranslator()
    return _translator_instance
```

### Шаг 4.3: Обновите `apps/common/utils/__init__.py`

```python
from .deepl_translator import DeepLTranslator, get_translator

__all__ = ['DeepLTranslator', 'get_translator']
```

---

## 5. Интеграция в Django Admin

### Шаг 5.1: Обновите `admin.py`

Файл `apps/posts/admin.py`:

```python
from django.contrib import admin
from modeltranslation.admin import TabbedTranslationAdmin
from .models import Post, Author
from apps.common.utils import get_translator


@admin.register(Author)
class AuthorAdmin(TabbedTranslationAdmin):
    """
    Админка для модели Author с поддержкой мультиязычности.
    """
    list_display = ['id', 'name', 'email']
    search_fields = ['name_ru', 'email']

    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'email')
        }),
        ('Биография', {
            'fields': ('bio',)
        }),
    )

    def save_model(self, request, obj, form, change):
        """
        Автоматический перевод при сохранении.
        Переводит только пустые поля, не перезаписывает ручные правки.
        """
        super().save_model(request, obj, form, change)

        # Получаем переводчик
        translator = get_translator()

        # Переводим поля
        translations = translator.translate_fields(
            obj,
            fields=['name', 'bio'],
            source_lang='ru',
            target_langs=['kk', 'en']
        )

        # Применяем переводы
        if translations:
            for field, value in translations.items():
                setattr(obj, field, value)
            obj.save()


@admin.register(Post)
class PostAdmin(TabbedTranslationAdmin):
    """
    Админка для модели Post с поддержкой мультиязычности.
    """
    list_display = ['id', 'title', 'author', 'created_at']
    list_filter = ['created_at', 'author']
    search_fields = ['title_ru', 'subtitle_ru', 'content_ru']
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'subtitle', 'author')
        }),
        ('Содержание', {
            'fields': ('content',)
        }),
    )

    def save_model(self, request, obj, form, change):
        """
        Автоматический перевод при сохранении.
        """
        super().save_model(request, obj, form, change)

        translator = get_translator()

        translations = translator.translate_fields(
            obj,
            fields=['title', 'subtitle', 'content'],
            source_lang='ru',
            target_langs=['kk', 'en']
        )

        if translations:
            for field, value in translations.items():
                setattr(obj, field, value)
            obj.save()
```

---

## 6. Настройка API для фронтенда

### Шаг 6.1: Создайте сериализаторы

Файл `apps/posts/serializers.py`:

```python
from rest_framework import serializers
from .models import Post, Author


class AuthorSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Author.
    Возвращает все языковые версии полей.
    """
    # Явно добавляем все языковые версии
    name_ru = serializers.CharField(required=False, allow_blank=True)
    name_kk = serializers.CharField(required=False, allow_blank=True)
    name_en = serializers.CharField(required=False, allow_blank=True)
    bio_ru = serializers.CharField(required=False, allow_blank=True)
    bio_kk = serializers.CharField(required=False, allow_blank=True)
    bio_en = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Author
        fields = [
            'id', 'name', 'email', 'bio',
            'name_ru', 'name_kk', 'name_en',
            'bio_ru', 'bio_kk', 'bio_en'
        ]


class PostSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Post.
    Возвращает все языковые версии полей.
    """
    author = AuthorSerializer(read_only=True)

    # Явно добавляем все языковые версии
    title_ru = serializers.CharField(required=False, allow_blank=True)
    title_kk = serializers.CharField(required=False, allow_blank=True)
    title_en = serializers.CharField(required=False, allow_blank=True)
    subtitle_ru = serializers.CharField(required=False, allow_blank=True)
    subtitle_kk = serializers.CharField(required=False, allow_blank=True)
    subtitle_en = serializers.CharField(required=False, allow_blank=True)
    content_ru = serializers.CharField(required=False, allow_blank=True)
    content_kk = serializers.CharField(required=False, allow_blank=True)
    content_en = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Post
        fields = [
            'id', 'title', 'subtitle', 'content', 'author', 'created_at',
            'title_ru', 'title_kk', 'title_en',
            'subtitle_ru', 'subtitle_kk', 'subtitle_en',
            'content_ru', 'content_kk', 'content_en'
        ]
```

### Шаг 6.2: Пример ответа API

```json
{
  "count": 1,
  "results": [
    {
      "id": 1,
      "title": "Заголовок на русском",
      "title_ru": "Заголовок на русском",
      "title_kk": "Орысша тақырып",
      "title_en": "Title in Russian",
      "subtitle": "Подзаголовок",
      "subtitle_ru": "Подзаголовок",
      "subtitle_kk": "Кіші тақырып",
      "subtitle_en": "Subtitle",
      "content": "Содержание статьи...",
      "content_ru": "Содержание статьи...",
      "content_kk": "Мақала мазмұны...",
      "content_en": "Article content...",
      "author": {
        "id": 1,
        "name": "Иван Иванов",
        "name_ru": "Иван Иванов",
        "name_kk": "Иван Иванов",
        "name_en": "Ivan Ivanov",
        "email": "ivan@example.com"
      },
      "created_at": "2025-12-04T10:00:00Z"
    }
  ]
}
```

### Шаг 6.3: Использование на фронтенде

```javascript
// React/Vue/Angular пример
const response = await fetch('/api/posts/');
const data = await response.json();

// Переключение языка на фронтенде
const currentLang = 'kk'; // или 'ru', 'en'
const post = data.results[0];

// Отображаем нужный язык
const title = post[`title_${currentLang}`] || post.title_ru;
const content = post[`content_${currentLang}`] || post.content_ru;
```

---

## 7. Миграции базы данных

### Шаг 7.1: Создайте миграции

После настройки `translation.py` создайте миграции:

```bash
python manage.py makemigrations
```

Вы увидите что-то вроде:

```
Migrations for 'posts':
  apps/posts/migrations/0002_auto_20251204_1234.py
    - Add field title_ru to post
    - Add field title_kk to post
    - Add field title_en to post
    - Add field subtitle_ru to post
    - Add field subtitle_kk to post
    - Add field subtitle_en to post
    - Add field content_ru to post
    - Add field content_kk to post
    - Add field content_en to post
    - Add field name_ru to author
    - Add field name_kk to author
    - Add field name_en to author
    - Add field bio_ru to author
    - Add field bio_kk to author
    - Add field bio_en to author
```

### Шаг 7.2: Примените миграции

```bash
python manage.py migrate
```

### Шаг 7.3: Обновите существующие данные (опционально)

Если у вас уже есть данные, создайте data migration:

```bash
python manage.py makemigrations --empty posts --name copy_existing_data
```

Отредактируйте созданную миграцию:

```python
from django.db import migrations


def copy_existing_data(apps, schema_editor):
    """Копирует существующие данные в поле _ru"""
    Post = apps.get_model('posts', 'Post')
    Author = apps.get_model('posts', 'Author')

    for post in Post.objects.all():
        post.title_ru = post.title
        post.subtitle_ru = post.subtitle
        post.content_ru = post.content
        post.save()

    for author in Author.objects.all():
        author.name_ru = author.name
        author.bio_ru = author.bio
        author.save()


class Migration(migrations.Migration):
    dependencies = [
        ('posts', '0002_auto_20251204_1234'),
    ]

    operations = [
        migrations.RunPython(copy_existing_data),
    ]
```

---

## 8. Тестирование

### Шаг 8.1: Тест в Django Shell

```bash
python manage.py shell
```

```python
from apps.posts.models import Post, Author
from apps.common.utils import get_translator

# Создаем автора
author = Author.objects.create(
    name_ru="Иван Иванов",
    email="ivan@example.com"
)

# Создаем пост
post = Post.objects.create(
    title_ru="Тестовый заголовок",
    subtitle_ru="Тестовый подзаголовок",
    content_ru="Это тестовое содержание статьи",
    author=author
)

# Переводим
translator = get_translator()
translations = translator.translate_fields(
    post,
    fields=['title', 'subtitle', 'content'],
    source_lang='ru',
    target_langs=['kk', 'en']
)

# Применяем переводы
for field, value in translations.items():
    setattr(post, field, value)
post.save()

# Проверяем результат
print(f"RU: {post.title_ru}")
print(f"KK: {post.title_kk}")
print(f"EN: {post.title_en}")
```

### Шаг 8.2: Тест через Admin

1. Запустите сервер: `python manage.py runserver`
2. Откройте админку: `http://127.0.0.1:8000/admin/`
3. Создайте новый пост, заполнив только русские поля
4. Сохраните - переводы создадутся автоматически
5. Проверьте вкладки KK и EN

### Шаг 8.3: Тест API

```bash
curl http://127.0.0.1:8000/api/posts/ | python -m json.tool
```

Вы должны увидеть все языковые версии полей в ответе.

---

## 🎯 Итоговый чеклист

- [ ] Установлены пакеты: `django-modeltranslation`, `deepl`
- [ ] Настроен `settings.py` (INSTALLED_APPS, LANGUAGES, MODELTRANSLATION_*)
- [ ] Создан файл `translation.py` с регистрацией моделей
- [ ] Создана утилита `deepl_translator.py`
- [ ] Обновлен `admin.py` с TabbedTranslationAdmin и save_model()
- [ ] Созданы сериализаторы с языковыми полями
- [ ] Выполнены миграции
- [ ] Добавлен DEEPL_AUTH_KEY в .env
- [ ] Протестирована работа в админке
- [ ] Протестирован API

---

## 📚 Дополнительные ресурсы

- [Документация django-modeltranslation](https://django-modeltranslation.readthedocs.io/)
- [Документация DeepL API](https://www.deepl.com/docs-api)
- [DeepL Python Library](https://github.com/DeepLcom/deepl-python)
- [Бета-языки DeepL](https://www.deepl.com/docs-api/general/get-languages/)

---

## ⚠️ Важные замечания

1. **Казахский язык (KK)** - бета-язык, требует `enable_beta_languages: true`
2. **Не перезаписывайте ручные правки** - проверяйте пустоту полей перед переводом
3. **API ключ** - храните в переменных окружения, не коммитьте в Git
4. **Лимиты DeepL** - Free план: 500,000 символов/месяц
5. **Порядок в INSTALLED_APPS** - `modeltranslation` должен быть ПЕРЕД вашими приложениями

---

**Готово! 🎉** Теперь ваш Django-проект поддерживает автоматический перевод с DeepL.


