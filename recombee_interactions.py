import random
import pandas as pd
from recombee_api_client.api_client import RecombeeClient, Region
from recombee_api_client.api_requests import (
    AddDetailView,
    Batch,
    RecommendItemsToUser,
)
from recombee_api_client.exceptions import APIException

import os
from dotenv import load_dotenv

load_dotenv()

# Configurare credentiale Recombee (aceleasi ca la Lab 2 / Lab 3)
DB_NAME = 'recommender-systems-dev'
PRIVATE_TOKEN = os.getenv("RECOMBEE_PRIVATE_TOKEN")
REGION = Region.EU_WEST

if not PRIVATE_TOKEN:
    raise SystemExit("Lipseste RECOMBEE_PRIVATE_TOKEN (adauga-l in fisierul .env).")

client = RecombeeClient(DB_NAME, PRIVATE_TOKEN, region=REGION)

PATH_DATASET = 'IMDb_All_Genres_etf_clean1.csv'

# Configurare generator utilizatori si interactiuni
NUMAR_UTILIZATORI = 20
VIZUALIZARI_PER_UTILIZATOR = 10      # 20 x 10 = 200 interactiuni (> 100 cerute)
PROCENT_GEN_PREFERAT = 0.7           # 70% din vizualizari sunt din genul preferat
DEMO_USER_ID = 'demo_user'
DEMO_DIRECTOR = 'Christopher Nolan'  # demo_user a vazut filme de Nolan
RANDOM_SEED = 42


def load_catalog():
    """
    Citeste CSV-ul folosit la Lab 3 si reconstruieste ID-urile item-urilor.
    La Lab 3 ID-ul a fost generat ca movie_<index>, deci il refacem identic.
    """
    df = pd.read_csv(PATH_DATASET)
    df["item_id"] = [f"movie_{i}" for i in range(len(df))]
    df["main_genre"] = df["main_genre"].astype(str).str.strip()
    print(f"S-au incarcat {len(df)} item_id-uri valide din '{PATH_DATASET}'.")
    return df


def generate_interactions(df):
    """
    Genereaza perechi (user_id, item_id) pentru AddDetailView.
    Fiecare utilizator sintetic are un gen preferat, ca interactiunile sa aiba
    un tipar real (altfel recomandarile ar fi practic aleatorii).
    """
    rng = random.Random(RANDOM_SEED)
    all_items = df["item_id"].tolist()
    items_by_genre = df.groupby("main_genre")["item_id"].apply(list).to_dict()
    # Folosim doar genurile cu suficiente filme
    genres = [g for g, items in items_by_genre.items() if len(items) >= VIZUALIZARI_PER_UTILIZATOR]

    interactions = set()  # set => fara perechi duplicate
    user_genres = {}

    for i in range(1, NUMAR_UTILIZATORI + 1):
        user_id = f"user_{i:03d}"
        genre = rng.choice(genres)
        user_genres[user_id] = genre

        viewed = set()
        while len(viewed) < VIZUALIZARI_PER_UTILIZATOR:
            if rng.random() < PROCENT_GEN_PREFERAT:
                viewed.add(rng.choice(items_by_genre[genre]))
            else:
                viewed.add(rng.choice(all_items))
        interactions.update((user_id, item_id) for item_id in viewed)

    # Utilizatorul demonstrativ: a vizualizat filme ale unui regizor anume
    demo_items = df.loc[df["Director"] == DEMO_DIRECTOR, "item_id"].tolist()
    interactions.update((DEMO_USER_ID, item_id) for item_id in demo_items)

    print("Genuri preferate atribuite utilizatorilor:")
    for user_id, genre in user_genres.items():
        print(f"  {user_id}: {genre}")
    print(f"{DEMO_USER_ID}: {len(demo_items)} filme de {DEMO_DIRECTOR}")

    return sorted(interactions)


def send_batch(requests):
    """Trimite un Batch si raporteaza eventualele cereri esuate din lot."""
    responses = client.send(Batch(requests))
    errors = [r for r in responses if r["code"] not in (200, 201)]
    for r in errors:
        print(f"  Eroare in batch: {r}")
    return len(requests) - len(errors)


def send_detail_views(interactions):
    """Trimite interactiunile AddDetailView catre Recombee in loturi (Batch) de cate 100."""
    print(f"\nSe trimit {len(interactions)} interactiuni AddDetailView in Recombee...")
    requests = []
    ok = 0

    for user_id, item_id in interactions:
        # cascade_create=True creeaza automat utilizatorul daca nu exista deja
        requests.append(AddDetailView(user_id, item_id, cascade_create=True))

        if len(requests) == 100:
            ok += send_batch(requests)
            requests = []
            print("S-a trimis un lot de 100 interactiuni...")

    if requests:
        ok += send_batch(requests)
        print("S-a trimis ultimul lot de interactiuni.")

    print(f"{ok}/{len(interactions)} interactiuni AddDetailView trimise cu succes!")


def get_recommendations_for_user(user_id, count=5):
    """Apeleaza RecommendItemsToUser pentru un utilizator si afiseaza rezultatele."""
    print(f"\nSe cer {count} recomandari pentru utilizatorul '{user_id}'...")
    try:
        response = client.send(RecommendItemsToUser(
            user_id,
            count,
            cascade_create=True,
            return_properties=True,
            included_properties=["Movie_Title", "Year", "Director", "main_genre", "Rating"],
        ))
        recs = response.get("recomms", [])

        if not recs:
            print("Nu s-au returnat recomandari (verifica daca exista item-uri in baza).")
            return

        print(f"Recomandari pentru '{user_id}' (recommId={response.get('recommId')}):")
        for idx, rec in enumerate(recs, start=1):
            v = rec.get("values", {})
            print(f"  {idx}. [{rec['id']}] {v.get('Movie_Title')} ({v.get('Year')}) - "
                  f"{v.get('Director')} | {v.get('main_genre')} | rating {v.get('Rating')}")
    except APIException as e:
        print(f"Eroare API la obtinerea recomandarilor: {e}")


if __name__ == "__main__":
    catalog = load_catalog()
    interactions = generate_interactions(catalog)
    send_detail_views(interactions)

    get_recommendations_for_user(DEMO_USER_ID, count=5)
    get_recommendations_for_user("user_001", count=5)
