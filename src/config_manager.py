import json
from datetime import date, datetime
from src.database import get_all_stations
from src.time_format import BERLIN, parse_german_date

CONFIG_FILE = "data/user_config.json"
DEFAULT_CHART_DAYS = 7
MAX_CHART_DAYS = 365


def ask_number_of_days() -> int:
    while True:
        days = input(f"Zeitraum in Tagen (1-{MAX_CHART_DAYS}, Enter={DEFAULT_CHART_DAYS}): ").strip()
        if not days:
            return DEFAULT_CHART_DAYS
        if days.isdigit() and 1 <= int(days) <= MAX_CHART_DAYS:
            return int(days)
        print("Ungültige Eingabe, wiederholen Sie")


def ask_date(prompt: str) -> date:
    while True:
        try:
            return parse_german_date(input(prompt))
        except ValueError:
            print("Ungültiges Datum, Format: TT.MM.JJJJ (z.B. 01.09.2026)")


def ask_period() -> dict:
    today = datetime.now(BERLIN).date()
    while True:
        first_day = ask_date("Von (TT.MM.JJJJ): ")
        last_day = ask_date("Bis (TT.MM.JJJJ): ")
        if first_day > last_day:
            print("Das Startdatum liegt nach dem Enddatum. Bitte erneut eingeben.")
        elif first_day > today:
            print("Das Startdatum liegt in der Zukunft. Bitte erneut eingeben.")
        else:
            return {"type": "period", "first_day": first_day.isoformat(), "last_day": last_day.isoformat()}


def ask_chart_settings(station_name: str) -> dict | None:
    print(f"Diagramm für {station_name}:")
    print("  [1] Kein Diagramm")
    print("  [2] Letzte X Tage")
    print("  [3] Fester Zeitraum (von - bis)")
    while True:
        choice = input("Auswahl (1-3): ").strip()
        if choice == "1":
            return None
        if choice == "2":
            return {"type": "days", "days": ask_number_of_days()}
        if choice == "3":
            return ask_period()
        print("Ungültige Eingabe, wiederholen Sie")


def configure_stations():
    print("=" * 60)

    stations = get_all_stations()

    for idx, station in enumerate(stations, start=1):
        print(f"[{idx:>2}] {station.name:<30}", end="\n" if idx % 2 == 0 else "  ")
    
    print("-" * 60)
    print("Wähle Stationen nacheinander aus. (Leere Eingabe zum Beenden)")
    
    selected_list = []
    used_symbols = set()
    used_stations = set()

    #Station wählen
    while True:
        choice = input("\n Stationsnummer eingeben (Enter=Fertig): ").strip()
        if not choice:
            break

        if not choice.isdigit() or not (1 <= int(choice) <= len(stations)):
            print("Ungültige Eingabe, wiederholen Sie")
            continue

        
        idx = int(choice) -1
        st = stations[idx]
        if st.uuid in used_stations:
            print(f"{st.name} wurde bereits hinzugefügt")
            continue

        #Symbol wählen
        while True:
            symbol = input(f"1 Zeichen Symbol für {st.name} eingeben: ").strip()
            if len(symbol) != 1:
                print("Ungültige Eingabe, Wiederholen Sie")
            elif symbol in used_symbols:
                print(f"Symbol {symbol} wird schon für eine andere Station verwendet")
            else:
                break

        chart = ask_chart_settings(st.name)

        used_symbols.add(symbol)
        used_stations.add(st.uuid)

        selected_list.append({
            "symbol" :symbol,
            "name": st.name,
            "uuid": st.uuid,
            "row": st.row,
            "col": st.col,
            "chart": chart
        })

        print(f"Station {st.name} mit Symbol {symbol} hinzugefügt")

    if selected_list:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(selected_list, f, indent=4, ensure_ascii=False)
        print(f"\n{len(selected_list)} Stationen erfolgreich in '{CONFIG_FILE}' gespeichert!")
    else:
        print("\nKeine Änderungen gespeichert.")

if __name__  == "__main__":
    configure_stations()