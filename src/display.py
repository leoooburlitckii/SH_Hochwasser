from src.colors_for_terminal import YELLOW, WHITE, RED, GREEN
from src.time_format import format_timestamp
from src.BASE_MAP import BASE_MAP

LINE_WIDTH = 78

MAP_TITLE = """
    =======================================================================
                    SCHLESWIG-HOLSTEIN PEGELLOGGER
    =======================================================================
"""


def build_map(stations: list[dict]) -> list[str]:
    station_map = BASE_MAP.copy()
    for station in stations:
        row = station["row"]
        col = station["col"]
        symbol = str(station["symbol"])
        line = station_map[row]
        # Symbol überschreibt so viele Zeichen, wie es lang ist (z.B. 10 ist 2 Zeichen lang)
        station_map[row] = line[:col] + symbol + line[col + len(symbol):]
    return station_map


def print_map(stations: list[dict]):
    print(MAP_TITLE)
    for line in build_map(stations):
        print(line)


def get_level_color(value, mean_low_water, mean_high_water) -> str:
    
    if value == "--" or mean_low_water == "--" or mean_high_water == "--":
        return GREEN
    if value > mean_high_water:
        return RED
    if value < mean_low_water:
        return YELLOW
    return GREEN


def print_table_header():
    print(f"{'NR':<4}   | {'STATION':<24} | {'WASSERSTAND':<11} | {'ZEITSTEMPEL'}")
    print("-" * LINE_WIDTH)
    print(f"Farben: {YELLOW}[Gelb = Niedrigwasser]{WHITE}, {GREEN}[Grün = Normal]{WHITE}, {RED}[Rot = Hochwasser]{WHITE}")
    print("-" * LINE_WIDTH)


def format_station_row(symbol, name: str, data: dict) -> str:
    # data kommt aus get_latest_measurement()
    color = get_level_color(data["value"], data["mean_low_water"], data["mean_high_water"])
    value_str = f"{color}{data['value']:>4} cm    {WHITE}"
    timestamp_str = format_timestamp(data["timestamp"])
    return f"{symbol:<4}   | {name:<24} | {value_str} | {timestamp_str}"
