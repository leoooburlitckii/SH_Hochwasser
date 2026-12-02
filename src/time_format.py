from datetime import datetime
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")


def format_timestamp(timestamp) -> str:
    # Wenn keine Messung da ist, kommt "--" aus der DB
    if not isinstance(timestamp, datetime):
        return str(timestamp)

    # In die Berliner Zeit umrechnen (Sommer-/Winterzeit automatisch)
    berlin_time = timestamp.astimezone(BERLIN)
    return berlin_time.strftime("%d.%m.%Y %H:%M")
