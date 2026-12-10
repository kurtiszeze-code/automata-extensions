
import pytest

from automata_extensions.fa.dfa import ExtendedDFA
from automata.fa.dfa import DFA
from automata.fa.nfa import NFA
from automata_extensions.fa.mixins.grammaire import GrammaireMixin
from automata_extensions.fa.dfa import ExtendedDFA
@pytest.fixture
def automate_simple():
    """Automate reconnaissant le langage a*b."""
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q0", "b": "q1"},
            "q1": {},
        },
        initial_state="q0",
        final_states={"q1"},
        allow_partial=True,
    )


@pytest.fixture
def automate_equivalent():
    """DFA dont les deux états reconnaissent le langage vide."""
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states=set(),
    )


# ==========================================================
# OBJECTIF 55 : AUTOMATE VERS GRAMMAIRE
# ==========================================================

def test_to_grammar(automate_simple):
    grammar = automate_simple.to_grammar()

    assert grammar["start_symbol"] == "q0"
    assert grammar["nonterminals"] == frozenset({"q0", "q1"})
    assert grammar["terminals"] == frozenset({"a", "b"})

    assert ("a", "q0") in grammar["productions"]["q0"]
    assert ("b", "q1") in grammar["productions"]["q0"]
    assert () in grammar["productions"]["q1"]


def test_from_grammar():
    grammar = {
        "nonterminals": {"S", "A"},
        "terminals": {"a", "b"},
        "start_symbol": "S",
        "productions": {
            "S": {("a", "S"), ("b", "A")},
            "A": {()},
        },
    }

    automate = ExtendedDFA.from_grammar(grammar)

    assert isinstance(automate, NFA)
    assert automate.accepts_input("b")
    assert automate.accepts_input("ab")
    assert automate.accepts_input("aab")
    assert not automate.accepts_input("")
    assert not automate.accepts_input("a")


def test_from_grammar_invalid_start():
    grammar = {
        "nonterminals": {"S"},
        "terminals": {"a"},
        "start_symbol": "X",
        "productions": {"S": {("a",)}},
    }

    with pytest.raises(ValueError):
        ExtendedDFA.from_grammar(grammar)


def test_grammar_round_trip(automate_simple):
    grammar = automate_simple.to_grammar()
    automate = ExtendedDFA.from_grammar(grammar)

    for word in ("", "a", "b", "ab", "aab", "aaaab", "bb"):
        assert automate.accepts_input(word) == (
            automate_simple.accepts_input(word)
        )


# ==========================================================
# OBJECTIF 56 : ARBRES DE DERIVATION
# ==========================================================

def test_derivation_tree():
    grammar = {
        "nonterminals": {"S", "A"},
        "terminals": {"a", "b"},
        "start_symbol": "S",
        "productions": {
            "S": {("a", "S"), ("b", "A")},
            "A": {()},
        },
    }

    arbre = ExtendedDFA.derivation_tree(grammar, "aab")

    assert arbre is not None
    assert arbre["nonterminal"] == "S"
    assert arbre["children"][0]["terminal"] == "a"


def test_derivation_tree_epsilon():
    grammar = {
        "nonterminals": {"S"},
        "terminals": {"a"},
        "start_symbol": "S",
        "productions": {
            "S": {()},
        },
    }

    arbre = ExtendedDFA.derivation_tree(grammar, "")

    assert arbre is not None
    assert arbre["production"] == "ε"


def test_derivation_tree_invalid_word():
    grammar = {
        "nonterminals": {"S"},
        "terminals": {"a"},
        "start_symbol": "S",
        "productions": {
            "S": {("a",)},
        },
    }

    assert ExtendedDFA.derivation_tree(grammar, "b") is None


# ==========================================================
# OBJECTIF 57 : LEMME D'ARDEN
# ==========================================================

def test_arden_simple():
    resultat = ExtendedDFA.arden("a", "b")

    assert resultat == "(a)*b"


def test_arden_epsilon_coefficient():
    resultat = ExtendedDFA.arden("ε", "b")

    assert resultat == "b"


def test_arden_empty_coefficient():
    resultat = ExtendedDFA.arden("", "b")

    assert resultat == "b"


def test_arden_invalid_type():
    with pytest.raises(TypeError):
        ExtendedDFA.arden(123, "b")


# ==========================================================
# OBJECTIF 58 : SYSTEMES D'EQUATIONS RATIONNELLES
# ==========================================================

def test_rational_equations(automate_simple):
    equations = automate_simple.rational_equations()

    assert set(equations) == {"q0", "q1"}
    assert all(isinstance(expr, str) for expr in equations.values())


def test_rational_equations_rejects_nfa():
    automate = NFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": {"q0"}}},
        initial_state="q0",
        final_states={"q0"},
    )

    with pytest.raises(TypeError):
        GrammaireMixin.rational_equations(automate)


# ==========================================================
# OBJECTIF 59 : CLASSES DE MYHILL-NERODE
# ==========================================================

def test_myhill_nerode_classes(automate_equivalent):
    classes = automate_equivalent.myhill_nerode_classes()

    assert frozenset({"q0", "q1"}) in classes


def test_myhill_nerode_classes_separate_final_states():
    automate = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    classes = automate.myhill_nerode_classes()

    assert frozenset({"q0"}) in classes
    assert frozenset({"q1"}) in classes


# ==========================================================
# OBJECTIF 60 : AUTOMATE RESIDUEL
# ==========================================================

def test_residual_automaton(automate_simple):
    residuels = automate_simple.residual_automaton()

    assert set(residuels) == {"q0", "q1"}

    assert residuels["q0"].initial_state == "q0"
    assert residuels["q1"].initial_state == "q1"

    assert residuels["q0"].accepts_input("b")
    assert residuels["q1"].accepts_input("")


def test_residual_automaton_rejects_nfa():
    automate = NFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": {"q0"}}},
        initial_state="q0",
        final_states={"q0"},
    )

    with pytest.raises(TypeError):
        GrammaireMixin.residual_automaton(automate)


# ==========================================================
# OBJECTIF 61 : MORPHISMES D'AUTOMATES
# ==========================================================

def test_morphism_valid():
    source = DFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )

    cible = DFA(
        states={"p0"},
        input_symbols={"a"},
        transitions={"p0": {"a": "p0"}},
        initial_state="p0",
        final_states={"p0"},
    )

    mapping = {"q0": "p0"}

    assert ExtendedDFA.morphism(source, cible, mapping)


def test_morphism_invalid():
    source = DFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )

    cible = DFA(
        states={"p0"},
        input_symbols={"a"},
        transitions={"p0": {"a": "p0"}},
        initial_state="p0",
        final_states=set(),
    )

    mapping = {"q0": "p0"}

    assert not ExtendedDFA.morphism(source, cible, mapping)


# ==========================================================
# OBJECTIF 62 : MONOIDE SYNTAXIQUE
# ==========================================================

def test_syntactic_monoid_one_state():
    automate = ExtendedDFA(
        states={"q0"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q0"}},
        initial_state="q0",
        final_states={"q0"},
    )

    monoide = automate.syntactic_monoid()

    assert len(monoide) == 1
    assert (0,) in monoide


def test_syntactic_monoid_contains_identity():
    automate = ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={
            "q0": {"a": "q1"},
            "q1": {"a": "q1"},
        },
        initial_state="q0",
        final_states={"q1"},
    )

    monoide = automate.syntactic_monoid()

    assert (0, 1) in monoide
