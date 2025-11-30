#!/usr/bin/env sh
set -e

# Run database migration (idempotent)
echo "Running migration..."
python migrate.py

echo "Starting uvicorn..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
