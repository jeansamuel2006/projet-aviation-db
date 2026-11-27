"""Modèle d'un avion construit à partir d'un state vector OpenSky."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Aeroplane:
    """Un avion issu de l'API OpenSky (une ligne de la table aeroplanes)."""

    icao24: str
    callsign: str
    origin_country: str
    longitude: float | None
    latitude: float | None
    velocity: float | None

    @classmethod
    def from_state_vector(cls, state: list) -> "Aeroplane":
        """Construit un Aeroplane à partir d'un state vector OpenSky.

        Indices OpenSky : 0=icao24, 1=callsign, 2=origin_country,
        5=longitude, 6=latitude, 9=velocity.
        """
        callsign = (state[1] or "").strip()
        return cls(
            icao24=state[0],
            callsign=callsign,
            origin_country=state[2],
            longitude=state[5],
            latitude=state[6],
            velocity=state[9],
        )
