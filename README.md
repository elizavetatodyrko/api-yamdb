# API YaMDb

Проект собирает отзывы пользователей на произведения (книги, фильмы,
музыка), с оценками, рейтингом и комментариями.

## Стек

Python 3.9+, Django 3.2, Django REST Framework, Simple JWT, django-filter,
SQLite.

## Установка и запуск

```bash
python3 -m venv venv
source venv/bin/activate           # windows: venv\Scripts\activate
pip install -r requirements.txt

cd api_yamdb
python manage.py migrate
python manage.py createsuperuser
python manage.py import_csv         # заполнить БД из static/data/*.csv
python manage.py runserver
```

Документация API (Redoc): http://127.0.0.1:8000/redoc/

## Аутентификация

1. `POST /api/v1/auth/signup/` с `email` и `username` → confirmation_code
   сохраняется файлом в `sent_emails/` (см. `EMAIL_BACKEND` в settings —
   заменить на боевой SMTP-backend перед продакшеном).
2. `POST /api/v1/auth/token/` с `username` и `confirmation_code` → вернёт
   JWT `token`.
3. Передавайте токен в заголовке `Authorization: Bearer <token>`.

## Роли

- Аноним — читает произведения, отзывы, комментарии.
- `user` (по умолчанию) — плюс пишет отзывы/комментарии, ставит оценки.
- `moderator` — плюс редактирует/удаляет любые отзывы и комментарии.
- `admin` (и суперпользователь) — полное управление всем контентом и
  пользователями.

## Импорт csv

Файлы лежат в `api_yamdb/static/data/`. Команда
`python manage.py import_csv` читает их через Django ORM, пропускает
некорректные строки (не роняя весь импорт) и печатает сводку по каждому
файлу. Путь можно переопределить: `--path=/other/dir`.

## Структура

- `users/` — только модель `User`, `admin.py`, `validators.py`.
- `reviews/` — только модели `Category`, `Genre`, `Title`, `Review`,
  `Comment`, `admin.py`, `validators.py` + management-команда импорта csv.
- `core/constants.py` — общие константы-ограничения (длины полей,
  диапазон оценок, запрещённые username), используемые в моделях и
  сериализаторах.
- `api/` — версионирование API: `api/urls.py` подключает `api/v1/urls.py`.
  Вся логика текущей версии (сериализаторы, вьюсеты, права доступа,
  фильтры, роутинг) лежит в `api/v1/`. При появлении `v2` — новая версия
  добавляется рядом отдельной папкой, `v1` не трогаем.
