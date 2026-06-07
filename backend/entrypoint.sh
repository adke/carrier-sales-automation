#!/bin/sh
set -e

# Seed the load board if the database is empty (idempotent), then start the API.
python -m app.seed

exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
