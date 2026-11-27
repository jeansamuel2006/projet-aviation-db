"""Gestion de la base PostgreSQL : création, remplissage et requêtes."""

from __future__ import annotations

from typing import Any

import psycopg2

from src.models import Aeroplane


def create_database(db_config: dict[str, Any]) -> None:
    """Crée la base de données si elle n'existe pas encore.

    On se connecte à la base système 'postgres' en autocommit, car
    CREATE DATABASE ne peut pas s'exécuter dans une transaction.
    """
    params = {**db_config, "database": "postgres"}
    conn = psycopg2.connect(**params)
    conn.autocommit = True
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s;",
                (db_config["database"],),
            )
            if cur.fetchone() is None:
                cur.execute(f'CREATE DATABASE "{db_config["database"]}";')
    finally:
        conn.close()


class DBManager:
    """Gère la connexion à PostgreSQL et les opérations sur les tables
    countries et aeroplanes."""

    def __init__(self, db_config: dict[str, Any]) -> None:
        """Mémorise les paramètres de connexion à la base."""
        self.db_config = db_config

    def _connect(self):
        """Ouvre une nouvelle connexion psycopg2."""
        return psycopg2.connect(**self.db_config)

    def create_tables(self) -> None:
        """(Re)crée les tables countries et aeroplanes."""
        ddl = """
        DROP TABLE IF EXISTS aeroplanes;
        DROP TABLE IF EXISTS countries;

        CREATE TABLE countries (
            country_id SERIAL PRIMARY KEY,
            name       VARCHAR(100) UNIQUE NOT NULL
        );

        CREATE TABLE aeroplanes (
            aeroplane_id   SERIAL PRIMARY KEY,
            icao24         VARCHAR(10),
            callsign       VARCHAR(20),
            origin_country VARCHAR(100),
            country_id     INTEGER NOT NULL REFERENCES countries (country_id),
            longitude      REAL,
            latitude       REAL,
            velocity       REAL
        );
        """
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(ddl)
            conn.commit()
        finally:
            conn.close()

    def insert_country(self, name: str) -> int:
        """Insère un pays et renvoie son country_id."""
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO countries (name) VALUES (%s) "
                    "RETURNING country_id;",
                    (name,),
                )
                country_id = cur.fetchone()[0]
            conn.commit()
            return country_id
        finally:
            conn.close()

    def insert_aeroplanes(
        self, country_id: int, aeroplanes: list[Aeroplane]
    ) -> None:
        """Insère tous les avions d'un pays (liste d'objets Aeroplane)."""
        if not aeroplanes:
            return
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.executemany(
                    "INSERT INTO aeroplanes (icao24, callsign, "
                    "origin_country, country_id, longitude, latitude, "
                    "velocity) VALUES (%s, %s, %s, %s, %s, %s, %s);",
                    [
                        (
                            a.icao24,
                            a.callsign,
                            a.origin_country,
                            country_id,
                            a.longitude,
                            a.latitude,
                            a.velocity,
                        )
                        for a in aeroplanes
                    ],
                )
            conn.commit()
        finally:
            conn.close()

    def _fetch_all(self, query: str, params: tuple | None = None) -> list:
        """Exécute une requête de lecture et renvoie toutes les lignes."""
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute(query, params)
                return cur.fetchall()
        finally:
            conn.close()

    def get_countries_and_aeroplanes_count(self) -> list[tuple]:
        """Liste des pays et nombre d'avions dans leur espace aérien."""
        return self._fetch_all(
            "SELECT c.name, COUNT(a.aeroplane_id) AS aeroplanes_count "
            "FROM countries c "
            "LEFT JOIN aeroplanes a ON a.country_id = c.country_id "
            "GROUP BY c.name "
            "ORDER BY aeroplanes_count DESC, c.name;"
        )

    def get_all_aeroplanes(self) -> list[tuple]:
        """Liste de tous les avions (indicatif, pays d'origine, vitesse)."""
        return self._fetch_all(
            "SELECT callsign, origin_country, velocity "
            "FROM aeroplanes "
            "ORDER BY callsign;"
        )

    def get_avg_speed(self) -> float | None:
        """Vitesse moyenne de tous les avions (en m/s)."""
        return self._fetch_all(
            "SELECT ROUND(AVG(velocity)::numeric, 2) FROM aeroplanes;"
        )[0][0]

    def get_aeroplanes_with_higher_speed(self) -> list[tuple]:
        """Avions dont la vitesse est supérieure à la vitesse moyenne."""
        return self._fetch_all(
            "SELECT callsign, origin_country, velocity "
            "FROM aeroplanes "
            "WHERE velocity > (SELECT AVG(velocity) FROM aeroplanes) "
            "ORDER BY velocity DESC;"
        )

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[tuple]:
        """Avions dont l'indicatif contient le mot-clé (ex. 'ACA')."""
        return self._fetch_all(
            "SELECT callsign, origin_country, velocity "
            "FROM aeroplanes "
            "WHERE callsign ILIKE %s "
            "ORDER BY callsign;",
            (f"%{keyword}%",),
        )
