"""Remplissage des tables à partir des API Nominatim + OpenSky."""

from __future__ import annotations

import time

from src.api import AeroplanesAPI, APIError
from src.config import COUNTRIES
from src.db_manager import DBManager
from src.models import Aeroplane


def load_data(db: DBManager, api: AeroplanesAPI | None = None) -> None:
    """Crée les tables puis les remplit pour chaque pays de COUNTRIES.

    Le pays est toujours inséré (même si l'API ne renvoie aucun avion),
    afin de garder la table countries complète.
    """
    api = api or AeroplanesAPI()
    db.create_tables()

    for country in COUNTRIES:
        country_id = db.insert_country(country)
        try:
            states = api.get_aeroplanes(country)
        except (APIError, ValueError) as exc:
            print(f"  {country:<15} : 0 avion ({exc})")
            continue
        aeroplanes = [Aeroplane.from_state_vector(s) for s in states]
        db.insert_aeroplanes(country_id, aeroplanes)
        print(f"  {country:<15} : {len(aeroplanes)} avion(s)")
        time.sleep(1)  # politesse envers les API (limites de débit)
