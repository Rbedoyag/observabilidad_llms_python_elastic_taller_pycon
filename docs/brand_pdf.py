"""Helpers de marca NowBit para ReportLab (subconjunto para el TUTORIAL.pdf).

Basado en el manual de marca: colores #36454F / #42BAC3, tipografia Roboto
(fallback Helvetica), logo inferior derecho y regla turquesa superior.
"""

from __future__ import annotations

import os

from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

BRAND = {
    "gray": "#36454F",
    "teal": "#42BAC3",
    "gray_light": "#EFEFF0",
    "gray_mid": "#777778",
    "purple": "#644594",
    "white": "#FFFFFF",
}

_FONTS_DIR = os.path.join(os.path.dirname(__file__), "assets", "fonts")


def register_fonts() -> dict[str, str]:
    """Registra Roboto si esta disponible; si no, cae a Helvetica."""
    names = {"regular": "Helvetica", "bold": "Helvetica-Bold"}
    mapping = {"Roboto": "Roboto-Regular.ttf", "Roboto-Bold": "Roboto-Bold.ttf"}
    registered = {}
    for font_name, filename in mapping.items():
        path = os.path.join(_FONTS_DIR, filename)
        if os.path.isfile(path):
            try:
                pdfmetrics.registerFont(TTFont(font_name, path))
                registered[font_name] = True
            except Exception:
                pass
    if "Roboto" in registered:
        names["regular"] = "Roboto"
    if "Roboto-Bold" in registered:
        names["bold"] = "Roboto-Bold"
    return names


def table_style(fonts: dict[str, str], header_cols: int = 2) -> list[tuple]:
    """Estilo estandar de tablas NowBit."""
    return [
        ("BACKGROUND", (0, 0), (header_cols - 1, 0), colors.HexColor(BRAND["gray"])),
        ("TEXTCOLOR", (0, 0), (header_cols - 1, 0), colors.HexColor(BRAND["white"])),
        ("FONTNAME", (0, 0), (header_cols - 1, 0), fonts["bold"]),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor(BRAND["gray"])),
        ("FONTNAME", (0, 1), (-1, -1), fonts["regular"]),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.HexColor(BRAND["white"]), colors.HexColor(BRAND["gray_light"])]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor(BRAND["gray_light"])),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]


def make_page_callback(logo_path: str | None, fonts: dict[str, str]):
    """Devuelve un callback de pagina: logo inferior derecho + numero + regla turquesa."""
    logo_w, logo_h = 1.18 * 72, 0.44 * 72

    def _draw(canvas, doc_obj):
        canvas.saveState()
        width, _height = doc_obj.pagesize
        page_num = canvas.getPageNumber()

        if logo_path and os.path.isfile(logo_path):
            x = width - doc_obj.rightMargin - logo_w
            try:
                canvas.drawImage(logo_path, x, 0.3 * 72, width=logo_w, height=logo_h,
                                 preserveAspectRatio=True, mask="auto")
            except Exception:
                pass

        if page_num > 1:
            canvas.setFont(fonts["regular"], 9)
            canvas.setFillColor(colors.HexColor(BRAND["gray_mid"]))
            canvas.drawCentredString(width / 2, 0.35 * 72, str(page_num))

        if page_num > 1:
            canvas.setStrokeColor(colors.HexColor(BRAND["teal"]))
            canvas.setLineWidth(1.5)
            top_y = doc_obj.pagesize[1] - doc_obj.topMargin + 12
            canvas.line(doc_obj.leftMargin, top_y, width - doc_obj.rightMargin, top_y)

        canvas.restoreState()

    return _draw
