"""
exemples.py — Des dépenses de démonstration, pour découvrir l'application avec des données.

Six mois de dépenses réalistes : des dépenses fixes chaque mois (loyer, abonnements…)
et des dépenses variables (courses, sorties…). Le hasard est « fixé » (random.seed) :
les exemples sont les mêmes à chaque fois, ce qui rend une démonstration reproductible.

Pour changer les exemples, il suffit de modifier les deux listes ci-dessous.
"""

import random
from datetime import date

NOMBRE_DE_MOIS = 6
BUDGET_EXEMPLE = 1400

# Chaque mois, le même jour : (libellé, catégorie, montant, jour du mois)
DEPENSES_FIXES = [
    ("Loyer", "Logement", 750.00, 5),
    ("Électricité", "Logement", 58.40, 10),
    ("Box internet", "Logement", 29.99, 12),
    ("Navigo", "Transport", 86.40, 2),
    ("Abonnement streaming", "Loisirs", 13.49, 15),
    ("Forfait téléphone", "Autre", 15.99, 20),
]

# Au hasard dans le mois : (libellé, catégorie, montant minimum, montant maximum, fois par mois)
DEPENSES_VARIABLES = [
    ("Carrefour", "Courses", 35, 90, 3),
    ("Marché", "Courses", 15, 40, 2),
    ("Boulangerie", "Courses", 4, 12, 4),
    ("Restaurant", "Loisirs", 22, 65, 2),
    ("Cinéma", "Loisirs", 10, 25, 1),
    ("Essence", "Transport", 40, 70, 1),
    ("Pharmacie", "Autre", 8, 30, 1),
]


def creer_exemples(carnet):
    """Remplit le carnet avec les exemples et fixe un budget mensuel."""
    hasard = random.Random(2026)        # toujours le même tirage
    aujourdhui = date.today()

    for numero_mois in range(NOMBRE_DE_MOIS):
        # Le premier jour du mois, en remontant de numero_mois mois depuis aujourd'hui
        annee = aujourdhui.year
        mois = aujourdhui.month - numero_mois
        while mois < 1:
            mois = mois + 12
            annee = annee - 1

        for libelle, categorie, montant, jour in DEPENSES_FIXES:
            ajouter_si_passe(carnet, libelle, categorie, montant, date(annee, mois, jour), aujourdhui)

        for libelle, categorie, minimum, maximum, fois in DEPENSES_VARIABLES:
            for _ in range(fois):
                jour = date(annee, mois, hasard.randint(1, 28))
                montant = round(hasard.uniform(minimum, maximum), 2)
                ajouter_si_passe(carnet, libelle, categorie, montant, jour, aujourdhui)

    carnet.depenses.sort(key=date_de)
    carnet.definir_budget(BUDGET_EXEMPLE)


def ajouter_si_passe(carnet, libelle, categorie, montant, jour, aujourdhui):
    """On n'invente pas de dépense dans le futur."""
    if jour <= aujourdhui:
        carnet.ajouter(libelle, categorie, montant, jour.isoformat())


def date_de(depense):
    return depense.date
