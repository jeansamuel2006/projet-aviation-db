"""Configuration : connexion à la base et liste des pays suivis."""

# Paramètres de connexion à PostgreSQL (base dédiée "aviation")
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "aviation",
    "user": "postgres",
    "password": "postgres",
}

# Pays dont on suit les avions (>= 10 pour le critère). Noms en anglais,
# tels que Nominatim et OpenSky les reconnaissent.
COUNTRIES = [
    "Ivory Coast",  # Côte d'Ivoire
    "South Africa",
    "Nigeria",
    "Ghana",
    "Senegal",
    "Morocco",
    "Egypt",
    "Kenya",
    "Ethiopia",
    "Algeria",
    "Cameroon",
    "Tanzania",
]
