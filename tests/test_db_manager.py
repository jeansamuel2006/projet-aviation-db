"""Tests du DBManager avec psycopg2 simulé (mock) + du modèle Aeroplane."""

from unittest.mock import MagicMock

from src.db_manager import DBManager
from src.models import Aeroplane

CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "aviation",
    "user": "postgres",
    "password": "postgres",
}


def _manager_with_cursor(cursor: MagicMock) -> tuple[DBManager, MagicMock]:
    """Renvoie un DBManager dont _connect donne une connexion simulée."""
    conn = MagicMock()
    conn.cursor.return_value.__enter__.return_value = cursor
    manager = DBManager(CONFIG)
    manager._connect = MagicMock(return_value=conn)
    return manager, conn


def test_insert_country_returns_id() -> None:
    cur = MagicMock()
    cur.fetchone.return_value = (7,)
    db, conn = _manager_with_cursor(cur)
    assert db.insert_country("Ghana") == 7
    conn.commit.assert_called_once()


def test_get_avg_speed() -> None:
    cur = MagicMock()
    cur.fetchall.return_value = [(123.45,)]
    db, _ = _manager_with_cursor(cur)
    assert db.get_avg_speed() == 123.45


def test_get_aeroplanes_with_keyword_uses_ilike() -> None:
    cur = MagicMock()
    cur.fetchall.return_value = []
    db, _ = _manager_with_cursor(cur)
    db.get_aeroplanes_with_keyword("ACA")
    query, params = cur.execute.call_args[0]
    assert "ILIKE" in query
    assert params == ("%ACA%",)


def test_higher_speed_uses_subquery() -> None:
    cur = MagicMock()
    cur.fetchall.return_value = []
    db, _ = _manager_with_cursor(cur)
    db.get_aeroplanes_with_higher_speed()
    query = cur.execute.call_args[0][0]
    assert "AVG(velocity)" in query


def test_insert_aeroplanes_empty_does_nothing() -> None:
    db, _ = _manager_with_cursor(MagicMock())
    db._connect = MagicMock()
    db.insert_aeroplanes(1, [])
    db._connect.assert_not_called()


def test_aeroplane_from_state_vector() -> None:
    state = [
        "abc123",
        "ACA123 ",
        "Canada",
        1,
        2,
        -73.5,
        45.5,
        1000.0,
        False,
        250.0,
    ]
    plane = Aeroplane.from_state_vector(state)
    assert plane.icao24 == "abc123"
    assert plane.callsign == "ACA123"
    assert plane.origin_country == "Canada"
    assert plane.longitude == -73.5
    assert plane.latitude == 45.5
    assert plane.velocity == 250.0
