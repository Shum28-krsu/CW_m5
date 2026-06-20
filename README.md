# Blog API

REST API для простого блога на Django REST Framework: посты и комментарии с JWT-аутентификацией.

## Стек

- Python 3.12, Django 6, Django REST Framework
- JWT-аутентификация — `djangorestframework-simplejwt`
- PostgreSQL (можно переключиться на SQLite через `.env`)
- Документация API — `drf-spectacular` (Swagger / ReDoc)

## Модели

- **Post** — `id, author (FK → User), title, body, created_at, updated_at, is_published`
- **Comment** — `id, post (FK → Post), author (FK → User), body, created_at, updated_at, is_approved`

Автором постов и комментариев выступает стандартная Django-модель `User`.

## Как запустить

### 1. Клонировать репозиторий

```bash
git clone <https://github.com/Shum28-krsu/CW_m5.git>
cd blog_api
```

### 2. Создать виртуальное окружение и установить зависимости

```bash
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Настроить переменные окружения

Скопируйте `.env.example` в `.env` и при необходимости поправьте значения:

```bash
cp .env.example .env
```

```env
SECRET_KEY=django-insecure-change-me-in-production
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# DB_ENGINE=postgresql или sqlite
DB_ENGINE=postgresql
DB_NAME=blog_api
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
```

Для быстрого локального запуска без установки PostgreSQL можно поставить `DB_ENGINE=sqlite` — база будет создана файлом `db.sqlite3`.

### 4. Поднять PostgreSQL (если используете его)

Через Docker:

```bash
docker run --name blog-postgres \
  -e POSTGRES_DB=blog_api \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  -d postgres:16
```

Либо используйте локально установленный PostgreSQL — главное, чтобы данные в `.env` совпадали с реальными.

### 5. Применить миграции

```bash
python manage.py migrate
```

### 6. Создать суперпользователя (опционально, для админки)

```bash
python manage.py createsuperuser
```

### 7. Запустить сервер

```bash
python manage.py runserver
```

API будет доступен на `http://127.0.0.1:8000/`.

## Документация API

- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- ReDoc: `http://127.0.0.1:8000/api/redoc/`
- OpenAPI-схема (raw): `http://127.0.0.1:8000/api/schema/`

## Аутентификация

JWT-токены выдаются через `simplejwt`. Авторизованные запросы требуют заголовок:

```
Authorization: Bearer <access_token>
```

### Регистрация

```
POST /api/v1/auth/register/
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "strongpassword123"
}
```

### Получение токена

```
POST /api/v1/auth/login/
{
  "username": "alice",
  "password": "strongpassword123"
}
```

Ответ: `{"access": "...", "refresh": "..."}`

### Обновление access-токена

```
POST /api/v1/auth/login/refresh/
{
  "refresh": "<refresh_token>"
}
```

## Эндпоинты

| Метод | URL | Доступ | Описание |
|---|---|---|---|
| GET | `/api/v1/posts/` | все | список постов (пагинация); гостям видны только опубликованные |
| POST | `/api/v1/posts/` | авторизован | создание поста, автором становится текущий пользователь |
| GET | `/api/v1/posts/{id}/` | все* | подробная информация о посте |
| PUT | `/api/v1/posts/{id}/` | только автор | редактирование поста |
| DELETE | `/api/v1/posts/{id}/` | только автор | удаление поста |
| GET | `/api/v1/posts/{id}/comments/` | все | список комментариев к посту |
| POST | `/api/v1/posts/{id}/comments/` | авторизован | добавить комментарий |
| PUT | `/api/v1/comments/{id}/` | только автор | редактирование комментария |
| DELETE | `/api/v1/comments/{id}/` | только автор | удаление комментария |

\* неопубликованный пост виден только своему автору, для остальных — `404`.

## Права доступа

- Чтение постов и комментариев доступно всем, включая гостей (только опубликованные посты).
- Создавать посты и комментарии может только авторизованный пользователь.
- Редактировать и удалять пост или комментарий может только его автор (`403 Forbidden` для остальных).

## Пример сценария через curl

```bash
# Регистрация
curl -X POST http://127.0.0.1:8000/api/v1/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "email": "alice@example.com", "password": "strongpassword123"}'

# Логин
curl -X POST http://127.0.0.1:8000/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "password": "strongpassword123"}'

# Создание поста (вставьте access-токен из ответа логина)
curl -X POST http://127.0.0.1:8000/api/v1/posts/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d '{"title": "Мой первый пост", "body": "Текст поста", "is_published": true}'
```

## Структура проекта

```
blog_api/
├── config/              # настройки проекта, главный urls.py
├── blog/                # модели Post/Comment, сериализаторы, views, permissions
├── users/                # регистрация, JWT-эндпоинты
├── requirements.txt
├── .env.example
└── manage.py
```
