# Automata Extensions

**Bibliothèque d'extensions pour les automates finis en Python**

## 1. Présentation du projet

`Automata Extensions` est un projet Python visant à étendre les fonctionnalités de la bibliothèque [automata-lib](https://pypi.org/project/automata-lib/) en ajoutant des algorithmes d'analyse, de transformation, de conversion et de visualisation des automates finis.

Le projet s'appuie sur la version **9.2.0 de automata-lib**. Il conserve les classes et les mécanismes de la bibliothèque d'origine et apporte de nouvelles fonctionnalités grâce à l'héritage et à l'utilisation de mixins.

L'objectif est de proposer une bibliothèque organisée, lisible et pédagogique, permettant de manipuler différents types d'automates tout en facilitant l'étude de leurs propriétés et de leurs langages reconnus.

### Objectifs principaux

- Étendre les fonctionnalités des automates déterministes et non déterministes.
- Implémenter des algorithmes classiques de théorie des automates.
- Faciliter les conversions entre automates, expressions rationnelles et grammaires régulières.
- Étudier les propriétés structurelles et algébriques des langages.
- Proposer plusieurs formats d'exportation pour visualiser les automates.
- Garantir le bon fonctionnement des fonctionnalités grâce à des tests unitaires.

---

## 2. Fonctionnalités

Les fonctionnalités sont réparties en plusieurs catégories afin de séparer les responsabilités et de faciliter la maintenance du projet.

### 2.1 Analyse des automates

Les algorithmes d'analyse permettent d'étudier la structure d'un automate et les propriétés de ses états.

Les fonctionnalités comprennent notamment :

- Parcours en profondeur (DFS).
- Parcours en largeur (BFS).
- Recherche des états accessibles.
- Recherche des états co-accessibles.
- Détermination des états utiles.
- Analyse des relations entre les états.
- Étude de propriétés structurelles des automates.

Ces opérations permettent notamment de déterminer quels états peuvent être atteints depuis l'état initial et lesquels peuvent conduire à un état final.

### 2.2 Transformations et opérations sur les automates

Le projet propose différentes opérations permettant de construire de nouveaux automates à partir d'automates existants.

Parmi les opérations prises en charge :

- Union de deux automates.
- Intersection de deux automates déterministes.
- Différence entre deux langages reconnus.
- Transformations et réductions d'automates.
- Opérations liées aux quotients de langages.
- Construction d'automates associés à certaines opérations sur les langages.

Ces transformations permettent de manipuler les langages reconnus sans avoir à reconstruire manuellement chaque automate.

### 2.3 Conversions et expressions rationnelles

Cette partie regroupe les algorithmes permettant de passer d'une représentation à une autre.

Elle comprend notamment :

- Conversion entre automates déterministes et non déterministes.
- Suppression des transitions epsilon.
- Renversement d'un automate.
- Conversion d'expressions rationnelles en automates.
- Calcul des dérivées d'expressions rationnelles par la méthode de Brzozowski.
- Conversion d'automates en expressions rationnelles.
- Utilisation de méthodes de résolution fondées sur le lemme d'Arden.

Ces algorithmes permettent d'étudier les différentes représentations d'un même langage régulier.

### 2.4 Grammaires et propriétés algébriques

Le projet intègre également des outils liés aux grammaires régulières et à l'algèbre des langages.

Les fonctionnalités concernent notamment :

- Conversion entre automates et grammaires régulières.
- Construction et étude des arbres de dérivation.
- Résolution de systèmes d'équations rationnelles.
- Étude des classes d'équivalence de Myhill-Nerode.
- Construction d'automates résiduels.
- Étude des morphismes d'automates.
- Construction du monoïde syntaxique.

### 2.5 Visualisation et exportation

Le module de visualisation permet de représenter les automates et d'exporter leurs représentations dans différents formats.

Les formats proposés comprennent :

- **DOT** : description textuelle destinée à Graphviz.
- **SVG** : image vectorielle.
- **PDF** : document exportable.
- **TikZ** : code utilisable dans un document LaTeX.

Les états initiaux et finaux sont représentés de manière distincte afin de faciliter la lecture des graphes.

---

## 3. Installation

### Prérequis

- Python 3.12 ou supérieur.
- pip.
- Les dépendances du projet.

### Récupération du projet

Depuis le répertoire du projet, créer et activer un environnement virtuel :

```bash
python -m venv .venv
```

Sous Windows PowerShell :

```powershell
.venv\Scripts\Activate.ps1
```

Installer ensuite le projet et ses dépendances de développement :

```bash
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

Cette installation en mode éditable permet de modifier le code source sans devoir réinstaller le package après chaque modification.

---

## 4. Architecture du projet

Le projet repose sur une architecture utilisant l'héritage multiple et les mixins.

Cette organisation permet de séparer les fonctionnalités par domaine : analyse, conversions, grammaires et visualisation.

### Arborescence

```text
automata-etendu/
│
├── automata_extensions/
│   ├── __init__.py
│   │
│   └── fa/
│       ├── __init__.py
│       ├── base.py
│       ├── dfa.py
│       ├── nfa.py
│       ├── gnfa.py
│       │
│       └── mixins/
│           ├── analyse.py
│           ├── conversions.py
│           ├── grammaire.py
│           └── visualisation.py
│
├── tests/
│   ├── __init__.py
│   ├── test_analyse.py
│   ├── test_conversions.py
│   ├── test_grammaire.py
│   └── test_visualisation.py
│
├── pyproject.toml
└── requirements.txt
```

### Rôle des différents modules

| Module | Responsabilité |
|---|---|
| `base.py` | Classe de base `ExtendedFA`. |
| `dfa.py` | Extension des automates déterministes. |
| `nfa.py` | Extension des automates non déterministes. |
| `gnfa.py` | Extension des automates généralisés. |
| `analyse.py` | Algorithmes d'analyse et de parcours. |
| `conversions.py` | Transformations et conversions entre représentations. |
| `grammaire.py` | Opérations liées aux grammaires régulières et aux propriétés algébriques. |
| `visualisation.py` | Représentation et exportation des automates. |

### Principe des mixins

Un mixin est une classe qui apporte des méthodes supplémentaires à une classe principale, sans avoir besoin de définir son propre constructeur ou de stocker un état interne.

Dans ce projet, les mixins permettent de regrouper les méthodes par fonctionnalité et de les réutiliser dans plusieurs types d'automates.

Par exemple, `ExtendedDFA` combine les fonctionnalités des différents mixins avec la classe `DFA` de automata-lib.

```python
class ExtendedDFA(
    GrammaireMixin,
    AnalyseMixin,
    ConversionMixin,
    ExtendedFA,
    VisualisationMixin,
    DFA,
):
    pass
```

Cette approche évite de modifier directement la bibliothèque d'origine et limite la duplication de code.

---

## 5. Exemples d'utilisation

### 5.1 Création d'un automate déterministe

Les classes étendues peuvent être importées directement depuis le package.

```python
from automata_extensions.fa import ExtendedDFA

automate = ExtendedDFA(
    states={"q0", "q1"},
    input_symbols={"a", "b"},
    transitions={
        "q0": {
            "a": "q1",
            "b": "q0",
        },
        "q1": {
            "a": "q1",
            "b": "q0",
        },
    },
    initial_state="q0",
    final_states={"q1"},
)
```

Cet automate reconnaît les mots sur l'alphabet `{a, b}` qui se terminent par le symbole `a`.

### 5.2 Reconnaissance d'un mot

La méthode `accepts_input` de automata-lib permet de vérifier si un mot appartient au langage reconnu par l'automate.

```python
print(automate.accepts_input("a"))
print(automate.accepts_input("ba"))
print(automate.accepts_input("bb"))
```

Résultat attendu :

```text
True
True
False
```

### 5.3 Analyse des états accessibles

La méthode `accessible_states()` permet de récupérer les états pouvant être atteints depuis l'état initial.

```python
etats = automate.accessible_states()

print(etats)
```

Cette opération repose sur un parcours du graphe de transitions. Elle permet notamment d'identifier les états qui ne peuvent jamais être visités pendant l'exécution de l'automate.

### 5.4 Opérations entre automates

Les opérations sur les langages permettent de construire un nouvel automate à partir de deux automates compatibles.

Par exemple, l'intersection de deux automates déterministes peut être calculée avec :

```python
intersection = automate1.intersection(automate2)
```

L'intersection reconnaît les mots acceptés simultanément par les deux automates.

### 5.5 Calcul d'une dérivée d'expression rationnelle

Le projet propose également le calcul des dérivées d'expressions rationnelles selon la méthode de Brzozowski.

```python
derivee = automate.derivee_regex_brz(regex, "a")
```

La dérivée d'une expression rationnelle par rapport à un symbole décrit le langage des suffixes qui, précédés de ce symbole, appartiennent au langage initial.

---

## 6. Principes des principaux algorithmes

Cette section présente le principe théorique de plusieurs algorithmes importants du projet.

### 6.1 Parcours en largeur (BFS)

Le parcours en largeur explore les états d'un automate par niveaux, à partir de son état initial.

Il utilise une file FIFO :

1. Placer l'état de départ dans la file.
2. Retirer le premier état de la file.
3. Examiner ses voisins.
4. Ajouter à la file les états qui n'ont pas encore été visités.
5. Continuer jusqu'à ce que la file soit vide.

Cet algorithme permet notamment de déterminer l'ensemble des états accessibles.

**Complexité temporelle :**

\[
O(|Q|+|E|)
\]

avec :
- \(Q\) l'ensemble des états ;
- \(E\) l'ensemble des transitions.

Chaque état et chaque transition sont examinés au plus un nombre constant de fois.

### 6.2 Déterminisation par construction des sous-ensembles

La déterminisation transforme un automate non déterministe en un automate déterministe équivalent.

L'idée consiste à considérer chaque ensemble d'états de l'automate initial comme un état du nouvel automate.

Pour chaque ensemble d'états et chaque symbole de l'alphabet, on calcule l'ensemble des destinations possibles.

Un ensemble est final s'il contient au moins un état final de l'automate initial.

**Complexité temporelle :**

La construction peut produire jusqu'à \(2^{|Q|}\) états. Le nombre d'états du nouvel automate peut donc croître exponentiellement avec le nombre d'états de départ.

### 6.3 Dérivées de Brzozowski

La dérivée d'une expression rationnelle par rapport à un symbole permet de calculer le langage restant après la lecture de ce symbole.

Elle repose sur des règles récursives appliquées à la structure de l'expression :

- Dérivée d'une constante.
- Dérivée d'un symbole.
- Dérivée d'une union.
- Dérivée d'une concaténation.
- Dérivée d'une étoile de Kleene.

La dérivée d'une concaténation dépend notamment de la nullabilité de la première expression, c'est-à-dire de sa capacité à reconnaître le mot vide.

Le calcul récursif permet ainsi de construire une nouvelle expression rationnelle représentant le langage résiduel.

La complexité dépend de la taille de l'expression, de sa structure et des simplifications effectuées. Elle n'est pas résumée par une borne unique indépendante de ces paramètres.

### 6.4 Conversion d'un automate en expression rationnelle

La conversion par élimination des états consiste à supprimer progressivement les états intermédiaires d'un automate généralisé.

Lorsqu'un état est éliminé, les transitions entrantes et sortantes sont combinées avec les boucles éventuelles de cet état afin de préserver le langage reconnu.

Les étiquettes des transitions deviennent alors des expressions rationnelles.

À la fin de la procédure, il ne reste qu'une transition entre l'état initial et l'état final : son étiquette représente une expression rationnelle équivalente au langage de l'automate.

Le nombre d'opérations peut croître rapidement avec le nombre d'états, notamment à cause de la taille des expressions rationnelles produites.

---

## 7. Schéma de fonctionnement d'un automate

L'exemple suivant représente un automate déterministe reconnaissant les mots qui se terminent par `a`.

```mermaid
flowchart LR
    S((Départ)) --> q0((q0))
    q0 -->|a| q1(((q1)))
    q0 -->|b| q0
    q1 -->|a| q1
    q1 -->|b| q0
```

- `q0` est l'état initial.
- `q1` est l'état final.
- Une transition est déclenchée par la lecture d'un symbole.
- Un mot est accepté si sa lecture se termine dans un état final.

---

## 8. Visualisation et exportation

Le module `VisualisationMixin` permet de générer différentes représentations d'un automate.

Par exemple, pour obtenir une représentation DOT :

```python
dot = automate.to_dot()
print(dot)
```

Pour exporter l'automate au format SVG :

```python
automate.to_svg("automate.svg")
```

Pour obtenir une représentation TikZ :

```python
tikz = automate.to_tikz()
print(tikz)
```

Ces formats permettent d'intégrer les automates dans des documents, des supports pédagogiques ou des environnements compatibles avec Graphviz et LaTeX.

---

## 9. Tests unitaires

Le projet utilise **pytest** pour vérifier le fonctionnement des différentes fonctionnalités.

Les tests sont répartis selon les modules :

- `test_analyse.py` : tests des algorithmes d'analyse.
- `test_conversions.py` : tests des conversions et transformations.
- `test_grammaire.py` : tests des fonctionnalités liées aux grammaires.
- `test_visualisation.py` : tests des méthodes de visualisation.

Pour exécuter l'ensemble des tests depuis la racine du projet :

```bash
python -m pytest
```

Pour obtenir un affichage détaillé :

```bash
python -m pytest -v
```

Les tests permettent de vérifier les résultats des algorithmes et de détecter les régressions lors des évolutions du projet.

---

## 10. Dépendances

Les principales dépendances du projet sont :

| Dépendance | Utilisation |
|---|---|
| `automata-lib==9.2.0` | Classes et fonctionnalités de base des automates. |
| `pygraphviz` | Manipulation et représentation des graphes avec Graphviz. |
| `reportlab` | Outils de génération de documents PDF. |
| `pytest` | Exécution des tests unitaires. |

Les dépendances et les informations de packaging sont définies dans `pyproject.toml`.

---

## 11. Choix de conception

Plusieurs principes ont guidé le développement :

- **Séparation des responsabilités :** chaque mixin regroupe un domaine fonctionnel précis.
- **Réutilisation :** les fonctionnalités communes sont factorisées pour éviter les duplications.
- **Compatibilité :** les classes d'origine de automata-lib sont étendues sans modifier directement la bibliothèque.
- **Lisibilité :** les algorithmes privilégient une implémentation compréhensible et pédagogique.
- **Vérification :** les fonctionnalités sont accompagnées de tests unitaires.

L'utilisation de l'héritage multiple permet de conserver les comportements de automata-lib tout en ajoutant les méthodes propres au projet.

---

## 12. Conclusion

`Automata Extensions` constitue une extension de automata-lib destinée à enrichir la manipulation et l'étude des automates finis.

L'organisation en mixins permet de regrouper les algorithmes par domaine et de faciliter leur réutilisation. Les fonctionnalités d'analyse, de conversion, de grammaire et de visualisation offrent un ensemble d'outils pour travailler sur les langages réguliers et leurs différentes représentations.

Le projet cherche ainsi à associer rigueur théorique, clarté des implémentations et facilité d'utilisation.
## Licence et attribution

Ce projet étend la bibliothèque [automata-lib](https://github.com/caleb531/automata), créée par Caleb Evans et distribuée sous licence MIT.

Le fichier `LICENSE` conserve la mention de copyright de la bibliothèque originale. Les extensions et fonctionnalités ajoutées dans ce projet ont été développées dans le cadre du projet universitaire.
