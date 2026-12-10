from collections import deque
class AnalyseMixin:
    """Algorithmes d'analyse applicables aux automates finis."""
    # ---------------------------------------------------------
    # OUTILS INTERNES
    # ---------------------------------------------------------
    def _voisins(self, etat):
        """Renvoie les états atteints en une seule transition depuis un état."""
        voisins = set()
        for destinations in self.transitions.get(etat, {}).values():
            if isinstance(destinations, (set, frozenset)):
                voisins.update(destinations)
            else:
                voisins.add(destinations)
        return voisins
    def _predecesseurs(self):
        """Construit un dictionnaire qui associe à chaque état ses prédécesseurs."""
        resultat = {etat: set() for etat in self.states}
        for etat, transitions in self.transitions.items():
            for destinations in transitions.values():
                if isinstance(destinations, (set, frozenset)):
                    for destination in destinations:
                        resultat[destination].add(etat)
                else:
                    resultat[destinations].add(etat)
        return resultat
    def _construire_automate(
        self, states, transitions, initial_state, final_states
    ):
        """Construit un nouvel automate avec les états et transitions fournis."""
        from automata.fa.dfa import DFA
        from automata.fa.nfa import NFA
        if isinstance(self, DFA):
            return type(self)(
                states=set(states),
                input_symbols=set(self.input_symbols),
                transitions=transitions,
                initial_state=initial_state,
                final_states=set(final_states),
                allow_partial=True,
            )
        if isinstance(self, NFA):
            return type(self)(
                states=set(states),
                input_symbols=set(self.input_symbols),
                transitions=transitions,
                initial_state=initial_state,
                final_states=set(final_states),
            )
        raise TypeError("Type d'automate non pris en charge.")
    # ---------------------------------------------------------
    # 1. PARCOURS DFS ET BFS
    # ---------------------------------------------------------
    def dfs(self, depart=None):
        """Parcourt l'automate en profondeur à partir de l'état donné."""
        if depart is None:
            depart = self.initial_state
        if depart not in self.states:
            raise ValueError("L'état de départ n'appartient pas à l'automate.")
        visites = set()
        pile = [depart]
        ordre = []
        while pile:
            etat = pile.pop()
            if etat in visites:
                continue
            visites.add(etat)
            ordre.append(etat)
            for voisin in self._voisins(etat):
                if voisin not in visites:
                    pile.append(voisin)
        return ordre
    def dfs_recursif(self, depart=None):
        """Parcourt récursivement l'automate en profondeur."""
        if depart is None:
            depart = self.initial_state
        if depart not in self.states:
            raise ValueError("L'état de départ n'appartient pas à l'automate.")
        visites = set()
        ordre = []
        def visiter(etat):
            if etat in visites:
                return
            visites.add(etat)
            ordre.append(etat)
            for voisin in self._voisins(etat):
                visiter(voisin)
        visiter(depart)
        return ordre
    def bfs(self, depart=None):
        """Parcourt l'automate en largeur à partir de l'état donné."""
        if depart is None:
            depart = self.initial_state
        if depart not in self.states:
            raise ValueError("L'état de départ n'appartient pas à l'automate.")
        visites = {depart}
        file = deque([depart])
        ordre = []
        while file:
            etat = file.popleft()
            ordre.append(etat)
            for voisin in self._voisins(etat):
                if voisin not in visites:
                    visites.add(voisin)
                    file.append(voisin)
        return ordre
    # ---------------------------------------------------------
    # 2. ACCESSIBILITE ET COACCESSIBILITE
    # ---------------------------------------------------------
    def etats_accessibles(self):
        """Renvoie les états accessibles depuis l'état initial."""
        return set(self.bfs())
    def est_accessible(self, etat):
        """Teste si un état est accessible depuis l'état initial."""
        return etat in self.etats_accessibles()
    def etats_coaccessibles(self):
        """Renvoie les états qui permettent d'atteindre au moins un état final."""
        inverse = self._predecesseurs()
        visites = set(self.final_states)
        file = deque(self.final_states)
        while file:
            etat = file.popleft()
            for precedent in inverse[etat]:
                if precedent not in visites:
                    visites.add(precedent)
                    file.append(precedent)
        return visites
    def est_coaccessible(self, etat):
        """Teste si un état permet d'atteindre un état final."""
        return etat in self.etats_coaccessibles()
    def etats_utiles(self):
        """Renvoie les états accessibles et coaccessibles."""
        return self.etats_accessibles() & self.etats_coaccessibles()
    def est_emonde(self):
        """Indique si tous les états de l'automate sont utiles."""
        return self.etats_utiles() == set(self.states)
    def trim(self):
        """Construit un automate émondé sans modifier l'original."""
        utiles = self.etats_utiles()
        # Un DFA doit conserver un état initial, même si le langage est vide.
        if not utiles:
            utiles = {self.initial_state}
        transitions = {}
        for etat in utiles:
            transitions[etat] = {}
            for symbole, destinations in self.transitions.get(etat, {}).items():
                if isinstance(destinations, (set, frozenset)):
                    nouvelles = set(destinations) & utiles
                    if nouvelles:
                        transitions[etat][symbole] = frozenset(nouvelles)
                elif destinations in utiles:
                    transitions[etat][symbole] = destinations
        finaux = set(self.final_states) & utiles
        return self._construire_automate(
            utiles, transitions, self.initial_state, finaux
        )

    def sous_automate_induit(self, etats):
        """
        Extrait le sous-automate induit par un ensemble d'états.

        Seuls les états sélectionnés et les transitions entre ces états
        sont conservés. L'automate original n'est pas modifié.
        """
        etats = set(etats)

        if not etats:
            raise ValueError("L'ensemble des états ne peut pas être vide.")

        if not etats <= set(self.states):
            raise ValueError("Certains états n'appartiennent pas à l'automate.")

        if self.initial_state not in etats:
            raise ValueError("L'état initial doit être conservé.")

        transitions = {}

        for etat in etats:
            transitions[etat] = {}

            for symbole, destinations in self.transitions.get(etat, {}).items():

                if isinstance(destinations, (set, frozenset)):
                    nouvelles = set(destinations) & etats

                    if nouvelles:
                        transitions[etat][symbole] = frozenset(nouvelles)

                elif destinations in etats:
                    transitions[etat][symbole] = destinations

        finaux = set(self.final_states) & etats

        return self._construire_automate(
            etats,
            transitions,
            self.initial_state,
            finaux
        )

    # ---------------------------------------------------------
    # 3. ETATS ATTEIGNABLES ET PREDECESSEURS
    # ---------------------------------------------------------
    def etats_atteignables_depuis(self, depart):
        """Renvoie les états atteignables depuis un état donné."""
        return set(self.bfs(depart))
    def predecesseurs(self, etat):
        """Renvoie les prédécesseurs directs d'un état."""
        return self._predecesseurs().get(etat, set())
    # ---------------------------------------------------------
    # 4. COMPOSANTES FORTEMENT CONNEXES
    # ---------------------------------------------------------
    def composantes_fortement_connexes(self):
        """Regroupe les états qui peuvent tous s'atteindre entre eux."""
        index = 0
        indices = {}
        bas = {}
        pile = []
        dans_pile = set()
        composantes = []
        def visiter(etat):
            nonlocal index
            indices[etat] = index
            bas[etat] = index
            index += 1
            pile.append(etat)
            dans_pile.add(etat)
            for voisin in self._voisins(etat):
                if voisin not in indices:
                    visiter(voisin)
                    bas[etat] = min(bas[etat], bas[voisin])
                elif voisin in dans_pile:
                    bas[etat] = min(bas[etat], indices[voisin])
            if bas[etat] == indices[etat]:
                composante = set()
                while True:
                    sommet = pile.pop()
                    dans_pile.remove(sommet)
                    composante.add(sommet)
                    if sommet == etat:
                        break
                composantes.append(composante)
        for etat in self.states:
            if etat not in indices:
                visiter(etat)
        return composantes
    # ---------------------------------------------------------
    # 5. DETECTION DE CYCLES
    # ---------------------------------------------------------
    def contient_cycle(self):
        """Teste l'existence d'un cycle dans le graphe de l'automate."""
        visites = set()
        pile_active = set()
        def visiter(etat):
            visites.add(etat)
            pile_active.add(etat)
            for voisin in self._voisins(etat):
                if voisin not in visites:
                    if visiter(voisin):
                        return True
                elif voisin in pile_active:
                    return True
            pile_active.remove(etat)
            return False
        for etat in self.states:
            if etat not in visites and visiter(etat):
                return True
        return False
    def contient_cycle_depuis(self, depart):
        """Teste l'existence d'un cycle atteignable depuis un état donné."""
        if depart not in self.states:
            raise ValueError("L'état de départ n'appartient pas à l'automate.")
        visites = set()
        pile_active = set()
        def visiter(etat):
            visites.add(etat)
            pile_active.add(etat)
            for voisin in self._voisins(etat):
                if voisin not in visites:
                    if visiter(voisin):
                        return True
                elif voisin in pile_active:
                    return True
            pile_active.remove(etat)
            return False
        return visiter(depart)
    # ---------------------------------------------------------
    # 6. PROBLEMES DE LANGAGE
    # ---------------------------------------------------------
    def langage_vide(self):
        """Indique si le langage reconnu est vide."""
        return not bool(self.etats_accessibles() & set(self.final_states))
    def langage_infini(self):
        """
        Indique si le langage reconnu est infini.
        Il faut un cycle accessible et coaccessible contenant au moins
        une transition qui consomme un symbole. Les cycles epsilon seuls
        ne rendent pas le langage infini.
        """
        utiles = self.etats_utiles()
        if not utiles:
            return False
        # On calcule les composantes fortement connexes du sous-graphe utile.
        # Un cycle productif existe si une transition non-epsilon reste
        # à l'intérieur d'une même composante fortement connexe.
        composantes = []
        index = 0
        indices = {}
        bas = {}
        pile = []
        dans_pile = set()
        def visiter(etat):
            nonlocal index
            indices[etat] = index
            bas[etat] = index
            index += 1
            pile.append(etat)
            dans_pile.add(etat)
            for voisin in self._voisins(etat) & utiles:
                if voisin not in indices:
                    visiter(voisin)
                    bas[etat] = min(bas[etat], bas[voisin])
                elif voisin in dans_pile:
                    bas[etat] = min(bas[etat], indices[voisin])
            if bas[etat] == indices[etat]:
                composante = set()
                while True:
                    sommet = pile.pop()
                    dans_pile.remove(sommet)
                    composante.add(sommet)
                    if sommet == etat:
                        break
                composantes.append(composante)
        for etat in utiles:
            if etat not in indices:
                visiter(etat)
        for composante in composantes:
            for etat in composante:
                for symbole, destinations in self.transitions.get(etat, {}).items():
                    if symbole == "":
                        continue
                    if isinstance(destinations, (set, frozenset)):
                        destinations = set(destinations)
                    else:
                        destinations = {destinations}
                    if destinations & composante:
                        return True

        return False

    def langage_universel(self):
        """Teste si le langage reconnu par un DFA est universel."""
        from automata.fa.dfa import DFA

        if not isinstance(self, DFA):
            raise TypeError("Le test d'universalité nécessite un DFA.")

        automate_complementaire = self.complement()
        return automate_complementaire.isempty()
    # ---------------------------------------------------------
    # 7. RECONNAISSANCE ET TRACE
    # ---------------------------------------------------------
    def reconnait_mot(self, mot):
        """Teste si l'automate reconnaît un mot."""
        return self.accepts_input(mot)
    def trace_mot(self, mot):
        """Renvoie les étapes suivies par l'automate pendant la lecture du mot."""
        return list(self.read_input_stepwise(mot))
    # ---------------------------------------------------------
    # 8. DETERMINISME ET COMPLETUDE
    # ---------------------------------------------------------
    def est_deterministe(self):
        """
        Teste si l'automate est déterministe.
        Un NFA comportant une transition epsilon ou plusieurs destinations
        pour un même couple (état, symbole) n'est pas déterministe.
        """
        for transitions in self.transitions.values():
            for symbole, destinations in transitions.items():
                if symbole == "":
                    return False
                if isinstance(destinations, (set, frozenset)):
                    if len(destinations) > 1:
                        return False
        return True
    def est_complet(self):
        """Vérifie que chaque état possède une transition pour chaque symbole."""
        from automata.fa.dfa import DFA
        if not isinstance(self, DFA):
            raise TypeError("La complétude est définie ici pour un DFA.")
        for etat in self.states:
            transitions = self.transitions.get(etat, {})
            for symbole in self.input_symbols:
                if symbole not in transitions:
                    return False
        return True
    def completer(self):
        """Renvoie une version complète du DFA."""
        from automata.fa.dfa import DFA
        if not isinstance(self, DFA):
            raise TypeError("La complétion nécessite un DFA.")
        return self.to_complete()
    def complementaire(self):
        """Renvoie le complément du langage reconnu par le DFA."""
        from automata.fa.dfa import DFA
        if not isinstance(self, DFA):
            raise TypeError("Le complément nécessite un DFA.")
        return self.complement()
    # ---------------------------------------------------------
    # 9. OPERATIONS SUR LES DFA
    # ---------------------------------------------------------
    def produit(self, autre):
        """
        Construit le produit synchronisé de deux DFA.
        Les états sont des couples (état_de_self, état_de_autre).
        Les états finaux sont les couples dont les deux composantes sont
        finales : le langage reconnu est donc l'intersection des langages.
        Seuls les couples atteignables sont construits.
        """
        from automata.fa.dfa import DFA
        if not isinstance(self, DFA) or not isinstance(autre, DFA):
            raise TypeError("Le produit nécessite deux DFA.")
        if set(self.input_symbols) != set(autre.input_symbols):
            raise ValueError("Les deux DFA doivent avoir le même alphabet.")
        alphabet = set(self.input_symbols)
        initial = (self.initial_state, autre.initial_state)
        etats = {initial}
        transitions = {}
        finaux = set()
        file = deque([initial])
        while file:
            paire = file.popleft()
            etat1, etat2 = paire
            transitions[paire] = {}
            if etat1 in self.final_states and etat2 in autre.final_states:
                finaux.add(paire)
            for symbole in alphabet:
                dest1 = self.transitions.get(etat1, {}).get(symbole)
                dest2 = autre.transitions.get(etat2, {}).get(symbole)
                # Les DFA partiels sont complétés implicitement par un puits.
                # Pour garder le produit partiel, une transition absente
                # dans l'un des deux automates rend la transition absente.
                if dest1 is None or dest2 is None:
                    continue
                destination = (dest1, dest2)
                transitions[paire][symbole] = destination
                if destination not in etats:
                    etats.add(destination)
                    file.append(destination)
        return DFA(
            states=etats,
            input_symbols=alphabet,
            transitions=transitions,
            initial_state=initial,
            final_states=finaux,
            allow_partial=True,
        )
    def inclusion(self, autre):
        """Teste si le langage de self est inclus dans celui de autre."""
        from automata.fa.dfa import DFA
        if not isinstance(self, DFA) or not isinstance(autre, DFA):
            raise TypeError("L'inclusion nécessite deux DFA.")
        return self.issubset(autre)
    def egalite_langages(self, autre):
        """Teste l'égalité des langages de deux DFA."""
        return self.inclusion(autre) and autre.inclusion(self)
    def isomorphe(self, autre):
        """
        Teste l'isomorphisme de deux DFA, y compris leurs états inaccessibles.

        L'isomorphisme préserve l'état initial, les états finaux et les
        transitions pour chaque symbole.
        """
        from automata.fa.dfa import DFA

        if not isinstance(self, DFA) or not isinstance(autre, DFA):
            raise TypeError("L'isomorphisme nécessite deux DFA.")

        if set(self.input_symbols) != set(autre.input_symbols):
            return False
        if len(self.states) != len(autre.states):
            return False

        # Une bijection doit préserver le caractère final des états.
        if len(self.final_states) != len(autre.final_states):
            return False
        if ((self.initial_state in self.final_states)
                != (autre.initial_state in autre.final_states)):
            return False

        correspondance = {self.initial_state: autre.initial_state}
        inverse = {autre.initial_state: self.initial_state}

        def compatible(etat1, etat2):
            if ((etat1 in self.final_states)
                    != (etat2 in autre.final_states)):
                return False

            for deja1, deja2 in correspondance.items():
                for symbole in self.input_symbols:
                    dest1 = self.transitions.get(deja1, {}).get(symbole)
                    dest2 = autre.transitions.get(deja2, {}).get(symbole)

                    if dest1 is None or dest2 is None:
                        if dest1 is not dest2:
                            return False
                        continue

                    if dest1 == etat1 and dest2 != etat2:
                        return False
                    if dest2 == etat2 and dest1 != etat1:
                        return False

                    if dest1 in correspondance and correspondance[dest1] != dest2:
                        return False
                    if dest2 in inverse and inverse[dest2] != dest1:
                        return False

            return True

        def rechercher():
            if len(correspondance) == len(self.states):
                return True

            non_apparies = [
                etat for etat in self.states if etat not in correspondance
            ]

            # Choisit d'abord l'état ayant le moins de candidats possibles.
            etat1 = min(
                non_apparies,
                key=lambda etat: sum(
                    1 for candidat in autre.states
                    if candidat not in inverse
                    and compatible(etat, candidat)
                ),
            )

            for etat2 in autre.states:
                if etat2 in inverse or not compatible(etat1, etat2):
                    continue

                correspondance[etat1] = etat2
                inverse[etat2] = etat1

                # Vérifie aussi les transitions sortantes du nouvel appariement.
                if (all(
                    compatible(a, b)
                    for a, b in correspondance.items()
                ) and rechercher()):
                    return True

                del correspondance[etat1]
                del inverse[etat2]

            return False

        return rechercher()

    # ---------------------------------------------------------
    # 10. LANGAGES PREFIXES CLOS
    # ---------------------------------------------------------
    def est_prefixe_clos(self):
        """Teste si tous les états utiles sont finaux."""
        return self.etats_utiles() <= set(self.final_states)

    def plus_grand_sous_langage_prefixe_clos(self):
        """
        Construit un DFA reconnaissant le plus grand sous-langage
        préfixe clos du langage initial.

        Seuls les états finaux accessibles en restant dans des états
        finaux sont conservés.
        """
        from automata.fa.dfa import DFA

        if not isinstance(self, DFA):
            raise TypeError(
                "Cette opération nécessite un DFA."
            )

        # Si l'état initial n'est pas final, aucun mot ne peut appartenir
        # à un sous-langage préfixe clos non vide.
        if self.initial_state not in self.final_states:
            return self._construire_automate(
                {self.initial_state},
                {self.initial_state: {}},
                self.initial_state,
                set()
            )

        etats_finaux = set(self.final_states)
        visites = {self.initial_state}
        file = deque([self.initial_state])
        transitions = {}

        while file:
            etat = file.popleft()
            transitions[etat] = {}

            for symbole, destination in self.transitions.get(etat, {}).items():

                if destination in etats_finaux:
                    transitions[etat][symbole] = destination

                    if destination not in visites:
                        visites.add(destination)
                        file.append(destination)

        return self._construire_automate(
            visites,
            transitions,
            self.initial_state,
            visites
        )

    # ---------------------------------------------------------
    # 11. ETATS DISTINGUABLES ET MINIMISATION
    # ---------------------------------------------------------
    def etats_distinguables(self):
        """Renvoie les paires d'états qui peuvent être distinguées par un mot."""
        from automata.fa.dfa import DFA
        if not isinstance(self, DFA):
            raise TypeError("La distinction nécessite un DFA.")
        # Un DFA partiel est interprété comme un DFA complet muni d'un
        # état puits implicite, non final, qui boucle sur chaque symbole.
        puits = object()
        etats = list(self.states) + [puits]
        distinguables = set()
        def destination(etat, symbole):
            if etat is puits:
                return puits
            resultat = self.transitions.get(etat, {}).get(symbole)
            return puits if resultat is None else resultat
        for i, p in enumerate(etats):
            for q in etats[i + 1:]:
                p_final = p is not puits and p in self.final_states
                q_final = q is not puits and q in self.final_states
                if p_final != q_final:
                    distinguables.add(frozenset((p, q)))
        changement = True
        while changement:
            changement = False
            for i, p in enumerate(etats):
                for q in etats[i + 1:]:
                    paire = frozenset((p, q))
                    if paire in distinguables:
                        continue
                    for symbole in self.input_symbols:
                        dp = destination(p, symbole)
                        dq = destination(q, symbole)
                        if (dp != dq
                                and frozenset((dp, dq)) in distinguables):
                            distinguables.add(paire)
                            changement = True
                            break
        # On ne renvoie que les paires constituées de véritables états.
        return {
            paire for paire in distinguables
            if puits not in paire
        }
    def classes_equivalence(self):
        """Calcule les classes d'équivalence des états du DFA."""
        distinguables = self.etats_distinguables()
        classes = []
        non_classes = set()
        for etat in self.states:
            if etat in non_classes:
                continue
            classe = {
                autre for autre in self.states
                if autre == etat
                or frozenset((etat, autre)) not in distinguables
            }
            classes.append(classe)
            non_classes.update(classe)
        return classes
    def est_minimal(self):
        """
        Teste si le DFA est minimal : tous ses états sont accessibles et
        deux états distincts quelconques sont distinguables.
        """
        from automata.fa.dfa import DFA
        if not isinstance(self, DFA):
            raise TypeError("La minimalité nécessite un DFA.")
        nombre_etats = len(self.states)
        nombre_paires = nombre_etats * (nombre_etats - 1) // 2
        return (
            self.etats_accessibles() == set(self.states)
            and len(self.etats_distinguables()) == nombre_paires
        )
    def minifier(self):
        """Renvoie un DFA minimal sans modifier l'automate original."""
        from automata.fa.dfa import DFA
        if not isinstance(self, DFA):
            raise TypeError("La minimisation nécessite un DFA.")
        return self.minify()
    
    # ---------------------------------------------------------
    # 12. QUOTIENTS
    # ---------------------------------------------------------
    def _automate_mot(self, mot):
        """Construit un automate qui reconnaît seulement le mot donné."""
        from automata.fa.nfa import NFA

        if not isinstance(mot, str):
            raise TypeError("Le mot doit être une chaîne de caractères.")

        if not set(mot).issubset(self.input_symbols):
            raise ValueError("Le mot contient un symbole absent de l'alphabet.")

        etats = [("mot", i) for i in range(len(mot) + 1)]
        transitions = {}

        for i, symbole in enumerate(mot):
            transitions[etats[i]] = {
                symbole: {etats[i + 1]}
            }

        return NFA(
            states=set(etats),
            input_symbols=set(self.input_symbols),
            transitions=transitions,
            initial_state=etats[0],
            final_states={etats[-1]}
        )

    def quotient_gauche(self, mot):
        """Calcule le quotient à gauche du langage par un mot."""
        from automata.fa.nfa import NFA

        if not isinstance(self, NFA):
            raise TypeError("Le quotient gauche nécessite un NFA.")

        automate_mot = self._automate_mot(mot)
        return self.left_quotient(automate_mot)

    def quotient_droit(self, mot):
        """Calcule le quotient à droite du langage par un mot."""
        from automata.fa.nfa import NFA

        if not isinstance(self, NFA):
            raise TypeError("Le quotient droit nécessite un NFA.")

        automate_mot = self._automate_mot(mot)
        return self.right_quotient(automate_mot)

    # ---------------------------------------------------------
    # OPERATIONS SUR LES LANGAGES
    # ---------------------------------------------------------

    def union(self, autre):
        """
        Construit l'union des langages de deux automates.

        Returns
        -------
        NFA
            Automate reconnaissant L(self) ∪ L(autre).
        """
        from automata.fa.nfa import NFA

        if not isinstance(self, NFA) or not isinstance(autre, NFA):
            raise TypeError("L'union nécessite deux NFA.")

        if self.input_symbols != autre.input_symbols:
            raise ValueError("Les alphabets doivent être identiques.")

        return NFA.union(self, autre)
    
    def intersection(self, autre):
        """
        Construit l'intersection des langages de deux DFA.

        Returns
        -------
        DFA
            Automate reconnaissant L(self) ∩ L(autre).
        """
        from automata.fa.dfa import DFA

        if not isinstance(self, DFA) or not isinstance(autre, DFA):
            raise TypeError("L'intersection nécessite deux DFA.")

        if self.input_symbols != autre.input_symbols:
            raise ValueError("Les alphabets doivent être identiques.")

        return DFA.intersection(self, autre)        

    def difference(self, autre):
        """
        Construit la différence de deux langages reconnus par des DFA.

        Returns
        -------
        DFA
            Automate reconnaissant L(self) \\ L(autre).
        """
        from automata.fa.dfa import DFA

        if not isinstance(self, DFA) or not isinstance(autre, DFA):
            raise TypeError("La différence nécessite deux DFA.")

        if self.input_symbols != autre.input_symbols:
            raise ValueError("Les alphabets doivent être identiques.")

        return DFA.difference(self, autre)

    def concatenation(self, autre):
        """
        Construit la concaténation de deux langages.

        Returns
        -------
        NFA
            Automate reconnaissant L(self)L(autre).
        """
        from automata.fa.nfa import NFA

        if not isinstance(self, NFA) or not isinstance(autre, NFA):
            raise TypeError("La concaténation nécessite deux NFA.")

        if self.input_symbols != autre.input_symbols:
            raise ValueError("Les alphabets doivent être identiques.")

        return NFA.concatenate(self, autre)

    def etoile_kleene(self):
        """
        Construit l'étoile de Kleene du langage.

        Returns
        -------
        NFA
            Automate reconnaissant L(self)*.
        """
        from automata.fa.nfa import NFA

        if not isinstance(self, NFA):
            raise TypeError("L'étoile de Kleene nécessite un NFA.")

        return NFA.kleene_star(self)
