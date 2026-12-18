"""
test_carnet.py — Les tests automatiques du carnet.

Lancer :   python test_carnet.py

D'abord verifier(), le test de sauvegarde puis rechargement (✅ OK ou ❌ ÉCART), puis des tests
plus complets qui affichent « OK » chacun. Ils écrivent dans un dossier temporaire :
vos vraies données ne sont jamais touchées.
"""

import tempfile
from pathlib import Path

import assistant
from carnet import (IMPORT_MAX, LIBELLE_MAX, Carnet, ErreurCarnet, NumeroInexistant, SaisieInvalide,
                    importer_csv, lire_csv)


def verifier():
    """Crée un carnet, ajoute deux dépenses, sauvegarde, recharge dans un NOUVEAU carnet,
    et compare les totaux."""
    with tempfile.TemporaryDirectory() as dossier:
        chemin = Path(dossier) / "depenses.json"
        budget = Path(dossier) / "budget.json"

        mon_carnet = Carnet()
        mon_carnet.ajouter("Carrefour", "Courses", 45.20)
        mon_carnet.ajouter("Navigo", "Transport", 36.00)
        mon_carnet.sauvegarder(chemin, budget)

        nouveau = Carnet()
        nouveau.charger(chemin, budget)

    if nouveau.calculer_total() == mon_carnet.calculer_total():
        print(f"✅ OK : {mon_carnet.calculer_total():.2f} € avant et après")
    else:
        print(f"❌ ÉCART : {mon_carnet.calculer_total():.2f} € avant, "
              f"{nouveau.calculer_total():.2f} € après")


# ----------------------------------------------------------------------------
# Tests plus complets
# ----------------------------------------------------------------------------

def carnet_test():
    carnet = Carnet()
    carnet.ajouter("Carrefour", "Courses", 45.20, "2026-10-01")
    carnet.ajouter("Navigo", "Transport", 36.00, "2026-10-05")
    carnet.ajouter("Cinéma", "Loisirs", 17.50, "2026-11-02")
    return carnet


def est_refuse(fonction, *valeurs):
    """True si l'appel lève SaisieInvalide (la saisie est refusée proprement)."""
    try:
        fonction(*valeurs)
    except SaisieInvalide:
        return True
    return False


def test_persistance():
    """Sauvegarde puis rechargement : mêmes dépenses, même total, même budget."""
    with tempfile.TemporaryDirectory() as dossier:
        chemin = Path(dossier) / "sous-dossier" / "depenses.json"     # dossier créé tout seul
        budget = Path(dossier) / "budget.json"
        avant = carnet_test()
        avant.definir_budget(500)
        avant.sauvegarder(chemin, budget)
        apres = Carnet()
        apres.charger(chemin, budget)
        assert apres.depenses == avant.depenses
        assert apres.calculer_total() == 98.70
        assert apres.budget == 500


def test_fichier_absent_ou_abime():
    """Fichier absent ou illisible : carnet vide, pas de plantage, original copié de côté."""
    with tempfile.TemporaryDirectory() as dossier:
        budget = Path(dossier) / "budget.json"
        carnet = Carnet()
        carnet.charger(Path(dossier) / "absent.json", budget)
        assert len(carnet) == 0

        abime = Path(dossier) / "depenses.json"
        abime.write_text("ceci n'est pas du json", encoding="utf-8")
        carnet.charger(abime, budget)
        assert len(carnet) == 0
        assert (Path(dossier) / "depenses_abime.json").exists()

        # Une dépense abîmée parmi des bonnes : on garde les bonnes
        abime.write_text('[{"date": "2026-10-01", "categorie": "Courses", "libelle": "Pain", "montant": 2},'
                         ' {"date": "2026-10-01", "categorie": "Courses", "libelle": "X", "montant": "abc"}]',
                         encoding="utf-8")
        carnet.charger(abime, budget)
        assert len(carnet) == 1 and carnet.calculer_total() == 2


def test_calculs():
    carnet = carnet_test()
    assert carnet.calculer_total() == 98.70
    assert round(carnet.calculer_moyenne(), 2) == 32.90
    assert Carnet().calculer_moyenne() == 0                     # pas de division par zéro
    assert list(carnet.par_categorie()) == ["Courses", "Transport", "Loisirs"]   # trié
    assert carnet.plus_grosse_depense().libelle == "Carrefour"
    assert carnet.total_par_mois() == {"2026-10": 81.20, "2026-11": 17.50}
    assert len(carnet) == 3
    assert str(carnet) == "Carnet de 3 dépense(s) — 98.70 €"


def test_deux_carnets_independants():
    """Chaque carnet a SA liste : ajouter dans l'un ne touche pas l'autre."""
    a = Carnet()
    b = Carnet()
    a.ajouter("Pain", "Courses", 1.20)
    assert len(a) == 1 and len(b) == 0


def test_saisies_absurdes():
    """Une saisie absurde est refusée avec un message, sans planter."""
    carnet = Carnet()
    assert est_refuse(carnet.ajouter, "Pain", "Courses", "abc")
    assert est_refuse(carnet.ajouter, "Pain", "Courses", -5)
    assert est_refuse(carnet.ajouter, "Pain", "Courses", 0)
    assert est_refuse(carnet.ajouter, "Pain", "Courses", "inf")
    assert est_refuse(carnet.ajouter, "Pain", "Inexistante", 3)
    assert est_refuse(carnet.ajouter, "   ", "Courses", 3)
    assert est_refuse(carnet.ajouter, "Pain", "Courses", 3, "pas-une-date")
    assert est_refuse(carnet.definir_budget, "beaucoup")
    assert len(carnet) == 0                                       # rien n'a été ajouté
    assert carnet.ajouter("Pain", "Courses", "1,20").montant == 1.20     # la virgule est acceptée
    assert carnet.ajouter("Pain", "Courses", 2, "15/12/2026").date == "2026-12-15"


def test_suppression():
    carnet = carnet_test()
    try:
        carnet.supprimer(99)
        assert False, "aurait dû lever NumeroInexistant"
    except NumeroInexistant as erreur:
        assert "entre 1 et 3" in str(erreur)                     # le message dit quoi faire
    assert est_refuse(carnet.supprimer, "abc")
    assert carnet.supprimer(1).libelle == "Carrefour"
    assert len(carnet) == 2


def test_modification():
    carnet = carnet_test()
    nouvelle = carnet.modifier(2, "Navigo annuel", "Transport", "40", "2026-10-06")
    assert carnet.depenses[1] == nouvelle and carnet.calculer_total() == 102.70
    assert est_refuse(carnet.modifier, 2, "Navigo", "Transport", "abc", "2026-10-06")
    assert carnet.depenses[1].libelle == "Navigo annuel"          # rien n'a changé
    assert len(carnet) == 3


def test_filtres():
    carnet = carnet_test()
    assert len(carnet.filtrer(categorie="Courses")) == 1
    assert len(carnet.filtrer(texte="navi")) == 1                 # insensible à la casse
    assert len(carnet.filtrer(date_debut="2026-10-02", date_fin="2026-10-31")) == 1
    assert len(carnet.filtrer()) == 3                             # aucun filtre = tout
    assert carnet.numerotees(carnet.filtrer(categorie="Loisirs"))[0][0] == 3   # le vrai numéro


def test_csv():
    """Export puis import ; un « ; » dans un libellé ne casse rien ;
    un CSV d'Excel (encodage Windows, virgules, dates JJ/MM/AAAA) est lu."""
    with tempfile.TemporaryDirectory() as dossier:
        carnet = carnet_test()
        carnet.ajouter("Pain; beurre", "Courses", 3, "2026-11-03")
        chemin = carnet.exporter_csv(Path(dossier) / "export.csv")
        relues, ignorees = importer_csv(chemin)
        assert relues == carnet.depenses and ignorees == 0
        assert isinstance(relues[0].montant, float)               # le texte a été converti

    excel = "date;categorie;libelle;montant\n15/12/2026;Courses;Café;3,50\nx;Courses;Faux;abc\n"
    relues, ignorees = lire_csv(excel.encode("cp1252"))
    assert relues[0].libelle == "Café" and relues[0].montant == 3.50 and ignorees == 1


def test_securite():
    """Les protections : longueur, caractères spéciaux, dates absurdes, formules Excel,
    fichier trop gros, sauvegarde sans fichier temporaire oublié."""
    carnet = Carnet()
    assert est_refuse(carnet.ajouter, "x" * (LIBELLE_MAX + 1), "Courses", 3)
    assert carnet.ajouter("Pain\nbeurre\tconfiture", "Courses", 3).libelle == "Pain beurre confiture"
    assert est_refuse(carnet.ajouter, "Pain", "Courses", 3, "1990-01-01")      # trop ancienne
    assert est_refuse(carnet.ajouter, "Pain", "Courses", 3, "2999-01-01")      # trop loin dans le futur

    with tempfile.TemporaryDirectory() as dossier:
        carnet.ajouter("=LIEN_HYPERTEXTE(\"http://piege\")", "Autre", 1)
        chemin = carnet.exporter_csv(Path(dossier) / "export.csv")
        assert "'=LIEN_HYPERTEXTE" in chemin.read_text(encoding="utf-8-sig")   # neutralisée pour Excel

        carnet.sauvegarder(Path(dossier) / "d.json", Path(dossier) / "b.json")
        assert not (Path(dossier) / "d.json.tmp").exists()                     # écriture terminée

    trop_gros = "date;categorie;libelle;montant\n" + "2026-10-01;Courses;Pain;1\n" * (IMPORT_MAX + 1)
    try:
        lire_csv(trop_gros.encode("utf-8"))
        assert False, "aurait dû refuser le fichier"
    except ErreurCarnet as erreur:
        assert "découpez-le" in str(erreur)


def test_assistant():
    """Le chatbot répond juste, et ne plante jamais."""
    carnet = carnet_test()
    assert "98,70" in assistant.repondre("Combien j'ai dépensé au total ?", carnet)
    assert "Carrefour" in assistant.repondre("Quelle est ma plus grosse dépense ?", carnet)
    assert "32,90" in assistant.repondre("la moyenne ?", carnet)
    assert "45,20" in assistant.repondre("Combien en courses ?", carnet)
    assert "Courses" in assistant.repondre("répartition", carnet)
    assert "Ajouter au carnet" in assistant.repondre("Comment ajouter une dépense ?", carnet)
    assert "vide" in assistant.repondre("quel est le total ?", Carnet())
    assert "pas compris" in assistant.repondre("azerty qsdfgh", carnet)
    assert assistant.nettoyer("Catégorie ÉLEVÉE") == "categorie elevee"


TESTS = [test_persistance, test_fichier_absent_ou_abime, test_calculs, test_deux_carnets_independants,
         test_saisies_absurdes, test_suppression, test_modification, test_filtres, test_csv,
         test_securite, test_assistant]


if __name__ == "__main__":
    verifier()
    print()
    for test in TESTS:
        test()
        print(f"OK  {test.__name__}")
    print(f"\nTous les tests passent ({len(TESTS)}/{len(TESTS)}).")
