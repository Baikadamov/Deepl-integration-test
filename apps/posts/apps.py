from django.apps import AppConfig


class PostsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.posts'

    def ready(self):
        """Импортируем translation.py для регистрации моделей в modeltranslation"""
        import apps.posts.translation  # noqa
