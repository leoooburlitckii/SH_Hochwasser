# SH_Hochwasser

Ein kleines Terminal-Tool, mit dem man sieht, wie hoch das Wasser gerade an den
Pegeln in Schleswig-Holstein steht. Alles läuft im Terminal: ASCII-Karte, Tabelle und Diagramme.
Die Daten kommen von der [PEGELONLINE REST-API](https://pegelonline.wsv.de/webservices/rest-api/v2/).

## Was es kann

- ASCII-Karte von Schleswig-Holstein, auf der die Stationen eingezeichnet sind
- Farben für den aktuellen Wasserstand:
  Gelb = unter dem mittleren Niedrigwasser (MNW), Grün = normal, Rot = über dem mittleren Hochwasser (MHW)
- Verlaufsdiagramme direkt im Terminal
- Persönliches Dashboard: du suchst dir selbst aus, welche Stationen und Diagramme angezeigt werden

## Screenshots

![Dashboard mit Karte](data/image.png)

![Diagramme](data/image1.png)

![Noch mehr Diagramme](data/image2.png)

## Installation

### 1. Was du brauchst

| Programm | Wofür | Download |
|---|---|---|
| **Git** | Projekt herunterladen | https://git-scm.com/downloads |
| **Docker** (mit Docker Compose) | Datenbank und Worker laufen in Containern | https://docs.docker.com/get-docker/ |
| **uv** | Python-Pakete installieren und die Dashboards starten | https://docs.astral.sh/uv/getting-started/installation/ |
| **make** | kurze Befehle wie `make dashboard` | https://www.gnu.org/software/make/ (Linux/WSL: `sudo apt install make`, macOS: `xcode-select --install`) |

Python musst du **nicht** selbst installieren: uv lädt automatisch die passende Version (Python 3.13).

**Windows:** Am einfachsten im WSL2-Terminal (Ubuntu) arbeiten und Docker Desktop mit
WSL2-Integration verwenden. Dort funktionieren alle Befehle genauso wie unter Linux.

Prüfen, ob alles installiert ist:

```bash
git --version
docker compose version
uv --version
make --version
```

### 2. Projekt herunterladen

```bash
git clone https://github.com/leoooburlitckii/SH_Hochwasser.git
cd SH_Hochwasser
```

### 3. Datenbank und Worker starten

```bash
make setup
```

Das passiert dabei:

1. Die Datei `.env` wird aus `.env.example` erstellt (nur wenn sie noch nicht existiert).
   Sie enthält die Zugangsdaten der Datenbank. Für den lokalen Test kannst du sie so lassen.
2. Docker startet zwei Container:
   - `db`: PostgreSQL-Datenbank
   - `worker`: legt die Tabellen an, trägt die Stationen ein und holt danach
     alle 15 Minuten neue Messwerte von PEGELONLINE

### 4. Dashboards anzeigen

```bash
make install      # Python-Pakete installieren (einmalig)
make dashboard    # Karte mit 11 wichtigen Stationen + Diagramme
make personal     # eigenes Dashboard
make config       # Stationen und Graphen für das eigene Dashboard auswählen
```

Beim ersten `make personal` startet die Stationsauswahl automatisch.
Die Auswahl wird in `data/user_config.json` gespeichert.


### 5. Stoppen

```bash
make down
```

Die Messwerte bleiben in einem Docker-Volume gespeichert und sind beim nächsten `make setup` wieder da.

Alle Befehle anzeigen: `make help`


### Probleme

- **„Datenbank nicht erreichbar"**: Läuft Docker? Mit `docker compose ps` prüfen, ob `hochwasser-db` läuft.
- **Port 5432 ist belegt**: Auf deinem Rechner läuft schon ein anderes PostgreSQL.
  Das musst du vorher stoppen.
- **Dashboard zeigt `--` statt Werten**: Der Worker hat noch keine Daten geladen. Kurz warten und `make logs` prüfen.

## Roadmap

- [ ] E-Mail-Benachrichtigung

## Lizenz

MIT, siehe [LICENSE](LICENSE).
