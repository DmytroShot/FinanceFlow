# FROM python:3.12-slim

# COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# WORKDIR /app

# # 1. Копіюємо pyproject і lockfile сервісу в робочу директорію
# COPY wallet_service/pyproject.toml ./wallet_service/
# COPY wallet_service/uv.lock ./wallet_service/uv.lock

# # 2. Синхронізуємо залежності для wallet_service
# RUN uv sync --project wallet_service/pyproject.toml --frozen --no-cache

# # 3. Копіюємо код сервісу
# COPY wallet_service/ ./wallet_service/

# # 5. Запуск вебсервера для гаманців
# CMD [".venv/bin/python", "-m", "uvicorn", "wallet_service.src.main:app", "--host", "0.0.0.0", "--port", "8000"]

FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Шари конфігів для кешу
COPY pyproject.toml uv.lock ./
COPY wallet_service/pyproject.toml ./wallet_service/

# Синхронізація
RUN uv sync --frozen --all-packages --no-cache

# Копіюємо код сервісу
COPY wallet_service/src/ ./wallet_service/src/

# Змінюємо директорію
WORKDIR /app/wallet_service

# Запускаємо uvicorn напряму через uv всередині мікросервісу
CMD ["uv", "run", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]