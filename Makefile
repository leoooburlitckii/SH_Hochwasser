.PHONY: help install up db down logs migrate seed dashboard personal test

help:
	@echo "make install    - Python-Abhängigkeiten installieren (uv sync)"
	@echo "make up         - Datenbank und Worker starten"
	@echo "make db         - nur die Datenbank starten"
	@echo "make down       - alle Container stoppen"
	@echo "make logs       - Logs des Workers anzeigen"
	@echo "make migrate    - Tabellen anlegen/aktualisieren (Alembic)"
	@echo "make seed       - Stationen in die Datenbank schreiben"
	@echo "make dashboard  - Dashboard mit Hotspots anzeigen"
	@echo "make personal   - persönliches Dashboard anzeigen"
	@echo "make test       - Tests ausführen"

install:
	uv sync

up:
	docker compose up -d --build --wait

db:
	docker compose up -d --wait db

down:
	docker compose down

logs:
	docker compose logs -f worker

migrate: db
	uv run alembic upgrade head

seed: db
	uv run python -m scripts.seed

dashboard: db
	uv run python -m scripts.dashboard

personal: db
	uv run python -m scripts.personal_dashboard

test:
	uv run pytest
