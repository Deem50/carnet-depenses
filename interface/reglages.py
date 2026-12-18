"""
reglages.py — Les réglages de l'interface, réunis en un seul endroit.

Pour changer le titre de l'onglet, une icône ou une couleur de catégorie, c'est ici.
Le reste du thème (fond, police, barre latérale) est dans .streamlit/config.toml.
"""

from carnet import CATEGORIES

NOM_APPLICATION = "Carnet de dépenses"

PAGE_CONFIG = {
    "page_title": NOM_APPLICATION,
    "page_icon": ":material/account_balance_wallet:",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
    "menu_items": {
        "About": "Carnet de dépenses — projet d'Initiation Python (M1). "
                 "Les données sont enregistrées dans le dossier donnees/.",
    },
}

# Une couleur par catégorie, la même partout (graphiques, pastilles des tableaux).
# Une nouvelle catégorie sans couleur ici sera grise.
COULEURS_CATEGORIES = {
    "Courses": "#10B981",      # vert
    "Transport": "#3B82F6",    # bleu
    "Logement": "#8B5CF6",     # violet
    "Loisirs": "#F59E0B",      # ambre
    "Autre": "#64748B",        # gris ardoise
}
COULEUR_PRINCIPALE = "#4F46E5"     # indigo, la même que primaryColor dans config.toml


def lister_couleurs():
    """Les couleurs des catégories, dans l'ordre de CATEGORIES."""
    couleurs = []
    for categorie in CATEGORIES:
        couleurs.append(COULEURS_CATEGORIES.get(categorie, "#94A3B8"))
    return couleurs


HAUTEUR_CARTE = 150          # hauteur des cartes de chiffres clés, en pixels
NOMBRE_DERNIERES = 6          # lignes du tableau « Dernières dépenses »
NOMBRE_PLUS_GROSSES = 5       # lignes du tableau « Les plus grosses dépenses »
