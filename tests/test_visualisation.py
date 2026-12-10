import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA, ExtendedGNFA


@pytest.fixture
def automate():
    """Construit un petit automate déterministe pour les tests."""
    return ExtendedDFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": "q1", "b": "q0"},
            "q1": {"a": "q2", "b": "q0"},
            "q2": {"a": "q2", "b": "q2"},
        },
        initial_state="q0",
        final_states={"q2"},
    )


def test_to_dot_contient_les_etats(automate):
    """Vérifie que le DOT contient tous les états."""
    dot = automate.to_dot()

    assert "label=q0" in dot
    assert "label=q1" in dot
    assert "label=q2" in dot


def test_to_dot_identifie_les_etats_finaux(automate):
    """Vérifie que les états finaux sont représentés en double cercle."""
    dot = automate.to_dot()

    assert "shape=doublecircle" in dot


def test_to_dot_contient_les_transitions(automate):
    """Vérifie que les transitions sont présentes."""
    dot = automate.to_dot()

    assert "label=a" in dot
    assert "label=b" in dot


def test_to_dot_contient_etat_initial(automate):
    """Vérifie la présence de la flèche initiale."""
    dot = automate.to_dot()

    assert "__start__" in dot


def test_to_tikz_retourne_un_document(automate):
    """Vérifie la structure générale du code TikZ."""
    tikz = automate.to_tikz()

    assert r"\begin{tikzpicture}" in tikz
    assert r"\end{tikzpicture}" in tikz


def test_to_tikz_contient_les_etats(automate):
    """Vérifie que les états apparaissent dans le code TikZ."""
    tikz = automate.to_tikz()

    assert "q0" in tikz
    assert "q1" in tikz
    assert "q2" in tikz


def test_to_tikz_contient_les_transitions(automate):
    """Vérifie que les transitions sont présentes."""
    tikz = automate.to_tikz()

    assert "node {a}" in tikz
    assert "node {b}" in tikz


def test_to_tikz_identifie_les_etats_finaux(automate):
    """Vérifie que l'état final est représenté en double cercle."""
    tikz = automate.to_tikz()

    assert "double" in tikz


@pytest.fixture
def automate_nfa():
    """Construit un automate non déterministe."""
    return ExtendedNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {"a": {"q0", "q1"}},
            "q1": {"b": {"q2"}},
            "q2": {},
        },
        initial_state="q0",
        final_states={"q2"},
    )


@pytest.fixture
def automate_gnfa():
    """Construit un automate généralisé."""
    return ExtendedGNFA(
        states={"q0", "q1", "q2"},
        input_symbols={"a", "b"},
        transitions={
            "q0": {
                "q0": "",
                "q1": "a",
                "q2": "",
            },
            "q1": {
                "q0": "",
                "q1": "",
                "q2": "b",
            },
            "q2": {},
        },
        initial_state="q0",
        final_state="q2",
    )


def test_nfa_to_dot(automate_nfa):
    """Vérifie la visualisation DOT d'un NFA."""
    dot = automate_nfa.to_dot()

    assert "q0" in dot
    assert "q1" in dot
    assert "q2" in dot
    assert "a" in dot
    assert "b" in dot


def test_nfa_to_tikz(automate_nfa):
    """Vérifie la visualisation TikZ d'un NFA."""
    tikz = automate_nfa.to_tikz()

    assert r"\begin{tikzpicture}" in tikz
    assert "q0" in tikz
    assert "q2" in tikz


def test_gnfa_to_dot(automate_gnfa):
    """Vérifie la visualisation DOT d'un GNFA."""
    dot = automate_gnfa.to_dot()

    assert "q0" in dot
    assert "q1" in dot
    assert "q2" in dot
    assert "a" in dot
    assert "b" in dot


def test_gnfa_to_tikz(automate_gnfa):
    """Vérifie la visualisation TikZ d'un GNFA."""
    tikz = automate_gnfa.to_tikz()

    assert r"\begin{tikzpicture}" in tikz
    assert "q0" in tikz
    assert "q2" in tikz
    assert "a" in tikz
    assert "b" in tikz


def test_export_svg(automate, tmp_path):
    """Vérifie l'export SVG."""
    chemin = tmp_path / "automate.svg"

    automate.to_svg(chemin)

    assert chemin.exists()
    assert chemin.stat().st_size > 0
    assert "<svg" in chemin.read_text(encoding="utf-8")


def test_export_pdf(automate, tmp_path):
    """Vérifie l'export PDF."""
    chemin = tmp_path / "automate.pdf"

    automate.to_pdf(chemin)

    assert chemin.exists()
    assert chemin.stat().st_size > 0
    assert chemin.read_bytes().startswith(b"%PDF")


def test_export_svg_nfa(automate_nfa, tmp_path):
    """Vérifie l'export SVG d'un NFA."""
    chemin = tmp_path / "nfa.svg"

    automate_nfa.to_svg(chemin)

    assert chemin.exists()
    assert chemin.stat().st_size > 0


def test_export_pdf_gnfa(automate_gnfa, tmp_path):
    """Vérifie l'export PDF d'un GNFA."""
    chemin = tmp_path / "gnfa.pdf"

    automate_gnfa.to_pdf(chemin)

    assert chemin.exists()
    assert chemin.stat().st_size > 0
