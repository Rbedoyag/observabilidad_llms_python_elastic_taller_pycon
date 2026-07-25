"""Genera el TUTORIAL.pdf paso a paso del taller con branding NowBit.

Estructura del taller (4 partes):
  1. Teoria (presentacion) — el asistente solo escucha.
  2. Demo del ponente — el asistente solo observa.
  3. Hands-on (este PDF) — el asistente construye con mock.
  4. Cierre / Q&A.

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
        "title": ParagraphStyle(
            "title", fontName=FONTS["bold"], fontSize=24,
            textColor=gray, leading=28, alignment=TA_CENTER,
        ),
        "subtitle": ParagraphStyle(
            "subtitle", fontName=FONTS["regular"], fontSize=13,
            textColor=teal, leading=18, alignment=TA_CENTER,
        ),
        "h1": ParagraphStyle(
            "h1", fontName=FONTS["bold"], fontSize=17,
            textColor=gray, leading=22, spaceBefore=6, spaceAfter=6,
        ),
        "h2": ParagraphStyle(
            "h2", fontName=FONTS["bold"], fontSize=13,
            textColor=gray, leading=17, spaceBefore=8, spaceAfter=4,
        ),
        "body": ParagraphStyle(
            "body", fontName=FONTS["regular"], fontSize=10.5,
            textColor=gray, leading=15, spaceAfter=4,
        ),
        "bullet": ParagraphStyle(
            "bullet", fontName=FONTS["regular"], fontSize=10.5,
            textColor=gray, leading=15, leftIndent=14, spaceAfter=2,
        ),
        "code": ParagraphStyle(
            "code", fontName="Courier", fontSize=9.5,
            textColor=gray, backColor=BRAND["gray_light"],
            leading=13, leftIndent=6, spaceBefore=4, spaceAfter=6,
            borderPadding=6,
        ),
        "check": ParagraphStyle(
            "check", fontName=FONTS["bold"], fontSize=10.5,
            textColor=teal, leading=15, spaceBefore=4, spaceAfter=8,
            leftIndent=6,
        ),
        "note": ParagraphStyle(
            "note", fontName=FONTS["regular"], fontSize=9.5,
            textColor=BRAND["gray_mid"], leading=13,
            backColor="#F6F6F7", borderPadding=6, spaceAfter=6,
        ),
    }


def _p(story, style, text):
    story.append(Paragraph(text, style))


def _bullets(story, style, items):
    for it in items:
        story.append(Paragraph(f"&bull;&nbsp;&nbsp;{it}", style))


def _check(story, style, text):
    story.append(Paragraph(f"&raquo;&nbsp; Checkpoint: {text}", style))


def _screenshot(story, styles, filename, caption):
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


def _table(story, data, widths=None):
    table = Table(data, colWidths=widths or [2.4 * inch, 4.0 * inch])
    table.setStyle(TableStyle(table_style(FONTS, len(data[0]))))
    story.append(table)
    story.append(Spacer(1, 10))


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
        story.append(Spacer(1, 1.0 * inch))
        story.append(logo)
    story.append(Spacer(1, 0.4 * inch))
    _p(story, styles["title"], "Tu LLM esta sangrando dinero<br/>y Python puede pararlo")
    story.append(Spacer(1, 0.15 * inch))
    _p(
        story, styles["subtitle"],
        "Taller PyCon Colombia &middot; Observabilidad de LLM con Python + Elastic",
    )
    story.append(Spacer(1, 0.1 * inch))
    _p(story, styles["subtitle"], "Ponente: Roberto Bedoya")
    story.append(Spacer(1, 0.3 * inch))
    _p(story, styles["body"],
       "<para alignment='center'>Guia del asistente (Parte 3 &mdash; Hands-on).<br/>"
       "La teoria y la demo en vivo las hace el ponente; tu construyes el torniquete.</para>")
    story.append(PageBreak())

    # --- Como esta organizado el taller ---
    _p(story, styles["h1"], "Como esta organizado el taller (120 min)")
    _table(story, [
        ["Parte", "Que pasa", "Tu rol"],
        ["1. Teoria (~32 min)", "Presentacion: diagnostico de los 3 sangrados", "Escuchas"],
        ["2. Demo (~8 min)", "El ponente corre un LLM local y lo muestra en Kibana", "Observas"],
        ["3. Hands-on (~65 min)", "Completas TODOs con mock (+ Elastic opcional)", "Construyes"],
        ["4. Cierre (~15 min)", "Q&A, rezagados y camino a produccion", "Preguntas"],
    ], widths=[1.7 * inch, 2.8 * inch, 1.9 * inch])
    _p(story, styles["note"],
       "<b>Importante:</b> no necesitas instalar Ollama ni un modelo local. "
       "La demo con LLM real la hace el ponente. Tu trabajas en modo <b>mock</b>.")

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

    # --- Parte 2 (solo observar) ---
    _p(story, styles["h1"], "Parte 2 &middot; Demo del ponente (solo observas)")
    _p(story, styles["body"],
       "El ponente corre <font face='Courier'>python src/demo_live.py</font> en su laptop "
       "(Ollama o mock) y muestra en Kibana: costo, PII redactada, latencia y calidad.")
    _bullets(story, styles["bullet"], [
        "Veras un LLM real (o mock) pasar por la misma tuberia que tu vas a construir.",
        "No copies credenciales del proyector. No instales modelos en este momento.",
        "Tu momento llega en la Parte 3 con el modo mock.",
    ])

    # --- Bloque 0 ---
    _p(story, styles["h1"], "Parte 3 &middot; Bloque 0 &mdash; Verificacion de ambiente")
    _p(story, styles["body"], "Todo el hands-on funciona en modo <b>mock</b> sin credenciales.")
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
        "Crea un deployment <b>Hosted</b> (Elasticsearch + Kibana), no un proyecto Serverless "
        "de Observability: ahi no hay Cloud ID clasico.",
        "Copia el <b>Cloud ID</b> (Deployment &gt; Manage) y crea una <b>API Key</b> "
        "(Kibana &gt; Stack Management &gt; Security &gt; API Keys).",
    ])
    _p(story, styles["h2"], "TODO #1 &middot; Credenciales en .env")
    _p(story, styles["code"], "ELASTIC_CLOUD_ID=...<br/>ELASTIC_API_KEY=...")
    _screenshot(story, styles, "elastic-credentials.png", "Donde encontrar Cloud ID y API Key")
    _check(story, styles["check"], "el indice 'llm-observability' aparece en Kibana con su mapping.")
    _p(story, styles["note"],
       "Sin Elastic? Sigue en mock: los eventos se imprimen en consola. No te detengas.")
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
    _p(story, styles["h2"], "Paso A &middot; Data view (obligatorio)")
    _bullets(story, styles["bullet"], [
        "Stack Management &gt; Data Views &gt; Create data view.",
        "Index pattern: <b>llm-observability</b> &middot; Timestamp field: <b>timestamp</b>.",
        "Abre Discover, rango <b>Last 24 hours</b>, y confirma que ves tus documentos.",
    ])
    _p(story, styles["h2"], "Paso B &middot; Los 4 paneles")
    _bullets(story, styles["bullet"], [
        "Panel 1: costo en el tiempo (line) &mdash; Sum <font face='Courier'>cost_usd</font>.",
        "Panel 2: tokens por modelo (bar) &mdash; Sum <font face='Courier'>total_tokens</font> "
        "+ Terms <font face='Courier'>model</font>.",
        "Panel 3: latencia p95 (metric) &mdash; Percentile 95 de "
        "<font face='Courier'>latency_ms</font>.",
        "Panel 4: flags (tabla) &mdash; Count + Terms "
        "<font face='Courier'>quality_flag</font> / <font face='Courier'>has_pii</font>.",
    ])
    _p(story, styles["h2"], "Atajo de tiempo")
    _p(story, styles["body"],
       "Importa <font face='Courier'>dashboards/llm_observability.ndjson</font> "
       "(Stack Management &gt; Saved Objects &gt; Import, overwrite ON). "
       "Abre el dashboard <b>Observabilidad de LLM - NowBit</b> (no crees uno vacio). "
       "Detalle: <font face='Courier'>dashboards/README.md</font>.")
    _p(story, styles["note"],
       "Si ves <i>indexPatternLoad requires the id argument</i>: falta el Data view. "
       "Crearlo (Paso A) y armar los paneles a mano (Paso B).")
    _screenshot(story, styles, "kibana-dashboard.png", "Dashboard final con tus datos")
    _check(story, styles["check"], "ves tu propio dashboard con TUS datos de simulacion.")

    # --- Atajos ---
    _p(story, styles["h1"], "Atajos de seguridad de tiempo")
    _table(story, [
        ["Si vas atrasado en...", "Atajo disponible"],
        ["Bloque 1 (Elastic)", "Quedate en mock; no bloquea el resto"],
        ["Bloque 2 (backend)", "Rama solution: git switch solution"],
        ["Bloque 4 (dashboard)", "Importar el .ndjson pre-armado"],
        ["Todo el lab", "Seguir el hilo en la rama solution"],
    ])

    # --- Errores ---
    _p(story, styles["h1"], "Errores comunes y solucion")
    _table(story, [
        ["Sintoma", "Solucion"],
        ["ModuleNotFoundError", "pip install -r requirements.txt en el venv activo"],
        ["No conecta a Elastic", "Usa Hosted + Cloud ID; sigue en mock si falla"],
        ["cost_usd = 0", "TODO #2 (observer) o Ollama (precio local = 0, es normal)"],
        ["No detecta PII", "Falta completar el TODO #5 en decision_engine.py"],
        ["Dashboard vacio / indexPatternLoad", "Crea Data view llm-observability + timestamp; Discover 24h"],
        ["Quiero Ollama", "Opcional DESPUES del taller: LLM_PROVIDER=ollama en .env"],
    ])

    # --- Parte 4 ---
    _p(story, styles["h1"], "Parte 4 &middot; De laboratorio a produccion")
    _bullets(story, styles["bullet"], [
        "Cambiar a un LLM real (OpenAI/Anthropic/Bedrock/Ollama) es cambiar el provider "
        "en .env (y, si aplica, una sola funcion).",
        "En produccion: volumen, seguridad de credenciales, retencion y APM + OpenTelemetry.",
        "Recursos: repo del taller, documentacion de Elastic y la comunidad.",
    ])
    _p(story, styles["subtitle"], "Hoy dejaste de operar a ciegas.")

    _render(story)
    return OUTPUT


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
