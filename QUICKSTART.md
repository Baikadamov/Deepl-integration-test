# ⚡ Быстрый старт - Мультиязычный Django с DeepL

Краткая шпаргалка для быстрого добавления мультиязычности в Django-проект.

---

## 📦 1. Установка (2 минуты)

```bash
pip install django-modeltranslation deepl
```

---

## ⚙️ 2. Настройка settings.py (3 минуты)

```python
# settings.py

INSTALLED_APPS = [
    'django.contrib.admin',
    # ...
    'modeltranslation',  # ⚠️ ПЕРЕД вашими приложениями!
    'apps.posts',
]

# Языки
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

# DeepL
DEEPL_AUTH_KEY = os.getenv('DEEPL_AUTH_KEY')
```

---

## 📝 3. Регистрация моделей (2 минуты)

Создайте `apps/posts/translation.py`:

```python
from modeltranslation.translator import register, TranslationOptions
from .models import Post

@register(Post)
class PostTranslationOptions(TranslationOptions):
    fields = ('title', 'content')  # Поля для перевода
    required_languages = ('ru',)
```

---

## 🔧 4. Утилита DeepL (5 минут)

Создайте `apps/common/utils/deepl_translator.py`:

```python
import deepl
from django.conf import settings

class DeepLTranslator:
    BETA_LANGUAGES = {'KK'}
    LANGUAGE_MAP = {'ru': 'RU', 'kk': 'KK', 'en': 'EN-US'}
    
    def __init__(self):
        self.translator = deepl.Translator(settings.DEEPL_AUTH_KEY)
    
    def translate(self, text, target_lang, source_lang=None):
        if not text:
            return None
        
        target_code = self.LANGUAGE_MAP.get(target_lang, target_lang.upper())
        params = {'text': text, 'target_lang': target_code}
        
        if source_lang:
            params['source_lang'] = self.LANGUAGE_MAP.get(source_lang, source_lang.upper())
        
        if target_code in self.BETA_LANGUAGES:
            params['extra_body_parameters'] = {'enable_beta_languages': True}
        
        result = self.translator.translate_text(**params)
        return result.text
    
    def translate_fields(self, instance, fields, source_lang='ru', target_langs=None):
        if target_langs is None:
            target_langs = ['kk', 'en']
        
        translations = {}
        for field in fields:
            source_value = getattr(instance, f"{field}_{source_lang}", None)
            if not source_value:
                continue
            
            for target_lang in target_langs:
                target_field = f"{field}_{target_lang}"
                if getattr(instance, target_field, None):
                    continue  # Не перезаписываем существующие
                
                translated = self.translate(source_value, target_lang, source_lang)
                if translated:
                    translations[target_field] = translated
        
        return translations

_instance = None

def get_translator():
    global _instance
    if _instance is None:
        _instance = DeepLTranslator()
    return _instance
```

---

## 🎨 5. Django Admin (3 минуты)

Обновите `apps/posts/admin.py`:

```python
from django.contrib import admin
from modeltranslation.admin import TabbedTranslationAdmin
from .models import Post
from apps.common.utils import get_translator

@admin.register(Post)
class PostAdmin(TabbedTranslationAdmin):
    list_display = ['id', 'title', 'created_at']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'content')
        }),
    )
    
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        
        translator = get_translator()
        translations = translator.translate_fields(
            obj,
            fields=['title', 'content'],
            source_lang='ru',
            target_langs=['kk', 'en']
        )
        
        if translations:
            for field, value in translations.items():
                setattr(obj, field, value)
            obj.save()
```

---

## 🌐 6. API Serializers (2 минуты)

Обновите `apps/posts/serializers.py`:

```python
from rest_framework import serializers
from .models import Post

class PostSerializer(serializers.ModelSerializer):
    # Явно добавляем языковые поля
    title_ru = serializers.CharField(required=False, allow_blank=True)
    title_kk = serializers.CharField(required=False, allow_blank=True)
    title_en = serializers.CharField(required=False, allow_blank=True)
    content_ru = serializers.CharField(required=False, allow_blank=True)
    content_kk = serializers.CharField(required=False, allow_blank=True)
    content_en = serializers.CharField(required=False, allow_blank=True)
    
    class Meta:
        model = Post
        fields = [
            'id', 'title', 'content', 'created_at',
            'title_ru', 'title_kk', 'title_en',
            'content_ru', 'content_kk', 'content_en'
        ]
```

---

## 🗄️ 7. Миграции (1 минута)

```bash
python manage.py makemigrations
python manage.py migrate
```

---

## 🧪 8. Тест (1 минута)

```bash
python manage.py shell
```

```python
from apps.posts.models import Post
from apps.common.utils import get_translator

# Создаем пост
post = Post.objects.create(
    title_ru="Тестовый заголовок",
    content_ru="Тестовое содержание"
)

# Переводим
translator = get_translator()
translations = translator.translate_fields(
    post,
    fields=['title', 'content'],
    source_lang='ru',
    target_langs=['kk', 'en']
)

for field, value in translations.items():
    setattr(post, field, value)
post.save()

# Проверяем
print(f"RU: {post.title_ru}")
print(f"KK: {post.title_kk}")
print(f"EN: {post.title_en}")
```

---

## 🎯 Итого: ~20 минут

✅ Установка пакетов  
✅ Настройка settings.py  
✅ Регистрация моделей  
✅ Утилита DeepL  
✅ Django Admin  
✅ API Serializers  
✅ Миграции  
✅ Тестирование  

---

## 📚 Полная документация

- **[DEEPL_DJANGO_INTEGRATION.md](./DEEPL_DJANGO_INTEGRATION.md)** - Подробное руководство
- **[API_MULTILINGUAL_GUIDE.md](./API_MULTILINGUAL_GUIDE.md)** - Руководство для фронтенда
- **[README.md](./README.md)** - Общая информация о проекте

---

**Готово! 🎉** Теперь ваш Django-проект поддерживает мультиязычность с автопереводом.

