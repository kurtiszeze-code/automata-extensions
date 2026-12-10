
"""Automate non déterministe étendu."""

from automata.fa.nfa import NFA

from .base import ExtendedFA
from .mixins.analyse import AnalyseMixin
from .mixins.conversions import ConversionMixin
from .mixins.grammaire import GrammaireMixin
from .mixins.visualisation import VisualisationMixin


class ExtendedNFA(
    GrammaireMixin,
    AnalyseMixin,
    ConversionMixin,
    VisualisationMixin,
    ExtendedFA,
    NFA,
):
    """Automate non déterministe étendu."""
