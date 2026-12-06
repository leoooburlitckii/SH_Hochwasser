from datetime import date, datetime, timezone
import pytest
from src.time_format import BERLIN, format_timestamp, parse_german_date, period_to_datetimes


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


def test_parse_german_date():
    assert parse_german_date(" 03.12.2026 ") == date(2026, 12, 3)


@pytest.mark.parametrize("text", ["32.12.2026", "2026-12-03", "abc", ""])
def test_parse_german_date_rejects_invalid_input(text):
    with pytest.raises(ValueError):
        parse_german_date(text)


def test_period_end_is_midnight_after_last_day():
    start, end = period_to_datetimes(date(2026, 12, 1), date(2026, 12, 3))
    assert start == datetime(2026, 12, 1, hour=0, minute=0, tzinfo=BERLIN)
    assert end == datetime(2026, 12, 4, hour=0, minute=0,  tzinfo=BERLIN)


def test_last_day_is_fully_included():
    start, end = period_to_datetimes(date(2026, 12, 1), date(2026, 12, 3))
    last_measurement_of_day = datetime(2026, 12, 3, 23, 45, tzinfo=BERLIN)
    next_day_midnight = datetime(2026, 12, 4, 0, 0, tzinfo=BERLIN)
    assert start <= last_measurement_of_day < end
    assert not (next_day_midnight < end)


def test_period_over_year_end():
    _, end = period_to_datetimes(date(2026, 12, 1), date(2026, 12, 31))
    assert end == datetime(2027, 1, 1, tzinfo=BERLIN)


def test_period_with_start_after_end_raises():
    with pytest.raises(ValueError):
        period_to_datetimes(date(2026, 12, 3), date(2026, 12, 1))
