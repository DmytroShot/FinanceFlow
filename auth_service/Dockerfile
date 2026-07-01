# FROM python:3.12-slim

# # Встановлюємо uv всередину контейнера
# COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# WORKDIR /app

# # 1. Копіюємо pyproject і lockfile сервісу в робочу директорію
# COPY auth_service/pyproject.toml ./auth_service/
# COPY auth_service/uv.lock ./auth_service/uv.lock

# # 2. Синхронізуємо залежності для auth_service
# RUN uv sync --project auth_service/pyproject.toml --frozen --no-cache

# # 3. Копіюємо код сервісу
# COPY auth_service/ ./auth_service/

# # 5. Копіюємо стартовий скрипт
# COPY auth_service/start.sh ./auth_service/
# RUN chmod +x ./auth_service/start.sh

# # 6. Запуск gRPC + FastAPI через скрипт
# WORKDIR /app/auth_service

# CMD ["./start.sh"]

FROM python:3.12-slim

# Встановлюємо uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Працюємо строго в корені додатка
WORKDIR /app

# Шари конфігів воркспейсу (кешуються)
COPY pyproject.toml uv.lock ./
COPY auth_service/pyproject.toml ./auth_service/

# Синхронізуємо весь воркспейс (створює /app/.venv)
RUN uv sync --frozen --all-packages --no-cache

# Копіюємо код сервісу та стартовий скрипт
COPY auth_service/src/ ./auth_service/src/
COPY auth_service/start.sh ./auth_service/

# Даємо права на виконання скрипта
RUN chmod +x ./auth_service/start.sh

# Запускаємо скрипт із кореня (WORKDIR міняти не треба!)
CMD ["./auth_service/start.sh"]