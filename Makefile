.PHONY: help setup install update up db down logs migrate seed dashboard config personal test

help:
	@echo "make setup      - erster Start: .env anlegen und alles starten"
	@echo "make install    - Python-Abhängigkeiten installieren (uv sync)"
	@echo "make update     - neuesten Stand holen (git pull) und alles aktualisieren"
	@echo "make up         - Datenbank und Worker starten"
	@echo "make db         - nur die Datenbank starten"
	@echo "make down       - alle Container stoppen"
	@echo "make logs       - Logs des Workers anzeigen"
	@echo "make migrate    - Tabellen anlegen/aktualisieren (Alembic)"
	@echo "make seed       - Stationen in die Datenbank schreiben"
	@echo "make dashboard  - Dashboard  anzeigen"
	@echo "make config     - Stationen für das persönliche Dashboard auswählen"
	@echo "make personal   - persönliches Dashboard anzeigen"
	@echo "make test       - Tests ausführen"

setup:
	test -f .env || cp .env.example .env
	$(MAKE) up

install:
	uv sync

update:
	git pull --ff-only
	uv sync
	$(MAKE) migrate
	$(MAKE) up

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

config: db
	uv run python -m src.config_manager

personal: db
	uv run python -m scripts.personal_dashboard

test:
	uv run pytest
