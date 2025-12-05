# 🌐 Мультиязычный API - Руководство для фронтенда

Краткое руководство по работе с мультиязычным API на фронтенде.

---

## 📋 Основная концепция

API возвращает **все языковые версии** полей в одном запросе. Переключение языка происходит на фронтенде без дополнительных запросов к серверу.

### ✅ Преимущества такого подхода:

- **Мгновенное переключение языка** - без задержек на запросы
- **Меньше нагрузки на сервер** - один запрос вместо трех
- **Работает offline** - после загрузки данных
- **Проще кеширование** - один ответ для всех языков
- **Идеально для SPA** - React, Vue, Angular

---

## 🔌 Использование API

### Endpoint

```
GET /api/posts/
```

### Пример ответа

```json
{
  "count": 2,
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

---

## 💻 Примеры использования на фронтенде

### React (TypeScript)

```typescript
import { useState, useEffect } from 'react';

interface Post {
  id: number;
  title: string;
  title_ru: string;
  title_kk: string;
  title_en: string;
  subtitle: string;
  subtitle_ru: string;
  subtitle_kk: string;
  subtitle_en: string;
  content: string;
  content_ru: string;
  content_kk: string;
  content_en: string;
  author: {
    id: number;
    name: string;
    name_ru: string;
    name_kk: string;
    name_en: string;
    email: string;
  };
  created_at: string;
}

type Language = 'ru' | 'kk' | 'en';

function PostList() {
  const [posts, setPosts] = useState<Post[]>([]);
  const [currentLang, setCurrentLang] = useState<Language>('ru');

  useEffect(() => {
    fetch('/api/posts/')
      .then(res => res.json())
      .then(data => setPosts(data.results));
  }, []);

  // Функция для получения переведенного поля
  const getTranslated = (post: Post, field: keyof Post): string => {
    const translatedField = `${field}_${currentLang}` as keyof Post;
    return (post[translatedField] as string) || (post[`${field}_ru`] as string) || '';
  };

  return (
    <div>
      {/* Переключатель языка */}
      <div className="language-switcher">
        <button onClick={() => setCurrentLang('ru')}>Русский</button>
        <button onClick={() => setCurrentLang('kk')}>Қазақша</button>
        <button onClick={() => setCurrentLang('en')}>English</button>
      </div>

      {/* Список постов */}
      {posts.map(post => (
        <article key={post.id}>
          <h2>{getTranslated(post, 'title')}</h2>
          <h3>{getTranslated(post, 'subtitle')}</h3>
          <p>{getTranslated(post, 'content')}</p>
          <footer>
            Автор: {getTranslated(post.author, 'name')}
          </footer>
        </article>
      ))}
    </div>
  );
}
```

### Vue 3 (Composition API)

```vue
<template>
  <div>
    <!-- Переключатель языка -->
    <div class="language-switcher">
      <button @click="currentLang = 'ru'">Русский</button>
      <button @click="currentLang = 'kk'">Қазақша</button>
      <button @click="currentLang = 'en'">English</button>
    </div>

    <!-- Список постов -->
    <article v-for="post in posts" :key="post.id">
      <h2>{{ getTranslated(post, 'title') }}</h2>
      <h3>{{ getTranslated(post, 'subtitle') }}</h3>
      <p>{{ getTranslated(post, 'content') }}</p>
      <footer>Автор: {{ getTranslated(post.author, 'name') }}</footer>
    </article>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';

type Language = 'ru' | 'kk' | 'en';

const posts = ref([]);
const currentLang = ref<Language>('ru');

onMounted(async () => {
  const response = await fetch('/api/posts/');
  const data = await response.json();
  posts.value = data.results;
});

const getTranslated = (obj: any, field: string): string => {
  const translatedField = `${field}_${currentLang.value}`;
  return obj[translatedField] || obj[`${field}_ru`] || '';
};
</script>
```

### JavaScript (Vanilla)

```javascript
let currentLang = 'ru';
let posts = [];

// Загрузка данных
async function loadPosts() {
  const response = await fetch('/api/posts/');
  const data = await response.json();
  posts = data.results;
  renderPosts();
}

// Получение переведенного поля
function getTranslated(obj, field) {
  const translatedField = `${field}_${currentLang}`;
  return obj[translatedField] || obj[`${field}_ru`] || '';
}

// Отрисовка постов
function renderPosts() {
  const container = document.getElementById('posts-container');
  container.innerHTML = posts.map(post => `
    <article>
      <h2>${getTranslated(post, 'title')}</h2>
      <h3>${getTranslated(post, 'subtitle')}</h3>
      <p>${getTranslated(post, 'content')}</p>
      <footer>Автор: ${getTranslated(post.author, 'name')}</footer>
    </article>
  `).join('');
}

// Переключение языка
function switchLanguage(lang) {
  currentLang = lang;
  renderPosts(); // Перерисовываем с новым языком
}

// Инициализация
loadPosts();
```

---

## 🎨 Сохранение выбранного языка

### LocalStorage

```javascript
// Сохранение выбранного языка
function setLanguage(lang) {
  currentLang = lang;
  localStorage.setItem('preferredLanguage', lang);
  renderPosts();
}

// Загрузка сохраненного языка при старте
const savedLang = localStorage.getItem('preferredLanguage') || 'ru';
currentLang = savedLang;
```

### React Context

```typescript
// LanguageContext.tsx
import { createContext, useContext, useState, ReactNode } from 'react';

type Language = 'ru' | 'kk' | 'en';

interface LanguageContextType {
  currentLang: Language;
  setLanguage: (lang: Language) => void;
  getTranslated: (obj: any, field: string) => string;
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

export function LanguageProvider({ children }: { children: ReactNode }) {
  const [currentLang, setCurrentLang] = useState<Language>(() => {
    return (localStorage.getItem('preferredLanguage') as Language) || 'ru';
  });

  const setLanguage = (lang: Language) => {
    setCurrentLang(lang);
    localStorage.setItem('preferredLanguage', lang);
  };

  const getTranslated = (obj: any, field: string): string => {
    const translatedField = `${field}_${currentLang}`;
    return obj[translatedField] || obj[`${field}_ru`] || '';
  };

  return (
    <LanguageContext.Provider value={{ currentLang, setLanguage, getTranslated }}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage() {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error('useLanguage must be used within LanguageProvider');
  }
  return context;
}

// Использование:
// import { useLanguage } from './LanguageContext';
// const { currentLang, setLanguage, getTranslated } = useLanguage();
```

---

## 📝 Структура полей

### Поля с переводами

Каждое текстовое поле имеет 4 версии:

- `field` - текущий активный язык (по умолчанию русский)
- `field_ru` - русская версия
- `field_kk` - казахская версия
- `field_en` - английская версия

### Модель Post

```typescript
interface Post {
  id: number;
  
  // Основные поля (текущий язык)
  title: string;
  subtitle: string;
  content: string;
  
  // Русский
  title_ru: string;
  subtitle_ru: string;
  content_ru: string;
  
  // Казахский
  title_kk: string | null;
  subtitle_kk: string | null;
  content_kk: string | null;
  
  // Английский
  title_en: string | null;
  subtitle_en: string | null;
  content_en: string | null;
  
  // Связанные объекты
  author: Author;
  created_at: string;
}
```

### Модель Author

```typescript
interface Author {
  id: number;
  email: string;
  
  // Основные поля (текущий язык)
  name: string;
  
  // Русский
  name_ru: string;
  
  // Казахский
  name_kk: string | null;
  
  // Английский
  name_en: string | null;
}
```

---

## 🔍 Обработка null значений

Некоторые переводы могут быть `null` (если не были созданы). Используйте fallback:

```javascript
function getTranslated(obj, field) {
  const translatedField = `${field}_${currentLang}`;
  
  // Приоритет: текущий язык -> русский -> пустая строка
  return obj[translatedField] || obj[`${field}_ru`] || '';
}
```

---

## 🚀 Оптимизация

### Кеширование

```javascript
// React Query
import { useQuery } from '@tanstack/react-query';

function usePosts() {
  return useQuery({
    queryKey: ['posts'],
    queryFn: async () => {
      const response = await fetch('/api/posts/');
      return response.json();
    },
    staleTime: 5 * 60 * 1000, // 5 минут
  });
}
```

### SWR (React)

```javascript
import useSWR from 'swr';

const fetcher = (url) => fetch(url).then(res => res.json());

function usePosts() {
  const { data, error } = useSWR('/api/posts/', fetcher);
  
  return {
    posts: data?.results || [],
    isLoading: !error && !data,
    isError: error
  };
}
```

---

## 📚 Итоги

✅ **Один запрос** - получаете все языки сразу  
✅ **Мгновенное переключение** - без задержек  
✅ **Простая интеграция** - работает с любым фреймворком  
✅ **Fallback на русский** - если перевод отсутствует  
✅ **Кешируемо** - один ответ для всех языков  

---

**Готово! 🎉** Теперь вы можете легко интегрировать мультиязычный API в свой фронтенд.

