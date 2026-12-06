from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

BERLIN = ZoneInfo("Europe/Berlin")


def format_timestamp(timestamp) -> str:
    # Wenn keine Messung da ist, kommt "--" aus der DB
    if not isinstance(timestamp, datetime):
        return str(timestamp)

    # In die Berliner Zeit umrechnen (Sommer-/Winterzeit automatisch)
    berlin_time = timestamp.astimezone(BERLIN)
    return berlin_time.strftime("%d.%m.%Y %H:%M")


def parse_german_date(text: str) -> date:
    # "03.12.2026" -> date(2026, 12, 3)
    # Bei falscher Eingabe (z.B. "32.12.2026" oder "abc") wirft strptime einen ValueError
    return datetime.strptime(text.strip(), "%d.%m.%Y").date()


def period_to_datetimes(first_day: date, last_day: date) -> tuple[datetime, datetime]:
    
    if first_day > last_day:
        raise ValueError("Das Startdatum liegt nach dem Enddatum.")

    start = datetime(first_day.year, first_day.month, first_day.day, hour=0, minute=0, tzinfo=BERLIN)

    # end = Tag NACH dem letzten Tag um 00:00, damit der letzte Tag komplett drin ist
    day_after = last_day + timedelta(days=1)
    end = datetime(day_after.year, day_after.month, day_after.day, hour=0, minute=0, tzinfo=BERLIN)
    return start, end
