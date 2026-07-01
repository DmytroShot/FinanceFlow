#!/bin/sh
set -e

# Запуск gRPC сервера в фоні з кореня воркспейсу
echo "Starting gRPC Auth Server..."
/app/.venv/bin/python -m auth_service.src.grpc_server &

# Невелика затримка, щоб gRPC сервер встиг піднятися
sleep 2

# Запуск FastAPI сервера з кореня воркспейсу через exec
echo "Starting FastAPI Auth Service..."
exec /app/.venv/bin/python -m uvicorn auth_service.src.main:app --host 0.0.0.0 --port 8000