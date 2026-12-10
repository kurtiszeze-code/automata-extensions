
import pytest

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

from automata_extensions.fa.mixins.analyse import AnalyseMixin


class AutomateDFA(DFA, AnalyseMixin):
    pass


class AutomateNFA(NFA, AnalyseMixin):
    pass


@pytest.fixture
def automate_dfa():
    return AutomateDFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"b": "q2"},
            "q2": {"a": "q1"},
            "q3": {"a": "q3"},
        },
        initial_state="q0",
        final_states={"q2"},
        allow_partial=True,
    )


@pytest.fixture
def automate_nfa():
    return AutomateNFA(
        states={"q0", "q1", "q2", "q3"},
        input_symbols={"a", "b", "c"},
        transitions={
            "q0": {"a": {"q1"}},
            "q1": {
                "b": {"q2"},
                "c": {"q3"},
            },
        },
        initial_state="q0",
        final_states={"q2", "q3"},
    )


# ---------------------------------------------------------
# PARCOURS ET ACCESSIBILITE
# ---------------------------------------------------------

def test_dfs(automate_dfa):
    assert set(automate_dfa.dfs()) == {"q0", "q1", "q2"}


def test_bfs(automate_dfa):
    assert set(automate_dfa.bfs()) == {"q0", "q1", "q2"}


def test_etats_accessibles(automate_dfa):
    assert automate_dfa.etats_accessibles() == {"q0", "q1", "q2"}


def test_etats_coaccessibles(automate_dfa):
    assert automate_dfa.etats_coaccessibles() == {"q0", "q1", "q2"}


def test_etats_utiles(automate_dfa):
    assert automate_dfa.etats_utiles() == {"q0", "q1", "q2"}


def test_etats_inutiles(automate_dfa):
    assert "q3" not in automate_dfa.etats_utiles()


# ---------------------------------------------------------
# PROBLEMES DE LANGAGE
# ---------------------------------------------------------

def test_langage_vide(automate_dfa):
    assert automate_dfa.langage_vide() is False


def test_langage_infini(automate_dfa):
    assert automate_dfa.langage_infini() is True


def test_reconnait_mot(automate_dfa):
    assert automate_dfa.reconnait_mot("ab") is True
    assert automate_dfa.reconnait_mot("aba") is False


# ---------------------------------------------------------
# QUOTIENT A GAUCHE
# ---------------------------------------------------------

def test_quotient_gauche(automate_nfa):
    resultat = automate_nfa.quotient_gauche("a")

    assert resultat.accepts_input("b")
    assert resultat.accepts_input("c")
    assert not resultat.accepts_input("a")


# ---------------------------------------------------------
# QUOTIENT A DROITE
# ---------------------------------------------------------

def test_quotient_droit(automate_nfa):
    resultat = automate_nfa.quotient_droit("b")

    assert resultat.accepts_input("a")
    assert not resultat.accepts_input("b")


# ---------------------------------------------------------
# CAS PARTICULIER : MOT VIDE
# ---------------------------------------------------------

def test_quotients_mot_vide(automate_nfa):
    gauche = automate_nfa.quotient_gauche("")
    droite = automate_nfa.quotient_droit("")

    for mot in ("", "ab", "ac", "a", "b"):
        assert gauche.accepts_input(mot) == automate_nfa.accepts_input(mot)
        assert droite.accepts_input(mot) == automate_nfa.accepts_input(mot)


# ---------------------------------------------------------
# VALIDATION DES ENTREES
# ---------------------------------------------------------

def test_quotient_mot_invalide(automate_nfa):
    with pytest.raises(ValueError):
        automate_nfa.quotient_gauche("z")


def test_quotient_type_invalide(automate_nfa):
    with pytest.raises(TypeError):
        automate_nfa.quotient_gauche(123)


# =========================================================
# TESTS COMPLEMENTAIRES DE ANALYSEMIXIN
# =========================================================

def test_dfs_recursif(automate_dfa):
    assert set(automate_dfa.dfs_recursif()) == {"q0", "q1", "q2"}


def test_est_accessible(automate_dfa):
    assert automate_dfa.est_accessible("q1")
    assert not automate_dfa.est_accessible("q3")


def test_est_coaccessible(automate_dfa):
    assert automate_dfa.est_coaccessible("q0")
    assert not automate_dfa.est_coaccessible("q3")


def test_est_emonde(automate_dfa):
    assert not automate_dfa.est_emonde()


def test_trim(automate_dfa):
    resultat = automate_dfa.trim()

    assert resultat.states == {"q0", "q1", "q2"}
    assert resultat.final_states == {"q2"}
    assert automate_dfa.states == {"q0", "q1", "q2", "q3"}


def test_predecesseurs(automate_dfa):
    assert automate_dfa.predecesseurs("q1") == {"q0", "q2"}


def test_composantes_fortement_connexes(automate_dfa):
    composantes = automate_dfa.composantes_fortement_connexes()

    assert {"q1", "q2"} in composantes
    assert {"q0"} in composantes
    assert {"q3"} in composantes


def test_contient_cycle(automate_dfa):
    assert automate_dfa.contient_cycle()


def test_contient_cycle_depuis(automate_dfa):
    assert automate_dfa.contient_cycle_depuis("q0")
    assert automate_dfa.contient_cycle_depuis("q3")


def test_trace_mot(automate_dfa):
    trace = automate_dfa.trace_mot("ab")

    assert len(trace) > 0


def test_est_deterministe(automate_dfa):
    assert automate_dfa.est_deterministe()


def test_est_deterministe_nfa():
    automate = AutomateNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": {"q1", "q2"}}
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert not automate.est_deterministe()


def test_est_complet(automate_dfa):
    assert not automate_dfa.est_complet()


def test_completer(automate_dfa):
    resultat = automate_dfa.completer()

    assert resultat.est_complet()
    assert automate_dfa.est_complet() is False


def test_complementaire(automate_dfa):
    resultat = automate_dfa.complementaire()

    assert resultat.accepts_input("a")
    assert not resultat.accepts_input("ab")


def test_produit(automate_dfa):
    resultat = automate_dfa.produit(automate_dfa)

    assert resultat.accepts_input("ab")
    assert not resultat.accepts_input("a")

def test_intersection(automate_dfa):
    resultat = automate_dfa.intersection(automate_dfa)

    assert resultat.accepts_input("ab")
    assert not resultat.accepts_input("a")
    
def test_inclusion(automate_dfa):
    assert automate_dfa.inclusion(automate_dfa)


def test_egalite_langages(automate_dfa):
    assert automate_dfa.egalite_langages(automate_dfa)


def test_isomorphe(automate_dfa):
    autre = AutomateDFA(
        states={"x", "y", "z", "w"},
        input_symbols={"a", "b"},
        transitions={
            "x": {"a": "y"},
            "y": {"b": "z"},
            "z": {"a": "y"},
            "w": {"a": "w"},
        },
        initial_state="x",
        final_states={"z"},
        allow_partial=True,
    )

    assert automate_dfa.isomorphe(autre)


def test_est_prefixe_clos():
    automate = AutomateDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )

    assert automate.est_prefixe_clos()


def test_etats_distinguables():
    automate = AutomateDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert frozenset({"q0", "q1"}) in automate.etats_distinguables()


def test_classes_equivalence():
    automate = AutomateDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    classes = automate.classes_equivalence()

    assert len(classes) == 2


def test_est_minimal():
    automate = AutomateDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    assert automate.est_minimal()


def test_minifier(automate_dfa):
    resultat = automate_dfa.minifier()

    assert resultat.accepts_input("ab") == automate_dfa.accepts_input("ab")
    assert resultat.accepts_input("a") == automate_dfa.accepts_input("a")


def test_langage_universel():
    automate = AutomateDFA(
        states={"q0"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q0", "b": "q0"}
        },
        initial_state="q0",
        final_states={"q0"},
    )

    assert automate.langage_universel()

# ---------------------------------------------------------
# SOUS-AUTOMATE INDUIT
# ---------------------------------------------------------

def test_sous_automate_induit(automate_dfa):
    resultat = automate_dfa.sous_automate_induit({"q0", "q1", "q3"})

    assert resultat.states == {"q0", "q1", "q3"}
    assert resultat.initial_state == "q0"
    assert resultat.final_states == set()

    assert resultat.transitions["q0"]["a"] == "q1"
    assert "b" not in resultat.transitions["q1"]
    assert resultat.transitions["q3"]["a"] == "q3"

    # L'automate original ne doit pas être modifié.
    assert automate_dfa.states == {"q0", "q1", "q2", "q3"}


def test_sous_automate_induit_ensemble_vide(automate_dfa):
    with pytest.raises(ValueError):
        automate_dfa.sous_automate_induit(set())


def test_sous_automate_induit_etat_inexistant(automate_dfa):
    with pytest.raises(ValueError):
        automate_dfa.sous_automate_induit({"q0", "q5"})


def test_sous_automate_induit_sans_initial(automate_dfa):
    with pytest.raises(ValueError):
        automate_dfa.sous_automate_induit({"q1", "q2"})


# ---------------------------------------------------------
# PLUS GRAND SOUS-LANGAGE PREFIXE CLOS
# ---------------------------------------------------------

def test_plus_grand_sous_langage_prefixe_clos():
    automate = AutomateDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q2"},
            "q1": {"a": "q1", "b": "q2"},
            "q2": {"a": "q2"},
        },
        initial_state="q0",
        final_states={"q0", "q1"},
        allow_partial=True,
    )

    resultat = automate.plus_grand_sous_langage_prefixe_clos()

    assert resultat.states == {"q0", "q1"}
    assert resultat.final_states == {"q0", "q1"}

    assert resultat.accepts_input("")
    assert resultat.accepts_input("a")
    assert resultat.accepts_input("aa")
    assert not resultat.accepts_input("b")
    assert not resultat.accepts_input("ab")


def test_plus_grand_sous_langage_prefixe_clos_initial_non_final():
    automate = AutomateDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )

    resultat = automate.plus_grand_sous_langage_prefixe_clos()

    assert resultat.initial_state == "q0"
    assert resultat.final_states == set()
    assert not resultat.accepts_input("")
    assert not resultat.accepts_input("a")