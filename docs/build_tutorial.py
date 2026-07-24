"""Genera el TUTORIAL.pdf paso a paso del taller con branding NowBit.

Reutiliza los helpers de marca de brand_pdf.py. Los screenshots reales
(Elastic/Kibana) se agregan en docs/images/ durante el ensayo; si faltan, se
inserta un marcador visible.

Uso:
    python docs/build_tutorial.py
"""

from __future__ import annotations

import os

from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from brand_pdf import BRAND, make_page_callback, register_fonts, table_style

HERE = os.path.dirname(__file__)
ROOT = os.path.dirname(HERE)
IMAGES = os.path.join(HERE, "images")
LOGO_DARK = os.path.join(ROOT, "brand", "nowbit-logo-dark.png")
OUTPUT = os.path.join(ROOT, "TUTORIAL.pdf")

FONTS = register_fonts()


def _styles() -> dict[str, ParagraphStyle]:
    gray, teal = BRAND["gray"], BRAND["teal"]
    return {
        "title": ParagraphStyle("title", fontName=FONTS["bold"], fontSize=24,
                                textColor=gray, leading=28, alignment=TA_CENTER),
        "subtitle": ParagraphStyle("subtitle", fontName=FONTS["regular"], fontSize=13,
                                   textColor=teal, leading=18, alignment=TA_CENTER),
        "h1": ParagraphStyle("h1", fontName=FONTS["bold"], fontSize=17,
                             textColor=gray, leading=22, spaceBefore=6, spaceAfter=6),
        "h2": ParagraphStyle("h2", fontName=FONTS["bold"], fontSize=13,
                             textColor=gray, leading=17, spaceBefore=8, spaceAfter=4),
        "body": ParagraphStyle("body", fontName=FONTS["regular"], fontSize=10.5,
                               textColor=gray, leading=15, spaceAfter=4),
        "bullet": ParagraphStyle("bullet", fontName=FONTS["regular"], fontSize=10.5,
                                 textColor=gray, leading=15, leftIndent=14, spaceAfter=2),
        "code": ParagraphStyle("code", fontName="Courier", fontSize=9.5,
                               textColor=gray, backColor=BRAND["gray_light"],
                               leading=13, leftIndent=6, spaceBefore=4, spaceAfter=6,
                               borderPadding=6),
        "check": ParagraphStyle("check", fontName=FONTS["bold"], fontSize=10.5,
                                textColor=teal, leading=15, spaceBefore=4, spaceAfter=8,
                                leftIndent=6),
        "note": ParagraphStyle("note", fontName=FONTS["regular"], fontSize=9.5,
                               textColor=BRAND["gray_mid"], leading=13,
                               backColor="#F6F6F7", borderPadding=6, spaceAfter=6),
    }


def _p(story, style, text):
    story.append(Paragraph(text, style))


def _bullets(story, style, items):
    for it in items:
        story.append(Paragraph(f"&bull;&nbsp;&nbsp;{it}", style))


def _check(story, style, text):
    story.append(Paragraph(f"&raquo;&nbsp; Checkpoint: {text}", style))


def _screenshot(story, styles, filename, caption):
    """Inserta una captura si existe; si no, un marcador visible."""
    path = os.path.join(IMAGES, filename)
    if os.path.isfile(path):
        img = Image(path)
        max_w = 6.3 * inch
        if img.imageWidth > max_w:
            ratio = max_w / img.imageWidth
            img.drawWidth = max_w
            img.drawHeight = img.imageHeight * ratio
        story.append(img)
    else:
        _p(story, styles["note"], f"[ Captura pendiente: {caption} &rarr; {filename} ]")
    story.append(Spacer(1, 6))


def build() -> str:
    styles = _styles()
    story: list = []

    # --- Portada ---
    if os.path.isfile(LOGO_DARK):
        logo = Image(LOGO_DARK)
        ratio = (2.2 * inch) / logo.imageWidth
        logo.drawWidth = 2.2 * inch
        logo.drawHeight = logo.imageHeight * ratio
        logo.hAlign = "CENTER"
        story.append(Spacer(1, 1.2 * inch))
        story.append(logo)
    story.append(Spacer(1, 0.5 * inch))
    _p(story, styles["title"], "Tu LLM esta sangrando dinero<br/>y Python puede pararlo")
    story.append(Spacer(1, 0.2 * inch))
    _p(story, styles["subtitle"], "Taller PyCon Colombia &middot; Observabilidad de LLM con Python + Elastic")
    story.append(Spacer(1, 0.15 * inch))
    _p(story, styles["subtitle"], "Ponente: Roberto Bedoya")
    story.append(PageBreak())

    # --- Que vas a construir ---
    _p(story, styles["h1"], "Que vas a construir")
    _screenshot(story, styles, "architecture-overview.png", "Diagrama de arquitectura")
    _p(story, styles["body"],
       "Un backend en Python que captura lo que hace un LLM, lo indexa en Elastic, "
       "lo visualiza en Kibana y frena el sangrado con un motor de decision.")
    _p(story, styles["h2"], "Los 3 sangrados")
    _bullets(story, styles["bullet"], [
        "<b>Tokens desperdiciados</b>: prompts inflados, contexto redundante, sin cache.",
        "<b>Fallos silenciosos</b>: alucinaciones, latencia (p95/p99), errores de API.",
        "<b>Seguridad</b>: prompt injection (OWASP LLM01), fuga de PII (LLM02, Ley 1581).",
    ])
    story.append(PageBreak())

    # --- Bloque 0 ---
    _p(story, styles["h1"], "Bloque 0 &middot; Verificacion de ambiente")
    _p(story, styles["body"], "Todo el taller funciona en modo <b>mock</b> sin credenciales.")
    _p(story, styles["code"],
       "python -m venv .venv<br/>"
       "pip install -r requirements.txt<br/>"
       "cp .env.example .env<br/>"
       "python check_setup.py")
    _check(story, styles["check"], "deberias ver [ OK ] en Python y dependencias del nucleo.")
    _p(story, styles["note"],
       "Si algo falla, usa la rama <b>mock-only</b>: git switch mock-only (plan B sin Elastic).")

    # --- Bloque 1 ---
    _p(story, styles["h1"], "Bloque 1 &middot; Elastic Cloud y el indice")
    _bullets(story, styles["bullet"], [
        "Crea/entra a tu cuenta trial de Elastic Cloud.",
        "Copia el <b>Cloud ID</b> (Deployment &gt; Manage) y crea una <b>API Key</b> (Kibana &gt; Security).",
    ])
    _p(story, styles["h2"], "TODO #1 &middot; Credenciales en .env")
    _p(story, styles["code"], "ELASTIC_CLOUD_ID=...<br/>ELASTIC_API_KEY=...")
    _screenshot(story, styles, "elastic-credentials.png", "Donde encontrar Cloud ID y API Key")
    _check(story, styles["check"], "el indice 'llm-observability' aparece en Kibana con su mapping.")
    story.append(PageBreak())

    # --- Bloque 2 ---
    _p(story, styles["h1"], "Bloque 2 &middot; El backend que captura")
    _p(story, styles["body"],
       "El decorador observador envuelve la llamada al LLM y captura todo sin cambiar su logica.")
    _p(story, styles["h2"], "TODO #2 &middot; Tokens y costo (src/observer.py)")
    _p(story, styles["body"],
       "Calcula prompt_tokens, completion_tokens, total_tokens y cost_usd con "
       "estimate_cost(provider, model, ...) de pricing.py.")
    _p(story, styles["h2"], "TODO #3 &middot; Armar el documento e indexar")
    _p(story, styles["body"],
       "Completa el documento con el esquema canonico (schema.py) mapeando los campos de "
       "'decision' y llama a self.client.index_event(doc).")
    _p(story, styles["code"], "python src/run_simulation.py")
    _check(story, styles["check"], "los documentos llegan a Elastic (o al mock) con cost_usd &gt; 0.")

    # --- Bloque 3 ---
    _p(story, styles["h1"], "Bloque 3 &middot; El motor que frena el sangrado")
    _bullets(story, styles["bullet"], [
        "<b>TODO #4</b>: si el costo acumulado supera el umbral &rarr; cost_alert.",
        "<b>TODO #5</b>: detecta PII (email/telefono/cedula), marca has_pii y redacta el prompt.",
        "<b>TODO #6</b>: latency_alert por latencia alta y quality_flag por baja calidad.",
    ])
    _p(story, styles["code"], "python src/run_simulation.py")
    _check(story, styles["check"],
           "las consultas problematicas se detectan: PII, latencia y baja calidad marcadas.")
    story.append(PageBreak())

    # --- Bloque 4 ---
    _p(story, styles["h1"], "Bloque 4 &middot; El dashboard en Kibana")
    _bullets(story, styles["bullet"], [
        "Panel 1: costo en el tiempo (line).",
        "Panel 2: tokens por modelo (bar).",
        "Panel 3: latencia p95 (metric).",
        "Panel 4: flags de seguridad y calidad (tabla).",
    ])
    _p(story, styles["body"],
       "Atajo: importa dashboards/llm_observability.ndjson en Kibana "
       "(Stack Management &gt; Saved Objects &gt; Import).")
    _screenshot(story, styles, "kibana-dashboard.png", "Dashboard final con tus datos")
    _check(story, styles["check"], "ves tu propio dashboard con TUS datos de simulacion.")

    # --- Atajos de tiempo ---
    _p(story, styles["h1"], "Atajos de seguridad de tiempo")
    atajos = [
        ["Si vas atrasado en...", "Atajo disponible"],
        ["Bloque 1 (Elastic)", "Usar indice pre-creado via script"],
        ["Bloque 2 (backend)", "Descomentar la solucion (rama solution)"],
        ["Bloque 4 (dashboard)", "Importar el .ndjson pre-armado"],
        ["Todo el lab", "Seguir el hilo en la rama solution"],
    ]
    _table(story, atajos)

    # --- Errores comunes ---
    _p(story, styles["h1"], "Errores comunes y solucion")
    errores = [
        ["Sintoma", "Solucion"],
        ["ModuleNotFoundError", "pip install -r requirements.txt en el venv activo"],
        ["No conecta a Elastic", "Revisa Cloud ID / API Key en .env; usa modo mock si falla"],
        ["cost_usd = 0", "Falta completar el TODO #2 en observer.py"],
        ["No detecta PII", "Falta completar el TODO #5 en decision_engine.py"],
    ]
    _table(story, errores)

    # --- Produccion ---
    _p(story, styles["h1"], "De laboratorio a produccion")
    _bullets(story, styles["bullet"], [
        "Cambiar a un LLM real (OpenAI/Anthropic/Bedrock) es cambiar una sola funcion.",
        "En produccion: volumen, seguridad de credenciales, retencion y APM + OpenTelemetry.",
        "Recursos: repo del taller, documentacion de Elastic y la comunidad.",
    ])
    _p(story, styles["subtitle"], "Hoy dejaste de operar a ciegas.")

    _render(story)
    return OUTPUT


def _table(story, data):
    table = Table(data, colWidths=[2.4 * inch, 4.0 * inch])
    table.setStyle(TableStyle(table_style(FONTS, 2)))
    story.append(table)
    story.append(Spacer(1, 10))


def _render(story):
    doc = BaseDocTemplate(
        OUTPUT, pagesize=LETTER,
        leftMargin=0.8 * inch, rightMargin=0.8 * inch,
        topMargin=0.9 * inch, bottomMargin=0.9 * inch,
        title="Tutorial - Taller PyCon", author="Roberto Bedoya / NowBit",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    callback = make_page_callback(LOGO_DARK, FONTS)
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=callback)])
    doc.build(story)


if __name__ == "__main__":
    path = build()
    print(f"TUTORIAL.pdf generado: {path}")
