# Carnet de dépenses

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)
![Tests](https://img.shields.io/badge/tests-automatiques-2ea44f)

Un carnet de dépenses en menu texte et en
interface graphique Streamlit, qui sauvegarde automatiquement vos données.

**Points clés** : programmation orientée objet (`@dataclass`), interface Streamlit avec graphiques
reliés entre eux, import/export CSV compatible Excel, validation centralisée des saisies et tests automatiques.

### Aperçu

![Vue d'ensemble : indicateurs du mois, évolution des dépenses et répartition par catégorie](docs/apercu_vue_ensemble.png)

![Statistiques : dépenses par catégorie et plus grosses dépenses](docs/apercu_statistiques.png)

*Captures réalisées avec les données d'exemple intégrées à l'application.*

## 1. Lancer le programme

Il faut **Python 3.9 ou plus récent**. Dans VS Code : *Fichier > Ouvrir le dossier…* (le dossier
du projet), puis *Terminal > Nouveau terminal* et :

```bash
pip install -r requirements.txt     # installe Streamlit (une seule fois)
streamlit run app.py                # l'interface graphique (s'ouvre dans le navigateur)
python main.py                      # le menu texte, dans le terminal
python test_carnet.py               # les tests automatiques
```

Si la commande `streamlit` est introuvable (fréquent sous Windows) :
`python -m streamlit run app.py` (ou `py -m streamlit run app.py`).
Pour arrêter l'application : **Ctrl + C** dans le terminal.

> Le dossier caché `.streamlit/` contient le thème clair (`config.toml`). S'il manque,
> l'application s'affiche quand même.

## 2. Ce que fait le programme

**Fonctionnalités principales**

1. Ajouter une dépense (libellé, catégorie, montant, date)
2. Afficher le carnet, numéroté et lisible
3. Calculer le total et la moyenne
4. Afficher la répartition par catégorie
5. Supprimer une dépense (par son numéro d'affichage)
6. Sauvegarder et recharger automatiquement (JSON, dossier `donnees/`)
7. Exporter en CSV (séparateur `;`, s'ouvre dans Excel)
8. Un menu qui tourne jusqu'à ce qu'on quitte (menu texte, ou barre latérale Streamlit)

**Pour aller plus loin**

- **Une classe pour structurer le carnet** : `Depense` (un `@dataclass`) et `Carnet`,
  avec `len(carnet)`, `for d in carnet` et `print(carnet)` (méthodes `__len__`, `__iter__`, `__str__`)
- **Une interface graphique** Streamlit : tableau de bord avec indicateurs et mini-courbes,
  graphiques en couleur (une couleur par catégorie), menu rangé par sections
- **Modifier une dépense** directement dans le tableau du carnet (date, catégorie, libellé, montant),
  avec la même vérification que pour un ajout (`Carnet.modifier()`)
- **Graphiques reliés entre eux (filtrage croisé)** : sur la Vue d'ensemble, cliquer sur un morceau
  de barre (une catégorie un jour donné) ou sur une catégorie du tableau filtre toute la page ;
  dans Statistiques, cliquer sur une catégorie affiche son détail
- **Confirmation** dans une fenêtre avant de supprimer une dépense ou de vider le carnet
- **Gestion avancée des exceptions** : mes propres erreurs (`SaisieInvalide`, `NumeroInexistant`)
  avec des messages qui disent quoi corriger, et un fichier abîmé copié de côté au lieu d'être écrasé
- **Des fonctionnalités en plus** : filtre par catégorie, recherche, filtre par mois, tri,
  budget mensuel, import d'un CSV (même enregistré par Excel), assistant qui répond aux questions
- **Un test automatique** : `verifier()` sauvegarde, recharge dans un nouveau carnet et compare
  les totaux (✅ OK ou ❌ ÉCART), suivi d'autres tests

**Organisation des fichiers** — un fichier, une responsabilité

| Fichier | Rôle |
|---|---|
| `carnet.py` | les classes `Depense` et `Carnet`, mes erreurs, le JSON et le CSV. **Aucun `print`** |
| `affichage.py` | tout ce qui s'affiche dans le terminal. **Aucun calcul** |
| `main.py` | le menu et les saisies robustes, dans `main()` sous `if __name__ == "__main__":` |
| `assistant.py` | le chatbot : des règles à mots-clés, sans internet ni clé d'API |
| `test_carnet.py` | les tests automatiques |
| `app.py` | lance l'interface Streamlit : configuration, menu, page choisie |
| `interface/` | une page par fichier `page_xxx.py`, les composants communs (`composants.py`), les réglages et couleurs (`reglages.py`), les données d'exemple (`exemples.py`) |
| `.streamlit/config.toml` | le thème (couleurs, police) et les réglages de sécurité du serveur |
| `donnees/` | créé automatiquement : `depenses.json`, `budget.json`, l'export CSV |

`app.py` et `main.py` utilisent les **mêmes** classes de `carnet.py` : un calcul corrigé une fois
l'est pour les deux. L'interface n'utilise que des composants de Streamlit (`st.metric`,
`st.dataframe`, `st.navigation`…) : pas de HTML ni de CSS.

**Faire évoluer le programme** — chaque changement se fait à un seul endroit

| Je veux… | Je modifie seulement |
|---|---|
| une nouvelle catégorie | `CATEGORIES` dans `carnet.py`, et sa couleur dans `COULEURS_CATEGORIES` (`interface/reglages.py`) |
| changer une limite (montant, longueur du libellé, dates) | les constantes en haut de `carnet.py` : le menu texte et Streamlit suivent |
| un nouveau calcul | une méthode du `Carnet`, utilisable ensuite partout |
| une nouvelle page Streamlit | un fichier `interface/page_xxx.py`, et une ligne `st.Page(...)` dans `app.py` |
| un nouveau choix du menu texte | une fonction et un `elif` dans `main.py` |
| une question de plus pour l'assistant | une fonction `reponse_xxx` et une ligne dans `SUJETS` (`assistant.py`) |
| d'autres données d'exemple | les deux listes de `interface/exemples.py` |
| relier un nouveau graphique aux autres | appeler `prendre_en_compte()` et lire `lire_filtre()` (`interface/filtre.py`) |
| les couleurs de l'interface | `.streamlit/config.toml` |

**Sécurité**

- **Vérification de toutes les saisies** au même endroit (`creer_depense()` dans `carnet.py`),
  qu'elles viennent du clavier, de Streamlit, du JSON ou d'un CSV : libellé de 60 caractères au plus
  et sans retour à la ligne, montant entre 0,01 € et 1 000 000 €, date entre 2000 et l'an prochain.
- **Formules Excel neutralisées à l'export** : un libellé qui commence par `=`, `+`, `-` ou `@`
  reçoit une apostrophe devant, pour qu'Excel l'affiche comme du texte au lieu de l'exécuter.
- **Import limité** : 5 Mo et 10 000 lignes au plus, pour qu'un fichier énorme ne bloque pas l'application.
- **Aucune perte de données** : la sauvegarde écrit d'abord un fichier temporaire, puis le renomme ;
  un fichier abîmé est copié de côté au lieu d'être écrasé.
- **Application privée** : elle n'est visible que sur cet ordinateur (`address = "localhost"`),
  pas par les autres appareils du même Wi-Fi. Aucun texte saisi n'est interprété comme du code
  (pas de HTML dans l'interface, pas d'`eval`).

## 3. Choix techniques

**Un carnet qui est un objet, et des fichiers séparés.** Au départ, mon carnet était une liste
de dictionnaires, et toutes mes fonctions recevaient `carnet` en paramètre. Je l'ai transformé
en classe `Carnet`, qui porte ses propres données : on écrit `mon_carnet.calculer_total()` au
lieu de `calculer_total(carnet)`. `Depense` est un `@dataclass` parce qu'elle porte surtout des
données, alors que `Carnet` est une classe classique parce qu'elle agit. La liste des dépenses
est créée dans `__init__`, pour que deux carnets ne partagent jamais la même liste (c'est
vérifié par un test). `carnet.py` ne contient aucun `print` : il lève une erreur avec un message
clair, et c'est `main.py` ou Streamlit qui choisit comment l'afficher. La vérification des
saisies n'est donc écrite qu'une fois, dans `creer_depense()`, que la dépense vienne du clavier,
de Streamlit, du JSON ou d'un CSV.

**JSON pour sauvegarder, CSV pour exporter, et ne jamais perdre de données.** Le JSON garde les
types : un montant `45.2` est relu comme un nombre. Comme `json.dump` ne sait pas écrire un
objet, je convertis chaque `Depense` avec `asdict()`, puis je la reconstruis au chargement. Le
CSV rend tout en texte, il faut reconvertir avec `float()`, mais il s'ouvre dans Excel : d'où son
rôle d'export. Deux cas limites m'ont demandé du soin. Si `depenses.json` est abîmé, le programme
ne plante pas : il garde les dépenses lisibles et **copie le fichier d'origine** dans
`depenses_abime.json`, sinon la sauvegarde suivante aurait effacé ce qu'on n'a pas su lire. Et un
CSV enregistré par Excel en français utilise un autre encodage, des virgules dans les montants
et des dates `JJ/MM/AAAA` : l'import accepte ces trois formes au lieu de planter.
