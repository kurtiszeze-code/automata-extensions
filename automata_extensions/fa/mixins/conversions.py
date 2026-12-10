"""Conversions entre automates finis et expressions régulières."""

from typing import FrozenSet, Hashable, Optional, Set

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA
from automata.fa.gnfa import GNFA


class ConversionMixin:
    """Méthodes de conversion entre automates finis et expressions régulières."""

    EPSILON = ""

    # ------------------------------------------------------------------
    # OUTILS INTERNES POUR LES EXPRESSIONS REGULIERES
    # ------------------------------------------------------------------

    @staticmethod
    def _regex_union(
        regex1: Optional[str],
        regex2: Optional[str],
    ) -> Optional[str]:
        """
        Calcule l'union de deux expressions régulières.

        None représente le langage vide et "" représente epsilon.

        Parameters
        ----------
        regex1 : Optional[str]
            Première expression régulière.
        regex2 : Optional[str]
            Deuxième expression régulière.

        Returns
        -------
        Optional[str]
            Expression représentant l'union des deux langages.

        Complexity
        ----------
        O(n + m), où n et m sont les longueurs des expressions.
        """
        if regex1 is None:
            return regex2
        if regex2 is None:
            return regex1
        if regex1 == regex2:
            return regex1
        return f"({regex1}|{regex2})"

    @staticmethod
    def _regex_concat(
        regex1: Optional[str],
        regex2: Optional[str],
    ) -> Optional[str]:
        """
        Calcule la concaténation de deux expressions régulières.

        Parameters
        ----------
        regex1 : Optional[str]
            Première expression régulière.
        regex2 : Optional[str]
            Deuxième expression régulière.

        Returns
        -------
        Optional[str]
            Expression de concaténation, ou None si le langage est vide.

        Complexity
        ----------
        O(n + m), où n et m sont les longueurs des expressions.
        """
        if regex1 is None or regex2 is None:
            return None
        if regex1 == "":
            return regex2
        if regex2 == "":
            return regex1
        return f"({regex1})({regex2})"

    @staticmethod
    def _regex_star(regex: Optional[str]) -> str:
        """
        Calcule l'étoile de Kleene d'une expression régulière.

        Parameters
        ----------
        regex : Optional[str]
            Expression régulière à mettre en étoile.

        Returns
        -------
        str
            Expression représentant zéro ou plusieurs répétitions.

        Complexity
        ----------
        O(n), où n est la longueur de l'expression.
        """
        if regex is None or regex == "":
            return ""
        return f"({regex})*"

    @staticmethod
    def _escape_regex_symbol(symbol: str) -> str:
        """
        Vérifie qu'un symbole peut être utilisé dans une regex automata-lib.

        Parameters
        ----------
        symbol : str
            Symbole de l'alphabet.

        Returns
        -------
        str
            Symbole inchangé.

        Raises
        ------
        ValueError
            Si le symbole contient plusieurs caractères.

        Complexity
        ----------
        O(1) pour les symboles d'un seul caractère.
        """
        if len(symbol) != 1:
            raise ValueError(
                "La conversion en expression régulière exige des "
                "symboles d'alphabet composés d'un seul caractère."
            )
        return symbol

    # ------------------------------------------------------------------
    # OBJECTIF 34 : FERMETURE EPSILON
    # ------------------------------------------------------------------

    def epsilon_closure(
        self,
        etats: FrozenSet[Hashable],
    ) -> FrozenSet[Hashable]:
        """
        Calcule la fermeture epsilon d'un ensemble d'états.

        Parameters
        ----------
        etats : FrozenSet[Hashable]
            Ensemble des états de départ.

        Returns
        -------
        FrozenSet[Hashable]
            États accessibles depuis les états de départ en utilisant
            uniquement des transitions epsilon, y compris les états
            de départ eux-mêmes.

        Complexity
        ----------
        O(|Q| + |E_epsilon|), avec Q l'ensemble des états et
        E_epsilon l'ensemble des transitions epsilon parcourues.
        """
        fermeture = set(etats)
        pile = list(etats)

        while pile:
            etat = pile.pop()
            destinations = self.transitions.get(
                etat, {}
            ).get(self.EPSILON, set())

            if not isinstance(destinations, (set, frozenset)):
                destinations = {destinations}

            for destination in destinations:
                if destination not in fermeture:
                    fermeture.add(destination)
                    pile.append(destination)

        return frozenset(fermeture)

    # ------------------------------------------------------------------
    # OBJECTIFS 35 ET 52 : DETERMINISATION
    # ------------------------------------------------------------------

    def determinize(self) -> DFA:
        """
        Déterminise l'automate courant.

        Les transitions epsilon sont d'abord supprimées, puis la
        construction par sous-ensembles est effectuée par automata-lib.

        Returns
        -------
        DFA
            Nouvel automate déterministe équivalent.

        Complexity
        ----------
        O(2^|Q| * |Sigma|) dans le pire cas, hors coût des validations.
        """
        automate = self.remove_epsilon_transitions()
        return DFA.from_nfa(automate)

    def to_dfa(self) -> DFA:
        """
        Convertit l'automate courant en automate déterministe.

        Returns
        -------
        DFA
            Automate déterministe équivalent.

        Complexity
        ----------
        O(2^|Q| * |Sigma|) dans le pire cas.
        """
        return self.determinize()

    # ------------------------------------------------------------------
    # OUTIL INTERNE : RENVERSEMENT D'UN AUTOMATE QUELCONQUE
    # ------------------------------------------------------------------

    @staticmethod
    def _reverse_automaton(automate) -> NFA:
        """
        Construit un NFA reconnaissant le langage renversé d'un automate.

        Parameters
        ----------
        automate : DFA ou NFA
            Automate à renverser.

        Returns
        -------
        NFA
            Automate reconnaissant le langage miroir.
        """
        nouvel_initial = "__reverse_initial__"

        while nouvel_initial in automate.states:
            nouvel_initial += "_"

        transitions = {
            etat: {}
            for etat in automate.states
        }

        for etat, symboles in automate.transitions.items():
            for symbole, destinations in symboles.items():
                if not isinstance(destinations, (set, frozenset)):
                    destinations = {destinations}

                for destination in destinations:
                    transitions[destination].setdefault(
                        symbole, set()
                    ).add(etat)

        transitions[nouvel_initial] = {}

        if automate.final_states:
            transitions[nouvel_initial][""] = set(
                automate.final_states
            )

        return NFA(
            states=set(automate.states) | {nouvel_initial},
            input_symbols=set(automate.input_symbols),
            transitions=transitions,
            initial_state=nouvel_initial,
            final_states={automate.initial_state},
        )

    # ------------------------------------------------------------------
    # OBJECTIF 36 : RENVERSEMENT
    # ------------------------------------------------------------------

    def reverse(self) -> NFA:
        """
        Construit un automate reconnaissant le langage renversé.

        Chaque transition est inversée. Un nouvel état initial est créé
        et relié par epsilon aux anciens états finaux. L'ancien état
        initial devient l'unique état final.

        Returns
        -------
        NFA
            Nouvel automate non déterministe reconnaissant le langage
            miroir de celui de l'automate courant.

        Complexity
        ----------
        O(|Q| + |E|), où Q est l'ensemble des états et E celui des
        transitions.
        """
        return self._reverse_automaton(self)

    # ------------------------------------------------------------------
    # OBJECTIF 37 : SUPPRESSION DES TRANSITIONS EPSILON
    # ------------------------------------------------------------------

    def remove_epsilon_transitions(self) -> NFA:
        """
        Supprime les transitions epsilon sans modifier le langage reconnu.

        La fermeture epsilon de chaque état est calculée. Un état devient
        final si sa fermeture epsilon contient un ancien état final.

        Returns
        -------
        NFA
            Nouvel automate équivalent ne contenant aucune transition
            epsilon.

        Complexity
        ----------
        O(|Q| * (|Q| + |E_epsilon| + |Sigma| * |E|)) dans cette
        implémentation, qui recalcule les fermetures puis les transitions.
        """
        fermetures = {
            etat: self.epsilon_closure(frozenset({etat}))
            for etat in self.states
        }

        nouveaux_finaux = {
            etat
            for etat in self.states
            if fermetures[etat] & self.final_states
        }

        transitions = {
            etat: {}
            for etat in self.states
        }

        for etat in self.states:
            for symbole in self.input_symbols:
                destinations = set()

                for courant in fermetures[etat]:
                    cibles = self.transitions.get(
                        courant, {}
                    ).get(symbole, set())

                    if not isinstance(cibles, (set, frozenset)):
                        cibles = {cibles}

                    for cible in cibles:
                        destinations.update(fermetures[cible])

                if destinations:
                    transitions[etat][symbole] = destinations

        return NFA(
            states=set(self.states),
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=nouveaux_finaux,
        )

    # ------------------------------------------------------------------
    # OBJECTIF 39 : ELIMINATION DES ETATS / CONVERSION EN GNFA
    # ------------------------------------------------------------------

    def to_gnfa(self) -> GNFA:
        """
        Convertit l'automate courant en automate généralisé.

        Les transitions epsilon sont supprimées avant la conversion d'un
        NFA. La construction du GNFA est ensuite déléguée à automata-lib.

        Returns
        -------
        GNFA
            Automate généralisé reconnaissant le même langage.

        Complexity
        ----------
        Dépend de la taille de l'automate et de la construction du GNFA.
        """
        automate = self

        if isinstance(self, NFA):
            automate = self.remove_epsilon_transitions()

        if isinstance(automate, DFA):
            return GNFA.from_dfa(automate)

        return GNFA.from_nfa(automate)

    def eliminate_states_to_regex(self) -> str:
        """
        Convertit l'automate en expression régulière par élimination d'états.

        L'algorithme d'élimination est fourni par la classe GNFA
        d'automata-lib.

        Returns
        -------
        str
            Expression régulière équivalente.

        Complexity
        ----------
        O(|Q|^3) opérations sur les expressions régulières dans le
        schéma classique d'élimination, sans compter leur croissance.
        """
        gnfa = self.to_gnfa()
        return gnfa.to_regex()

    # ------------------------------------------------------------------
    # OBJECTIF 50 : AUTOMATE DE BRZOZOWSKI
    # ------------------------------------------------------------------

    def brzozowski_automaton(self) -> DFA:
        """
        Construit un automate déterministe minimal par la méthode
        de Brzozowski.

        La méthode applique deux renversements, chacun suivi d'une
        déterminisation, puis minimise le DFA obtenu.

        Returns
        -------
        DFA
            Automate déterministe minimal équivalent.

        Complexity
        ----------
        Exponentielle dans le pire cas.
        """
        premier_reverse = self.reverse()
        premier_reverse_sans_epsilon = (
            premier_reverse.eliminate_lambda()
        )
        premier_dfa = DFA.from_nfa(
            premier_reverse_sans_epsilon
        )

        second_reverse = self._reverse_automaton(premier_dfa)
        second_reverse_sans_epsilon = (
            second_reverse.eliminate_lambda()
        )
        second_dfa = DFA.from_nfa(
            second_reverse_sans_epsilon
        )

        return second_dfa.minify()

    # ------------------------------------------------------------------
    # OBJECTIF 51 : REGEX VERS NFA
    # ------------------------------------------------------------------

    @staticmethod
    def regex_to_nfa(
        regex: str,
        input_symbols: Optional[Set[str]] = None,
    ) -> NFA:
        """
        Construit un NFA à partir d'une expression régulière.

        La construction est déléguée à la méthode NFA.from_regex
        d'automata-lib.

        Parameters
        ----------
        regex : str
            Expression régulière à convertir, dans la syntaxe
            acceptée par automata-lib.
        input_symbols : Optional[Set[str]]
            Alphabet de l'expression. Si None, automata-lib applique
            son alphabet par défaut.

        Returns
        -------
        NFA
            Automate non déterministe équivalent.

        Complexity
        ----------
        Dépend de la taille et de la structure de l'expression régulière.
        """
        return NFA.from_regex(
            regex,
            input_symbols=input_symbols,
        )

    # ------------------------------------------------------------------
    # OBJECTIF 53 : DFA VERS REGEX PAR ELIMINATION
    # ------------------------------------------------------------------

    def dfa_to_regex_elimination(self) -> str:
        """
        Convertit un DFA en expression régulière par élimination d'états.

        Returns
        -------
        str
            Expression régulière équivalente.

        Raises
        ------
        TypeError
            Si l'objet courant n'est pas une instance de DFA.

        Complexity
        ----------
        O(|Q|^3) opérations sur les expressions régulières dans le
        schéma classique d'élimination, sans compter leur croissance.
        """
        if not isinstance(self, DFA):
            raise TypeError("Cette méthode nécessite un DFA.")

        return GNFA.from_dfa(self).to_regex()

    # ------------------------------------------------------------------
    # OBJECTIF 54 : DFA VERS REGEX PAR LE LEMME D'ARDEN
    # ------------------------------------------------------------------

    def dfa_to_regex_arden(self) -> Optional[str]:
        """
        Convertit un DFA en expression régulière à l'aide du lemme d'Arden.

        Les équations sont construites sous la forme
        X_i = somme(R_ij X_j) + B_i, puis les variables autres que
        celle de l'état initial sont éliminées.

        None représente le langage vide. La chaîne vide "" représente
        le langage contenant uniquement le mot epsilon.

        Returns
        -------
        Optional[str]
            Expression régulière équivalente, ou None si le langage
            reconnu est vide.

        Raises
        ------
        TypeError
            Si l'objet courant n'est pas une instance de DFA.
        ValueError
            Si un symbole de l'alphabet contient plusieurs caractères.

        Complexity
        ----------
        O(|Q|^3) opérations sur les expressions régulières, sans compter
        la croissance potentiellement exponentielle de leur taille.
        """
        if not isinstance(self, DFA):
            raise TypeError("Cette méthode nécessite un DFA.")

        etats = list(self.states)
        initial = self.initial_state

        coefficients = {
            etat: {
                autre: None
                for autre in etats
            }
            for etat in etats
        }

        constantes = {
            etat: ("" if etat in self.final_states else None)
            for etat in etats
        }

        # Construction des équations à partir des transitions.
        for etat, symboles in self.transitions.items():
            for symbole, destination in symboles.items():
                symbole_regex = self._escape_regex_symbol(symbole)
                coefficients[etat][destination] = self._regex_union(
                    coefficients[etat][destination],
                    symbole_regex,
                )

        # Élimination des variables sauf celle de l'état initial.
        for etat_elimine in etats:
            if etat_elimine == initial:
                continue

            boucle = self._regex_star(
                coefficients[etat_elimine][etat_elimine]
            )
            constante_eliminee = constantes[etat_elimine]

            for etat in etats:
                if etat == etat_elimine:
                    continue

                vers_elimine = coefficients[etat][etat_elimine]
                if vers_elimine is None:
                    continue

                contribution_constante = self._regex_concat(
                    vers_elimine,
                    self._regex_concat(
                        boucle,
                        constante_eliminee,
                    ),
                )
                constantes[etat] = self._regex_union(
                    constantes[etat],
                    contribution_constante,
                )

                for destination in etats:
                    if destination == etat_elimine:
                        continue

                    chemin = self._regex_concat(
                        vers_elimine,
                        self._regex_concat(
                            boucle,
                            coefficients[etat_elimine][destination],
                        ),
                    )
                    coefficients[etat][destination] = self._regex_union(
                        coefficients[etat][destination],
                        chemin,
                    )

        # Résolution de X = R X + B par le lemme d'Arden.
        boucle_initiale = self._regex_star(
            coefficients[initial][initial]
        )
        return self._regex_concat(
            boucle_initiale,
            constantes[initial],
        )

    # ------------------------------------------------------------------
    # METHODE RACCOURCI
    # ------------------------------------------------------------------

    def to_regex(self) -> str:
        """
        Convertit l'automate courant en expression régulière.

        Cette méthode utilise la conversion par GNFA et l'élimination
        d'états fournie par automata-lib.

        Returns
        -------
        str
            Expression régulière équivalente.

        Complexity
        ----------
        O(|Q|^3) opérations sur les expressions régulières dans le
        schéma classique d'élimination, sans compter leur croissance.
        """
        return self.eliminate_states_to_regex()

    @staticmethod
    def _parser_regex_brz(regex):
        """Analyse une expression régulière et construit son arbre syntaxique."""
        if not isinstance(regex, str):
            raise TypeError("L'expression régulière doit être une chaîne.")

        tokens = list(regex)
        position = 0

        def union():
            nonlocal position
            gauche = concatenation()

            while position < len(tokens) and tokens[position] == "|":
                position += 1
                droite = concatenation()
                gauche = ("union", gauche, droite)

            return gauche

        def concatenation():
            nonlocal position
            elements = []

            while position < len(tokens):
                if tokens[position] in ")|":
                    break
                elements.append(repetition())

            if not elements:
                return ("epsilon",)

            resultat = elements[0]
            for element in elements[1:]:
                resultat = ("concat", resultat, element)

            return resultat

        def repetition():
            nonlocal position
            resultat = atome()

            while position < len(tokens) and tokens[position] == "*":
                position += 1
                resultat = ("star", resultat)

            return resultat

        def atome():
            nonlocal position

            if position >= len(tokens):
                raise ValueError("Expression régulière incomplète.")

            symbole = tokens[position]
            position += 1

            if symbole == "(":
                resultat = union()
                if position >= len(tokens) or tokens[position] != ")":
                    raise ValueError("Parenthèse fermante manquante.")
                position += 1
                return resultat

            if symbole == "ε":
                return ("epsilon",)

            if symbole == "∅":
                return ("vide",)

            if symbole in ")*|":
                raise ValueError(f"Symbole inattendu : {symbole}")

            if symbole == "\\":
                if position >= len(tokens):
                    raise ValueError("Caractère d'échappement incomplet.")
                symbole = tokens[position]
                position += 1

            return ("symbole", symbole)

        arbre = union()

        if position != len(tokens):
            raise ValueError("Expression régulière mal formée.")

        return arbre

    @staticmethod
    def _nullable_regex_brz(arbre):
        """Indique si l'expression reconnaît le mot epsilon."""
        nature = arbre[0]

        if nature in ("epsilon", "star"):
            return True

        if nature in ("vide", "symbole"):
            return False

        if nature == "union":
            return (
                ConversionMixin._nullable_regex_brz(arbre[1])
                or ConversionMixin._nullable_regex_brz(arbre[2])
            )

        if nature == "concat":
            return (
                ConversionMixin._nullable_regex_brz(arbre[1])
                and ConversionMixin._nullable_regex_brz(arbre[2])
            )

        raise ValueError("Type d'expression inconnue.")

    @staticmethod
    def _simplifier_regex_brz(arbre):
        """Simplifie un arbre syntaxique d'expression régulière."""
        nature = arbre[0]

        if nature in ("vide", "epsilon", "symbole"):
            return arbre

        if nature == "union":
            gauche = ConversionMixin._simplifier_regex_brz(arbre[1])
            droite = ConversionMixin._simplifier_regex_brz(arbre[2])

            if gauche[0] == "vide":
                return droite
            if droite[0] == "vide":
                return gauche
            if gauche == droite:
                return gauche

            return ("union", gauche, droite)

        if nature == "concat":
            gauche = ConversionMixin._simplifier_regex_brz(arbre[1])
            droite = ConversionMixin._simplifier_regex_brz(arbre[2])

            if gauche[0] == "vide" or droite[0] == "vide":
                return ("vide",)
            if gauche[0] == "epsilon":
                return droite
            if droite[0] == "epsilon":
                return gauche

            return ("concat", gauche, droite)

        if nature == "star":
            enfant = ConversionMixin._simplifier_regex_brz(arbre[1])

            if enfant[0] in ("vide", "epsilon"):
                return ("epsilon",)
            if enfant[0] == "star":
                return enfant

            return ("star", enfant)

        raise ValueError("Type d'expression inconnue.")

    @staticmethod
    def _derivee_arbre_regex_brz(arbre, symbole):
        """Calcule récursivement la dérivée de l'arbre syntaxique."""
        nature = arbre[0]

        if nature in ("vide", "epsilon"):
            return ("vide",)

        if nature == "symbole":
            if arbre[1] == symbole:
                return ("epsilon",)
            return ("vide",)

        if nature == "union":
            gauche = ConversionMixin._derivee_arbre_regex_brz(
                arbre[1], symbole
            )
            droite = ConversionMixin._derivee_arbre_regex_brz(
                arbre[2], symbole
            )
            return ("union", gauche, droite)

        if nature == "concat":
            gauche = arbre[1]
            droite = arbre[2]
            derivee_gauche = ConversionMixin._derivee_arbre_regex_brz(
                gauche, symbole
            )
            resultat = ("concat", derivee_gauche, droite)

            if ConversionMixin._nullable_regex_brz(gauche):
                derivee_droite = ConversionMixin._derivee_arbre_regex_brz(
                    droite, symbole
                )
                resultat = ("union", resultat, derivee_droite)

            return resultat

        if nature == "star":
            derivee_enfant = ConversionMixin._derivee_arbre_regex_brz(
                arbre[1], symbole
            )
            return ("concat", derivee_enfant, arbre)

        raise ValueError("Type d'expression inconnue.")

    @staticmethod
    def _arbre_vers_regex_brz(arbre):
        """Convertit un arbre syntaxique en expression régulière."""
        nature = arbre[0]

        if nature == "vide":
            return "∅"

        if nature == "epsilon":
            return "ε"

        if nature == "symbole":
            symbole = arbre[1]
            if symbole in {"|", "*", "(", ")", "\\"}:
                return "\\" + symbole
            return symbole

        if nature == "union":
            gauche = ConversionMixin._arbre_vers_regex_brz(arbre[1])
            droite = ConversionMixin._arbre_vers_regex_brz(arbre[2])
            return f"({gauche}|{droite})"

        if nature == "concat":
            gauche = ConversionMixin._arbre_vers_regex_brz(arbre[1])
            droite = ConversionMixin._arbre_vers_regex_brz(arbre[2])
            return gauche + droite

        if nature == "star":
            enfant_arbre = arbre[1]
            enfant = ConversionMixin._arbre_vers_regex_brz(enfant_arbre)

            if enfant_arbre[0] in ("symbole", "union", "star"):
                return f"{enfant}*"

            return f"({enfant})*"

        raise ValueError("Type d'expression inconnue.")

    @staticmethod
    def derivee_regex_brz(regex: str, symbole: str) -> str:
        """
        Calcule la dérivée de Brzozowski d'une expression régulière.

        Supports : union, concaténation, étoile, parenthèses,
        epsilon et langage vide.
        """
        if not isinstance(symbole, str) or len(symbole) != 1:
            raise ValueError("Le symbole doit être un caractère.")

        arbre = ConversionMixin._parser_regex_brz(regex)
        derivee = ConversionMixin._derivee_arbre_regex_brz(arbre, symbole)
        derivee = ConversionMixin._simplifier_regex_brz(derivee)

        return ConversionMixin._arbre_vers_regex_brz(derivee)
    @staticmethod
    def derivee_regex_brz(regex: str, symbole: str) -> str:
        """
        Calcule la dérivée de Brzozowski d'une expression régulière.
        """
        if not isinstance(symbole, str) or len(symbole) != 1:
            raise ValueError("Le symbole doit être un caractère.")

        arbre = ConversionMixin._parser_regex_brz(regex)

        derivee = ConversionMixin._derivee_arbre_regex_brz(
            arbre, symbole
        )

        derivee = ConversionMixin._simplifier_regex_brz(derivee)

        return ConversionMixin._arbre_vers_regex_brz(derivee)
    def derivee_brz(self, symbole: str) -> NFA:
        """
        Calcule la dérivée de Brzozowski de l'automate par un symbole.

        La dérivée par a reconnaît les mots w tels que aw appartient
        au langage reconnu par l'automate.

        Parameters
        ----------
        symbole : str
            Symbole par lequel dériver le langage.

        Returns
        -------
        NFA
            Automate reconnaissant la dérivée du langage.

        Complexity
        ----------
        O(|Q| + |E|), où Q est l'ensemble des états et E
        l'ensemble des transitions.
        """
        if not isinstance(self, NFA):
            raise TypeError("La dérivée nécessite un NFA.")

        if symbole not in self.input_symbols:
            raise ValueError("Le symbole doit appartenir à l'alphabet.")

        # Fermeture epsilon de l'état initial
        fermeture = self.epsilon_closure(
            frozenset({self.initial_state})
        )

        # États atteints après lecture du symbole
        atteints = set()

        for etat in fermeture:
            destinations = self.transitions.get(etat, {}).get(symbole, set())
            if not isinstance(destinations, (set, frozenset)):
                destinations = {destinations}

            atteints.update(destinations)

        # Fermeture epsilon des états atteints
        initiaux_derives = self.epsilon_closure(frozenset(atteints))

        nouvel_initial = ("__derivee_brz__", id(self))

        transitions = {
            etat: {
                symbole_transition: (
                    set(destinations)
                    if isinstance(destinations, (set, frozenset))
                    else {destinations}
                )
                for symbole_transition, destinations
                in transitions_etat.items()
            }
            for etat, transitions_etat in self.transitions.items()
        }

        transitions[nouvel_initial] = {
            "": set(initiaux_derives)
        } if initiaux_derives else {}

        return NFA(
            states=set(self.states) | {nouvel_initial},
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=nouvel_initial,
            final_states=set(self.final_states),
        )
