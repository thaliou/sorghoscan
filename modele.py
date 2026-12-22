"""Chargement du modèle, préparation de l'image et prédiction.

Ce fichier ne contient aucun affichage : il peut être testé seul
(voir tests/test_modele.py).
"""

import io
from pathlib import Path

import numpy as np
import streamlit as st
from PIL import Image, ImageOps, UnidentifiedImageError

CHEMIN_MODELE = Path(__file__).parent / "models" / "EfficientNetB0.keras"

# Taille d'entrée du réseau EfficientNetB0 utilisée à l'entraînement.
TAILLE = (224, 224)

# Ordre des 4 sorties du modèle (ordre alphabétique des dossiers d'entraînement).
CLASSES = [
    "1_pucerons_fumagine",
    "2_chenille_legionnaire",
    "3_foreurs_tige",
    "7_saine",
]

# Seuil de confiance en dessous duquel on n'affiche aucun diagnostic.
# Il a été choisi à la main, il n'a PAS été calibré sur des données.
# Il ne suffit pas à détecter une photo hors sujet (voir README).
SEUIL_CONFIANCE = 0.60

# Au-delà de ce niveau, la confiance est dite « élevée ».
SEUIL_ELEVEE = 0.80


class ModeleAbsent(Exception):
    """Le fichier du modèle est introuvable."""


class ImageIllisible(Exception):
    """Le fichier envoyé n'est pas une image que l'on peut ouvrir."""


@st.cache_resource(show_spinner=False)
def charger_modele(chemin=CHEMIN_MODELE):
    """Charge le modèle Keras une seule fois (mis en cache par Streamlit)."""
    chemin = Path(chemin)
    if not chemin.is_file():
        raise ModeleAbsent(f"Modèle introuvable : {chemin}")
    # Import ici : TensorFlow est long à importer, on ne le fait qu'une fois.
    import keras

    return keras.saving.load_model(chemin)


def ouvrir_image(donnees):
    """Ouvre les octets d'une photo et renvoie une image PIL en RVB.

    - corrige l'orientation des photos de téléphone (balise EXIF) ;
    - pose les images transparentes (PNG) sur un fond blanc ;
    - convertit les niveaux de gris et les palettes en RVB.
    """
    try:
        image = Image.open(io.BytesIO(donnees))
        image.load()  # force la lecture complète : détecte les fichiers tronqués
        image = ImageOps.exif_transpose(image)
    except (UnidentifiedImageError, OSError, ValueError, SyntaxError,
            Image.DecompressionBombError) as erreur:
        raise ImageIllisible(str(erreur)) from erreur

    # Une palette (mode « P ») peut contenir de la transparence : on passe en RGBA.
    if image.mode == "P" and "transparency" in image.info:
        image = image.convert("RGBA")

    if image.mode in ("RGBA", "LA", "PA"):
        image = image.convert("RGBA")
        fond = Image.new("RGBA", image.size, (255, 255, 255, 255))
        image = Image.alpha_composite(fond, image)

    return image.convert("RGB")


def preparer_image(image):
    """Transforme une image PIL RVB en tableau (1, 224, 224, 3) pour le modèle.

    Les valeurs restent entre 0 et 255 : on ne normalise PAS, car les couches
    Rescaling et Normalization sont déjà dans le modèle.
    Le redimensionnement est le même qu'à l'entraînement : tf.image.resize,
    sans garder les proportions, sans recadrage ni bandes.
    """
    import tensorflow as tf

    tableau = np.asarray(image, dtype=np.float32)
    tableau = tf.image.resize(tableau, TAILLE).numpy()
    return tableau[np.newaxis, ...]  # ajoute la dimension « lot » (batch)


def predire(modele, tableau):
    """Renvoie les 4 probabilités (softmax) dans l'ordre de CLASSES.

    predict() utilise training=False : les couches d'augmentation sont inactives.
    """
    probas = modele.predict(tableau, verbose=0)[0]
    return np.asarray(probas, dtype=np.float64)


def niveau_confiance(confiance):
    """Mot affiché après le pourcentage."""
    if confiance >= SEUIL_ELEVEE:
        return "élevée"
    if confiance >= SEUIL_CONFIANCE:
        return "moyenne"
    return "faible"


def interpreter(probas):
    """Résume la sortie du modèle pour l'affichage.

    Renvoie un dictionnaire :
    - classe : la classe la plus probable ;
    - confiance : sa probabilité ;
    - certain : True si la confiance atteint le seuil ;
    - niveau : « élevée », « moyenne » ou « faible » ;
    - top3 : les 3 classes les plus probables, avec leur probabilité.
    """
    probas = np.asarray(probas, dtype=np.float64)
    ordre = np.argsort(probas)[::-1]  # indices du plus probable au moins probable
    meilleur = int(ordre[0])
    confiance = float(probas[meilleur])
    return {
        "classe": CLASSES[meilleur],
        "confiance": confiance,
        "certain": confiance >= SEUIL_CONFIANCE,
        "niveau": niveau_confiance(confiance),
        "top3": [(CLASSES[i], float(probas[i])) for i in ordre[:3]],
    }


def formater_pourcentage(proba):
    """Écrit une probabilité en pourcentage entier, à la française (« 94 % »).

    On arrondit vers le bas pour ne jamais afficher « 60 % » pour une
    confiance de 59,7 % (qui est sous le seuil), ni « 100 % ».
    """
    pourcent = int(proba * 100)
    if pourcent < 1:
        return "< 1 %"
    return f"{pourcent} %"
