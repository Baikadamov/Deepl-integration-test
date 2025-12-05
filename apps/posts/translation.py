from modeltranslation.translator import translator, TranslationOptions
from .models import Author, Post


class AuthorTranslationOptions(TranslationOptions):
    fields = ('name', 'bio')


class PostTranslationOptions(TranslationOptions):
    fields = ('title', 'subtitle', 'content')


translator.register(Author, AuthorTranslationOptions)
translator.register(Post, PostTranslationOptions)

