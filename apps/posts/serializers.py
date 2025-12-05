from rest_framework import serializers
from .models import Author, Post


class AuthorSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Author с поддержкой мультиязычности.
    Автоматически возвращает поля на языке, указанном в заголовке Accept-Language.
    """
    posts_count = serializers.IntegerField(source='posts.count', read_only=True)

    # Дополнительные поля для всех языков (опционально, для явного доступа)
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
            'bio_ru', 'bio_kk', 'bio_en',
            'created_at', 'updated_at', 'posts_count'
        ]
        read_only_fields = ['created_at', 'updated_at']


class AuthorListSerializer(serializers.ModelSerializer):
    """
    Упрощенный сериализатор для списка авторов.
    Возвращает все языковые версии полей для гибкости на frontend.
    """
    # Явно добавляем все языковые версии
    name_ru = serializers.CharField(required=False, allow_blank=True)
    name_kk = serializers.CharField(required=False, allow_blank=True)
    name_en = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Author
        fields = [
            'id', 'name', 'email',
            'name_ru', 'name_kk', 'name_en'
        ]


class PostSerializer(serializers.ModelSerializer):
    """
    Сериализатор для модели Post с поддержкой мультиязычности.
    Автоматически возвращает поля на языке, указанном в заголовке Accept-Language.
    """
    author = AuthorListSerializer(read_only=True)
    author_id = serializers.PrimaryKeyRelatedField(
        queryset=Author.objects.all(),
        source='author',
        write_only=True
    )

    # Дополнительные поля для всех языков (опционально, для явного доступа)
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
            'id', 'title', 'subtitle', 'content',
            'title_ru', 'title_kk', 'title_en',
            'subtitle_ru', 'subtitle_kk', 'subtitle_en',
            'content_ru', 'content_kk', 'content_en',
            'author', 'author_id',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class PostListSerializer(serializers.ModelSerializer):
    """
    Упрощенный сериализатор для списка постов.
    Возвращает все языковые версии полей для гибкости на frontend.
    """
    author = AuthorListSerializer(read_only=True)

    # Явно добавляем все языковые версии
    title_ru = serializers.CharField(required=False, allow_blank=True)
    title_kk = serializers.CharField(required=False, allow_blank=True)
    title_en = serializers.CharField(required=False, allow_blank=True)
    subtitle_ru = serializers.CharField(required=False, allow_blank=True)
    subtitle_kk = serializers.CharField(required=False, allow_blank=True)
    subtitle_en = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Post
        fields = [
            'id', 'title', 'subtitle', 'author', 'created_at',
            'title_ru', 'title_kk', 'title_en',
            'subtitle_ru', 'subtitle_kk', 'subtitle_en'
        ]
