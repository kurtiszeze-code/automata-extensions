"""Extensions pour les grammaires régulières et les structures algébriques."""

from collections import deque
from typing import Any, Dict, FrozenSet, Hashable, Iterable, List, Optional, Set, Tuple

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

class GrammaireMixin:
    """Méthodes relatives aux grammaires et aux structures algébriques."""

    # ==========================================================
    # OUTILS POUR LES EXPRESSIONS REGULIERES
    # ==========================================================

    @staticmethod
    def _regex_union(a: str, b: str) -> str:
        """Construit l'union de deux expressions régulières."""
        if not a:
            return b
        if not b:
            return a
        if a == b:
            return a
        return f"({a}|{b})"

    @staticmethod
    def _regex_concat(a: str, b: str) -> str:
        """Construit la concaténation de deux expressions régulières."""
        if not a or not b:
            return ""
        if a == "ε":
            return b
        if b == "ε":
            return a
        return f"({a})({b})"

    @staticmethod
    def _regex_star(a: str) -> str:
        """Construit l'étoile de Kleene d'une expression régulière."""
        if not a or a == "ε":
            return "ε"
        return f"({a})*"

    # ==========================================================
    # OBJECTIF 55 : AUTOMATE VERS GRAMMAIRE
    # ==========================================================

    def to_grammar(self) -> dict:
        """
        Convertit un automate fini en grammaire régulière à droite.

        Chaque état devient un non-terminal. Chaque transition
        devient une règle et chaque état final produit epsilon.

        Returns
        -------
        dict
            Dictionnaire contenant les non-terminaux, terminaux,
            productions et le symbole initial.

        Complexity
        ----------
        O(|Q| + |E|).
        """
        productions = {
            etat: set() for etat in self.states
        }

        for etat, transitions_etat in self.transitions.items():
            for symbole, destinations in transitions_etat.items():
                if not isinstance(destinations, (set, frozenset)):
                    destinations = {destinations}

                for destination in destinations:
                    productions[etat].add((symbole, destination))

        for etat in self.final_states:
            productions[etat].add(())

        return {
            "nonterminals": frozenset(self.states),
            "terminals": frozenset(self.input_symbols),
            "productions": productions,
            "start_symbol": self.initial_state,
        }

    # ==========================================================
    # OBJECTIF 55 : GRAMMAIRE VERS AUTOMATE
    # ==========================================================

    @staticmethod
    def from_grammar(grammar: dict) -> NFA:
        """
        Construit un NFA à partir d'une grammaire régulière à droite.

        Les productions acceptées sont :
            A -> aB
            A -> a
            A -> epsilon

        Parameters
        ----------
        grammar : dict
            Grammaire au format retourné par to_grammar().

        Returns
        -------
        NFA
            Automate reconnaissant le langage de la grammaire.

        Complexity
        ----------
        O(|P|), où P est le nombre de productions.
        """
        nonterminals = set(grammar["nonterminals"])
        terminals = set(grammar["terminals"])
        productions = grammar["productions"]
        start = grammar["start_symbol"]

        if start not in nonterminals:
            raise ValueError("Le symbole initial doit être un non-terminal.")

        final_state = "__GRAMMAR_FINAL__"
        while final_state in nonterminals:
            final_state += "_"

        states = nonterminals | {final_state}
        transitions = {etat: {} for etat in states}

        for gauche, regles in productions.items():
            if gauche not in nonterminals:
                raise ValueError(f"Non-terminal inconnu : {gauche}")

            for regle in regles:
                if regle == ():
                    transitions[gauche].setdefault("", set()).add(
                        final_state
                    )

                elif len(regle) == 2:
                    symbole, destination = regle

                    if symbole not in terminals:
                        raise ValueError(
                            f"Terminal inconnu : {symbole}"
                        )

                    if destination not in nonterminals:
                        raise ValueError(
                            f"Non-terminal inconnu : {destination}"
                        )

                    transitions[gauche].setdefault(
                        symbole, set()
                    ).add(destination)

                elif len(regle) == 1:
                    symbole = regle[0]

                    if symbole not in terminals:
                        raise ValueError(
                            f"Terminal inconnu : {symbole}"
                        )

                    transitions[gauche].setdefault(
                        symbole, set()
                    ).add(final_state)

                else:
                    raise ValueError(
                        "Production non régulière ou mal formée."
                    )

        return NFA(
            states=states,
            input_symbols=terminals,
            transitions=transitions,
            initial_state=start,
            final_states={final_state},
        )

    # ==========================================================
    # OBJECTIF 56 : ARBRES DE DERIVATION
    # ==========================================================

    @staticmethod
    def derivation_tree(
        grammar: dict,
        word: str,
        max_depth: int = 100,
    ) -> Optional[dict]:
        """
        Construit un arbre de dérivation pour un mot donné.

        Cette méthode traite les grammaires régulières à droite.

        Parameters
        ----------
        grammar : dict
            Grammaire régulière.
        word : str
            Mot à dériver.
        max_depth : int
            Profondeur maximale de recherche.

        Returns
        -------
        Optional[dict]
            Arbre de dérivation ou None si le mot n'est pas reconnu.

        Complexity
        ----------
        O(b^d), dans le pire cas, avec b le nombre de règles
        et d la profondeur maximale.
        """
        productions = grammar["productions"]
        start = grammar["start_symbol"]

        def construire(nonterminal, position, profondeur):
            if profondeur > max_depth:
                return None

            for regle in productions.get(nonterminal, set()):
                if regle == ():
                    if position == len(word):
                        return {
                            "nonterminal": nonterminal,
                            "production": "ε",
                            "children": [],
                        }
                    continue

                if len(regle) == 1:
                    symbole = regle[0]

                    if word[position:position + 1] == symbole:
                        if position + 1 == len(word):
                            return {
                                "nonterminal": nonterminal,
                                "production": symbole,
                                "children": [
                                    {"terminal": symbole}
                                ],
                            }

                elif len(regle) == 2:
                    symbole, suivant = regle

                    if word[position:position + 1] != symbole:
                        continue

                    sous_arbre = construire(
                        suivant,
                        position + 1,
                        profondeur + 1,
                    )

                    if sous_arbre is not None:
                        return {
                            "nonterminal": nonterminal,
                            "production": symbole + str(suivant),
                            "children": [
                                {"terminal": symbole},
                                sous_arbre,
                            ],
                        }

            return None

        return construire(start, 0, 0)

    # ==========================================================
    # OBJECTIF 57 : LEMME D'ARDEN
    # ==========================================================

    @staticmethod
    def arden(a, b):
        """Résout l'équation X = AX + B selon le lemme d'Arden."""
        if not isinstance(a, str) or not isinstance(b, str):
            raise TypeError("Les coefficients doivent être des chaînes.")

        if a == "":
            return b

        if b == "":
            return ""

        if a == "ε":
            return b

        if b == "ε":
            return f"({a})*ε"

        return f"({a})*{b}"
    # ==========================================================
    # OBJECTIF 58 : SYSTEMES D'EQUATIONS RATIONNELLES
    # ==========================================================

    def rational_equations(self) -> Dict[Hashable, str]:
        """
        Construit les expressions régulières associées aux états
        d'un DFA.

        Chaque résultat représente le langage des mots permettant
        d'atteindre l'état correspondant depuis l'état initial.
        """
        if not isinstance(self, DFA):
            raise TypeError(
                "La résolution du système nécessite un DFA."
            )

        from automata.fa.gnfa import GNFA

        result = {}

        for etat in self.states:
            automate = DFA(
                states=set(self.states),
                input_symbols=set(self.input_symbols),
                transitions={
                    q: dict(self.transitions[q])
                    for q in self.states
                },
                initial_state=self.initial_state,
                final_states={etat},
                allow_partial=True,
            )

            result[etat] = GNFA.from_dfa(automate).to_regex()

        return result        
    # ==========================================================
    # OBJECTIF 59 : CLASSES DE MYHILL-NERODE
    # ==========================================================

    def myhill_nerode_classes(self) -> FrozenSet[FrozenSet]:
        """
        Calcule les classes d'équivalence de Myhill-Nerode
        représentées par les états d'un DFA accessible.

        Deux états sont équivalents s'ils reconnaissent le même
        langage résiduel.

        Returns
        -------
        FrozenSet[FrozenSet]
            Ensemble des classes d'états équivalents.

        Complexity
        ----------
        O(|Q|^2 * |Σ|) avec une exploration des paires d'états.
        """
        if not isinstance(self, DFA):
            raise TypeError("Cette méthode nécessite un DFA.")

        accessibles = set(self.states)
        classes = []
        non_classes = set()

        def equivalents(q1, q2):
            pile = [(q1, q2)]
            visites = set()

            while pile:
                a, b = pile.pop()

                if (a, b) in visites:
                    continue

                visites.add((a, b))

                if (a in self.final_states) != (
                    b in self.final_states
                ):
                    return False

                for symbole in self.input_symbols:
                    dest_a = self.transitions.get(a, {}).get(symbole)
                    dest_b = self.transitions.get(b, {}).get(symbole)

                    if dest_a is None and dest_b is None:
                        continue

                    if dest_a is None or dest_b is None:
                        return False

                    pile.append((dest_a, dest_b))

            return True

        for etat in accessibles:
            if etat in non_classes:
                continue

            classe = {etat}

            for autre in accessibles:
                if autre == etat or autre in non_classes:
                    continue

                if equivalents(etat, autre):
                    classe.add(autre)

            non_classes.update(classe)
            classes.append(frozenset(classe))

        return frozenset(classes)

    # ==========================================================
    # OBJECTIF 60 : AUTOMATE RESIDUEL
    # ==========================================================

    def residual_automaton(self) -> Dict[Hashable, DFA]:
        """
        Construit les automates résiduels associés aux états d'un DFA.

        Chaque automate possède comme état initial l'état considéré.
        Il reconnaît donc le quotient gauche correspondant.

        Returns
        -------
        Dict[Hashable, DFA]
            Dictionnaire associant chaque état à son automate résiduel.

        Complexity
        ----------
        O(|Q| * (|Q| + |E|)).
        """
        if not isinstance(self, DFA):
            raise TypeError("Cette méthode nécessite un DFA.")

        result = {}

        for etat in self.states:
            result[etat] = DFA(
                states=set(self.states),
                input_symbols=set(self.input_symbols),
                transitions={
                    q: dict(self.transitions[q])
                    for q in self.states
                },
                initial_state=etat,
                final_states=set(self.final_states),
                allow_partial=True,
            )

        return result

    # ==========================================================
    # OBJECTIF 61 : MORPHISMES D'AUTOMATES
    # ==========================================================

    @staticmethod
    def morphism(
        automate_source: DFA,
        automate_cible: DFA,
        mapping: dict,
    ) -> bool:
        """
        Vérifie si une application d'états définit un morphisme
        entre deux DFA.

        Le morphisme doit préserver l'état initial, les états finaux
        et les transitions.

        Parameters
        ----------
        automate_source : DFA
            Automate de départ.
        automate_cible : DFA
            Automate d'arrivée.
        mapping : dict
            Application des états source vers les états cibles.

        Returns
        -------
        bool
            True si le mapping est un morphisme valide.

        Complexity
        ----------
        O(|Q| * |Σ|).
        """
        if not isinstance(automate_source, DFA):
            raise TypeError("La source doit être un DFA.")

        if not isinstance(automate_cible, DFA):
            raise TypeError("La cible doit être un DFA.")

        if automate_source.input_symbols != automate_cible.input_symbols:
            return False

        if set(mapping) != set(automate_source.states):
            return False

        if not set(mapping.values()).issubset(automate_cible.states):
            return False

        if mapping[automate_source.initial_state] != (
            automate_cible.initial_state
        ):
            return False

        for etat in automate_source.states:
            image = mapping[etat]

            if (etat in automate_source.final_states) != (
                image in automate_cible.final_states
            ):
                return False

            for symbole in automate_source.input_symbols:
                destination_source = (
                    automate_source.transitions.get(etat, {}).get(symbole)
                )
                destination_cible = (
                    automate_cible.transitions.get(image, {}).get(symbole)
                )

                if destination_source is None:
                    if destination_cible is not None:
                        return False
                    continue

                if destination_cible is None:
                    return False

                if mapping[destination_source] != destination_cible:
                    return False

        return True

    # ==========================================================
    # OBJECTIF 62 : MONOIDE SYNTAXIQUE
    # ==========================================================

    def syntactic_monoid(self) -> FrozenSet[Tuple]:
        """
        Construit le monoïde de transformations induites par les mots
        sur les états d'un DFA minimal complet.

        Les éléments sont représentés par des tuples indiquant,
        pour chaque état, son image après lecture d'un mot.

        Returns
        -------
        FrozenSet[Tuple]
            Ensemble des transformations du monoïde syntaxique.

        Complexity
        ----------
        Peut être exponentielle en nombre d'états.
        """
        if not isinstance(self, DFA):
            raise TypeError("Cette méthode nécessite un DFA.")

        automate = self.minify().to_complete()

        etats = tuple(sorted(automate.states, key=repr))
        index = {etat: i for i, etat in enumerate(etats)}

        identite = tuple(range(len(etats)))

        generateurs = []

        for symbole in automate.input_symbols:
            transformation = []

            for etat in etats:
                destination = automate.transitions[etat][symbole]
                transformation.append(index[destination])

            generateurs.append(tuple(transformation))

        monoide = {identite}
        file = deque([identite])

        while file:
            transformation = file.popleft()

            for generateur in generateurs:
                composee = tuple(
                    generateur[transformation[i]]
                    for i in range(len(etats))
                )

                if composee not in monoide:
                    monoide.add(composee)
                    file.append(composee)

        return frozenset(monoide)
