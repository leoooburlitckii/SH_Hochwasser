from datetime import datetime, timezone
from src.colors_for_terminal import YELLOW, RED, GREEN
from src.display import get_level_color, format_station_row


def test_high_water_is_red():
    assert get_level_color(600, 400, 550) == RED


def test_low_water_is_yellow():
    assert get_level_color(300, 400, 550) == YELLOW


def test_normal_water_is_green():
    assert get_level_color(500, 400, 550) == GREEN


def test_missing_values_are_green():
    assert get_level_color("--", 400, 550) == GREEN
    assert get_level_color(500, "--", "--") == GREEN


def test_station_row_contains_name_value_and_time():
    data = {
        "value": 600,
        "timestamp": datetime(2026, 11, 28, 13, 15, tzinfo=timezone.utc),
        "mean_low_water": 400,
        "mean_high_water": 550,
    }
    row = format_station_row(1, "Kiel-Holtenau", data)
    assert "Kiel-Holtenau" in row
    assert f"{RED} 600 cm" in row
    assert "28.11.2026 14:15" in row


def test_station_row_without_measurement():
    data = {"value": "--", "timestamp": "--", "mean_low_water": "--", "mean_high_water": "--"}
    row = format_station_row("A", "Unbekannt", data)
    assert "  -- cm" in row
