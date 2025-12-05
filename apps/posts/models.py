from django.db import models
from tinymce.models import HTMLField
from apps.common.models import BaseModel


class Author(BaseModel):
    name = models.CharField(max_length=255, verbose_name="Имя автора")
    email = models.EmailField(unique=True, verbose_name="Email")
    bio = models.TextField(blank=True, verbose_name="Биография")

    class Meta:
        verbose_name = "Автор"
        verbose_name_plural = "Авторы"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class Post(BaseModel):
    title = models.CharField(max_length=255, verbose_name="Заголовок")
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name="posts",
        verbose_name="Автор"
    )
    subtitle = models.CharField(max_length=255, verbose_name="Подзаголовок")
    content = HTMLField(verbose_name="Содержание")

    class Meta:
        verbose_name = "Пост"
        verbose_name_plural = "Посты"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
