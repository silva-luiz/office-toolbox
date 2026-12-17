# syntax=docker/dockerfile:1

# ---- build: turn the project into a wheel ----
FROM python:3.13-slim AS build
WORKDIR /src
RUN pip install --no-cache-dir build
COPY pyproject.toml ./
COPY src ./src
RUN python -m build --wheel --outdir /dist

# ---- runtime ----
FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app

COPY --from=build /dist/*.whl /tmp/
RUN pip install --no-cache-dir /tmp/*.whl && rm /tmp/*.whl

COPY alembic.ini ./
COPY migrations ./migrations
COPY docker-entrypoint.sh ./

RUN useradd --create-home --uid 10001 toolbox
USER toolbox

EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=5 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')"

ENTRYPOINT ["sh", "./docker-entrypoint.sh"]
