"""
affichage.py — Tout ce qui s'affiche à l'écran, et la mise en forme du texte.

Ce fichier n'a aucun calcul : les totaux, moyennes et pourcentages viennent des
méthodes du Carnet (carnet.py). Ici, on ne fait que les mettre en forme et les afficher.
"""

MOIS_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
           "août", "septembre", "octobre", "novembre", "décembre"]
MOIS_COURTS = ["janv.", "févr.", "mars", "avr.", "mai", "juin",
               "juil.", "août", "sept.", "oct.", "nov.", "déc."]


# ----------------------------------------------------------------------------
# Mettre en forme (ces fonctions RENVOIENT du texte ; Streamlit et l'assistant s'en servent aussi)
# ----------------------------------------------------------------------------

def euros(montant):
    """1234.5 -> '1 234,50 €'."""
    return f"{montant:,.2f}".replace(",", " ").replace(".", ",") + " €"


def nom_du_mois(mois):
    """'2026-10' -> 'octobre 2026'."""
    annee, numero = mois.split("-")
    return f"{MOIS_FR[int(numero) - 1]} {annee}"


def nom_court_du_mois(mois):
    """'2026-10' -> 'oct. 26' (pour les graphiques)."""
    annee, numero = mois.split("-")
    return f"{MOIS_COURTS[int(numero) - 1]} {annee[2:]}"


def nom_du_mois_seul(mois):
    """'2026-10' -> 'octobre'."""
    return MOIS_FR[int(mois[5:7]) - 1]


# ----------------------------------------------------------------------------
# Afficher dans le terminal (ces fonctions AFFICHENT, elles ne renvoient rien)
# ----------------------------------------------------------------------------

def afficher_titre(texte):
    print(f"\n===== {texte} =====")


def afficher_menu(choix):
    """choix : la liste MENU de main.py."""
    afficher_titre("CARNET DE DÉPENSES")
    for numero, libelle in enumerate(choix, start=1):
        print(f" {numero}. {libelle}")


def afficher_categories(categories):
    for numero, categorie in enumerate(categories, start=1):
        print(f"  {numero}. {categorie}")


def afficher_depenses(numerotees):
    """numerotees : une liste de (numéro, dépense), comme celle de carnet.numerotees()."""
    if len(numerotees) == 0:
        print("Aucune dépense.")
        return
    for numero, depense in numerotees:
        print(f"{numero:>3}. {depense}")


def afficher_statistiques(carnet):
    print(f"Nombre de dépenses : {len(carnet)}")
    print(f"Total              : {euros(carnet.calculer_total())}")
    print(f"Moyenne            : {euros(carnet.calculer_moyenne())}")
    if len(carnet) == 0:
        return
    plus_grosse = carnet.plus_grosse_depense()
    print(f"Plus grosse        : {plus_grosse.libelle} ({euros(plus_grosse.montant)})")
    print("\nRépartition par catégorie :")
    for categorie, (somme, part) in carnet.repartition_en_pourcentage().items():
        print(f"  {categorie:<10} {euros(somme):>12}  {part:5.1f} %")


def afficher_info(texte):
    print(texte)


def afficher_erreur(texte):
    print(f"⚠ {texte}")
