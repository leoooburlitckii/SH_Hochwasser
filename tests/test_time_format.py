from datetime import datetime, timezone
from src.time_format import format_timestamp


def test_winter_time_is_utc_plus_one():
    ts = datetime(2026, 11, 28, 13, 15, tzinfo=timezone.utc)
    assert format_timestamp(ts) == "28.11.2026 14:15"


def test_summer_time_is_utc_plus_two():
    ts = datetime(2026, 7, 1, 13, 15, tzinfo=timezone.utc)
    assert format_timestamp(ts) == "01.07.2026 15:15"


def test_date_changes_after_midnight_in_berlin():
    # 23:30 UTC ist in Berlin schon der nächste Tag
    ts = datetime(2026, 12, 31, 23, 30, tzinfo=timezone.utc)
    assert format_timestamp(ts) == "01.01.2027 00:30"


def test_missing_timestamp_stays_dashes():
    assert format_timestamp("--") == "--"
