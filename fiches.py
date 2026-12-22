"""Textes affichés par l'application, séparés du code d'affichage.

Les clés du dictionnaire FICHES sont les noms de classes utilisés à
l'entraînement. Leur ordre doit rester celui de la sortie du modèle
(voir CLASSES dans modele.py).

Règle : aucun pesticide, aucune dose, aucune information agronomique
qui ne vient pas du cahier des charges.
"""

# Conseil commun aux trois ravageurs.
QUE_FAIRE_RAVAGEUR = (
    "Inspecter les plants voisins et signaler l'attaque à un conseiller "
    "agricole avant tout traitement."
)

FICHES = {
    "1_pucerons_fumagine": {
        "nom": "Pucerons et fumagine",
        "nom_court": "Pucerons",
        # Liste : chaque nom latin est mis en italique séparément.
        "noms_scientifiques": ["Melanaphis sacchari"],
        "degats": (
            "Colonies sous les feuilles, miellat collant, fumagine noire, "
            "feuilles qui jaunissent puis rougissent."
        ),
        "partie": "Feuilles.",
        "que_faire": QUE_FAIRE_RAVAGEUR,
    },
    "2_chenille_legionnaire": {
        "nom": "Chenille légionnaire d'automne",
        "nom_court": "Chenille légionnaire",
        "noms_scientifiques": ["Spodoptera frugiperda"],
        "degats": (
            "Fenêtres translucides, trous déchiquetés sur les jeunes feuilles, "
            "sciure brune dans le cornet."
        ),
        "partie": "Feuilles et cornet ; plus tard, les grains de la panicule.",
        "que_faire": QUE_FAIRE_RAVAGEUR,
    },
    "3_foreurs_tige": {
        "nom": "Foreurs de tige",
        "nom_court": "Foreurs de tige",
        "noms_scientifiques": [
            "Busseola fusca",
            "Sesamia calamistis",
            "Eldana saccharina",
            "Coniesta ignefusalis",
        ],
        "degats": "Trous avec sciure, galeries dans la tige, taches rouges, tige cassée.",
        "partie": "Tige.",
        "que_faire": QUE_FAIRE_RAVAGEUR,
    },
    "7_saine": {
        "nom": "Plante saine",
        "nom_court": "Plante saine",
        # Titre affiché à la place du nom quand cette classe est retenue.
        "titre_diagnostic": "Aucun dégât reconnu",
        "noms_scientifiques": [],
        "rappel": (
            "Le modèle ne reconnaît que trois ravageurs. Un dégât qu'il ne "
            "couvre pas (cœur mort, panicule vide, criquets…) peut passer "
            "inaperçu. En cas de doute, montrez la plante à un conseiller agricole."
        ),
    },
}

# Carte « Pour un bon diagnostic » (état 1).
CONSEILS_PHOTO = [
    "Photographiez le dégât de près, bien net et centré.",
    "Une seule plante par photo, à la lumière du jour.",
    "Feuilles : montrez les trous, les taches ou la sciure dans le cornet.",
    "Tige : montrez les trous ou la galerie ouverte.",
]

# Encadré bleu « Ce que le modèle sait reconnaître » (état 1).
CLASSES_CONNUES = (
    "Pucerons et fumagine, chenille légionnaire d'automne, foreurs de tige, "
    "ou plante saine. Pour tout autre dégât, notamment sur la panicule, "
    "le résultat ne sera pas fiable."
)

# Carte « Que faire ? » quand le diagnostic est incertain (état 3).
CONSEILS_INCERTAIN = [
    "Reprendre la photo de plus près, avec le dégât au centre.",
    "Vérifier s'il s'agit d'un cœur mort, d'une panicule vide ou de criquets : "
    "ces dégâts ne sont pas encore reconnus.",
    "En cas de doute, montrer la plante à un conseiller agricole.",
]

NON_COUVERTS = "Cœur mort, panicule vide, criquets : pas assez d'images pour les apprendre."

MENTION = (
    "Outil d'aide au diagnostic : il ne remplace pas l'avis d'un agent "
    "de protection des végétaux."
)
