"""SorghoScan : application Streamlit de diagnostic des ravageurs du sorgho.

Lancement : streamlit run app.py

Ce fichier ne s'occupe que de l'affichage. Le modèle est dans modele.py,
les textes des classes dans fiches.py.
"""

from html import escape

import streamlit as st

import fiches
import modele

st.set_page_config(page_title="SorghoScan", page_icon="🌾", layout="centered")

# ---------------------------------------------------------------------------
# Style : uniquement pour nos cartes, pastilles et barres (classes « ss- »).
# On ne touche pas aux classes internes de Streamlit.
# ---------------------------------------------------------------------------
st.markdown(
    """
<style>
.ss-sous-titre { color: #5C6170; margin: -0.5rem 0 1rem; }
.ss-marque { color: #1F4D2B; font-size: 1.5rem; font-weight: 700; margin: 0; }
.ss-section { color: #5C6170; font-size: 0.75rem; font-weight: 600;
              text-transform: uppercase; letter-spacing: 0.03em; margin: 1.2rem 0 0.4rem; }
.ss-pastille { display: inline-block; background: #E6F4EA; color: #1F4D2B;
               font-size: 0.85rem; font-weight: 600; padding: 0.2rem 0.75rem;
               border-radius: 1rem; margin: 0 0.3rem 0.4rem 0; }
.ss-pied { color: #5C6170; font-size: 0.75rem; margin-top: 3rem; }
.ss-carte { border-radius: 0.5rem; padding: 1rem 1.5rem; margin-bottom: 1rem; }
.ss-carte p { margin: 0; }
.ss-section, .ss-pied, .ss-sous-titre { line-height: 1.4; }
.ss-verte { background: #E6F4EA; color: #1F4D2B; }
.ss-verte .ss-etiquette { font-size: 0.75rem; font-weight: 600; text-transform: uppercase; }
.ss-verte .ss-diagnostic { font-size: 1.6rem; font-weight: 700; line-height: 1.25; margin: 0.3rem 0; }
.ss-bleue { background: #E8F1FB; color: #1C5D99; }
.ss-jaune { background: #FFF6DD; color: #8A6100; }
.ss-carte .ss-titre-encadre { font-weight: 600; margin-bottom: 0.25rem; }
.ss-confiance { margin: 0.5rem 0 1rem; color: #5C6170; }
.ss-confiance strong { font-size: 2.4rem; color: #1F2430; margin-right: 0.4rem; }
.ss-confiance.ss-faible strong { color: #8A6100; }
.ss-hypotheses-titre { font-weight: 600; margin-bottom: 0.5rem; }
.ss-ligne { display: flex; justify-content: space-between; font-size: 0.95rem; }
.ss-piste { background: #E6E8EC; border-radius: 0.25rem; height: 0.4rem;
            margin: 0.2rem 0 0.9rem; overflow: hidden; }
.ss-barre { background: #2E6B3F; height: 100%; }
.ss-barre.ss-jaune-barre { background: #C9A227; }
.ss-nom-fichier { color: #5C6170; font-size: 0.85rem; text-align: center;
                  overflow-wrap: anywhere; }
.ss-libelle { color: #5C6170; font-size: 0.9rem; font-weight: 600; margin-bottom: 0.2rem; }
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Petites fonctions d'affichage
# ---------------------------------------------------------------------------
def html(code):
    """Affiche du HTML (raccourci)."""
    st.markdown(code, unsafe_allow_html=True)


def noms_latins_html(noms):
    """« Busseola fusca, Sesamia calamistis » avec chaque nom en italique."""
    return ", ".join(f"<em>{escape(nom)}</em>" for nom in noms)


def barres_html(top3, couleur_jaune):
    """Les 3 hypothèses les plus probables, sous forme de barres."""
    classe_barre = "ss-barre ss-jaune-barre" if couleur_jaune else "ss-barre"
    lignes = ['<div class="ss-hypotheses-titre">Les 3 hypothèses les plus probables</div>']
    for classe, proba in top3:
        largeur = max(proba * 100, 1)  # au moins 1 % pour que la barre se voie
        lignes.append(
            f'<div class="ss-ligne"><span>{escape(fiches.FICHES[classe]["nom"])}</span>'
            f"<span>{modele.formater_pourcentage(proba)}</span></div>"
            f'<div class="ss-piste"><div class="{classe_barre}" '
            f'style="width:{largeur:.1f}%"></div></div>'
        )
    return "".join(lignes)


def vider_depot():
    """Change la clé du composant de dépôt : Streamlit en crée un nouveau, vide."""
    st.session_state.numero_depot += 1


def bouton_et_mention():
    """Bas de page commun aux états 2 et 3."""
    st.button("Charger une autre photo", on_click=vider_depot)
    st.caption(fiches.MENTION)


# ---------------------------------------------------------------------------
# Barre latérale (commune aux trois états)
# ---------------------------------------------------------------------------
with st.sidebar:
    pastilles = "".join(
        f'<span class="ss-pastille">{escape(f["nom_court"])}</span>'
        for f in fiches.FICHES.values()
    )
    html(
        f"""
<div class="ss-marque">SorghoScan</div>
<div class="ss-sous-titre" style="margin-top:0">Reconnaître un ravageur à partir de son dégât</div>
<div class="ss-section">Classes reconnues</div>
<div>{pastilles}</div>
<div class="ss-section">Non couverts</div>
<p>{escape(fiches.NON_COUVERTS)}</p>
<div class="ss-section">Modèle</div>
<p>EfficientNetB0 · transfert d'apprentissage<br>
Accuracy test : 95,9 % · F1 macro : 0,945</p>
<div class="ss-pied">Projet 2 – Principes et Techniques de Data Science<br>
Aliou THIAM · Adama FALL – Polytech Diamniadio (UAM)</div>
"""
    )

# ---------------------------------------------------------------------------
# En-tête et composant de dépôt
# ---------------------------------------------------------------------------
st.title("Diagnostic des ravageurs du sorgho")
html(
    '<div class="ss-sous-titre">Chargez la photo d\'une feuille ou d\'une tige abîmée : '
    "le modèle propose le ravageur le plus probable.</div>"
)

if "numero_depot" not in st.session_state:
    st.session_state.numero_depot = 0

# La photo reste en mémoire : elle n'est jamais enregistrée sur le disque.
fichier = st.file_uploader(
    "Photo de la plante (JPG, JPEG ou PNG · 10 Mo maximum)",
    type=["jpg", "jpeg", "png"],
    key=f"depot_{st.session_state.numero_depot}",
)

# ---------------------------------------------------------------------------
# État 1 : aucune photo
# ---------------------------------------------------------------------------
if fichier is None:
    with st.container(border=True):
        st.markdown("**Pour un bon diagnostic**")
        st.markdown("\n".join(f"- {conseil}" for conseil in fiches.CONSEILS_PHOTO))
    html(
        '<div class="ss-carte ss-bleue">'
        '<div class="ss-titre-encadre">ⓘ Ce que le modèle sait reconnaître</div>'
        f"<p>{escape(fiches.CLASSES_CONNUES)}</p></div>"
    )
    st.stop()

# ---------------------------------------------------------------------------
# Une photo a été chargée : lecture, puis prédiction
# ---------------------------------------------------------------------------
try:
    image = modele.ouvrir_image(fichier.getvalue())
except modele.ImageIllisible:
    st.error(
        "Ce fichier ne peut pas être lu comme une image. "
        "Vérifiez qu'il s'agit bien d'une photo JPG ou PNG, puis réessayez."
    )
    bouton_et_mention()
    st.stop()

try:
    with st.spinner("Chargement du modèle…"):
        reseau = modele.charger_modele()
except modele.ModeleAbsent:
    st.error(
        "Le modèle est introuvable (models/EfficientNetB0.keras). "
        "Le diagnostic est impossible pour le moment."
    )
    st.stop()

with st.spinner("Analyse de la photo…"):
    probas = modele.predire(reseau, modele.preparer_image(image))
resultat = modele.interpreter(probas)
fiche = fiches.FICHES[resultat["classe"]]

# ---------------------------------------------------------------------------
# États 2 et 3 : photo à gauche, résultat à droite
# ---------------------------------------------------------------------------
colonne_photo, colonne_resultat = st.columns(2, gap="large")

with colonne_photo:
    st.image(image, width="stretch")
    # Le nom du fichier vient de l'utilisateur : on l'échappe avant de l'insérer en HTML.
    html(f'<div class="ss-nom-fichier">{escape(fichier.name)}</div>')

pourcentage = modele.formater_pourcentage(resultat["confiance"])

with colonne_resultat:
    if resultat["certain"]:
        # État 2 : carte verte avec le diagnostic.
        titre = fiche.get("titre_diagnostic", fiche["nom"])
        latin = noms_latins_html(fiche["noms_scientifiques"])
        html(
            '<div class="ss-carte ss-verte">'
            '<div class="ss-etiquette">Diagnostic</div>'
            f'<div class="ss-diagnostic">{escape(titre)}</div>'
            + (f"<p>{latin}</p>" if latin else "")
            + "</div>"
        )
        html(
            f'<div class="ss-confiance"><strong>{pourcentage}</strong>'
            f'de confiance · {resultat["niveau"]}</div>'
        )
    else:
        # État 3 : aucune classe n'est présentée comme le diagnostic.
        seuil = modele.formater_pourcentage(modele.SEUIL_CONFIANCE)
        html(
            '<div class="ss-carte ss-jaune">'
            '<div class="ss-titre-encadre">⚠ Diagnostic incertain</div>'
            f"<p>La confiance du modèle est de {pourcentage}, sous le seuil de {seuil}. "
            "Ce dégât ne correspond peut-être à aucune des 4 classes connues.</p></div>"
        )
        html(
            f'<div class="ss-confiance ss-faible"><strong>{pourcentage}</strong>'
            f'de confiance · {resultat["niveau"]}</div>'
        )
    html(barres_html(resultat["top3"], couleur_jaune=not resultat["certain"]))

# ---------------------------------------------------------------------------
# Sous le résultat : fiche, conseils, bouton et mention
# ---------------------------------------------------------------------------
if not resultat["certain"]:
    with st.container(border=True):
        st.markdown("**Que faire ?**")
        st.markdown("\n".join(f"- {conseil}" for conseil in fiches.CONSEILS_INCERTAIN))
elif resultat["classe"] == "7_saine":
    with st.expander("À savoir", expanded=True):
        st.markdown(fiche["rappel"])
else:
    with st.expander("Fiche du ravageur", expanded=True):
        for colonne, libelle, texte in zip(
            st.columns(3),
            ["Dégâts typiques", "Partie touchée", "Que faire ?"],
            [fiche["degats"], fiche["partie"], fiche["que_faire"]],
        ):
            with colonne:
                html(f'<div class="ss-libelle">{libelle}</div><p>{escape(texte)}</p>')

bouton_et_mention()
