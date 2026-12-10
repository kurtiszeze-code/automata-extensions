"""Tests unitaires du ConversionMixin."""

import pytest

from automata.fa.dfa import DFA
from automata.fa.nfa import NFA

from automata_extensions.fa.mixins.conversions import ConversionMixin


class AutomateNFA(ConversionMixin, NFA):
    """NFA de test intégrant le ConversionMixin."""


class AutomateDFA(ConversionMixin, DFA):
    """DFA de test intégrant le ConversionMixin."""


@pytest.fixture
def nfa_epsilon():
    """Automate avec une transition epsilon reconnaissant le mot 'a'."""
    return AutomateNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"": {"q1"}},
            "q1": {"a": {"q2"}},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )


@pytest.fixture
def dfa_a():
    """DFA reconnaissant exactement le mot 'a'."""
    return AutomateDFA(
        states={"q0", "q1", "qd"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "qd"},
            "q1": {"a": "qd", "b": "qd"},
            "qd": {"a": "qd", "b": "qd"},
        },
        initial_state="q0",
        final_states={"q1"},
    )


def test_epsilon_closure(nfa_epsilon):
    """La fermeture epsilon de q0 contient q0 et q1."""
    assert nfa_epsilon.epsilon_closure(frozenset({"q0"})) == frozenset(
        {"q0", "q1"}
    )


def test_epsilon_closure_of_empty_set(nfa_epsilon):
    """La fermeture epsilon de l'ensemble vide reste vide."""
    assert nfa_epsilon.epsilon_closure(frozenset()) == frozenset()


def test_remove_epsilon_transitions(nfa_epsilon):
    """La suppression des epsilon conserve le langage."""
    without_epsilon = nfa_epsilon.remove_epsilon_transitions()

    assert "" not in {
        symbol
        for transitions in without_epsilon.transitions.values()
        for symbol in transitions
    }
    assert nfa_epsilon.accepts_input("a")
    assert without_epsilon.accepts_input("a")
    assert not without_epsilon.accepts_input("")
    assert not without_epsilon.accepts_input("b")


def test_determinize(nfa_epsilon):
    """La déterminisation conserve le langage reconnu."""
    dfa = nfa_epsilon.determinize()

    assert isinstance(dfa, DFA)
    assert dfa.accepts_input("a")
    assert not dfa.accepts_input("")
    assert not dfa.accepts_input("b")
    assert not dfa.accepts_input("aa")


def test_to_dfa(nfa_epsilon):
    """to_dfa renvoie un DFA équivalent."""
    dfa = nfa_epsilon.to_dfa()

    assert isinstance(dfa, DFA)
    assert dfa.accepts_input("a")
    assert not dfa.accepts_input("b")


def test_reverse(nfa_epsilon):
    """Le renversement reconnaît le langage miroir."""
    reversed_nfa = nfa_epsilon.reverse()

    assert isinstance(reversed_nfa, NFA)
    assert reversed_nfa.accepts_input("a")
    assert not reversed_nfa.accepts_input("b")


def test_reverse_of_dfa(dfa_a):
    """Le renversement fonctionne également sur un DFA."""
    reversed_nfa = dfa_a.reverse()

    assert isinstance(reversed_nfa, NFA)
    assert reversed_nfa.accepts_input("a")
    assert not reversed_nfa.accepts_input("b")


def test_brzozowski_automaton(nfa_epsilon):
    """Brzozowski produit un DFA reconnaissant le même langage."""
    minimal_dfa = nfa_epsilon.brzozowski_automaton()

    assert isinstance(minimal_dfa, DFA)
    assert minimal_dfa.accepts_input("a")
    assert not minimal_dfa.accepts_input("")
    assert not minimal_dfa.accepts_input("b")
    assert not minimal_dfa.accepts_input("aa")


def test_regex_to_nfa():
    """La conversion d'une regex en NFA reconnaît le langage attendu."""
    automate = ConversionMixin.regex_to_nfa(
        "a(b|a)*",
        input_symbols={"a", "b"},
    )

    assert automate.accepts_input("a")
    assert automate.accepts_input("ab")
    assert automate.accepts_input("aba")
    assert not automate.accepts_input("")
    assert not automate.accepts_input("b")


def test_to_gnfa(dfa_a):
    """La conversion en GNFA renvoie bien un GNFA."""
    gnfa = dfa_a.to_gnfa()

    # Vérification structurelle sans dépendre de la regex exacte produite.
    assert gnfa is not None
    assert hasattr(gnfa, "to_regex")


def test_dfa_to_regex_elimination(dfa_a):
    """L'élimination d'états produit une expression régulière."""
    regex = dfa_a.dfa_to_regex_elimination()

    assert isinstance(regex, str)
    assert regex != ""


def test_dfa_to_regex_arden(dfa_a):
    """La méthode d'Arden produit une expression non vide pour L={a}."""
    regex = dfa_a.dfa_to_regex_arden()

    assert regex is not None
    assert isinstance(regex, str)
    assert regex != ""


def test_arden_empty_language():
    """Arden distingue le langage vide du langage contenant epsilon."""
    empty_dfa = AutomateDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states=set(),
    )

    assert empty_dfa.dfa_to_regex_arden() is None


def test_arden_epsilon_language():
    """Arden représente le langage {epsilon} par la chaîne vide."""
    epsilon_dfa = AutomateDFA(
        states={"q0", "qd"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "qd"},
            "qd": {"a": "qd"},
        },
        initial_state="q0",
        final_states={"q0"},
    )

    assert epsilon_dfa.dfa_to_regex_arden() == ""


def test_arden_rejects_multichar_symbols():
    """Arden signale les symboles incompatibles avec la syntaxe regex."""
    dfa = AutomateDFA(
        states={"q0", "q1", "qd"},
        input_symbols={"ab"},
        transitions={
            "q0": {"ab": "q1"},
            "q1": {"ab": "qd"},
            "qd": {"ab": "qd"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    with pytest.raises(ValueError):
        dfa.dfa_to_regex_arden()


def test_dfa_to_regex_elimination_rejects_nfa(nfa_epsilon):
    """La conversion DFA vers regex refuse un NFA."""
    with pytest.raises(TypeError):
        nfa_epsilon.dfa_to_regex_elimination()


def test_dfa_to_regex_arden_rejects_nfa(nfa_epsilon):
    """La méthode d'Arden refuse un NFA."""
    with pytest.raises(TypeError):
        nfa_epsilon.dfa_to_regex_arden()

def test_derivee_regex_brz():
    derivee = ConversionMixin.derivee_regex_brz

    assert derivee("a", "a") == "ε"
    assert derivee("a", "b") == "∅"
    assert derivee("ε", "a") == "∅"
    assert derivee("∅", "a") == "∅"

    assert derivee("a|b", "a") == "ε"
    assert derivee("ab", "a") == "b"
    assert derivee("a*", "a") == "a*"
    assert derivee("(a|b)*", "a") == "(a|b)*"


def test_derivee_regex_brz_concatenation_nullable():
    derivee = ConversionMixin.derivee_regex_brz

    resultat = derivee("a*b", "a")

    assert resultat == "a*b"


def test_derivee_regex_brz_parentheses():
    derivee = ConversionMixin.derivee_regex_brz

    resultat = derivee("a(b|a)*", "a")

    assert resultat == "(b|a)*"


def test_derivee_regex_brz_symbole_invalide():
    with pytest.raises(ValueError):
        ConversionMixin.derivee_regex_brz("a", "ab")


def test_derivee_regex_brz_regex_invalide():
    with pytest.raises(ValueError):
        ConversionMixin.derivee_regex_brz("(a|b", "a")
