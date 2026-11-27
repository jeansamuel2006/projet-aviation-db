"""Point d'entrée : crée la base, la remplit et montre les 5 méthodes."""
from src.config import DB_CONFIG
from src.data_loader import load_data
from src.db_manager import DBManager, create_database


def main() -> None:
    """Orchestration complète du projet."""
    create_database(DB_CONFIG)
    db = DBManager(DB_CONFIG)

    print("Chargement des données (Nominatim + OpenSky)...")
    load_data(db)

    print("\n1) Pays et nombre d'avions :")
    for name, count in db.get_countries_and_aeroplanes_count():
        print(f"   {name:<20} {count}")

    print("\n2) Tous les avions (10 premiers) :")
    for callsign, country, velocity in db.get_all_aeroplanes()[:10]:
        print(f"   {callsign:<10} {country:<22} {velocity}")

    print(f"\n3) Vitesse moyenne : {db.get_avg_speed()} m/s")

    print("\n4) Avions plus rapides que la moyenne (10 premiers) :")
    for callsign, country, velocity in (
        db.get_aeroplanes_with_higher_speed()[:10]
    ):
        print(f"   {callsign:<10} {country:<22} {velocity}")

    print("\n5) Avions dont l'indicatif contient 'ACA' :")
    for callsign, country, velocity in db.get_aeroplanes_with_keyword("ACA"):
        print(f"   {callsign:<10} {country:<22} {velocity}")


if __name__ == "__main__":
    main()
