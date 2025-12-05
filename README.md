# 🌍 Django Мультиязычный проект с DeepL

Django-проект с поддержкой автоматического перевода на 3 языка (русский, казахский, английский) с использованием DeepL API и django-modeltranslation.

---

## 🚀 Возможности

- ✅ **Автоматический перевод** - DeepL API переводит контент при сохранении
- ✅ **3 языка** - Русский (основной), Казахский, Английский
- ✅ **Поддержка бета-языков** - Казахский язык (KK) в бета-режиме DeepL
- ✅ **Django Admin** - Удобные языковые вкладки для редактирования
- ✅ **REST API** - Все языковые версии в одном запросе
- ✅ **Умный перевод** - Не перезаписывает ручные правки

---

## 📋 Технологии

- **Django 5.2.6** - Web framework
- **django-modeltranslation 0.18.12** - Мультиязычность моделей
- **DeepL API** - Автоматический перевод
- **Django REST Framework** - API для фронтенда
- **SQLite** - База данных (можно заменить на PostgreSQL)

---

## 📚 Документация

### Для разработчиков Django:
📖 **[DEEPL_DJANGO_INTEGRATION.md](./DEEPL_DJANGO_INTEGRATION.md)** - Полное руководство по интеграции DeepL с django-modeltranslation в другие проекты

### Для фронтенд-разработчиков:
📖 **[API_MULTILINGUAL_GUIDE.md](./API_MULTILINGUAL_GUIDE.md)** - Руководство по работе с мультиязычным API

---

## 🔧 Быстрый старт

### 1. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 2. Настройка переменных окружения

Создайте файл `envs/dev/.env`:

```env
DEEPL_AUTH_KEY=your-deepl-api-key-here
SECRET_KEY=your-django-secret-key
DEBUG=True
```

### 3. Миграции

```bash
python manage.py migrate
```

### 4. Создание суперпользователя

```bash
python manage.py createsuperuser
```

### 5. Запуск сервера

```bash
python manage.py runserver
```

---

## 🌐 Использование

### Django Admin

1. Откройте http://127.0.0.1:8000/admin/
2. Создайте новый пост, заполнив только русские поля
3. Сохраните - переводы создадутся автоматически
4. Переключайтесь между языковыми вкладками (RU / KK / EN)

### API

```bash
# Получить все посты со всеми языковыми версиями
curl http://127.0.0.1:8000/api/posts/
```

Пример ответа:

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
      "subtitle_ru": "Подзаголовок",
      "subtitle_kk": "Кіші тақырып",
      "subtitle_en": "Subtitle",
      "author": {
        "name_ru": "Иван Иванов",
        "name_kk": "Иван Иванов",
        "name_en": "Ivan Ivanov"
      }
    }
  ]
}
```

---

## 📁 Структура проекта

```
.
├── apps/
│   ├── common/
│   │   └── utils/
│   │       └── deepl_translator.py  # Утилита для DeepL API
│   └── posts/
│       ├── models.py                # Модели Post, Author
│       ├── translation.py           # Регистрация полей для перевода
│       ├── admin.py                 # Django Admin с автопереводом
│       ├── serializers.py           # DRF сериализаторы
│       └── views.py                 # API views
├── config/
│   ├── settings.py                  # Настройки Django
│   └── urls.py                      # URL маршруты
├── DEEPL_DJANGO_INTEGRATION.md      # Руководство по интеграции
├── API_MULTILINGUAL_GUIDE.md        # Руководство по API
└── requirements.txt                 # Зависимости
```

---

## 🔑 Ключевые файлы

### `apps/posts/translation.py`

Регистрация полей для перевода:

```python
from modeltranslation.translator import register, TranslationOptions
from .models import Post

@register(Post)
class PostTranslationOptions(TranslationOptions):
    fields = ('title', 'subtitle', 'content')
    required_languages = ('ru',)
```

### `apps/common/utils/deepl_translator.py`

Утилита для работы с DeepL API:

```python
from apps.common.utils import get_translator

translator = get_translator()
translations = translator.translate_fields(
    post,
    fields=['title', 'content'],
    source_lang='ru',
    target_langs=['kk', 'en']
)
```

### `apps/posts/admin.py`

Автоматический перевод при сохранении:

```python
def save_model(self, request, obj, form, change):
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

## ⚙️ Настройки

### `config/settings.py`

```python
# Языковые настройки
LANGUAGE_CODE = 'ru'
LANGUAGES = (
    ('ru', 'Русский'),
    ('kk', 'Қазақша'),
    ('en', 'English'),
)

# django-modeltranslation
MODELTRANSLATION_DEFAULT_LANGUAGE = 'ru'
MODELTRANSLATION_LANGUAGES = ('ru', 'kk', 'en')
MODELTRANSLATION_FALLBACK_LANGUAGES = ('ru', 'en')

# DeepL API
DEEPL_AUTH_KEY = os.getenv('DEEPL_AUTH_KEY')
```

---

## 🧪 Тестирование

### Тест в Django Shell

```python
python manage.py shell

from apps.posts.models import Post
from apps.common.utils import get_translator

post = Post.objects.first()
translator = get_translator()

# Перевод одного поля
result = translator.translate("Привет", "kk")
print(result)  # "Сәлем"

# Перевод всех полей модели
translations = translator.translate_fields(
    post,
    fields=['title', 'content'],
    source_lang='ru',
    target_langs=['kk', 'en']
)
```

---

## 📝 Примечания

### Казахский язык (KK)

Казахский язык находится в бета-тестировании в DeepL. Для его использования требуется:

```python
# В deepl_translator.py
BETA_LANGUAGES = {'KK'}

translate_params['extra_body_parameters'] = {
    'enable_beta_languages': True
}
```

### Лимиты DeepL

- **Free план**: 500,000 символов/месяц
- **Pro план**: От 5€/месяц за 1,000,000 символов

---

## 🤝 Вклад

Проект создан как пример интеграции DeepL с Django. Вы можете использовать его как основу для своих проектов.

---

## 📄 Лицензия

MIT License

---

**Готово! 🎉** Теперь у вас есть полнофункциональный мультиязычный Django-проект с автоматическим переводом.

