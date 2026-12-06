# Architektur

## Überblick

Ein Worker im Docker-Container holt alle 15 Minuten die Wasserstände von PEGELONLINE und
speichert sie in PostgreSQL. Die Dashboards laufen lokal im Terminal.

## Stack

- **Sprache:** Python 3.13
- **Paketverwaltung:** uv (`pyproject.toml`, `uv.lock`)
- **Datenquelle:** PEGELONLINE REST-API v2, abgefragt mit `requests`
- **Datenbank:** PostgreSQL 16 (Docker-Image `postgres:16-alpine`)
- **Datenbankzugriff:** SQLAlchemy 2 mit dem Treiber `psycopg` 3
- **Migrationen:** Alembic
- **Diagramme im Terminal:** `plotext`
- **Tests:** `pytest`
- **Befehle:** `Makefile` 

## Diagramm

```mermaid
flowchart TB
    API([PEGELONLINE API])

    subgraph Docker
        WORKER(worker + seed)
        DB[(PostgreSQL)]
    end

    subgraph Terminal
        CONFIG(config_manager)
        JSON[/user_config.json/]
        DASH(dashboard)
        PERSONAL(personal_dashboard)
    end

    API -->|alle 15 Min.| WORKER
    WORKER --> DB
    DB --> DASH
    DB --> PERSONAL
    DB --> CONFIG
    CONFIG --> JSON
    JSON --> PERSONAL
```

## Module

- `src/settings.py`: liest die DB-Zugangsdaten aus `.env`
- `src/database.py`: Tabellen (`stations`, `measurements`, `users`) und alle DB-Funktionen
- `src/worker.py`: Endlosschleife, holt Messwerte und speichert sie
- `src/stations.py`: alle 52 Stationen mit Position auf der Karte
- `src/hotspots.py`: die 11 Stationen für das Haupt-Dashboard
- `src/BASE_MAP.py`: die leere ASCII-Karte von Schleswig-Holstein
- `src/display.py`: Karte zeichnen, Tabelle ausgeben, Farbe je nach Wasserstand
- `src/charts.py`: Verlaufsdiagramme
- `src/time_format.py`: Berliner Zeit, deutsches Datumsformat, Zeiträume
- `src/config_manager.py`: Auswahl der Stationen für das persönliche Dashboard
- `src/colors_for_terminal.py`: Farben
- `scripts/seed.py`: schreibt die Stationen und MNW/MHW in die Datenbank
- `scripts/dashboard.py`: Haupt-Dashboard
- `scripts/personal_dashboard.py`: persönliches Dashboard aus `data/user_config.json`
- `alembic/`: Migrationen
- `utils_for_dev_only/`: Hilfsskripte, z.B. `map_row_col_help.py` zum Finden von Kartenpositionen

## Designentscheidungen

**Jedes Mal 31 Tage laden.**  Wenn der Rechner ein paar
Tage aus war, füllt sich die Lücke beim nächsten Durchlauf von selbst. Doppelte Werte
landen nicht in der Datenbank, weil `(station_uuid, timestamp)` eindeutig ist und mit
`ON CONFLICT DO NOTHING` gespeichert wird. Gespeichert wird in Paketen zu 5000 Zeilen,
weil PostgreSQL höchstens 65535 Parameter pro Abfrage erlaubt.

**Karte als Liste von Strings.** Jede Station hat `row` und `col`. Das Symbol ersetzt an
dieser Stelle genau so viele Zeichen, wie es lang ist, damit die Zeile gleich breit
bleibt. Die Positionen habe ich von Hand mit `map_row_col_help.py` bestimmt.

**Zeit in UTC speichern, in Berlin anzeigen.** 
Das ist wegen Winter/Sommerzeit Zeitverschiebung damit die Datenbank nicht die Daten überschreibt.

**Eigene Konfiguration als JSON.** `data/user_config.json` ist schnell geschrieben, man
kann sie auch von Hand ändern, und sie gehört dem Nutzer, nicht der Datenbank.

## Grenzen und Ausblick

- Alte Messwerte werden nie gelöscht, die Datenbank wächst immer weiter.
- Dashboard lädt die Messwerte zu langsam
- Die Dashboards aktualisieren sich nicht selbst, man startet sie neu..
- Manche Stationen, (z.B Geesthacht) falls die Wasserstände linien an MNW od MHW linie zu nah dran sind, sidn diese Linien nciht mehr geld oder rot sondern Weiß
- Geplant: E-Mail-Benachrichtigung, wenn eine Station einen Schwellenwert überschreitet.
  Die Tabelle `users` gibt es schon.
