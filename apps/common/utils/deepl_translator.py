import deepl
from django.conf import settings
from typing import Dict, Optional


class DeepLTranslator:
    """
    Утилита для автоматического перевода текстов через DeepL API.
    Поддерживает бета-языки, включая казахский (KK).
    """

    # Маппинг языковых кодов Django на коды DeepL
    LANGUAGE_MAP = {
        'ru': 'RU',
        'kk': 'KK',  # Казахский язык в бета-тестировании DeepL
        'en': 'EN-US',
    }

    # Языки, находящиеся в бета-тестировании DeepL
    BETA_LANGUAGES = {'KK'}

    def __init__(self):
        """Инициализация клиента DeepL."""
        auth_key = settings.DEEPL_AUTH_KEY
        if not auth_key:
            raise ValueError("DEEPL_AUTH_KEY не установлен в настройках")
        self.translator = deepl.Translator(auth_key)

    def translate_text(
        self,
        text: str,
        source_lang: str = 'ru',
        target_lang: str = 'en'
    ) -> Optional[str]:
        """
        Переводит текст с одного языка на другой.
        Автоматически включает поддержку бета-языков, если целевой язык - казахский.

        Args:
            text: Текст для перевода
            source_lang: Исходный язык (ru, kk, en)
            target_lang: Целевой язык (ru, kk, en)

        Returns:
            Переведенный текст или None в случае ошибки
        """
        if not text or not text.strip():
            return text

        try:
            source_code = self.LANGUAGE_MAP.get(source_lang, 'RU')
            target_code = self.LANGUAGE_MAP.get(target_lang, 'EN-US')

            # Проверяем, нужно ли включить бета-языки
            # Включаем, если исходный или целевой язык - бета-язык
            enable_beta = (source_code in self.BETA_LANGUAGES or
                          target_code in self.BETA_LANGUAGES)

            # Параметры для перевода
            translate_params = {
                'text': text,
                'source_lang': source_code,
                'target_lang': target_code,
            }

            # Добавляем флаг бета-языков через extra_body_parameters, если нужно
            if enable_beta:
                translate_params['extra_body_parameters'] = {'enable_beta_languages': True}

            result = self.translator.translate_text(**translate_params)
            return result.text
        except Exception as e:
            print(f"Ошибка перевода с {source_lang} на {target_lang}: {e}")
            return None
    
    def translate_model_fields(
        self, 
        instance, 
        fields: list, 
        source_lang: str = 'ru',
        target_langs: list = None
    ) -> Dict[str, Dict[str, str]]:
        """
        Переводит указанные поля модели на целевые языки.
        
        Args:
            instance: Экземпляр модели Django
            fields: Список полей для перевода
            source_lang: Исходный язык (по умолчанию 'ru')
            target_langs: Список целевых языков (по умолчанию ['kk', 'en'])
            
        Returns:
            Словарь с переводами в формате {field_name: {lang: translated_text}}
        """
        if target_langs is None:
            target_langs = ['kk', 'en']
        
        translations = {}
        
        for field in fields:
            # Получаем значение поля на исходном языке
            source_field_name = f"{field}_{source_lang}"
            source_value = getattr(instance, source_field_name, None)
            
            if not source_value:
                # Если поле с языковым суффиксом не найдено, пробуем без суффикса
                source_value = getattr(instance, field, None)
            
            if not source_value:
                continue
            
            translations[field] = {}
            
            for target_lang in target_langs:
                translated_text = self.translate_text(
                    source_value,
                    source_lang=source_lang,
                    target_lang=target_lang
                )
                
                if translated_text:
                    translations[field][target_lang] = translated_text
                    # Устанавливаем переведенное значение в модель
                    target_field_name = f"{field}_{target_lang}"
                    if hasattr(instance, target_field_name):
                        setattr(instance, target_field_name, translated_text)
        
        return translations


def auto_translate_instance(instance, fields: list, source_lang: str = 'ru'):
    """
    Вспомогательная функция для автоматического перевода экземпляра модели.
    
    Args:
        instance: Экземпляр модели Django
        fields: Список полей для перевода
        source_lang: Исходный язык (по умолчанию 'ru')
        
    Returns:
        Обновленный экземпляр модели с переводами
    """
    translator = DeepLTranslator()
    translator.translate_model_fields(instance, fields, source_lang=source_lang)
    instance.save()
    return instance

