
"""Outils de visualisation et d'export des automates finis."""

from pathlib import Path
from typing import Any
from html import escape
import math

import pygraphviz as pgv

from reportlab.pdfgen import canvas


class VisualisationMixin:
    """Fournit des méthodes de visualisation et d'export des automates."""

    @staticmethod
    def _escape_tikz(text: str) -> str:
        """Échappe les caractères spéciaux pour une chaîne TikZ."""
        replacements = {
            "\\": r"\textbackslash{}",
            "&": r"\&",
            "%": r"\%",
            "$": r"\$",
            "#": r"\#",
            "_": r"\_",
            "{": r"\{",
            "}": r"\}",
            "~": r"\textasciitilde{}",
            "^": r"\textasciicircum{}",
        }
        return "".join(replacements.get(char, char) for char in text)

    def _transitions_visualisation(self) -> list[tuple[Any, Any, str]]:
        """Récupère les transitions source-cible-étiquette."""
        transitions_result = []

        for source, transitions in self.transitions.items():
            for symbole, destinations in transitions.items():
                if isinstance(destinations, (set, frozenset, list, tuple)):
                    destinations = sorted(destinations, key=str)
                else:
                    destinations = [destinations]

                etiquette = "ε" if symbole == "" else str(symbole)

                for destination in destinations:
                    transitions_result.append(
                        (source, destination, etiquette)
                    )

        return transitions_result

    def _identifiants_etats(self) -> dict[Any, str]:
        """Associe un identifiant graphique unique à chaque état."""
        return {
            etat: f"q{indice}"
            for indice, etat in enumerate(sorted(self.states, key=str))
        }

    def _positions_etats(self) -> dict[Any, tuple[float, float]]:
        """Calcule des positions circulaires pour les états."""
        etats = sorted(self.states, key=str)
        nombre = len(etats)

        if nombre == 0:
            return {}

        rayon = max(100, nombre * 35)
        centre_x = rayon + 70
        centre_y = rayon + 70

        return {
            etat: (
                centre_x + rayon * math.cos(2 * math.pi * i / nombre),
                centre_y + rayon * math.sin(2 * math.pi * i / nombre),
            )
            for i, etat in enumerate(etats)
        }

    def _svg_document(self) -> str:
        """Construit le document SVG représentant l'automate."""
        positions = self._positions_etats()
        identifiants = self._identifiants_etats()

        if not positions:
            raise ValueError("Impossible de visualiser un automate sans état.")

        rayon = max(100, len(positions) * 35)
        largeur = 2 * rayon + 140
        hauteur = 2 * rayon + 140

        lignes = [
            (
                f'<svg xmlns="http://www.w3.org/2000/svg" '
                f'width="{largeur}" height="{hauteur}" '
                f'viewBox="0 0 {largeur} {hauteur}">'
            ),
            '<defs><marker id="arrow" markerWidth="10" markerHeight="7" '
            'refX="9" refY="3.5" orient="auto">'
            '<polygon points="0 0, 10 3.5, 0 7" fill="black"/>'
            '</marker></defs>',
        ]

        # Transitions.
        for source, destination, etiquette in (
            self._transitions_visualisation()
        ):
            x1, y1 = positions[source]
            x2, y2 = positions[destination]

            if source == destination:
                d = (
                    f"M {x1 - 15} {y1 - 20} "
                    f"C {x1 - 65} {y1 - 100}, "
                    f"{x1 + 65} {y1 - 100}, "
                    f"{x1 + 15} {y1 - 20}"
                )
                label_x = x1
                label_y = y1 - 85
            else:
                dx, dy = x2 - x1, y2 - y1
                distance = math.hypot(dx, dy)
                ux, uy = dx / distance, dy / distance
                depart = 25
                arrivee = 30 if destination in self.final_states else 25

                debut_x = x1 + ux * depart
                debut_y = y1 + uy * depart
                fin_x = x2 - ux * arrivee
                fin_y = y2 - uy * arrivee

                d = f"M {debut_x} {debut_y} L {fin_x} {fin_y}"
                label_x = (debut_x + fin_x) / 2
                label_y = (debut_y + fin_y) / 2 - 8

            lignes.append(
                f'<path d="{d}" fill="none" stroke="black" '
                'stroke-width="1.5" marker-end="url(#arrow)"/>'
            )
            lignes.append(
                f'<text x="{label_x}" y="{label_y}" '
                f'text-anchor="middle" font-size="14">'
                f'{escape(etiquette)}</text>'
            )

        # Flèche initiale.
        ix, iy = positions[self.initial_state]
        lignes.append(
            f'<path d="M {ix - 65} {iy} L {ix - 28} {iy}" '
            'stroke="black" stroke-width="1.5" '
            'fill="none" marker-end="url(#arrow)"/>'
        )

        # États.
        for etat, (x, y) in positions.items():
            lignes.append(
                f'<circle cx="{x}" cy="{y}" r="25" '
                'fill="white" stroke="black" stroke-width="1.5"/>'
            )

            if etat in self.final_states:
                lignes.append(
                    f'<circle cx="{x}" cy="{y}" r="20" '
                    'fill="none" stroke="black" stroke-width="1.2"/>'
                )

            lignes.append(
                f'<text x="{x}" y="{y + 5}" text-anchor="middle" '
                f'font-size="14">{escape(str(etat))}</text>'
            )

        lignes.append("</svg>")
        return "\n".join(lignes)

    def to_dot(self) -> str:
        """Retourne la représentation DOT de l'automate."""
        graph = pgv.AGraph(
            directed=True,
            strict=False,
            rankdir="LR",
        )

        identifiants = self._identifiants_etats()

        for etat, identifiant in identifiants.items():
            forme = (
                "doublecircle"
                if etat in self.final_states
                else "circle"
            )
            graph.add_node(
                identifiant,
                label=str(etat),
                shape=forme,
            )

        graph.add_node("__start__", label="", shape="none")
        graph.add_edge("__start__", identifiants[self.initial_state])

        etiquettes = {}

        for source, destination, etiquette in (
            self._transitions_visualisation()
        ):
            cle = (source, destination)
            etiquettes.setdefault(cle, set()).add(etiquette)

        for (source, destination), symboles in etiquettes.items():
            graph.add_edge(
                identifiants[source],
                identifiants[destination],
                label=", ".join(sorted(symboles)),
            )

        return graph.string()

    def to_svg(self, chemin: str | Path) -> None:
        """Exporte l'automate au format SVG sans Graphviz."""
        svg = self._svg_document()
        Path(chemin).write_text(svg, encoding="utf-8")


    def to_pdf(self, chemin: str | Path) -> None:
        """Exporte l'automate au format PDF avec ReportLab."""
        positions = self._positions_etats()

        if not positions:
            raise ValueError("Impossible de visualiser un automate sans état.")

        marge = 60
        largeur = max(x for x, y in positions.values()) + 2 * marge
        hauteur = max(y for x, y in positions.values()) + 2 * marge

        pdf = canvas.Canvas(
            str(chemin),
            pagesize=(largeur, hauteur),
        )

        def coordonnees(etat):
            x, y = positions[etat]
            return x + marge, hauteur - y - marge

        # Déterminer les états finaux.
        finaux = getattr(self, "final_states", None)

        if finaux is None:
            finaux = {self.final_state}

        # Transitions.
        transitions = self._transitions_visualisation()

        etiquettes = {}
        for source, destination, etiquette in transitions:
            etiquettes.setdefault((source, destination), set()).add(etiquette)

        for (source, destination), symboles in etiquettes.items():
            x1, y1 = coordonnees(source)
            x2, y2 = coordonnees(destination)

            pdf.setLineWidth(1)

            if source == destination:
                pdf.circle(x1, y1 + 30, 12, stroke=1, fill=0)
                pdf.drawString(x1 + 15, y1 + 35, ", ".join(sorted(symboles)))
            else:
                pdf.line(x1, y1, x2, y2)

                angle = math.atan2(y2 - y1, x2 - x1)
                fleche = 8

                for decalage in (-0.5, 0.5):
                    a = angle + math.pi + decalage
                    pdf.line(
                        x2, y2,
                        x2 + fleche * math.cos(a),
                        y2 + fleche * math.sin(a),
                    )

                pdf.drawCentredString(
                    (x1 + x2) / 2,
                    (y1 + y2) / 2 + 8,
                    ", ".join(sorted(symboles)),
                )

        # États.
        for etat, (x, y) in positions.items():
            x, y = coordonnees(etat)

            pdf.circle(x, y, 25, stroke=1, fill=0)

            if etat in finaux:
                pdf.circle(x, y, 20, stroke=1, fill=0)

            pdf.drawCentredString(x, y - 4, str(etat))

        # Flèche vers l'état initial.
        x, y = coordonnees(self.initial_state)
        pdf.line(x - 45, y, x - 27, y)

        pdf.line(x - 27, y, x - 35, y + 5)
        pdf.line(x - 27, y, x - 35, y - 5)

        pdf.save()


    def to_tikz(self) -> str:
        """Retourne le code TikZ représentant l'automate."""
        identifiants = self._identifiants_etats()
        lignes = [
            r"\begin{tikzpicture}[->, >=stealth, auto, node distance=2.5cm]",
        ]

        for indice, (etat, identifiant) in enumerate(
            identifiants.items()
        ):
            position = "right of=previous" if indice > 0 else ""

            forme = (
                "double, double distance=2pt"
                if etat in self.final_states
                else ""
            )

            options = ", ".join(
                option for option in ("state", forme, position) if option
            )

            label = self._escape_tikz(str(etat))
            lignes.append(
                rf"\node[{options}] ({identifiant}) {{{label}}};"
            )

        lignes.append(
            r"\node[initial] at ("
            + identifiants[self.initial_state]
            + ") {};"
        )

        etiquettes = {}

        for source, destination, etiquette in (
            self._transitions_visualisation()
        ):
            cle = (source, destination)
            etiquettes.setdefault(cle, set()).add(etiquette)

        for (source, destination), symboles in etiquettes.items():
            label = self._escape_tikz(", ".join(sorted(symboles)))
            lignes.append(
                rf"\path ({identifiants[source]}) edge "
                rf"node {{{label}}} ({identifiants[destination]});"
            )

        lignes.append(r"\end{tikzpicture}")
        return "\n".join(lignes)
