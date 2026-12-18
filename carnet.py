"""
carnet.py — Les classes du projet : Depense et Carnet (séance 5).

- Depense : un @dataclass, car elle porte surtout des DONNÉES.
- Carnet  : une classe classique, car elle FAIT des choses (ajouter, calculer, sauvegarder…).

Ce fichier ne contient aucun print et aucun input : il ne parle jamais à l'utilisateur.
Quand une saisie est refusée, il lève une erreur (SaisieInvalide, NumeroInexistant),
et c'est main.py ou l'interface Streamlit qui décide comment l'afficher.
"""

import csv
import json
from dataclasses import asdict, dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

# ----------------------------------------------------------------------------
# Constantes
# ----------------------------------------------------------------------------

CATEGORIES = ["Courses", "Transport", "Logement", "Loisirs", "Autre"]
COLONNES = ["date", "categorie", "libelle", "montant"]     # les clés du JSON et les colonnes du CSV
MONTANT_MAX = 1000000                                       # au-delà, c'est une faute de frappe
LIBELLE_MAX = 60                                            # caractères au plus dans un libellé
DATE_MIN = "2000-01-01"                                     # plus ancien : sûrement une faute de frappe
JOURS_DANS_LE_FUTUR = 366                                   # on accepte une dépense prévue jusqu'à un an
IMPORT_MAX = 10000                                          # lignes lues au plus dans un CSV importé

# Les données vont dans donnees/, à côté de ce fichier (créé automatiquement).
# On part de l'emplacement de carnet.py, pas du dossier où l'on a tapé la commande.
DOSSIER = Path(__file__).resolve().parent / "donnees"
FICHIER_JSON = DOSSIER / "depenses.json"
FICHIER_BUDGET = DOSSIER / "budget.json"
FICHIER_CSV = DOSSIER / "export_depenses.csv"
FICHIER_ABIME = DOSSIER / "depenses_abime.json"     # copie d'un fichier qu'on n'a pas su relire


# ----------------------------------------------------------------------------
# Les erreurs du carnet
# ----------------------------------------------------------------------------

class ErreurCarnet(Exception):
    """La famille de toutes les erreurs prévues du carnet : except ErreurCarnet les attrape toutes."""


class SaisieInvalide(ErreurCarnet):
    """Une valeur est refusée : libellé vide, montant absurde, catégorie inconnue, date invalide."""


class NumeroInexistant(ErreurCarnet):
    """On demande une dépense par un numéro qui n'est pas dans le carnet."""


# ----------------------------------------------------------------------------
# Vérifier une saisie : renvoie la valeur propre, ou lève SaisieInvalide
# ----------------------------------------------------------------------------

def verifier_libelle(libelle):
    if libelle is None:             # une case vide dans un CSV
        libelle = ""
    libelle = str(libelle)
    # Sécurité : un retour à la ligne ou une tabulation casserait l'affichage et les fichiers
    for caractere in ["\n", "\r", "\t"]:
        libelle = libelle.replace(caractere, " ")
    libelle = libelle.strip()
    if libelle == "":
        raise SaisieInvalide("Le libellé est vide : écrivez par exemple « Carrefour ».")
    if len(libelle) > LIBELLE_MAX:
        raise SaisieInvalide(f"Le libellé est trop long ({len(libelle)} caractères, {LIBELLE_MAX} au plus).")
    return libelle


def verifier_categorie(categorie):
    if categorie not in CATEGORIES:
        raise SaisieInvalide(f"Catégorie « {categorie} » inconnue. Choisissez parmi : {', '.join(CATEGORIES)}.")
    return categorie


def verifier_montant(montant):
    """Accepte 12.5, "12.50" et "12,50". Refuse le texte, 0, les négatifs et les montants énormes."""
    try:
        montant = float(str(montant).strip().replace(",", "."))
    except ValueError:
        raise SaisieInvalide(f"Le montant « {montant} » n'est pas un nombre : écrivez par exemple 12.50.")
    if not 0 < montant <= MONTANT_MAX:          # refuse aussi « inf » et « nan »
        raise SaisieInvalide("Le montant doit être supérieur à 0 € et au plus 1 000 000 €.")
    return round(montant, 2)


def verifier_date(jour):
    """Renvoie la date au format AAAA-MM-JJ. Accepte AAAA-MM-JJ, et JJ/MM/AAAA (le format d'Excel)."""
    texte = str(jour).strip()
    resultat = None
    for format_date in ["%Y-%m-%d", "%d/%m/%Y"]:
        try:
            resultat = datetime.strptime(texte, format_date).date().isoformat()
            break
        except ValueError:
            pass        # pas ce format : on essaie le suivant
    if resultat is None:
        raise SaisieInvalide(f"La date « {texte} » est invalide : écrivez-la comme 2026-12-15 ou 15/12/2026.")
    date_max = (date.today() + timedelta(days=JOURS_DANS_LE_FUTUR)).isoformat()
    if resultat < DATE_MIN or resultat > date_max:
        raise SaisieInvalide(f"La date « {texte} » est hors limites : entre {DATE_MIN} et {date_max}.")
    return resultat


# ----------------------------------------------------------------------------
# Une dépense
# ----------------------------------------------------------------------------

@dataclass
class Depense:
    date: str
    libelle: str
    categorie: str
    montant: float

    def __str__(self):
        return f"{self.date}  {self.categorie:<10} {self.libelle:<25} {self.montant:>9.2f} €"


def creer_depense(libelle, categorie, montant, jour=None):
    """Vérifie les quatre valeurs et renvoie une Depense. Lève SaisieInvalide si une valeur est mauvaise.
    Toutes les dépenses passent par ici (clavier, Streamlit, JSON, CSV) : la règle n'est écrite qu'une fois."""
    if jour is None or jour == "":
        jour = date.today().isoformat()
    return Depense(verifier_date(jour), verifier_libelle(libelle),
                   verifier_categorie(categorie), verifier_montant(montant))


def depense_depuis_dict(ligne):
    """Reconstruit une Depense à partir d'un dictionnaire lu dans un fichier (JSON ou CSV)."""
    try:
        return creer_depense(ligne["libelle"], ligne["categorie"], ligne["montant"], ligne["date"])
    except (KeyError, TypeError):
        raise SaisieInvalide("Une dépense du fichier est incomplète.")


# ----------------------------------------------------------------------------
# Le carnet
# ----------------------------------------------------------------------------

class Carnet:
    def __init__(self, depenses=None):
        if depenses is None:
            depenses = []
        self.depenses = depenses        # la liste est créée DANS __init__ : une par carnet
        self.budget = 0.0               # budget mensuel, 0 = pas de budget

    # --- Méthodes spéciales : le carnet se comporte comme une liste Python ---

    def __len__(self):
        return len(self.depenses)

    def __iter__(self):
        return iter(self.depenses)

    def __str__(self):
        return f"Carnet de {len(self)} dépense(s) — {self.calculer_total():.2f} €"

    # --- Modifier ---

    def ajouter(self, libelle, categorie, montant, jour=None):
        """Crée la dépense (vérifiée), l'ajoute au carnet et la renvoie."""
        depense = creer_depense(libelle, categorie, montant, jour)
        self.depenses.append(depense)
        return depense

    def supprimer(self, numero):
        """Retire la dépense au numéro AFFICHÉ (le premier est le n°1) et la renvoie."""
        try:
            numero = int(numero)
        except (ValueError, TypeError):
            raise SaisieInvalide("Le numéro doit être un nombre entier, par exemple 3.")
        if len(self) == 0:
            raise NumeroInexistant("Le carnet est vide : il n'y a rien à supprimer.")
        if numero < 1 or numero > len(self):
            raise NumeroInexistant(f"Il n'y a pas de dépense n°{numero}. Choisissez entre 1 et {len(self)}.")
        return self.depenses.pop(numero - 1)        # numéro 1 -> indice 0

    def modifier(self, numero, libelle, categorie, montant, jour):
        """Remplace la dépense au numéro AFFICHÉ par une nouvelle, vérifiée comme dans ajouter().
        Renvoie la nouvelle dépense. Si une valeur est mauvaise, rien n'est modifié."""
        ancienne = self.supprimer(numero)                  # vérifie aussi que le numéro existe
        try:
            nouvelle = creer_depense(libelle, categorie, montant, jour)
        except SaisieInvalide:
            self.depenses.insert(int(numero) - 1, ancienne)    # on remet l'ancienne à sa place
            raise
        self.depenses.insert(int(numero) - 1, nouvelle)
        return nouvelle

    def vider(self):
        self.depenses.clear()

    def definir_budget(self, montant):
        try:
            montant = float(str(montant).replace(",", "."))
        except ValueError:
            raise SaisieInvalide("Le budget doit être un nombre, par exemple 1500.")
        if not 0 <= montant <= MONTANT_MAX:
            raise SaisieInvalide("Le budget doit être positif (0 pour ne pas en avoir).")
        self.budget = round(montant, 2)

    # --- Calculer (ces méthodes RENVOIENT, elles n'affichent jamais) ---

    def calculer_total(self):
        total = 0
        for depense in self.depenses:
            total = total + depense.montant
        return round(total, 2)

    def calculer_moyenne(self):
        if len(self) == 0:
            return 0                    # pas de division par zéro
        return self.calculer_total() / len(self)

    def par_categorie(self):
        """{catégorie: total}, de la plus grosse catégorie à la plus petite."""
        totaux = {}
        for depense in self.depenses:
            totaux[depense.categorie] = totaux.get(depense.categorie, 0) + depense.montant
        paires = sorted(totaux.items(), key=valeur_de_la_paire, reverse=True)
        resultat = {}
        for categorie, somme in paires:
            resultat[categorie] = round(somme, 2)       # 0.1 + 0.2 donne 0.30000000000000004
        return resultat

    def repartition_en_pourcentage(self):
        """{catégorie: (total, pourcentage)} : l'affichage n'a plus aucun calcul à faire."""
        total = self.calculer_total()
        resultat = {}
        for categorie, somme in self.par_categorie().items():
            resultat[categorie] = (somme, somme / total * 100)
        return resultat

    def plus_grosse_depense(self):
        """La dépense la plus chère, ou None si le carnet est vide."""
        plus_grosse = None
        for depense in self.depenses:
            if plus_grosse is None or depense.montant > plus_grosse.montant:
                plus_grosse = depense
        return plus_grosse

    def total_par_mois(self):
        """{'2026-10': total, ...}, trié par mois."""
        totaux = {}
        for depense in self.depenses:
            mois = depense.date[:7]                 # '2026-10-15' -> '2026-10'
            totaux[mois] = totaux.get(mois, 0) + depense.montant
        resultat = {}
        for mois, somme in sorted(totaux.items()):
            resultat[mois] = round(somme, 2)
        return resultat

    def depense_du_mois(self, mois=None):
        """Total d'un mois ('2026-10'). Par défaut : le mois en cours."""
        if mois is None:
            mois = date.today().isoformat()[:7]
        return self.filtrer(date_debut=mois + "-01", date_fin=mois + "-31").calculer_total()

    def reste_du_budget(self, mois=None):
        """Ce qu'il reste du budget ce mois-ci (négatif si dépassé), ou None sans budget."""
        if self.budget <= 0:
            return None
        return round(self.budget - self.depense_du_mois(mois), 2)

    # --- Sélectionner (renvoient un NOUVEAU carnet, celui-ci n'est pas modifié) ---

    def filtrer(self, categorie=None, texte="", date_debut=None, date_fin=None):
        """Les dépenses qui respectent TOUS les filtres. Un filtre vide (None ou "") est ignoré.
        Les dates AAAA-MM-JJ se comparent directement comme du texte."""
        resultat = []
        for depense in self.depenses:
            if categorie and depense.categorie != categorie:
                continue
            if texte and texte.lower() not in depense.libelle.lower():
                continue
            if date_debut and depense.date < date_debut:
                continue
            if date_fin and depense.date > date_fin:
                continue
            resultat.append(depense)
        selection = Carnet(resultat)
        selection.budget = self.budget
        return selection

    def numerotees(self, selection=None):
        """[(1, dépense), (2, dépense), ...] avec les numéros du carnet COMPLET.
        Si on donne une sélection (un carnet filtré), on ne garde que ses dépenses."""
        resultat = []
        for numero, depense in enumerate(self.depenses, start=1):
            if selection is None or depense in selection.depenses:
                resultat.append((numero, depense))
        return resultat

    def recentes(self, nombre=5):
        """Les dernières dépenses, de la plus récente à la plus ancienne."""
        return sorted(self.depenses, key=date_de, reverse=True)[:nombre]

    def plus_grosses(self, nombre=5):
        """Les dépenses les plus chères, de la plus chère à la moins chère."""
        return sorted(self.depenses, key=montant_de, reverse=True)[:nombre]

    # --- Fichiers : JSON pour sauvegarder (séance 4) ---

    def sauvegarder(self, chemin=FICHIER_JSON, chemin_budget=FICHIER_BUDGET):
        """Écrit les dépenses et le budget en JSON. Crée le dossier s'il n'existe pas.
        json.dump ne sait pas écrire un objet : on convertit chaque Depense en dictionnaire."""
        liste = []
        for depense in self.depenses:
            liste.append(asdict(depense))
        ecrire_json(liste, chemin)
        ecrire_json({"budget": self.budget}, chemin_budget)

    def charger(self, chemin=FICHIER_JSON, chemin_budget=FICHIER_BUDGET):
        """
        Remplit le carnet depuis le JSON. Ne plante jamais :
        - fichier absent (premier lancement) : carnet vide ;
        - fichier illisible ou dépenses abîmées : on garde ce qui est valide, et on COPIE
          le fichier d'origine dans depenses_abime.json, pour que la prochaine sauvegarde
          n'efface pas définitivement ce qu'on n'a pas su lire.
        """
        self.depenses = []
        self.budget = lire_budget(chemin_budget)
        try:
            with open(chemin, "r", encoding="utf-8") as f:
                donnees = json.load(f)
        except FileNotFoundError:
            return
        except (json.JSONDecodeError, UnicodeDecodeError):
            copier_de_cote(chemin)
            return

        if not isinstance(donnees, list):
            copier_de_cote(chemin)
            return
        abimees = 0
        for ligne in donnees:
            try:
                self.depenses.append(depense_depuis_dict(ligne))
            except SaisieInvalide:
                abimees = abimees + 1
        if abimees > 0:
            copier_de_cote(chemin)

    # --- Fichiers : CSV pour exporter (séance 4) ---

    def exporter_csv(self, chemin=FICHIER_CSV):
        """Écrit le CSV (séparateur « ; » pour Excel en français) et renvoie son chemin.
        utf-8-sig : la petite signature au début aide Excel à afficher les accents."""
        chemin = Path(chemin)
        chemin.parent.mkdir(parents=True, exist_ok=True)
        with open(chemin, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=COLONNES, delimiter=";")
            writer.writeheader()
            for depense in self.depenses:
                ligne = asdict(depense)
                ligne["libelle"] = proteger_pour_excel(ligne["libelle"])
                writer.writerow(ligne)
        return chemin


# ----------------------------------------------------------------------------
# Petites fonctions utilisées par les méthodes
# ----------------------------------------------------------------------------

def mois_precedent(mois):
    """'2026-01' -> '2025-12'."""
    annee, numero = int(mois[:4]), int(mois[5:7])
    if numero == 1:
        return f"{annee - 1}-12"
    return f"{annee}-{numero - 1:02d}"


def valeur_de_la_paire(paire):
    """Pour trier les paires (catégorie, total) par total."""
    return paire[1]


def date_de(depense):
    """Pour trier les dépenses par date."""
    return depense.date


def montant_de(depense):
    """Pour trier les dépenses par montant."""
    return depense.montant


def ecrire_json(donnees, chemin):
    """Écrit d'abord dans un fichier temporaire, puis le renomme. Si l'ordinateur s'éteint
    pendant l'écriture, l'ancien fichier reste intact : on ne perd jamais tout le carnet."""
    chemin = Path(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    temporaire = chemin.with_name(chemin.name + ".tmp")
    with open(temporaire, "w", encoding="utf-8") as f:
        json.dump(donnees, f, indent=4, ensure_ascii=False)
    temporaire.replace(chemin)          # remplace l'ancien fichier d'un seul coup


def proteger_pour_excel(texte):
    """Sécurité : Excel exécute une cellule qui commence par = + - ou @ comme une formule.
    Un libellé piégé (« =LIEN_HYPERTEXTE(...) ») pourrait alors agir à l'ouverture du CSV.
    On ajoute une apostrophe devant : Excel l'affiche comme du texte, sans l'exécuter."""
    if texte[:1] in ["=", "+", "-", "@"]:
        return "'" + texte
    return texte


def lire_budget(chemin):
    """Le budget enregistré, ou 0 si le fichier est absent ou illisible."""
    try:
        with open(chemin, "r", encoding="utf-8") as f:
            budget = float(json.load(f)["budget"])
    except (FileNotFoundError, json.JSONDecodeError, UnicodeDecodeError, KeyError, TypeError, ValueError):
        return 0.0
    if budget < 0:
        return 0.0
    return budget


def copier_de_cote(chemin):
    """Copie un fichier abîmé dans depenses_abime.json (à côté de l'original)."""
    copie = Path(chemin).parent / FICHIER_ABIME.name
    try:
        with open(chemin, "rb") as source, open(copie, "wb") as destination:
            destination.write(source.read())
    except OSError:
        pass        # copie impossible (droits, disque plein) : on n'empêche pas le programme de démarrer


def lire_csv(contenu):
    """
    Transforme le contenu d'un fichier CSV (des octets) en dépenses.
    Tout ce qui sort d'un CSV est du TEXTE : creer_depense() convertit le montant avec float().
    Renvoie (liste des dépenses valides, nombre de lignes ignorées).
    """
    try:
        texte = contenu.decode("utf-8-sig")         # utf-8, avec ou sans signature
    except UnicodeDecodeError:
        try:
            texte = contenu.decode("cp1252")        # l'encodage d'Excel sous Windows
        except UnicodeDecodeError:
            raise ErreurCarnet("Encodage inconnu : enregistrez le fichier en « CSV UTF-8 » depuis Excel.")

    separateur = ";"
    if texte.count(",") > texte.count(";"):
        separateur = ","
    depenses = []
    ignorees = 0
    try:
        for numero_ligne, ligne in enumerate(csv.DictReader(texte.splitlines(), delimiter=separateur)):
            if numero_ligne >= IMPORT_MAX:                # sécurité : un fichier énorme ne bloque pas l'appli
                raise ErreurCarnet(f"Le fichier dépasse {IMPORT_MAX} lignes : découpez-le en plusieurs fichiers.")
            try:
                depenses.append(depense_depuis_dict(ligne))
            except SaisieInvalide:
                ignorees = ignorees + 1
    except csv.Error:
        raise ErreurCarnet("Ce fichier n'est pas un CSV lisible.")
    return depenses, ignorees


def importer_csv(chemin):
    """Relit un fichier CSV. Renvoie (dépenses valides, nombre de lignes ignorées)."""
    try:
        with open(chemin, "rb") as f:
            contenu = f.read()
    except FileNotFoundError:
        raise ErreurCarnet(f"Fichier introuvable : {chemin}")
    return lire_csv(contenu)
