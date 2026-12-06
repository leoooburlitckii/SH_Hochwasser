from datetime import datetime, timedelta, timezone
from sqlalchemy.exc import OperationalError
from src.database import get_latest_measurement, DB_UNAVAILABLE_MESSAGE
from src.hotspots import HOTSPOTS
from src.stations import STATIONS
from src.display import print_map, print_table_header, format_station_row, LINE_WIDTH
from src.charts import print_station_chart

# Zeitraum der Diagramme in Tagen
CHART_DAYS = 7
# Höhe eines Diagramms in Terminal-Zeilen (kleiner = kompakter)
CHART_HEIGHT = 12


def get_hotspot_stations() -> list[dict]:
    # HOTSPOTS hat keine Position, deshalb row/col aus STATIONS über die uuid holen
    stations_by_uuid = {station["uuid"]: station for station in STATIONS}
    hotspot_stations = []
    for hotspot in HOTSPOTS:
        station = stations_by_uuid[hotspot["uuid"]]
        hotspot_stations.append({
            "symbol": hotspot["number"],
            "name": hotspot["name"],
            "uuid": hotspot["uuid"],
            "row": station["row"],
            "col": station["col"],
        })
    return hotspot_stations


def print_dashboard():

    # Leert den Terminal-Bildschirm (\033[2J), löscht den Scroll-Puffer/Historie (\033[3J)
    # und setzt den Cursor nach oben links (\033[H), ohne eine neue Zeile anzuhängen (end="")
    print("\033[2J\033[3J\033[H", end="")

    hotspot_stations = get_hotspot_stations()
    print_map(hotspot_stations)

    print_table_header()

    for station in hotspot_stations:
        data = get_latest_measurement(station["uuid"])
        print(format_station_row(station["symbol"], station["name"], data))

    print("=" * LINE_WIDTH)

    # Ein Diagramm pro Hotspot für die letzten CHART_DAYS Tage
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=CHART_DAYS)
    for station in hotspot_stations:
        print()
        print_station_chart(station["uuid"], start, end, height=CHART_HEIGHT)

if __name__  == "__main__":
    try:
        print_dashboard()
    except OperationalError:
        print(DB_UNAVAILABLE_MESSAGE)
        raise SystemExit(1)
