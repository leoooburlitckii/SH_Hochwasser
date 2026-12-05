from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import src.database as database
from src.database import Base, Station, Measurement


def make_test_session():
    # Temporäre SQLite-Datenbank im Arbeitsspeicher statt PostgreSQL
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)


def add_measurement(session, id: int, station_uuid: str, water_level: int, days_ago: int):
    # id wird explizit gesetzt, weil SQLite BigInteger nicht automatisch hochzählt
    session.add(Measurement(
        id=id,
        station_uuid=station_uuid,
        water_level=water_level,
        timestamp=datetime.now(timezone.utc) - timedelta(days=days_ago),
    ))

def utc(day: int, month: int = 11, year: int = 2026) -> datetime:
    return datetime(year, month, day, tzinfo=timezone.utc)


def add_measurement_at(session, id: int, station_uuid: str, water_level: int, timestamp: datetime):
    # wie add_measurement, aber mit festem Zeitstempel 
    session.add(Measurement(
        id=id, 
        station_uuid=station_uuid, 
        water_level=water_level, 
        timestamp=timestamp
        ))


def test_get_measurements_since_returns_last_7_days_of_one_station_oldest_first():
    TestSession = make_test_session()

    with TestSession() as session:
        session.add(Station(uuid="uuid-a", name="Station A", col=0, row=0, is_hotspot=False))
        session.add(Station(uuid="uuid-b", name="Station B", col=0, row=0, is_hotspot=False))
        add_measurement(session, 1, "uuid-a", 110, days_ago=1)
        add_measurement(session, 2, "uuid-a", 100, days_ago=3)
        add_measurement(session, 3, "uuid-a", 90, days_ago=10)  
        add_measurement(session, 4, "uuid-b", 500, days_ago=1)  
        session.commit()

    with patch.object(database, "SessionLocal", TestSession):
        result = database.get_measurements_since("uuid-a", days=7)

    # älteste zuerst
    levels = [water_level for timestamp, water_level in result]
    assert levels == [100, 110]
    assert result[0][0] < result[1][0]


def test_get_measurements_since_unknown_station_returns_empty_list():
    TestSession = make_test_session()

    with patch.object(database, "SessionLocal", TestSession):
        result = database.get_measurements_since("does-not-exist", days=7)

    assert result == []

def test_get_measurements_between_includes_start_excludes_end_oldest_first():
    TestSession = make_test_session()

    with TestSession() as session:
        session.add(Station(uuid="uuid-a", name="Station A", col=0, row=0, is_hotspot=False))
        session.add(Station(uuid="uuid-b", name="Station B", col=0, row=0, is_hotspot=False))
        add_measurement_at(session, 1, "uuid-a", 90, utc(9))    
        add_measurement_at(session, 2, "uuid-a", 120, utc(15))  
        add_measurement_at(session, 3, "uuid-a", 100, utc(10))  
        add_measurement_at(session, 4, "uuid-a", 130, utc(20))  
        add_measurement_at(session, 5, "uuid-b", 500, utc(15))  
        session.commit()

    with patch.object(database, "SessionLocal", TestSession):
        result = database.get_measurements_between("uuid-a", start=utc(10), end=utc(20))

    levels = [water_level for timestamp, water_level in result]
    assert levels == [100, 120]


def test_get_measurements_between_without_data_returns_empty_list():
    TestSession = make_test_session()

    with patch.object(database, "SessionLocal", TestSession):
        result = database.get_measurements_between("does-not-exist", start=utc(1), end=utc(30))

    assert result == []


def test_get_earliest_measurement_time_returns_oldest_of_this_station():
    TestSession = make_test_session()

    with TestSession() as session:
        session.add(Station(uuid="uuid-a", name="Station A", col=0, row=0, is_hotspot=False))
        session.add(Station(uuid="uuid-b", name="Station B", col=0, row=0, is_hotspot=False))
        add_measurement_at(session, 1, "uuid-a", 100, utc(15))
        add_measurement_at(session, 2, "uuid-a", 110, utc(5))
        add_measurement_at(session, 3, "uuid-b", 500, utc(1))   
        session.commit()

    with patch.object(database, "SessionLocal", TestSession):
        result = database.get_earliest_measurement_time("uuid-a")

    # SQLite speichert keine Zeitzone deswegen zum Vergleich auf beiden Seiten entfernen
    assert result.replace(tzinfo=None) == utc(5).replace(tzinfo=None)


def test_get_earliest_measurement_time_without_data_returns_none():
    TestSession = make_test_session()

    with patch.object(database, "SessionLocal", TestSession):
        result = database.get_earliest_measurement_time("does-not-exist")

    assert result is None
