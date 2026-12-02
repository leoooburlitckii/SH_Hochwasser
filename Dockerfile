FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app
ENV PYTHONUNBUFFERED=1

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-install-project

COPY . .

# Beim Start: 1) DB-Schema per Alembic aktualisieren, 2) Stationen eintragen, 3) Worker starten
CMD ["sh", "-c", "uv run alembic upgrade head && uv run python -m scripts.seed && uv run python -m src.worker"]