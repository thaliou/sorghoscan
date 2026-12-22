"""Tests de modele.py et fiches.py.

Toutes les images de test sont fabriquées dans le code : les tests ne
dépendent d'aucune photo extérieure (le dossier exemples/ n'est pas dans Git).

Lancement : python -m pytest
"""

import io
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

# Permet d'importer modele.py et fiches.py depuis le dossier parent.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import fiches  # noqa: E402
import modele  # noqa: E402


# ---------------------------------------------------------------------------
# Fabrication des images de test
# ---------------------------------------------------------------------------
def en_octets(image, format_, **options):
    """Enregistre une image PIL en mémoire et renvoie ses octets."""
    tampon = io.BytesIO()
    image.save(tampon, format=format_, **options)
    return tampon.getvalue()


def image_degrade(largeur=320, hauteur=240):
    """Image RVB en dégradé (plus réaliste qu'une couleur unie)."""
    x = np.linspace(0, 255, largeur, dtype=np.uint8)
    y = np.linspace(0, 255, hauteur, dtype=np.uint8)
    rouge = np.tile(x, (hauteur, 1))
    vert = np.tile(y[:, None], (1, largeur))
    bleu = np.full((hauteur, largeur), 90, dtype=np.uint8)
    return Image.fromarray(np.dstack([rouge, vert, bleu]), "RGB")


@pytest.fixture(scope="module")
def reseau():
    """Le vrai modèle, chargé une seule fois pour tous les tests."""
    return modele.charger_modele()


# ---------------------------------------------------------------------------
# Modèle
# ---------------------------------------------------------------------------
def test_sortie_quatre_probabilites(reseau):
    tableau = modele.preparer_image(image_degrade())
    probas = modele.predire(reseau, tableau)
    assert probas.shape == (4,)
    assert np.all(probas >= 0)
    assert probas.sum() == pytest.approx(1.0, abs=1e-4)


def test_prediction_deterministe(reseau):
    """Les couches d'augmentation doivent être inactives avec predict()."""
    tableau = modele.preparer_image(image_degrade())
    assert np.allclose(modele.predire(reseau, tableau), modele.predire(reseau, tableau))


def test_normalisation_dans_le_modele(reseau):
    """Les couches Rescaling et Normalization d'EfficientNet sont présentes."""
    base = reseau.get_layer("efficientnetb0")
    noms = [couche.__class__.__name__ for couche in base.layers]
    assert "Rescaling" in noms
    assert "Normalization" in noms
    moyenne = np.ravel(base.get_layer("normalization").mean)
    assert np.allclose(moyenne, [0.485, 0.456, 0.406])  # moyenne ImageNet


def test_modele_absent(tmp_path):
    with pytest.raises(modele.ModeleAbsent):
        modele.charger_modele(tmp_path / "inexistant.keras")


# ---------------------------------------------------------------------------
# Préparation de l'image
# ---------------------------------------------------------------------------
def test_preparation_forme_et_valeurs():
    tableau = modele.preparer_image(image_degrade())
    assert tableau.shape == (1, 224, 224, 3)
    assert tableau.dtype == np.float32
    assert tableau.min() >= 0
    # Valeurs entre 0 et 255, PAS divisées par 255.
    assert 200 < tableau.max() <= 255


def test_redimensionnement_identique_a_l_entrainement():
    """Même résultat que tf.image.resize sur toute l'image (sans recadrage)."""
    import tensorflow as tf

    image = image_degrade(500, 200)  # proportions très différentes du carré
    attendu = tf.image.resize(np.asarray(image, dtype=np.float32), (224, 224)).numpy()
    assert np.allclose(modele.preparer_image(image)[0], attendu)


def test_jpeg_normal():
    image = modele.ouvrir_image(en_octets(image_degrade(), "JPEG"))
    assert image.mode == "RGB"
    assert image.size == (320, 240)


def test_png_transparent_sur_fond_blanc():
    transparent = Image.new("RGBA", (50, 40), (0, 0, 0, 0))
    image = modele.ouvrir_image(en_octets(transparent, "PNG"))
    assert image.mode == "RGB"
    # Pixels entièrement transparents → blancs (et non noirs).
    assert np.all(np.asarray(image) == 255)


def test_png_palette_avec_transparence():
    palette = Image.new("P", (30, 30), 0)
    image = modele.ouvrir_image(en_octets(palette, "PNG", transparency=0))
    assert image.mode == "RGB"
    assert np.all(np.asarray(image) == 255)


def test_niveaux_de_gris():
    gris = image_degrade().convert("L")
    image = modele.ouvrir_image(en_octets(gris, "JPEG"))
    assert image.mode == "RGB"
    assert modele.preparer_image(image).shape == (1, 224, 224, 3)


def test_photo_tournee_par_exif():
    """Photo de téléphone : 320×240 enregistrée avec Orientation = 6 (90°)."""
    exif = Image.Exif()
    exif[0x0112] = 6  # balise « Orientation »
    octets = en_octets(image_degrade(320, 240), "JPEG", exif=exif.tobytes())
    image = modele.ouvrir_image(octets)
    assert image.size == (240, 320)  # largeur et hauteur échangées


@pytest.mark.parametrize(
    "octets",
    [
        b"",
        b"ceci n'est pas une image",
        b"\xff\xd8\xff\xe0" + b"\x00" * 50,  # début de JPEG puis rien
    ],
    ids=["vide", "texte", "faux_jpeg"],
)
def test_fichier_illisible(octets):
    with pytest.raises(modele.ImageIllisible):
        modele.ouvrir_image(octets)


def test_jpeg_tronque():
    octets = en_octets(image_degrade(), "JPEG")
    with pytest.raises(modele.ImageIllisible):
        modele.ouvrir_image(octets[: len(octets) // 2])


# ---------------------------------------------------------------------------
# Interprétation du résultat
# ---------------------------------------------------------------------------
def test_seuil():
    assert modele.SEUIL_CONFIANCE == 0.60


@pytest.mark.parametrize(
    "probas, certain, niveau",
    [
        ([0.85, 0.05, 0.05, 0.05], True, "élevée"),
        ([0.80, 0.10, 0.05, 0.05], True, "élevée"),
        ([0.10, 0.70, 0.10, 0.10], True, "moyenne"),
        ([0.10, 0.10, 0.60, 0.20], True, "moyenne"),
        ([0.48, 0.10, 0.16, 0.26], False, "faible"),
    ],
)
def test_interpreter(probas, certain, niveau):
    resultat = modele.interpreter(probas)
    assert resultat["certain"] is certain
    assert resultat["niveau"] == niveau
    assert resultat["classe"] == modele.CLASSES[int(np.argmax(probas))]


def test_top3_trie():
    resultat = modele.interpreter([0.48, 0.02, 0.16, 0.34])
    assert [c for c, _ in resultat["top3"]] == [
        "1_pucerons_fumagine", "7_saine", "3_foreurs_tige"
    ]


def test_formater_pourcentage():
    assert modele.formater_pourcentage(0.94) == "94 %"
    assert modele.formater_pourcentage(0.597) == "59 %"  # jamais « 60 % » sous le seuil
    assert modele.formater_pourcentage(0.9999) == "99 %"
    assert modele.formater_pourcentage(0.004) == "< 1 %"


# ---------------------------------------------------------------------------
# Fiches
# ---------------------------------------------------------------------------
def test_une_fiche_par_classe():
    assert list(fiches.FICHES) == modele.CLASSES


def test_plante_saine_sans_nom_scientifique():
    saine = fiches.FICHES["7_saine"]
    assert saine["titre_diagnostic"] == "Aucun dégât reconnu"
    assert saine["noms_scientifiques"] == []
    assert "inaperçu" in saine["rappel"]
