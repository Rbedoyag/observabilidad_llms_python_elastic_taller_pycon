"""Genera el diagrama de arquitectura del lab con la marca NowBit.

Produce docs/images/architecture-overview.png (reproducible, sin binarios externos).

Uso:
    python docs/build_diagram.py
"""

from __future__ import annotations

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

# Paleta NowBit
GRAY = "#36454F"
TEAL = "#42BAC3"
PURPLE = "#644594"
BG_LIGHT = "#EFEFF0"
WHITE = "#FFFFFF"

plt.rcParams.update({"font.family": "DejaVu Sans"})


def _box(ax, x, y, w, h, text, facecolor, textcolor):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        linewidth=1.5, edgecolor=GRAY, facecolor=facecolor,
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            color=textcolor, fontsize=10, fontweight="bold", wrap=True)


def _arrow(ax, start, end):
    ax.add_patch(FancyArrowPatch(
        start, end, arrowstyle="-|>", mutation_scale=18,
        linewidth=1.8, color=GRAY,
    ))


def build() -> str:
    fig, ax = plt.subplots(figsize=(11, 5))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")

    _box(ax, 0.2, 3.6, 2.9, 1.4, "Simulador LLM\n(mock / Ollama)", BG_LIGHT, GRAY)
    _box(ax, 4.2, 3.6, 3.6, 1.4, "Backend Python\n(captura, procesa, decide)", TEAL, WHITE)
    _box(ax, 8.9, 3.6, 2.9, 1.4, "Elastic Cloud\n(indice + Kibana)", BG_LIGHT, GRAY)
    _box(ax, 4.2, 0.7, 3.6, 1.6,
         "Motor de decision\nfrena el sangrado:\ncosto | PII | latencia | calidad",
         PURPLE, WHITE)

    _arrow(ax, (3.1, 4.3), (4.2, 4.3))
    _arrow(ax, (7.8, 4.3), (8.9, 4.3))
    _arrow(ax, (6.0, 3.6), (6.0, 2.3))

    ax.text(6, 5.6, "Tu LLM esta sangrando dinero - y Python puede pararlo",
            ha="center", va="center", color=GRAY, fontsize=13, fontweight="bold")

    output = os.path.join(os.path.dirname(__file__), "images", "architecture-overview.png")
    fig.savefig(output, dpi=150, bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)
    return output


if __name__ == "__main__":
    path = build()
    print(f"Diagrama generado: {path}")
