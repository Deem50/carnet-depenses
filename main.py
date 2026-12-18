"""
main.py — Le menu et les saisies : le carnet de dépenses dans le terminal.

Lancer :   python main.py
"""

from affichage import (afficher_categories, afficher_depenses, afficher_erreur, afficher_info,
                       afficher_menu, afficher_statistiques, afficher_titre, euros)
from carnet import (CATEGORIES, FICHIER_ABIME, Carnet, ErreurCarnet, SaisieInvalide,
                    verifier_libelle, verifier_montant)

MENU = [
    "Ajouter une dépense",
    "Afficher le carnet",
    "Statistiques (total, moyenne, répartition)",
    "Filtrer par catégorie",
    "Supprimer une dépense",
    "Exporter en CSV",
    "Quitter",
]


# ----------------------------------------------------------------------------
# Les saisies robustes (séance 3) : elles redemandent tant que la réponse est invalide
# ----------------------------------------------------------------------------

def demander_libelle():
    while True:
        try:
            return verifier_libelle(input("Libellé : "))
        except SaisieInvalide as erreur:
            afficher_erreur(str(erreur))


def demander_montant():
    """Accepte 12.50 comme 12,50. Refuse le texte, 0 et les négatifs."""
    while True:
        try:
            return verifier_montant(input("Montant en euros : "))
        except SaisieInvalide as erreur:
            afficher_erreur(str(erreur))


def demander_categorie():
    afficher_categories(CATEGORIES)
    while True:
        texte = input("Numéro de catégorie : ").strip()
        if texte.isdigit() and 1 <= int(texte) <= len(CATEGORIES):
            return CATEGORIES[int(texte) - 1]
        afficher_erreur(f"Tapez un numéro entre 1 et {len(CATEGORIES)}.")


def demander_numero(message):
    """Un numéro entier, ou None si l'on appuie seulement sur Entrée (pour annuler)."""
    while True:
        texte = input(message).strip()
        if texte == "":
            return None
        if texte.isdigit():
            return int(texte)
        afficher_erreur("Tapez un numéro (ou Entrée pour annuler).")


# ----------------------------------------------------------------------------
# Une fonction par choix du menu
# ----------------------------------------------------------------------------

def ajouter_depense(carnet):
    afficher_titre("Ajouter une dépense")
    libelle = demander_libelle()
    categorie = demander_categorie()
    montant = demander_montant()
    depense = carnet.ajouter(libelle, categorie, montant)      # date du jour
    carnet.sauvegarder()
    afficher_info(f"Ajoutée : {depense}")


def filtrer_par_categorie(carnet):
    afficher_titre("Filtrer par catégorie")
    categorie = demander_categorie()
    selection = carnet.filtrer(categorie=categorie)
    afficher_depenses(carnet.numerotees(selection))      # numéros du carnet complet
    afficher_info(f"Total {categorie} : {euros(selection.calculer_total())}")


def supprimer_depense(carnet):
    afficher_titre("Supprimer une dépense")
    afficher_depenses(carnet.numerotees())
    if len(carnet) == 0:
        return
    numero = demander_numero("Numéro à supprimer (Entrée pour annuler) : ")
    if numero is None:
        return
    supprimee = carnet.supprimer(numero)        # lève NumeroInexistant si le numéro n'existe pas
    carnet.sauvegarder()
    afficher_info(f"Supprimée : {supprimee.libelle}")


def exporter(carnet):
    chemin = carnet.exporter_csv()
    afficher_info(f"Export écrit dans {chemin}")


# ----------------------------------------------------------------------------
# Le programme principal : le menu tourne jusqu'à ce qu'on quitte
# ----------------------------------------------------------------------------

def main():
    mon_carnet = Carnet()
    mon_carnet.charger()
    afficher_info(f"{len(mon_carnet)} dépense(s) chargée(s).")
    if FICHIER_ABIME.exists():
        afficher_info(f"Remarque : un fichier abîmé a été mis de côté dans {FICHIER_ABIME}.")

    while True:
        afficher_menu(MENU)
        choix = input("Votre choix : ").strip()
        try:
            if choix == "1":
                ajouter_depense(mon_carnet)
            elif choix == "2":
                afficher_titre("Le carnet")
                afficher_depenses(mon_carnet.numerotees())
            elif choix == "3":
                afficher_titre("Statistiques")
                afficher_statistiques(mon_carnet)
            elif choix == "4":
                filtrer_par_categorie(mon_carnet)
            elif choix == "5":
                supprimer_depense(mon_carnet)
            elif choix == "6":
                exporter(mon_carnet)
            elif choix == "7":
                afficher_info("À bientôt !")
                break
            else:
                afficher_erreur(f"Choix invalide : tapez un chiffre entre 1 et {len(MENU)}.")
        except ErreurCarnet as erreur:          # nos erreurs prévues : un message, pas un plantage
            afficher_erreur(str(erreur))
        except OSError as erreur:               # disque plein, fichier CSV ouvert dans Excel…
            afficher_erreur(f"Impossible d'écrire le fichier ({erreur.strerror}). "
                            "Fermez-le s'il est ouvert, puis réessayez.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):       # Ctrl + C : on sort proprement
        print("\nÀ bientôt !")
