# Wallets API

![Python](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-async-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-4169E1?logo=postgresql&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00)

Асинхронный REST API для управления электронными кошельками. Приложение позволяет получать состояние кошелька, пополнять баланс, переводить средства на депозит и списывать деньги. Данные хранятся в PostgreSQL, работа с базой реализована через SQLAlchemy и `asyncpg`.

## Возможности

- получение кошелька по UUID;
- пополнение основного баланса;
- перевод средств с баланса на депозит;
- списание средств с баланса;
- проверка достаточности средств;
- асинхронная работа с PostgreSQL;
- автоматическая документация Swagger UI и ReDoc;
- запуск приложения и базы данных через Docker Compose;
- миграции базы данных через Alembic;
- базовые интеграционные тесты на `pytest` и `httpx`.

## Стек

| Компонент | Технология |
|---|---|
| API | FastAPI |
| ASGI-сервер | Uvicorn |
| База данных | PostgreSQL 18 |
| ORM | SQLAlchemy 2.0 |
| Асинхронный драйвер | asyncpg |
| Валидация и настройки | Pydantic, pydantic-settings |
| Миграции | Alembic |
| Тестирование | pytest, pytest-asyncio, httpx |
| Контейнеризация | Docker, Docker Compose |

## API

### Получение кошелька

```http
GET /api/v1/wallets/{wallet_uuid}
```

Пример:

```bash
curl http://localhost:8000/api/v1/wallets/550e8400-e29b-41d4-a716-446655440000
```

Пример ответа:

```json
{
  "wallet_uuid": "550e8400-e29b-41d4-a716-446655440000",
  "balance": 0,
  "deposit": 0
}
```

### Операция над кошельком

```http
POST /api/v1/wallets/{wallet_uuid}/operation/{operation_type}/{amount}
```

Поддерживаемые операции:

| Значение | Действие |
|---|---|
| `ADD` | Пополнение основного баланса |
| `DEPOSIT` | Перевод средств с основного баланса на депозит |
| `WITHDRAW` | Списание средств с основного баланса |

Пополнение баланса на 1000:

```bash
curl -X POST http://localhost:8000/api/v1/wallets/550e8400-e29b-41d4-a716-446655440000/operation/ADD/1000
```

Перевод 500 на депозит:

```bash
curl -X POST http://localhost:8000/api/v1/wallets/550e8400-e29b-41d4-a716-446655440000/operation/DEPOSIT/500
```

Списание 200 с баланса:

```bash
curl -X POST http://localhost:8000/api/v1/wallets/550e8400-e29b-41d4-a716-446655440000/operation/WITHDRAW/200
```

Успешный ответ:

```json
{
  "success": "True",
  "message": "Деньги успешно зачислены"
}
```

Ответ при недостаточном балансе:

```json
{
  "success": "False",
  "message": "Недостаточное количество денег на балансе"
}
```

## Быстрый запуск через Docker

### 1. Создайте файл `.env`

```env
DB_HOST=postgres
DB_PORT=5432
DB_USER=postgres
DB_PASS=change_me
DB_NAME=wallets
```

Для взаимодействия контейнеров в `DB_HOST` указывается имя сервиса PostgreSQL — `postgres`, а не `localhost`.

### 2. Соберите и запустите контейнеры

```bash
docker compose up --build
```

Для запуска в фоновом режиме:

```bash
docker compose up --build -d
```

### 3. Откройте приложение

- Swagger UI: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>
- OpenAPI-схема: <http://localhost:8000/openapi.json>

### 4. Остановка контейнеров

```bash
docker compose down
```

Удаление контейнеров вместе с томом PostgreSQL:

```bash
docker compose down -v
```

> Команда с `-v` полностью удаляет данные базы.

## Локальный запуск без Docker

### Требования

- Python 3.14;
- PostgreSQL;
- созданная база данных;
- виртуальное окружение Python.

### Установка

```bash
python -m venv .venv
```

Активация в PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Активация в Linux или macOS:

```bash
source .venv/bin/activate
```

Установка зависимостей:

```bash
pip install -r requirements.txt
```

Для локального запуска укажите в `.env`:

```env
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASS=change_me
DB_NAME=wallets
```

Запуск приложения:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## Миграции Alembic

Создание новой миграции после изменения ORM-моделей:

```bash
alembic revision --autogenerate -m "описание изменений"
```

Применение всех миграций:

```bash
alembic upgrade head
```

Откат последней миграции:

```bash
alembic downgrade -1
```

Просмотр истории:

```bash
alembic history
```

## Тестирование

Для запуска тестов требуется доступная PostgreSQL-база с настройками из `.env`.

```bash
pytest -v
```

Запуск одного файла:

```bash
pytest tests/test_api.py -v
```

Тесты отправляют запросы напрямую в ASGI-приложение через `httpx.ASGITransport` и проверяют получение кошелька и выполнение операций над балансом.

## Структура проекта

```text
fastApiTest/
├── main.py                  # FastAPI-приложение и API-маршруты
├── main_without_db.py       # Ранняя версия API с хранением данных в памяти
├── database.py              # ORM-модель, AsyncEngine, сессии и запросы к БД
├── config.py                # Настройки приложения из .env
├── migrations/              # Конфигурация и версии миграций Alembic
│   ├── env.py
│   └── versions/
├── tests/
│   └── test_api.py          # Асинхронные API-тесты
├── Dockerfile               # Образ backend-приложения
├── docker-compose.yaml      # Backend + PostgreSQL
├── alembic.ini              # Настройки Alembic
├── requirements.txt         # Python-зависимости
└── .env                     # Локальные настройки, не добавлять в Git
```

## Тестовые кошельки

При запуске текущей версии создаются два кошелька:

```text
550e8400-e29b-41d4-a716-446655440000
550e8400-e29b-41d4-a716-446655441234
```

Их начальные значения:

```json
{
  "balance": 0,
  "deposit": 0
}
```

## Важная особенность текущей версии

В `setup_database()` при каждом запуске приложения выполняются:

```python
Base.metadata.drop_all
Base.metadata.create_all
```

Это означает, что таблицы удаляются и создаются заново, а все ранее сохранённые данные теряются. Такое поведение подходит только для разработки и демонстрации.

Для постоянного хранения данных необходимо:

1. удалить вызов `drop_all()`;
2. не пересоздавать таблицы через `create_all()` при каждом старте;
3. управлять схемой базы через Alembic;
4. создавать тестовые записи отдельной командой или seed-скриптом.
