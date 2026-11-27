# Projet « Avions » — version base de données (курсовая)

Le programme récupère les avions présents dans l'espace aérien de plusieurs
pays africains (via **Nominatim** + **OpenSky**) et les enregistre dans une
base **PostgreSQL**. La classe `DBManager` fournit ensuite des requêtes
d'analyse sur ces données.

## Structure

- `src/api.py` — `BaseAPI` (abstrait) et `AeroplanesAPI` : appels Nominatim
  (bounding box d'un pays) puis OpenSky (avions dans cette zone).
- `src/models.py` — `Aeroplane` : un avion construit depuis un *state vector*
  OpenSky.
- `src/config.py` — paramètres de connexion à la base et liste des pays.
- `src/db_manager.py` — `create_database()` et la classe `DBManager`
  (création des tables, insertion, requêtes).
- `src/data_loader.py` — remplit les tables pour chaque pays.
- `main.py` — point d'entrée : crée la base, la remplit, affiche les 5 méthodes.
- `tests/` — tests (psycopg2 simulé pour `DBManager`).

## Tables

- `countries(country_id, name)`
- `aeroplanes(aeroplane_id, icao24, callsign, origin_country, country_id →
  countries, longitude, latitude, velocity)`

## Méthodes de `DBManager`

1. `get_countries_and_aeroplanes_count()` — pays + nombre d'avions (JOIN).
2. `get_all_aeroplanes()` — tous les avions.
3. `get_avg_speed()` — vitesse moyenne.
4. `get_aeroplanes_with_higher_speed()` — avions au-dessus de la moyenne.
5. `get_aeroplanes_with_keyword(mot)` — avions dont l'indicatif contient `mot`
   (ex. `ACA` = Air Canada).

## Lancement

1. Créer un environnement virtuel, puis `pip install -r requirements.txt`.
2. Vérifier `src/config.py` (hôte, utilisateur, mot de passe PostgreSQL).
3. Lancer `main.py` (la base `aviation` est créée automatiquement).
4. Tests : `pytest`.

> Remarque : OpenSky en accès anonyme est limité en débit et la couverture
> ADS-B au-dessus de l'Afrique est faible — certains pays peuvent renvoyer
> peu ou pas d'avions selon le moment. La table `countries` reste, elle,
> toujours remplie.
