from datetime import datetime, timedelta, timezone
import plotext as plt
from src.database import get_station, get_measurements_between, get_earliest_measurement_time
from src.time_format import BERLIN


def format_date(timestamp: datetime) -> str:
    return timestamp.astimezone(BERLIN).strftime("%d.%m.%Y")


def format_period(start: datetime, end: datetime) -> str:
    # end ist exklusiv (z.B. 04.12. 00:00 für "bis 03.12."),
    # deshalb 1 Mikrosekunde abziehen, damit der letzte enthaltene Tag angezeigt wird
    last_moment = end - timedelta(microseconds=1)
    return f"{format_date(start)} - {format_date(last_moment)}"


def draw_reference_line(figure, timestamps: list, value: float, color: str):
    x = [timestamps[0], timestamps[-1]]
    y = [value, value]
    line = figure.signal(x, y, marker=plt.marker("braille", color))
    line.lines()                                    
    figure.draw(line)


def print_station_chart(station_uuid: str, start: datetime, end: datetime, height: int = 25):
    station = get_station(station_uuid)
    if station is None:
        print(f"Station {station_uuid} nicht gefunden.")
        return

    requested_period = format_period(start, end)     

    earliest = get_earliest_measurement_time(station_uuid)
    if earliest is None:
        print(f"Keine Messungen für {station.name}.")
        return

    if end <= earliest:
        print(f"Keine Daten für {requested_period}. Früheste Messung: {format_date(earliest)}.")
        return

    #falls start < earliest -> auf earliest verschieben
    hint = None
    if start < earliest:
        start = earliest
        hint = f"Hinweis: Daten erst ab {format_date(earliest)}."

    # Ende liegt in der Zukunft -> auf "jetzt" verschieben
    now = datetime.now(timezone.utc)
    if end > now:
        end = now

    measurements = get_measurements_between(station_uuid, start, end)
    if not measurements:
        print(f"Keine Daten für {requested_period}.")
        return

    
    timestamps = []
    water_levels = []
    
    for timestamp, water_level in measurements:      
        berlin_time = timestamp.astimezone(BERLIN)   
        berlin_time = berlin_time.replace(tzinfo=None)  
        timestamps.append(berlin_time)
        water_levels.append(water_level)

    
    figure = plt.figure
    figure.clear()                                   
    figure.theme("simple")                           # kein weißer Hintergrund
    figure.plot_size(100, height)                    
    # Kurzer Zeitraum -> Uhrzeit mit anzeigen, sonst wiederholt sich dasselbe Datum
    if end - start < timedelta(days=4):
        date_format = "%d.%m. %H:%M"
    else:
        date_format = "%d.%m.%Y"
    figure.date(axis="x").activate(form=date_format)

    signal = figure.signal(timestamps, water_levels, marker=plt.marker("braille", "white"))
    figure.draw(signal)


    if station.mean_low_water is not None:
        draw_reference_line(figure, timestamps, station.mean_low_water, "yellow")
    if station.mean_high_water is not None:
        draw_reference_line(figure, timestamps, station.mean_high_water, "red")


    if hint:
        print(hint)
    figure.title(f"{station.name} : {format_period(start, end)}")
    figure.label("Wasserstand (cm)", axis="y")
    figure.show()
