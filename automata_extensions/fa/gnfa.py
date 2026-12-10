
"""Automate généralisé étendu."""

from typing import Any

from automata.fa.gnfa import GNFA

from .base import ExtendedFA
from .mixins.visualisation import VisualisationMixin


class GNFAVisualisationMixin(VisualisationMixin):
    """Adapte la visualisation aux transitions des GNFA."""

    def _transitions_visualisation(self) -> list[tuple[Any, Any, str]]:
        """Récupère les transitions source-cible-expression du GNFA."""
        transitions_result = []

        for source, destinations in self.transitions.items():
            for destination, expression in destinations.items():
                transitions_result.append(
                    (source, destination, str(expression))
                )

        return transitions_result


class ExtendedGNFA(
    GNFAVisualisationMixin,
    ExtendedFA,
    GNFA,
):
    """Automate généralisé étendu."""
