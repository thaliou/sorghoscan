# SorghoScan

Application web qui propose le ravageur le plus probable à partir de la photo
d'une feuille ou d'une tige de sorgho abîmée.

Bonus du Projet 2 – Principes et Techniques de Data Science
Aliou THIAM · Adama FALL – Polytech Diamniadio (UAM)

![Page d'accueil de SorghoScan](docs/capture.jpg)

## Ce que fait l'application

1. L'utilisateur charge une photo (JPG, JPEG ou PNG, 10 Mo maximum).
2. La photo est préparée comme à l'entraînement : orientation corrigée,
   conversion en RVB, redimensionnement en 224 × 224 avec `tf.image.resize`.
3. Le modèle EfficientNetB0 (transfert d'apprentissage) donne 4 probabilités :
   pucerons et fumagine, chenille légionnaire d'automne, foreurs de tige, plante saine.
4. Si la plus forte probabilité atteint 60 %, l'application affiche le diagnostic
   et la fiche du ravageur. Sinon, elle affiche « Diagnostic incertain » et ne
   présente aucune classe comme le diagnostic.

Aucune photo n'est enregistrée sur le serveur : elle reste en mémoire le temps
de l'analyse.

## Organisation des fichiers

| Fichier | Rôle |
|---|---|
| `app.py` | affichage (Streamlit) |
| `modele.py` | chargement du modèle, préparation de l'image, prédiction, seuil |
| `fiches.py` | textes des classes et conseils |
| `models/EfficientNetB0.keras` | modèle entraîné (enregistré avec Keras 3.15.1) |
| `tests/test_modele.py` | tests automatiques (images fabriquées dans le code) |
| `.streamlit/config.toml` | thème et taille maximale des photos |

## Installation

Il faut **Python 3.12** (TensorFlow 2.22 ne fonctionne pas avec Python 3.14).

```bash
# Windows
py -3.12 -m venv .venv
.venv\Scripts\activate

# Linux / macOS
python3.12 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

## Lancement

```bash
streamlit run app.py
```

L'application s'ouvre sur http://localhost:8501. Le premier chargement du
modèle prend quelques secondes.

## Tests

```bash
python -m pytest
```

Les tests vérifient notamment : la sortie du modèle (4 valeurs dont la somme
vaut 1), la présence des couches de normalisation dans le modèle, le
redimensionnement, les faux fichiers JPG, les PNG transparents, les images en
niveaux de gris, les photos de téléphone tournées et le modèle absent.

## Limites

- **4 classes seulement.** Cœur mort, panicule vide et criquets ne sont pas
  reconnus : une photo de ces dégâts recevra quand même l'une des 4 réponses.
- **Peu d'images de test.** Accuracy 95,9 % et F1 macro 0,945 sur 97 images de
  test, dont seulement 7 de chenille et 8 de foreurs.
- **Photos du web.** 91,7 % de bonnes réponses sur les 24 images de test venant
  du web ; seulement 2 sur 4 pour les pucerons du web.
- **Le seuil ne détecte pas les photos hors sujet.** Une photo hors sujet peut
  recevoir une confiance élevée : le seuil de 60 % ne suffit pas à la détecter.
  Ce seuil a été choisi à la main ; il n'a pas été calibré.
- **Petites différences avec le notebook.** L'application décode les JPEG avec
  Pillow, le notebook avec TensorFlow. Les deux décodeurs donnent des pixels très
  légèrement différents : les probabilités peuvent varier d'environ 1 à
  2 points. Quand deux classes sont presque à égalité, la classe la plus
  probable peut donc changer (la confiance reste alors sous le seuil).
- **PNG transparent.** Les zones transparentes sont posées sur un fond blanc
  avant l'analyse.
- C'est un outil d'aide au diagnostic : il ne remplace pas l'avis d'un agent de
  protection des végétaux.

## Déploiement sur Streamlit Community Cloud

1. Créer un dépôt GitHub (public ou privé) et y pousser ce dépôt local.
   Le modèle (42 Mo) passe sans Git LFS (limite GitHub : 100 Mo par fichier).
2. Se connecter sur https://share.streamlit.io avec son compte GitHub.
3. Cliquer sur **Create app**, choisir le dépôt, la branche `main` et le
   fichier `app.py`.
4. Dans **Advanced settings**, choisir **Python 3.12**.
5. Cliquer sur **Deploy**. L'installation de TensorFlow prend plusieurs minutes.

Les images du jeu de données ne sont pas dans le dépôt : la licence de
beaucoup d'entre elles est inconnue.
