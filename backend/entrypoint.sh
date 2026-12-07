#!/bin/sh
set -e

cd /app

# Run database migrations before starting the application.
alembic upgrade head

exec "$@"