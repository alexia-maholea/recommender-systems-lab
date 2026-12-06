# Recommender Systems – Laborator

## Descrierea dataset-ului

Pentru acest laborator am ales dataset-ul **IMDb 5000+ Movies & Multiple Genres Dataset**, disponibil pe Kaggle.

**Sursa dataset-ului:** [IMDb 5000+ Movies & Multiple Genres Dataset](https://www.kaggle.com/code/thedevastator/imdb-5000-movies-multiple-genres-dataset/input)

Dataset-ul conține **5.562 de înregistrări despre filme** și 10 coloane care descriu caracteristicile acestora.

## Atributele dataset-ului

- `Movie_Title` – titlul filmului.
- `Year` – anul lansării.
- `Director` – regizorul filmului.
- `Actors` – actorii asociați filmului.
- `Rating` – ratingul filmului.
- `main_genre` – genul principal al filmului.
- `side_genre` – genurile secundare ale filmului.
- `Runtime(Mins)` – durata filmului, exprimată în minute.
- `Censor` – informații privind clasificarea filmului.
- `Total_Gross` – încasările totale ale filmului.

## Laborator 3

Item-urile din dataset au fost încărcate cu succes în Recombee. Ca ID unic pentru fiecare film am folosit `movie_<index>` (ex.: `movie_0`, `movie_1`, ...), legat la proprietatea `itemId` din Recombee.

## Laborator 6

Script: `recombee_interactions.py` (rulare: `pip install -r requirements.txt`, token-ul Recombee în `.env` ca `RECOMBEE_PRIVATE_TOKEN`).

### Utilizatori și interacțiuni

- 20 de utilizatori sintetici (`user_001` … `user_020`) + utilizatorul demonstrativ `demo_user`.
- Fiecărui utilizator i se atribuie un gen preferat; 70% din cele 10 vizualizări ale sale sunt din acel gen, restul aleatorii din catalog (astfel interacțiunile au un tipar real).
- `demo_user` a vizualizat toate cele 11 filme regizate de Christopher Nolan.
- Item ID-urile sunt reconstruite ca `movie_<index>`, identic cu Lab 3, deci toate perechile (`userId`, `itemId`) sunt valide.
- **211 interacțiuni `AddDetailView`** trimise prin `Batch` (loturi de câte 100), cu `cascade_create=True` pentru crearea automată a utilizatorilor: `211/211 interactiuni AddDetailView trimise cu succes!`

### Exemple de recomandări (`RecommendItemsToUser`, `return_properties=True`)

**`demo_user`** (a văzut filme de Christopher Nolan):

| # | itemId | Film | Regizor | Gen | Rating |
|---|---|---|---|---|---|
| 1 | movie_501 | Jack Reacher (2012) | Christopher McQuarrie | Action | 7.0 |
| 2 | movie_278 | Mission: Impossible - Rogue Nation (2015) | Christopher McQuarrie | Action | 7.4 |
| 3 | movie_3150 | Triangle (2009) | Christopher Smith | Fantasy | 6.9 |
| 4 | movie_4857 | The Next Karate Kid (1994) | Christopher Cain | Action | 4.5 |
| 5 | movie_337 | Equilibrium (2002) | Kurt Wimmer | Action | 7.3 |

**`user_001`** (gen preferat: Adventure):

| # | itemId | Film | Regizor | Gen | Rating |
|---|---|---|---|---|---|
| 1 | movie_5318 | Bill & Ted Face the Music (2020) | Dean Parisot | Adventure | 5.9 |
| 2 | movie_5040 | Bill & Ted's Excellent Adventure (1989) | Stephen Herek | Adventure | 6.9 |
| 3 | movie_5417 | Cheaper by the Dozen 2 (2005) | Adam Shankman | Adventure | 5.5 |
| 4 | movie_5127 | Harold & Kumar Escape from Guantanamo Bay (2008) | Jon Hurwitz, Hayden Schlossberg | Adventure | 6.5 |
| 5 | movie_5232 | A Very Harold & Kumar 3D Christmas (2011) | Todd Strauss-Schulson | Adventure | 6.2 |

Recomandările reflectă istoricul: `user_001` primește exclusiv filme Adventure, iar `demo_user` primește în principal filme de acțiune. Deoarece există puține interacțiuni, Recombee se bazează mult pe similaritatea de conținut (proprietăți text), de aceea apar regizori cu prenumele „Christopher”.

Utilizatorii și interacțiunile DetailView au fost verificate în Recombee Admin UI (secțiunile **Users** și **Interactions**).
