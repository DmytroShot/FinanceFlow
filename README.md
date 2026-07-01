# FinanceFlow API

Асинхронний фінансовий трекер на FastAPI + SQLAlchemy 2.0 + PostgreSQL.

## Архітектура

- **Шарова архітектура**: Routes → Service Layer → Repository → Database
- **Асинхронність**: FastAPI + asyncpg
- **ORM**: SQLAlchemy 2.0 з сучасним синтаксисом (Mapped, mapped_column)
- **Валідація**: Pydantic v2
- **БД**: PostgreSQL

## Настройка

### 1. Встановлення залежностей

```bash
pip install -e ".[dev]"
```

### 2. Запуск PostgreSQL через Docker

```bash
docker-compose up -d db
```

Перевірити статус:
```bash
docker-compose ps
```

### 3. Конфігурація .env

```bash
cp .env.example .env
# DATABASE_URL повинна співпадати з docker-compose.yml
# DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/financeflow
```

### 4. Міграції бази даних

#### Створити нову міграцію (після зміни моделей)

```bash
uv run alembic revision --autogenerate -m "Опис змін"
```

Приклад:
```bash
uv run alembic revision --autogenerate -m "Add user roles table"
```

#### Застосувати всі міграції

```bash
uv run alembic upgrade head
```

#### Повернутися на попередню версію

```bash
uv run alembic downgrade -1
```

#### Переглянути поточну версію міграції

```bash
uv run alembic current
```

#### Переглянути історію міграцій

```bash
uv run alembic history
```

### 5. Запуск API

```bash
uvicorn main:app --reload
```

або

```bash
python main.py
```

API буде доступна на `http://localhost:8000`

### Зупинка БД

```bash
docker-compose down
```

Видалити дані:
```bash
docker-compose down -v
```

## Структура міграцій

```
alembic/
├── env.py                  # Конфігурація середовища Alembic
├── script.py.mako          # Шаблон для нових міграцій
├── versions/               # Папка з усіма міграціями
│   └── 09f5ed8986a6_initial_schema_users_wallets_.py
└── alembic.ini             # Налаштування Alembic
```

## Проект структура

```
FinanceFlowAPI/
├── main.py                 # FastAPI точка входу
├── pyproject.toml          # Залежності та конфігурація
├── src/
│   ├── __init__.py
│   ├── config.py          # Настройки (Pydantic Settings)
│   ├── database.py        # AsyncEngine + Session Factory
│   ├── models.py          # SQLAlchemy моделі (User, Wallet, Transaction)
│   ├── repositories/      # Repository pattern (Sprint 2)
│   ├── services/          # Service layer (Sprint 2)
│   ├── routes/            # API routes (Sprint 2)
│   └── schemas/           # Pydantic schemas (Sprint 2)
└── tests/                 # Тести (Sprint 2)
```

## Спринти

- **Sprint 1**: ✓ Базовий бойлерплейт + Моделі БД
- **Sprint 2**: Repository + Service Layer + Routes
- **Sprint 3**: Аутентифікація + Авторизація
- **Sprint 4**: Бізнес-логіка + Тести
