from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from modeltranslation.admin import TabbedTranslationAdmin
from .models import Author, Post
from apps.common.utils.deepl_translator import DeepLTranslator


@admin.register(Author)
class AuthorAdmin(TabbedTranslationAdmin):
    # Отображение в списке - все на русском языке
    list_display = ['name', 'email', 'created_at', 'posts_count', 'auto_translate_button']
    search_fields = ['name_ru', 'email']  # Поиск по русским полям
    list_filter = ['created_at']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['translate_to_all_languages']

    # Группировка полей - ВАЖНО: включаем переводимые поля
    # TabbedTranslationAdmin автоматически создаст вкладки для name и bio
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'bio', 'email', 'created_at', 'updated_at')
        }),
    )

    def posts_count(self, obj):
        """Количество постов автора"""
        return obj.posts.count()
    posts_count.short_description = 'Количество постов'

    def auto_translate_button(self, obj):
        """Кнопка автоперевода в списке объектов"""
        if obj.pk:
            url = reverse('admin:posts_author_change', args=[obj.pk])
            return format_html(
                '<a class="button" href="{}?auto_translate=1">Автоперевод</a>',
                url
            )
        return '-'
    auto_translate_button.short_description = 'Действия'

    def save_model(self, request, obj, form, change):
        """
        Автоматический перевод при сохранении.
        Переводит только пустые поля, не перезаписывает существующие переводы.
        """
        # Сначала сохраняем объект
        super().save_model(request, obj, form, change)

        # Проверяем, нужен ли автоперевод
        needs_translation = False
        fields_to_translate = ['name', 'bio']

        # Проверяем, есть ли русские значения и пустые переводы
        for field in fields_to_translate:
            ru_field = f"{field}_ru"
            kk_field = f"{field}_kk"
            en_field = f"{field}_en"

            ru_value = getattr(obj, ru_field, None)
            kk_value = getattr(obj, kk_field, None)
            en_value = getattr(obj, en_field, None)

            # Если есть русское значение и хотя бы один перевод пустой
            if ru_value and (not kk_value or not en_value):
                needs_translation = True
                break

        # Выполняем автоперевод только если нужно
        if needs_translation:
            try:
                translator = DeepLTranslator()

                for field in fields_to_translate:
                    ru_field = f"{field}_ru"
                    kk_field = f"{field}_kk"
                    en_field = f"{field}_en"

                    ru_value = getattr(obj, ru_field, None)

                    if ru_value:
                        # Переводим на казахский только если поле пустое
                        if not getattr(obj, kk_field, None):
                            kk_translation = translator.translate_text(ru_value, 'ru', 'kk')
                            if kk_translation:
                                setattr(obj, kk_field, kk_translation)

                        # Переводим на английский только если поле пустое
                        if not getattr(obj, en_field, None):
                            en_translation = translator.translate_text(ru_value, 'ru', 'en')
                            if en_translation:
                                setattr(obj, en_field, en_translation)

                # Сохраняем переводы
                obj.save()

                self.message_user(
                    request,
                    'Объект сохранен. Автоперевод выполнен для пустых полей.',
                    level='success'
                )
            except Exception as e:
                self.message_user(
                    request,
                    f'Объект сохранен, но автоперевод не удался: {e}',
                    level='warning'
                )

    def translate_to_all_languages(self, request, queryset):
        """Admin action для массового автоперевода"""
        count = 0
        for obj in queryset:
            try:
                translator = DeepLTranslator()
                translator.translate_model_fields(obj, ['name', 'bio'], source_lang='ru')
                obj.save()
                count += 1
            except Exception as e:
                self.message_user(request, f'Ошибка перевода {obj}: {e}', level='error')

        self.message_user(
            request,
            f'Успешно переведено {count} объектов',
            level='success'
        )
    translate_to_all_languages.short_description = 'Автоперевод выбранных объектов'

    def change_view(self, request, object_id, form_url='', extra_context=None):
        """Обработка автоперевода при открытии объекта"""
        if request.GET.get('auto_translate') == '1':
            obj = self.get_object(request, object_id)
            if obj:
                try:
                    translator = DeepLTranslator()
                    translator.translate_model_fields(obj, ['name', 'bio'], source_lang='ru')
                    obj.save()
                    self.message_user(
                        request,
                        'Автоперевод выполнен успешно!',
                        level='success'
                    )
                except Exception as e:
                    self.message_user(
                        request,
                        f'Ошибка автоперевода: {e}',
                        level='error'
                    )

        return super().change_view(request, object_id, form_url, extra_context)


@admin.register(Post)
class PostAdmin(TabbedTranslationAdmin):
    # Отображение в списке - все на русском языке
    list_display = ['title', 'author', 'created_at', 'updated_at', 'auto_translate_button']
    search_fields = ['title_ru', 'subtitle_ru', 'content_ru']  # Поиск по русским полям
    list_filter = ['author', 'created_at']
    readonly_fields = ['created_at', 'updated_at']
    autocomplete_fields = ['author']
    actions = ['translate_to_all_languages']

    # Группировка полей - ВАЖНО: включаем переводимые поля
    # TabbedTranslationAdmin автоматически создаст вкладки для title, subtitle, content
    fieldsets = (
        ('Основная информация', {
            'fields': ('author', 'created_at', 'updated_at')
        }),
        ('Содержание', {
            'fields': ('title', 'subtitle', 'content')
        }),
    )

    def auto_translate_button(self, obj):
        """Кнопка автоперевода в списке объектов"""
        if obj.pk:
            url = reverse('admin:posts_post_change', args=[obj.pk])
            return format_html(
                '<a class="button" href="{}?auto_translate=1">Автоперевод</a>',
                url
            )
        return '-'
    auto_translate_button.short_description = 'Действия'

    def save_model(self, request, obj, form, change):
        """
        Автоматический перевод при сохранении.
        Переводит только пустые поля, не перезаписывает существующие переводы.
        """
        # Сначала сохраняем объект
        super().save_model(request, obj, form, change)

        # Проверяем, нужен ли автоперевод
        needs_translation = False
        fields_to_translate = ['title', 'subtitle', 'content']

        # Проверяем, есть ли русские значения и пустые переводы
        for field in fields_to_translate:
            ru_field = f"{field}_ru"
            kk_field = f"{field}_kk"
            en_field = f"{field}_en"

            ru_value = getattr(obj, ru_field, None)
            kk_value = getattr(obj, kk_field, None)
            en_value = getattr(obj, en_field, None)

            # Если есть русское значение и хотя бы один перевод пустой
            if ru_value and (not kk_value or not en_value):
                needs_translation = True
                break

        # Выполняем автоперевод только если нужно
        if needs_translation:
            try:
                translator = DeepLTranslator()

                for field in fields_to_translate:
                    ru_field = f"{field}_ru"
                    kk_field = f"{field}_kk"
                    en_field = f"{field}_en"

                    ru_value = getattr(obj, ru_field, None)

                    if ru_value:
                        # Переводим на казахский только если поле пустое
                        if not getattr(obj, kk_field, None):
                            kk_translation = translator.translate_text(ru_value, 'ru', 'kk')
                            if kk_translation:
                                setattr(obj, kk_field, kk_translation)

                        # Переводим на английский только если поле пустое
                        if not getattr(obj, en_field, None):
                            en_translation = translator.translate_text(ru_value, 'ru', 'en')
                            if en_translation:
                                setattr(obj, en_field, en_translation)

                # Сохраняем переводы
                obj.save()

                self.message_user(
                    request,
                    'Объект сохранен. Автоперевод выполнен для пустых полей.',
                    level='success'
                )
            except Exception as e:
                self.message_user(
                    request,
                    f'Объект сохранен, но автоперевод не удался: {e}',
                    level='warning'
                )

    def translate_to_all_languages(self, request, queryset):
        """Admin action для массового автоперевода"""
        count = 0
        for obj in queryset:
            try:
                translator = DeepLTranslator()
                translator.translate_model_fields(obj, ['title', 'subtitle', 'content'], source_lang='ru')
                obj.save()
                count += 1
            except Exception as e:
                self.message_user(request, f'Ошибка перевода {obj}: {e}', level='error')

        self.message_user(
            request,
            f'Успешно переведено {count} объектов',
            level='success'
        )
    translate_to_all_languages.short_description = 'Автоперевод выбранных объектов'

    def change_view(self, request, object_id, form_url='', extra_context=None):
        """Обработка автоперевода при открытии объекта"""
        if request.GET.get('auto_translate') == '1':
            obj = self.get_object(request, object_id)
            if obj:
                try:
                    translator = DeepLTranslator()
                    translator.translate_model_fields(obj, ['title', 'subtitle', 'content'], source_lang='ru')
                    obj.save()
                    self.message_user(
                        request,
                        'Автоперевод выполнен успешно!',
                        level='success'
                    )
                except Exception as e:
                    self.message_user(
                        request,
                        f'Ошибка автоперевода: {e}',
                        level='error'
                    )

        return super().change_view(request, object_id, form_url, extra_context)
