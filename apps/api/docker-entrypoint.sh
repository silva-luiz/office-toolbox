#!/bin/sh
# Bring the database schema up to date, then start the API.
set -e
alembic upgrade head
exec uvicorn toolbox_api.main:app --host 0.0.0.0 --port 8000 --proxy-headers
