"""
assistant.py — Un petit chatbot « maison » pour le carnet de dépenses.

Il répond à deux types de questions :
  - sur l'APPLICATION   (« comment ajouter une dépense ? », « où sont mes données ? »)
  - sur VOS DÉPENSES    (« combien ce mois-ci ? », « ma plus grosse dépense ? »)

Comment ça marche : ce n'est pas une intelligence artificielle, c'est une liste de
règles. On nettoie la question (minuscules, sans accents), puis on cherche des
MOTS-CLÉS. Le sujet qui a le plus de mots-clés dans la question gagne.
Avantage : il marche sans internet, sans clé d'API, et ses réponses sont prévisibles.

Ce fichier ne contient aucun print et aucun code Streamlit : on peut le tester seul.

Ajouter un sujet : écrire une fonction reponse_xxx(carnet) qui RENVOIE un texte,
puis ajouter une ligne (mots-clés, reponse_xxx) dans la liste SUJETS, en bas du fichier.
"""

import unicodedata
from datetime import date

from affichage import euros, nom_du_mois
from carnet import CATEGORIES, mois_precedent


def nettoyer(texte):
    """Minuscules et sans accents, pour comparer facilement : 'Catégorie' -> 'categorie'."""
    texte = unicodedata.normalize("NFD", texte.lower())     # « é » devient « e » + un accent séparé
    resultat = ""
    for caractere in texte:
        if unicodedata.category(caractere) != "Mn":         # "Mn" = un accent seul : on le saute
            resultat = resultat + caractere
    return resultat


# ----------------------------------------------------------------------------
# Réponses sur l'application (du texte fixe)
# ----------------------------------------------------------------------------

ACCUEIL = (
    "Bonjour ! Je suis l'assistant du carnet. Posez-moi une question sur **l'application** "
    "(*comment ajouter une dépense ?*) ou sur **vos dépenses** (*combien ce mois-ci ?*)."
)

AIDE_AJOUTER = (
    "Ouvrez la page **Ajouter**, remplissez le libellé, la catégorie, le montant et la date, "
    "puis cliquez sur *Ajouter au carnet*. Si une saisie est incorrecte (montant négatif, "
    "libellé vide…), un message vous dit quoi corriger. La dépense est sauvegardée tout de suite."
)
AIDE_SUPPRIMER = (
    "Dans **Carnet**, cochez la case **Supprimer** de la dépense, puis cliquez sur *Enregistrer* : "
    "une fenêtre vous demande de confirmer. Pour tout effacer d'un coup, allez dans **Données**, "
    "bloc « Vider le carnet »."
)
AIDE_MODIFIER = (
    "Dans **Carnet**, double-cliquez sur la case à corriger (date, catégorie, libellé ou montant), "
    "modifiez-la, puis cliquez sur *Enregistrer*. Une valeur incorrecte est refusée avec un message."
)
AIDE_SAUVEGARDE = (
    "Tout est sauvegardé **automatiquement** après chaque ajout ou suppression, dans le fichier "
    "`donnees/depenses.json` (format JSON). Vous pouvez fermer l'application : vos dépenses "
    "sont rechargées au prochain lancement."
)
AIDE_EXPORT = (
    "Dans **Données**, cliquez sur *Télécharger le CSV*. Le séparateur est « ; » : "
    "le fichier s'ouvre directement dans Excel en français."
)
AIDE_IMPORT = (
    "Dans **Données**, déposez un fichier CSV (colonnes : date ; categorie ; libelle ; "
    "montant). Les lignes invalides sont ignorées, puis vous confirmez l'ajout."
)
AIDE_RECHERCHE = (
    "Dans **Carnet**, vous pouvez rechercher un mot du libellé, filtrer par catégorie "
    "et par mois, et trier la liste (par date ou par montant)."
)
AIDE_LANCER = (
    "Dans un terminal, dans le dossier du projet : `pip install -r requirements.txt` "
    "(une seule fois), puis `streamlit run app.py`. Si `streamlit` est introuvable : "
    "`python -m streamlit run app.py`. Pour arrêter : Ctrl + C."
)
AIDE_ERREUR = (
    "Quelques pistes : vérifiez que vous lancez bien `streamlit run app.py` depuis le dossier du "
    "projet, que `pip install -r requirements.txt` s'est terminé sans erreur, et relisez le "
    "message d'erreur **en commençant par la dernière ligne**. Si le fichier de données est "
    "abîmé, l'application le met de côté (`donnees/depenses_abime.json`) et repart de ce qui est lisible."
)
AIDE_CAPACITES = (
    "Je peux vous aider sur :\n"
    "- **l'application** : ajouter, supprimer, sauvegarde, export/import CSV, thème, lancement ;\n"
    "- **vos dépenses** : total, moyenne, plus grosse dépense, dépenses du mois, répartition par "
    "catégorie, budget, évolution mois par mois, dernières dépenses."
)
CARNET_VIDE = "Votre carnet est vide pour l'instant : ajoutez une dépense, puis reposez-moi la question."

# Suggestions affichées en boutons dans l'interface
SUGGESTIONS = [
    "Combien ai-je dépensé ce mois-ci ?",
    "Quelle est ma plus grosse dépense ?",
    "Comment ajouter une dépense ?",
    "Où sont sauvegardées mes données ?",
]


# ----------------------------------------------------------------------------
# Réponses sur les dépenses (elles CALCULENT à partir du carnet)
# ----------------------------------------------------------------------------

def reponse_total(carnet):
    if not carnet:
        return CARNET_VIDE
    return (f"Votre carnet contient **{len(carnet)} dépense(s)** pour un total de "
            f"**{euros(carnet.calculer_total())}**.")


def reponse_moyenne(carnet):
    if not carnet:
        return CARNET_VIDE
    return f"La dépense moyenne est de **{euros(carnet.calculer_moyenne())}**."


def reponse_nombre(carnet):
    return f"Votre carnet contient **{len(carnet)} dépense(s)**."


def reponse_plus_grosse(carnet):
    gros = carnet.plus_grosse_depense()
    if gros is None:
        return CARNET_VIDE
    return (f"Votre plus grosse dépense est **{gros.libelle}** : **{euros(gros.montant)}** "
            f"({gros.categorie}, le {gros.date}).")


def reponse_ce_mois(carnet):
    mois = date.today().isoformat()[:7]
    return (f"En {nom_du_mois(mois)}, vous avez dépensé "
            f"**{euros(carnet.depense_du_mois(mois))}**.")


def reponse_mois_dernier(carnet):
    mois = mois_precedent(date.today().isoformat()[:7])
    return (f"En {nom_du_mois(mois)}, vous avez dépensé "
            f"**{euros(carnet.depense_du_mois(mois))}**.")


def reponse_par_mois(carnet):
    if not carnet:
        return CARNET_VIDE
    lignes = []
    for mois, somme in carnet.total_par_mois().items():
        lignes.append(f"- {nom_du_mois(mois)} : **{euros(somme)}**")
    return "Vos dépenses mois par mois :\n" + "\n".join(lignes)


def reponse_repartition(carnet):
    if not carnet:
        return CARNET_VIDE
    repartition = carnet.repartition_en_pourcentage()     # déjà trié, du plus gros au plus petit
    lignes = []
    for categorie, (somme, part) in repartition.items():
        lignes.append(f"- {categorie} : **{euros(somme)}** ({part:.1f} %)")
    premiere = list(repartition)[0]
    return f"Votre première catégorie est **{premiere}**. Répartition :\n" + "\n".join(lignes)


def reponse_budget(carnet):
    budget = carnet.budget
    if budget <= 0:
        return ("Vous n'avez pas encore de budget mensuel. Fixez-en un dans la carte "
                "**Budget mensuel** de la **Vue d'ensemble** : je pourrai alors vous dire "
                "combien il vous reste.")
    depense = carnet.depense_du_mois()
    reste = carnet.reste_du_budget()
    if reste >= 0:
        return (f"Votre budget mensuel est de **{euros(budget)}**. Ce mois-ci, vous avez dépensé "
                f"{euros(depense)} : il vous reste **{euros(reste)}**.")
    return (f"Votre budget mensuel est de **{euros(budget)}** et vous avez dépensé "
            f"{euros(depense)} : il est **dépassé de {euros(-reste)}**.")


def reponse_dernieres(carnet):
    if not carnet:
        return CARNET_VIDE
    lignes = []
    for d in carnet.recentes(5):
        lignes.append(f"- {d.date} · {d.libelle} · **{euros(d.montant)}**")
    return "Vos dernières dépenses :\n" + "\n".join(lignes)


def reponse_categories(carnet):
    return "Les catégories disponibles sont : " + ", ".join(CATEGORIES) + "."


def reponse_categorie_precise(carnet, categorie):
    depenses = carnet.filtrer(categorie=categorie)
    if not depenses:
        return f"Aucune dépense dans la catégorie **{categorie}** pour l'instant."
    total = carnet.calculer_total()
    somme = depenses.calculer_total()
    return (f"Catégorie **{categorie}** : **{euros(somme)}** en {len(depenses)} dépense(s), "
            f"soit {somme / total * 100:.1f} % de vos dépenses.")


# ----------------------------------------------------------------------------
# La table des sujets : (mots-clés, réponse). L'ORDRE compte : à égalité, le premier gagne.
# La réponse est soit un texte, soit une fonction qui prend le carnet.
# ----------------------------------------------------------------------------

SUJETS = [
    (["bonjour", "salut", "hello", "coucou", "bonsoir"], ACCUEIL),
    (["ajout", "nouvelle depense", "saisir", "creer une depense", "enregistrer une depense"], AIDE_AJOUTER),
    (["supprim", "effac", "enlever", "retirer", "vider"], AIDE_SUPPRIMER),
    (["modifier", "corriger", "changer le montant"], AIDE_MODIFIER),
    (["sauvegard", "perdu", "persist", "json", "ou sont", "fichier"], AIDE_SAUVEGARDE),
    (["export", "csv", "excel", "telecharg"], AIDE_EXPORT),
    (["import"], AIDE_IMPORT),
    (["recherch", "filtr", "trouver", "chercher", "trier"], AIDE_RECHERCHE),
    (["lancer", "demarrer", "installer", "commande", "streamlit", "vscode", "vs code"], AIDE_LANCER),
    (["erreur", "plante", "bug", "probleme", "marche pas", "bloque"], AIDE_ERREUR),
    (["aide", "help", "que sais", "que peux", "qui es", "utiliser", "fonctionn"], AIDE_CAPACITES),
    (["budget"], reponse_budget),
    (["mois dernier", "mois precedent"], reponse_mois_dernier),
    (["ce mois", "mois en cours", "mois-ci", "mois ci"], reponse_ce_mois),
    (["par mois", "mois par mois", "evolution", "historique"], reponse_par_mois),
    (["plus grosse", "plus gros", "plus grande", "plus chere", "plus elevee", "maximum"], reponse_plus_grosse),
    (["moyenne", "moyen"], reponse_moyenne),
    (["nombre de depense", "combien de depense"], reponse_nombre),
    (["repartition", "par categorie", "quelle categorie", "categorie la plus"], reponse_repartition),
    (["quelles categories", "liste des categories", "categories"], reponse_categories),
    (["derniere", "recente", "recent"], reponse_dernieres),
    (["total", "somme", "en tout", "au total"], reponse_total),
]

# Si la question contient un de ces mots, on parle de l'application, pas des chiffres
MOTS_AIDE = ["ajout", "supprim", "export", "import", "sauvegard", "lancer", "installer", "modifier"]
# Si une catégorie est citée avec un de ces mots, on répond avec ses chiffres
MOTS_CHIFFRES = ["combien", "total", "depens", "part", "pourcent", "cout", "somme"]


def compter_mots(mots, texte):
    """Combien de mots de la liste apparaissent dans le texte."""
    nombre = 0
    for mot in mots:
        if mot in texte:
            nombre = nombre + 1
    return nombre


def repondre(question, carnet):
    """Renvoie la réponse (un texte) à la question. Ne plante jamais, même sur une question absurde."""
    q = nettoyer(question)
    if not q.strip():
        return "Posez-moi une question, par exemple : *combien ai-je dépensé ce mois-ci ?*"

    # 1. Une catégorie citée avec un mot « chiffres » : réponse sur cette catégorie
    parle_application = compter_mots(MOTS_AIDE, q) > 0
    parle_chiffres = compter_mots(MOTS_CHIFFRES, q) > 0
    if parle_chiffres and not parle_application:
        for categorie in CATEGORIES:
            if nettoyer(categorie) in q:
                return reponse_categorie_precise(carnet, categorie)

    # 2. Sinon, le sujet qui a le plus de mots-clés dans la question
    meilleure, meilleur_score = None, 0
    for mots, reponse in SUJETS:
        score = compter_mots(mots, q)
        if score > meilleur_score:
            meilleure, meilleur_score = reponse, score

    if meilleure is None:
        return ("Je n'ai pas compris cette question. Essayez par exemple : *combien ai-je "
                "dépensé ce mois-ci ?*, *quelle est ma plus grosse dépense ?* ou *comment "
                "exporter en CSV ?*")
    if isinstance(meilleure, str):      # une réponse toute faite
        return meilleure
    return meilleure(carnet)            # une fonction qui calcule à partir du carnet
