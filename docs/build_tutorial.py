"""Genera el TUTORIAL.pdf paso a paso del taller con branding NowBit.

Guía del asistente (Parte 3 — Hands-on). Alineada a:
  Teoría ~12 min · Demo ~10 min · Hands-on ~83 min (~70%) · Cierre ~15 min.

Uso:
    python docs/build_tutorial.py
"""

from __future__ import annotations

import os

from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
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
TEAL = BRAND["teal"]
GRAY = BRAND["gray"]


def _styles() -> dict[str, ParagraphStyle]:
    return {
        "title": ParagraphStyle(
            "title", fontName=FONTS["bold"], fontSize=22,
            textColor=GRAY, leading=26, alignment=TA_CENTER,
        ),
        "subtitle": ParagraphStyle(
            "subtitle", fontName=FONTS["regular"], fontSize=12,
            textColor=TEAL, leading=16, alignment=TA_CENTER, spaceAfter=4,
        ),
        "h1": ParagraphStyle(
            "h1", fontName=FONTS["bold"], fontSize=15,
            textColor=GRAY, leading=19, spaceBefore=4, spaceAfter=4,
        ),
        "h2": ParagraphStyle(
            "h2", fontName=FONTS["bold"], fontSize=12,
            textColor=GRAY, leading=15, spaceBefore=8, spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "body", fontName=FONTS["regular"], fontSize=10,
            textColor=GRAY, leading=14, spaceAfter=3, alignment=TA_JUSTIFY,
        ),
        "bullet": ParagraphStyle(
            "bullet", fontName=FONTS["regular"], fontSize=10,
            textColor=GRAY, leading=13.5, leftIndent=12, spaceAfter=2,
        ),
        "code": ParagraphStyle(
            "code", fontName="Courier", fontSize=8.5,
            textColor=GRAY, backColor=BRAND["gray_light"],
            leading=11.5, leftIndent=4, spaceBefore=3, spaceAfter=5,
            borderPadding=5,
        ),
        "check": ParagraphStyle(
            "check", fontName=FONTS["bold"], fontSize=10,
            textColor=TEAL, leading=13.5, spaceBefore=4, spaceAfter=6,
            leftIndent=4,
        ),
        "note": ParagraphStyle(
            "note", fontName=FONTS["regular"], fontSize=9,
            textColor=BRAND["gray_mid"], leading=12,
            backColor="#F6F6F7", borderPadding=5, spaceAfter=5, spaceBefore=2,
        ),
        "time": ParagraphStyle(
            "time", fontName=FONTS["bold"], fontSize=9.5,
            textColor=TEAL, leading=12, spaceAfter=4,
        ),
        "center": ParagraphStyle(
            "center", fontName=FONTS["regular"], fontSize=10,
            textColor=GRAY, leading=14, alignment=TA_CENTER, spaceAfter=4,
        ),
    }


def _p(story, style, text):
    story.append(Paragraph(text, style))


def _bullets(story, style, items):
    for it in items:
        story.append(Paragraph(f"&bull;&nbsp;&nbsp;{it}", style))


def _check(story, style, text):
    story.append(Paragraph(f"<b>Deberías ver:</b> {text}", style))


def _rule(story):
    story.append(Spacer(1, 2))
    story.append(HRFlowable(width="100%", thickness=1.5, color=TEAL, spaceAfter=8))


def _screenshot(story, styles, filename, caption):
    path = os.path.join(IMAGES, filename)
    if os.path.isfile(path):
        img = Image(path)
        max_w = 6.2 * inch
        if img.imageWidth > max_w:
            ratio = max_w / img.imageWidth
            img.drawWidth = max_w
            img.drawHeight = img.imageHeight * ratio
        story.append(img)
    else:
        _p(story, styles["note"], f"[Captura de referencia: {caption}]")
    story.append(Spacer(1, 4))


def _table(story, data, widths=None):
    table = Table(data, colWidths=widths)
    table.setStyle(TableStyle(table_style(FONTS, len(data[0]))))
    story.append(table)
    story.append(Spacer(1, 8))


def build() -> str:
    S = _styles()
    story: list = []

    # ----- Portada -----
    if os.path.isfile(LOGO_DARK):
        logo = Image(LOGO_DARK)
        ratio = (2.0 * inch) / logo.imageWidth
        logo.drawWidth = 2.0 * inch
        logo.drawHeight = logo.imageHeight * ratio
        logo.hAlign = "CENTER"
        story.append(Spacer(1, 0.7 * inch))
        story.append(logo)
    story.append(Spacer(1, 0.35 * inch))
    _p(story, S["title"], "Tu LLM está sangrando dinero<br/>y Python puede pararlo")
    story.append(Spacer(1, 0.12 * inch))
    _p(story, S["subtitle"],
       "Taller PyCon Colombia · Observabilidad de LLM con Python + Elastic")
    _p(story, S["subtitle"], "Ponente: Roberto Bedoya · NowBit")
    story.append(Spacer(1, 0.25 * inch))
    _p(story, S["center"],
       "<b>Guía del asistente — Parte 3 (Hands-on)</b><br/>"
       "Síguela bloque a bloque mientras construyes.<br/>"
       "La teoría corta y la demo en vivo las hace el ponente.")
    story.append(Spacer(1, 0.2 * inch))
    _p(story, S["note"],
       "<b>Cómo usar esta guía:</b> objetivo → pasos → TODO → comando → checkpoint. "
       "Si te trabas, usa el atajo del bloque (<b>mock</b> o "
       "<font face='Courier'>git switch solution</font>). "
       "Levanta la mano: el ponente circula para ayudarte.")
    story.append(PageBreak())

    # ----- Organización -----
    _p(story, S["h1"], "Cómo está organizado el taller (120 min)")
    _rule(story)
    _p(story, S["body"],
       "La mayor parte del tiempo es <b>práctica (~70%)</b>. La teoría es corta: "
       "contexto de negocio (plata + seguridad) y el decorador Python como solución "
       "elegante, no invasiva y fácil de integrar.")
    _table(story, [
        ["Parte", "Tiempo", "Qué pasa", "Tu rol"],
        ["1. Teoría", "~12 min", "3 sangrados + Python como torniquete", "Escuchas"],
        ["2. Demo", "~10 min", "LLM local del ponente + Kibana", "Observas"],
        ["3. Hands-on", "~83 min", "Completas # TODO con mock (+ Elastic opcional)", "Construyes"],
        ["4. Cierre", "~15 min", "Q&A, rezagados y camino a producción", "Preguntas"],
    ], widths=[1.15 * inch, 0.85 * inch, 3.0 * inch, 1.15 * inch])
    _p(story, S["note"],
       "<b>Importante:</b> no instales Ollama ni un modelo. "
       "La demo con <font face='Courier'>llama3.2:3b</font> la hace el ponente. "
       "Tú trabajas en <b>mock</b>. Elastic es opcional.")

    _p(story, S["h2"], "Mapa del hands-on — ~83 min")
    _table(story, [
        ["Bloque", "Min", "Archivo clave", "TODO"],
        ["0 · Ambiente", "5", "check_setup.py", "—"],
        ["1 · Elastic + índice", "12", ".env + schema.py", "#1"],
        ["2 · Backend que captura", "22", "observer.py", "#2 y #3"],
        ["3 · Motor de decisión", "22", "decision_engine.py", "#4 #5 #6"],
        ["4 · Dashboard Kibana", "22", "dashboards/*.ndjson", "—"],
    ], widths=[1.85 * inch, 0.55 * inch, 2.2 * inch, 1.55 * inch])

    # ----- Qué vas a construir -----
    _p(story, S["h1"], "Qué vas a construir")
    _rule(story)
    _screenshot(story, S, "architecture-overview.png", "Diagrama de arquitectura")
    _p(story, S["code"],
       "Simulador LLM ──▶ Backend Python ──▶ Elastic / mock<br/>"
       "(mock)              (captura + decide)   (índice + Kibana)<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;│<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;▼<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
       "Motor de decisión<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(alerta costo · PII · latencia/calidad)")
    _p(story, S["h2"], "Los 3 sangrados")
    _bullets(story, S["bullet"], [
        "<b>#1 Tokens</b> → costo → <font face='Courier'>cost_alert</font>",
        "<b>#2 Fallos silenciosos</b> → "
        "<font face='Courier'>latency_alert</font> + <font face='Courier'>quality_flag</font>",
        "<b>#3 Seguridad / PII</b> → <font face='Courier'>has_pii</font> + prompt redactado "
        "(Ley 1581 / OWASP LLM02)",
    ])
    _p(story, S["body"],
       "El decorador <b>observa</b>. El motor <b>decide y actúa</b>. "
       "Cada acción queda en el índice: trazabilidad.")
    story.append(PageBreak())

    # ----- Parte 2 -----
    _p(story, S["h1"], "Parte 2 · Demo del ponente (solo observas)")
    _p(story, S["time"], "⏱ ~10 min · No tocas código todavía")
    _rule(story)
    _p(story, S["body"],
       "El ponente corre <font face='Courier'>python src/demo_live.py</font> "
       "(Ollama o mock) y muestra en Kibana: costo, PII, latencia y calidad.")
    _bullets(story, S["bullet"], [
        "Es la misma tubería que vas a construir en mock.",
        "No copies credenciales del proyector. No instales modelos.",
        "Cuando diga «abran su terminal», empieza el Bloque 0.",
    ])

    # ===== BLOQUE 0 =====
    _p(story, S["h1"], "Bloque 0 · Verificación de ambiente")
    _p(story, S["time"], "⏱ ~5 min · Sin TODO")
    _rule(story)
    _p(story, S["body"],
       "<b>Objetivo:</b> entorno listo. El taller funciona en <b>mock</b> sin credenciales.")
    _p(story, S["h2"], "Pasos")
    _p(story, S["code"],
       "python -m venv .venv<br/>"
       "# Windows: .venv\\Scripts\\activate<br/>"
       "# macOS/Linux: source .venv/bin/activate<br/>"
       "pip install -r requirements.txt<br/>"
       "cp .env.example .env<br/>"
       "# PowerShell: Copy-Item .env.example .env<br/>"
       "python check_setup.py")
    _check(story, S["check"],
           "<font face='Courier'>[ OK ]</font> en Python y dependencias del núcleo.")
    _p(story, S["note"],
       "<b>Atajo:</b> si algo falla → "
       "<font face='Courier'>git switch mock-only</font> y sigue. "
       "No te quedes atrás por Docker o Elastic.")
    story.append(PageBreak())

    # ===== BLOQUE 1 =====
    _p(story, S["h1"], "Bloque 1 · Elastic Cloud y el índice")
    _p(story, S["time"], "⏱ ~12 min · TODO #1")
    _rule(story)
    _p(story, S["body"],
       "<b>Objetivo:</b> (opcional) conectar Elastic Hosted y dejar listo el índice "
       "<font face='Courier'>llm-observability</font>. Sin Elastic, sigues en mock.")
    _p(story, S["h2"], "Pasos (si usas Elastic)")
    _bullets(story, S["bullet"], [
        "Crea un deployment <b>Hosted</b> (Elasticsearch + Kibana), "
        "<b>no</b> Serverless Observability (ahí no hay Cloud ID clásico).",
        "Copia el <b>Cloud ID</b> (Deployment → Manage).",
        "Crea una <b>API Key</b> (Kibana → Stack Management → Security → API Keys).",
    ])
    _p(story, S["h2"], "TODO #1 · Credenciales en .env")
    _p(story, S["code"],
       "ELASTIC_CLOUD_ID=...tu cloud id...<br/>"
       "ELASTIC_API_KEY=...tu api key...<br/>"
       "ELASTIC_INDEX=llm-observability")
    _p(story, S["body"],
       "Los nombres de campo del índice están en "
       "<font face='Courier'>src/schema.py</font> (esquema canónico). "
       "No los renombres: código, índice y Kibana hablan el mismo idioma.")
    _screenshot(story, S, "elastic-credentials.png", "Dónde encontrar Cloud ID y API Key")
    _check(story, S["check"],
           "con Elastic: el índice aparece en Kibana. Sin Elastic: al correr la simulación "
           "verás líneas <font face='Courier'>[mock] Evento #...</font> en consola.")
    _p(story, S["note"],
       "<b>Atajo:</b> sin Elastic o sin tiempo → deja .env sin credenciales y sigue. "
       "El cliente mock usa la misma interfaz.")
    story.append(PageBreak())

    # ===== BLOQUE 2 =====
    _p(story, S["h1"], "Bloque 2 · El backend que captura")
    _p(story, S["time"], "⏱ ~22 min · TODO #2 y #3 · Archivo: src/observer.py")
    _rule(story)
    _p(story, S["body"],
       "<b>Objetivo:</b> el decorador envuelve la llamada al LLM, calcula tokens/costo "
       "y arma el documento. <b>No reescribe</b> el LLM: es elegante y no invasivo.")
    _p(story, S["body"],
       "El ponente abrirá en proyector: "
       "<font face='Courier'>simulate()</font>, "
       "<font face='Courier'>estimate_cost()</font> y "
       "<font face='Courier'>observe()</font>. Luego tú completas.")
    _p(story, S["h2"], "TODO #2 · Tokens y costo")
    _p(story, S["body"],
       "En <font face='Courier'>Observer.process</font>: calcula "
       "<font face='Courier'>prompt_tokens</font>, "
       "<font face='Courier'>completion_tokens</font>, "
       "<font face='Courier'>total_tokens</font> y "
       "<font face='Courier'>cost_usd</font>.")
    _bullets(story, S["bullet"], [
        "Pista: <font face='Courier'>count_tokens(...)</font> si el mock no reporta tokens.",
        "Pista: <font face='Courier'>estimate_cost(provider, model, ...)</font> en "
        "<font face='Courier'>pricing.py</font>.",
        "Fórmula: (tok_in/1000)×precio_in + (tok_out/1000)×precio_out.",
    ])
    _p(story, S["h2"], "TODO #3 · Armar el documento e indexar")
    _p(story, S["body"],
       "Completa el dict con el esquema canónico. Mapea los campos de "
       "<font face='Courier'>decision</font>. Usa "
       "<font face='Courier'>decision.redacted_prompt</font> como "
       "<font face='Courier'>prompt</font>. Llama a "
       "<font face='Courier'>self.client.index_event(doc)</font>.")
    _p(story, S["code"], "python src/run_simulation.py")
    _check(story, S["check"],
           "eventos indexados (Elastic o mock) con <font face='Courier'>cost_usd &gt; 0</font>. "
           "En consola pueden aparecer flechas "
           "<font face='Courier'>→ [PII]</font> / "
           "<font face='Courier'>→ [COSTO]</font> (acciones del motor).")
    _p(story, S["note"],
       "<b>Atajo:</b> <font face='Courier'>git switch solution</font> y sigue el hilo visual. "
       "Luego vuelve a <font face='Courier'>main</font> si quieres reintentar los TODO.")
    story.append(PageBreak())

    # ===== BLOQUE 3 =====
    _p(story, S["h1"], "Bloque 3 · El motor que frena el sangrado")
    _p(story, S["time"], "⏱ ~22 min · TODO #4 #5 #6 · Archivo: src/decision_engine.py")
    _rule(story)
    _p(story, S["body"],
       "<b>Objetivo:</b> Python no solo observa: <b>decide y actúa</b>. "
       "Este es el corazón del título del taller.")
    _p(story, S["body"],
       "El ponente recorrerá <font face='Courier'>evaluate()</font> en proyector. "
       "Tú completas las 3 reglas:")
    _table(story, [
        ["TODO", "Sangrado", "Qué hacer"],
        ["#4", "#1 Tokens", "Acumula cost_usd; si supera el umbral → cost_alert = True"],
        ["#5", "#3 Seguridad", "Detecta PII con regex; marca has_pii y REDACTA el prompt"],
        ["#6", "#2 Fallos", "latency_alert si latencia alta; quality_flag si respuesta pobre"],
    ], widths=[0.7 * inch, 1.2 * inch, 4.3 * inch])
    _p(story, S["body"],
       "Umbrales en <font face='Courier'>.env</font>: "
       "<font face='Courier'>COST_ALERT_THRESHOLD_USD</font> y "
       "<font face='Courier'>LATENCY_ALERT_MS</font>.")
    _p(story, S["code"], "python src/run_simulation.py")
    _check(story, S["check"],
           "en el resumen: al menos 1 flag de PII, 1 de latencia y 1 de baja calidad. "
           "En consola: líneas <font face='Courier'>→ [PII] bloqueado y redactado: ...</font>")
    _p(story, S["note"],
       "<b>Atajo:</b> mira la solución en "
       "<font face='Courier'>git switch solution</font> → "
       "<font face='Courier'>src/decision_engine.py</font>. "
       "El checkpoint es ver las <b>acciones</b>, no solo «corrió sin error».")
    story.append(PageBreak())

    # ===== BLOQUE 4 =====
    _p(story, S["h1"], "Bloque 4 · El dashboard en Kibana")
    _p(story, S["time"], "⏱ ~22 min · Sin TODO de código")
    _rule(story)
    _p(story, S["body"],
       "<b>Objetivo:</b> ver tus datos: costo, tokens, latencia y flags. "
       "Lo que Python escribió, Kibana lo muestra.")
    _p(story, S["note"],
       "Si estás solo en mock (sin Elastic), este bloque es opcional: "
       "la consola ya mostró las decisiones. Si tienes Elastic, sigue.")

    _p(story, S["h2"], "Paso A · Data view (una vez)")
    _bullets(story, S["bullet"], [
        "Stack Management → Data Views → Create data view.",
        "Index pattern: <b>llm-observability</b> · Timestamp field: <b>timestamp</b>.",
        "Discover → rango <b>Last 24 hours</b> → confirma tus documentos.",
        "Si acabas de recrear el índice: Refresh field list en el Data view.",
    ])

    _p(story, S["h2"], "Paso B · Importar el dashboard (ruta recomendada)")
    _bullets(story, S["bullet"], [
        "Stack Management → Saved Objects → Import.",
        "Archivo: <font face='Courier'>dashboards/llm_observability.ndjson</font>.",
        "Activa <b>Overwrite</b> / conflicto: overwrite.",
        "Abre el dashboard <b>Observabilidad de LLM - NowBit</b> "
        "(no crees un dashboard vacío).",
    ])
    _p(story, S["body"],
       "Detalle extra: <font face='Courier'>dashboards/README.md</font>. "
       "Si el import falla, arma paneles con Lens "
       "(ver <font face='Courier'>dashboards/CREAR_AHORA.md</font>).")
    _p(story, S["h2"], "Qué deberías ver en el dashboard")
    _bullets(story, S["bullet"], [
        "Costo total / costo en el tiempo (<font face='Courier'>cost_usd</font>).",
        "Tokens por modelo (<font face='Courier'>total_tokens</font>).",
        "Latencia (p95 de <font face='Courier'>latency_ms</font>).",
        "Flags de seguridad / calidad (<font face='Courier'>has_pii</font>, "
        "<font face='Courier'>quality_flag</font>).",
    ])
    _screenshot(story, S, "kibana-dashboard.png", "Dashboard final con tus datos")
    _check(story, S["check"],
           "tu dashboard (o Discover) muestra TUS eventos de la simulación "
           "con costo, tokens y flags.")
    story.append(PageBreak())

    # ----- Atajos -----
    _p(story, S["h1"], "Atajos de seguridad de tiempo")
    _rule(story)
    _table(story, [
        ["Si vas atrasado en…", "Atajo"],
        ["Bloque 1 (Elastic)", "Quédate en mock; no bloquea el resto"],
        ["Bloque 2 (backend)", "git switch solution y sigue el hilo"],
        ["Bloque 3 (motor)", "Abre decision_engine.py en solution"],
        ["Bloque 4 (dashboard)", "Importa el .ndjson; Data view con timestamp"],
        ["Todo el lab", "Rama solution + consola / Kibana del ponente"],
    ], widths=[2.2 * inch, 4.0 * inch])

    # ----- Errores -----
    _p(story, S["h1"], "Errores comunes y solución")
    _rule(story)
    _table(story, [
        ["Síntoma", "Solución"],
        ["ModuleNotFoundError", "pip install -r requirements.txt (venv activo)"],
        ["No conecta a Elastic", "Usa Hosted + Cloud ID; o sigue en mock"],
        ["cost_usd = 0 en mock", "Completa TODO #2 en observer.py"],
        ["No detecta PII", "Completa TODO #5 en decision_engine.py"],
        ["Dashboard vacío", "Data view + Last 24h + Refresh fields"],
        ["indexPatternLoad…", "Falta Data view; créalo y reimporta o usa Lens"],
        ["Quiero Ollama", "Opcional DESPUÉS: LLM_PROVIDER=ollama, OLLAMA_MODEL=llama3.2:3b"],
    ], widths=[2.0 * inch, 4.2 * inch])

    # ----- Parte 4 -----
    _p(story, S["h1"], "Parte 4 · De laboratorio a producción")
    _rule(story)
    _bullets(story, S["bullet"], [
        "Cambiar de mock a OpenAI / Anthropic / Bedrock / Ollama = el "
        "<font face='Courier'>provider</font> en <font face='Courier'>.env</font>.",
        "En producción: secretos, retención, volumen, APM + OpenTelemetry.",
        "El decorador sigue siendo el mismo patrón: observar sin reescribir el LLM.",
    ])
    story.append(Spacer(1, 0.25 * inch))
    _p(story, S["subtitle"], "Hoy dejaste de operar a ciegas.")

    _render(story)
    return OUTPUT


def _render(story):
    doc = BaseDocTemplate(
        OUTPUT, pagesize=LETTER,
        leftMargin=0.75 * inch, rightMargin=0.75 * inch,
        topMargin=0.85 * inch, bottomMargin=0.85 * inch,
        title="Tutorial - Taller PyCon",
        author="Roberto Bedoya / NowBit",
    )
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    callback = make_page_callback(LOGO_DARK, FONTS)
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=callback)])
    doc.build(story)


if __name__ == "__main__":
    path = build()
    print(f"TUTORIAL.pdf generado: {path}")
