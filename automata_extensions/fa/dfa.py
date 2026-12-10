from automata.fa.dfa import DFA

from .base import ExtendedFA
from .mixins.analyse import AnalyseMixin
from .mixins.conversions import ConversionMixin
from .mixins.grammaire import GrammaireMixin
from .mixins.visualisation import VisualisationMixin

class ExtendedDFA(
    GrammaireMixin,
    AnalyseMixin,
    ConversionMixin,
    ExtendedFA,
    VisualisationMixin,
    DFA,
):
    """Automate déterministe étendu."""