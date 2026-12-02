from src.BASE_MAP import BASE_MAP
import json
from src.database import get_latest_measurement
from src.config_manager import configure_stations, CONFIG_FILE
from src.display import print_table_header, format_station_row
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
    personal_map = BASE_MAP.copy()

    for station in user_stations:

        row = station["row"]
        col = station["col"]
        num = station["symbol"]
        personal_map[row] = personal_map[row][:col] + num + personal_map[row][col+1:]


    print("""
    =======================================================================
                        SCHLESWIG-HOLSTEIN PEGELLOGGER
    =======================================================================
    
    """)
    for row in personal_map:
        print(row)

    print("\n")
    print_table_header()

    for station in user_stations:
        data = get_latest_measurement(station["uuid"])
        print(format_station_row(station["symbol"], station["name"], data))

if __name__  == "__main__":
    print_personal_dashboard()
