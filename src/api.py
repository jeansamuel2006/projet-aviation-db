"""Classes d'accès aux API externes (Nominatim et OpenSky)."""

from abc import ABC, abstractmethod
from typing import Any

import requests


class APIError(Exception):
    """Erreur lors d'un appel à une API externe."""


class BaseAPI(ABC):
    """Contrat commun pour les classes d'accès à une API."""

    @abstractmethod
    def connect(self, url: str, params: dict | None = None) -> Any:
        """Envoie une requête et renvoie la réponse décodée."""

    @abstractmethod
    def get_country_bbox(
        self, country: str
    ) -> tuple[float, float, float, float]:
        """Renvoie (lat_min, lat_max, lon_min, lon_max) d'un pays."""

    @abstractmethod
    def get_aeroplanes(self, country: str) -> list[list]:
        """Renvoie les données brutes des avions au-dessus d'un pays."""


class AeroplanesAPI(BaseAPI):
    """Interroge nominatim.openstreetmap.org puis opensky-network.org."""

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    OPENSKY_URL = "https://opensky-network.org/api/states/all"
    HEADERS = {"User-Agent": "projet-aviation-coursework/1.0"}
    TIMEOUT = 15

    def connect(self, url: str, params: dict | None = None) -> Any:
        try:
            response = requests.get(
                url, params=params, headers=self.HEADERS, timeout=self.TIMEOUT
            )
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            raise APIError(f"Échec de la requête vers {url} : {exc}") from exc
        except ValueError as exc:
            raise APIError(f"Réponse non JSON de {url}") from exc

    def get_country_bbox(
        self, country: str
    ) -> tuple[float, float, float, float]:
        if not country or not country.strip():
            raise ValueError("Le nom du pays ne peut pas être vide.")
        data = self.connect(
            self.NOMINATIM_URL,
            {"q": country.strip(), "format": "json", "limit": 1},
        )
        if not data:
            raise APIError(f"Pays introuvable : {country}")
        try:
            south, north, west, east = (
                float(v) for v in data[0]["boundingbox"]
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise APIError("Boundingbox absente ou invalide.") from exc
        return south, north, west, east

    def get_aeroplanes(self, country: str) -> list[list]:
        south, north, west, east = self.get_country_bbox(country)
        data = self.connect(
            self.OPENSKY_URL,
            {"lamin": south, "lamax": north, "lomin": west, "lomax": east},
        )
        states = (data or {}).get("states")
        return states or []
