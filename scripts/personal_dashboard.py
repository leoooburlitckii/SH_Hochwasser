import json
from sqlalchemy.exc import OperationalError
from src.database import get_latest_measurement, DB_UNAVAILABLE_MESSAGE
from src.config_manager import configure_stations, CONFIG_FILE
from src.display import print_map, print_table_header, format_station_row, LINE_WIDTH
import os
import time

# Hat der User eine json Datei? Wenn nicht, starte config_manager.py
def get_user_stations():
    if not os.path.exists(CONFIG_FILE):
        print("Keine user.config.json gefunden.")
        print("Starte Einrichtung")
        time.sleep(1)

        configure_stations()

        # Falls die Konfigurierung sofort abgebrochen wurde
        if not os.path.exists(CONFIG_FILE):
            print("\n Es wurde keine Konfiguration erstellt. Abbruch.")
            return None

    with open(CONFIG_FILE, "r", encoding="utf-8") as json_file:
        return json.load(json_file)

def print_personal_dashboard():

    user_stations = get_user_stations()
    if not user_stations:
        return

    # Terminal leeren
    print("\033[2J\033[3J\033[H", end="")
    print_map(user_stations)

    print("\n")
    print_table_header()

    for station in user_stations:
        data = get_latest_measurement(station["uuid"])
        print(format_station_row(station["symbol"], station["name"], data))
    
    print("=" * LINE_WIDTH)

if __name__  == "__main__":
    try:
        print_personal_dashboard()
    except OperationalError:
        print(DB_UNAVAILABLE_MESSAGE)
        raise SystemExit(1)
