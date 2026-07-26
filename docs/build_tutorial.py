"""Genera el TUTORIAL.pdf paso a paso del taller con branding NowBit.

Guía del asistente y del ponente (Parte 3 — Hands-on). Alineada a:
  Teoría ~12 min · Demo ~10 min · Hands-on ~83 min (~70%) · Cierre ~15 min.

Uso (desde la carpeta observabilidad/):
    python docs/build_tutorial.py
"""

from __future__ import annotations

import os

from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    Image,
    KeepTogether,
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

REPO_URL = "https://github.com/Rbedoyag/observabilidad_llms_python_elastic_taller_pycon.git"
REPO_NAME = "observabilidad_llms_python_elastic_taller_pycon"

FONTS = register_fonts()
TEAL = BRAND["teal"]
GRAY = BRAND["gray"]


def _styles() -> dict[str, ParagraphStyle]:
    return {
        "title": ParagraphStyle(
            "title", fontName=FONTS["bold"], fontSize=20,
            textColor=GRAY, leading=24, alignment=TA_CENTER,
        ),
        "subtitle": ParagraphStyle(
            "subtitle", fontName=FONTS["regular"], fontSize=11,
            textColor=TEAL, leading=15, alignment=TA_CENTER, spaceAfter=3,
        ),
        "h1": ParagraphStyle(
            "h1", fontName=FONTS["bold"], fontSize=14,
            textColor=GRAY, leading=18, spaceBefore=2, spaceAfter=3,
        ),
        "h2": ParagraphStyle(
            "h2", fontName=FONTS["bold"], fontSize=11.5,
            textColor=GRAY, leading=14.5, spaceBefore=7, spaceAfter=3,
        ),
        "h3": ParagraphStyle(
            "h3", fontName=FONTS["bold"], fontSize=10.5,
            textColor=TEAL, leading=13.5, spaceBefore=5, spaceAfter=2,
        ),
        "body": ParagraphStyle(
            "body", fontName=FONTS["regular"], fontSize=9.5,
            textColor=GRAY, leading=13, spaceAfter=3, alignment=TA_JUSTIFY,
        ),
        "bullet": ParagraphStyle(
            "bullet", fontName=FONTS["regular"], fontSize=9.5,
            textColor=GRAY, leading=12.5, leftIndent=12, spaceAfter=2,
        ),
        "step": ParagraphStyle(
            "step", fontName=FONTS["regular"], fontSize=9.5,
            textColor=GRAY, leading=12.5, leftIndent=4, spaceAfter=3,
            alignment=TA_LEFT,
        ),
        "code": ParagraphStyle(
            "code", fontName="Courier", fontSize=8,
            textColor=GRAY, backColor=BRAND["gray_light"],
            leading=10.5, leftIndent=3, spaceBefore=2, spaceAfter=4,
            borderPadding=4,
        ),
        "check": ParagraphStyle(
            "check", fontName=FONTS["bold"], fontSize=9.5,
            textColor=TEAL, leading=12.5, spaceBefore=3, spaceAfter=5,
            leftIndent=3,
        ),
        "note": ParagraphStyle(
            "note", fontName=FONTS["regular"], fontSize=8.5,
            textColor=BRAND["gray_mid"], leading=11.5,
            backColor="#F6F6F7", borderPadding=4, spaceAfter=4, spaceBefore=2,
        ),
        "why": ParagraphStyle(
            "why", fontName=FONTS["regular"], fontSize=9,
            textColor=BRAND["gray_mid"], leading=12,
            leftIndent=8, spaceAfter=4, spaceBefore=1,
        ),
        "time": ParagraphStyle(
            "time", fontName=FONTS["bold"], fontSize=9,
            textColor=TEAL, leading=11.5, spaceAfter=3,
        ),
        "center": ParagraphStyle(
            "center", fontName=FONTS["regular"], fontSize=9.5,
            textColor=GRAY, leading=13, alignment=TA_CENTER, spaceAfter=3,
        ),
        "caption": ParagraphStyle(
            "caption", fontName=FONTS["regular"], fontSize=8,
            textColor=BRAND["gray_mid"], leading=10,
            alignment=TA_CENTER, spaceAfter=6, spaceBefore=1,
        ),
        "branch": ParagraphStyle(
            "branch", fontName=FONTS["bold"], fontSize=9,
            textColor="#007079", leading=12,
            backColor="#E8F6F7", borderPadding=4, spaceAfter=5, spaceBefore=2,
        ),
    }


def _p(story, style, text):
    story.append(Paragraph(text, style))


def _bullets(story, style, items):
    for it in items:
        story.append(Paragraph(f"&bull;&nbsp;&nbsp;{it}", style))


def _check(story, style, text):
    story.append(Paragraph(f"<b>✓ Deberías ver:</b> {text}", style))


def _why(story, style, text):
    story.append(Paragraph(f"<b>¿Para qué?</b> {text}", style))


def _rule(story):
    story.append(Spacer(1, 1))
    story.append(HRFlowable(width="100%", thickness=1.5, color=TEAL, spaceAfter=6))


def _screenshot(story, styles, filename, caption, max_w=5.9 * inch, max_h=3.2 * inch):
    """Inserta captura; escala para caber en ancho y alto máximos."""
    path = os.path.join(IMAGES, filename)
    block = []
    if os.path.isfile(path):
        img = Image(path)
        w, h = float(img.imageWidth), float(img.imageHeight)
        ratio = min(max_w / w, max_h / h, 1.0)
        img.drawWidth = w * ratio
        img.drawHeight = h * ratio
        img.hAlign = "CENTER"
        block.append(img)
        block.append(Paragraph(f"<i>{caption}</i>", styles["caption"]))
        story.append(KeepTogether(block))
    else:
        _p(story, styles["note"], f"[Falta captura: {filename} — {caption}]")


def _table(story, data, widths=None):
    table = Table(data, colWidths=widths)
    table.setStyle(TableStyle(table_style(FONTS, len(data[0]))))
    story.append(table)
    story.append(Spacer(1, 6))


def _branch_banner(story, S, text):
    _p(story, S["branch"], f"Rama: {text}")


def build() -> str:
    S = _styles()
    story: list = []

    # ========== PORTADA ==========
    if os.path.isfile(LOGO_DARK):
        logo = Image(LOGO_DARK)
        ratio = (1.85 * inch) / logo.imageWidth
        logo.drawWidth = 1.85 * inch
        logo.drawHeight = logo.imageHeight * ratio
        logo.hAlign = "CENTER"
        story.append(Spacer(1, 0.45 * inch))
        story.append(logo)
    story.append(Spacer(1, 0.25 * inch))
    _p(story, S["title"], "Tu LLM está sangrando dinero<br/>y Python puede pararlo")
    story.append(Spacer(1, 0.08 * inch))
    _p(story, S["subtitle"],
       "Taller PyCon Colombia · Observabilidad de LLM con Python + Elastic")
    _p(story, S["subtitle"], "Ponente: Roberto Bedoya · NowBit")
    story.append(Spacer(1, 0.18 * inch))
    _p(story, S["center"],
       "<b>Guía paso a paso — Parte 3 (Hands-on)</b><br/>"
       "La misma guía la sigue el ponente en pantalla y tú en tu laptop.<br/>"
       "Al final debes ver <b>tus datos</b> en consola y, si puedes, en Kibana.")
    story.append(Spacer(1, 0.14 * inch))
    _p(story, S["note"],
       "<b>Cómo usarla:</b> cada bloque tiene objetivo → conceptos → pasos numerados → "
       "TODO → comando → <b>✓ Deberías ver</b>. "
       "Si te trabas: atajo del bloque o levanta la mano.")
    _p(story, S["code"],
       f"Repo: {REPO_URL}<br/>"
       "Rama de trabajo del taller: <b>main</b> (con # TODO)<br/>"
       "Si te trabas: git switch solution &nbsp;|&nbsp; Plan B sin deps: git switch mock-only")
    story.append(PageBreak())

    # ========== ORGANIZACIÓN ==========
    _p(story, S["h1"], "1. Cómo está organizado el taller (120 min)")
    _rule(story)
    _p(story, S["body"],
       "La mayor parte del tiempo es <b>práctica (~70%)</b>. La teoría es corta: "
       "contexto de negocio y el decorador Python como torniquete elegante.")
    _table(story, [
        ["Parte", "Tiempo", "Qué pasa", "Tu rol"],
        ["1. Teoría", "~12 min", "3 sangrados + Python como torniquete", "Escuchas"],
        ["2. Demo", "~10 min", "LLM local del ponente + Kibana", "Observas"],
        ["3. Hands-on", "~83 min", "Completas # TODO en main (+ Elastic opcional)", "Construyes"],
        ["4. Cierre", "~15 min", "Q&A y camino a producción", "Preguntas"],
    ], widths=[1.1 * inch, 0.8 * inch, 3.1 * inch, 1.1 * inch])

    _p(story, S["h2"], "Mapa del hands-on (~83 min)")
    _table(story, [
        ["Bloque", "Min", "Archivo", "Qué aprendes"],
        ["0 Ambiente", "5", "check_setup.py", "Repo + venv listos"],
        ["1 Elastic + índice", "12", ".env / schema.py", "Dónde viven los eventos (TODO #1)"],
        ["2 Backend captura", "22", "observer.py", "Medir tokens/costo e indexar (#2 #3)"],
        ["3 Motor decisión", "22", "decision_engine.py", "Actuar: costo, PII, latencia (#4–#6)"],
        ["4 Dashboard Kibana", "22", "dashboards/*.ndjson", "Ver el sangrado y el torniquete"],
    ], widths=[1.45 * inch, 0.5 * inch, 1.55 * inch, 2.65 * inch])
    _p(story, S["note"],
       "<b>Importante:</b> no instales Ollama ni un modelo. "
       "La demo con <font face='Courier'>llama3.2:3b</font> la hace el ponente. "
       "Tú trabajas en <b>mock</b>. Elastic es opcional pero recomendado para el Bloque 4.")

    # ========== CLONAR ==========
    _p(story, S["h1"], "2. Clonar el repo y elegir la rama")
    _rule(story)
    _p(story, S["body"],
       "Si aún no tienes el proyecto (o el ponente lo está mostrando en pantalla), "
       "haz esto <b>antes del Bloque 0</b>.")
    _p(story, S["h3"], "Paso A — Clonar")
    _p(story, S["code"],
       "git clone https://github.com/Rbedoyag/observabilidad_llms_python_elastic_taller_pycon.git<br/>"
       f"cd {REPO_NAME}")
    _p(story, S["h3"], "Paso B — Rama del taller")
    _p(story, S["body"],
       "Trabajas en <b>main</b>: ahí están los <font face='Courier'># TODO</font> "
       "para completar. No empieces en <font face='Courier'>solution</font> "
       "(esa es la referencia si te trabas).")
    _p(story, S["code"],
       "git switch main<br/>"
       "git status<br/>"
       "# Debes ver: On branch main")
    _table(story, [
        ["Rama", "Cuándo usarla"],
        ["main", "Durante el taller: completas los TODO"],
        ["solution", "Si te trabas o se acaba el tiempo: ves el resultado"],
        ["mock-only", "Plan B si fallan deps pesadas / Docker"],
    ], widths=[1.3 * inch, 4.9 * inch])
    _check(story, S["check"],
           "carpeta del repo abierta, rama <font face='Courier'>main</font>, "
           "y puedes listar <font face='Courier'>src/</font> y "
           "<font face='Courier'>TUTORIAL.pdf</font>.")
    story.append(PageBreak())

    # ========== QUÉ CONSTRUYES ==========
    _p(story, S["h1"], "3. Qué vas a construir (el concepto)")
    _rule(story)
    _screenshot(story, S, "architecture-overview.png",
                "Arquitectura: simulador → Python (captura + decide) → Elastic/Kibana")
    _p(story, S["code"],
       "Simulador LLM ──▶ Backend Python ──▶ Elastic Cloud / mock<br/>"
       "(mock)              (captura + decide)   (índice + Kibana)<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;│<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
       "Motor de decisión<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;(alerta costo · PII · latencia/calidad)")
    _p(story, S["h2"], "Los 3 sangrados = 3 campos que vas a llenar")
    _bullets(story, S["bullet"], [
        "<b>#1 Tokens / dinero</b> → mides "
        "<font face='Courier'>cost_usd</font> y el motor pone "
        "<font face='Courier'>cost_alert</font>",
        "<b>#2 Fallos silenciosos</b> → "
        "<font face='Courier'>latency_alert</font> + "
        "<font face='Courier'>quality_flag</font>",
        "<b>#3 Seguridad / PII</b> → "
        "<font face='Courier'>has_pii</font> + prompt <b>redactado</b> "
        "(Ley 1581 / OWASP LLM02)",
    ])
    _p(story, S["body"],
       "Frase del taller: el decorador <b>observa</b>; el motor <b>decide y actúa</b>. "
       "Cada acción queda en el índice → luego la ves en el dashboard.")

    _p(story, S["h1"], "Parte 2 · Demo del ponente (solo observas)")
    _p(story, S["time"], "⏱ ~10 min · No tocas código todavía")
    _rule(story)
    _p(story, S["body"],
       "El ponente corre <font face='Courier'>python src/demo_live.py</font> "
       "y muestra en Kibana costo, PII, latencia y calidad. "
       "Es la misma tubería que construirás en mock. "
       "Cuando diga «abran su terminal», empieza el Bloque 0.")
    story.append(PageBreak())

    # ========== BLOQUE 0 ==========
    _p(story, S["h1"], "Bloque 0 · Verificación de ambiente")
    _p(story, S["time"], "⏱ ~5 min · Sin TODO de código")
    _branch_banner(story, S, "<font face='Courier'>main</font> · carpeta del repo clonado")
    _rule(story)
    _p(story, S["body"],
       "<b>Objetivo:</b> Python, dependencias y <font face='Courier'>.env</font> listos. "
       "El taller funciona en <b>mock</b> sin Elastic ni Ollama.")
    _why(story, S["why"],
         "Si el ambiente falla, no llegas a ver datos. Este bloque evita "
         "perder los 22 min del Bloque 2 peleando con el venv.")

    _p(story, S["h2"], "Pasos")
    _p(story, S["step"],
       "<b>1.</b> Confirma la rama y crea el entorno virtual:")
    _p(story, S["code"],
       "git switch main<br/>"
       "python -m venv .venv<br/>"
       "# Windows PowerShell:<br/>"
       ".\\.venv\\Scripts\\Activate.ps1<br/>"
       "# macOS / Linux:<br/>"
       "source .venv/bin/activate")
    _p(story, S["step"],
       "<b>2.</b> Instala dependencias y copia la plantilla de configuración:")
    _p(story, S["code"],
       "pip install -r requirements.txt<br/>"
       "copy .env.example .env<br/>"
       "# PowerShell: Copy-Item .env.example .env<br/>"
       "# macOS/Linux: cp .env.example .env")
    _p(story, S["step"],
       "<b>3.</b> Verifica el ambiente:")
    _p(story, S["code"], "python check_setup.py")
    _check(story, S["check"],
           "líneas <font face='Courier'>[ OK ]</font> en Python y dependencias del núcleo. "
           "Elastic puede salir como opcional / no configurado: está bien.")
    _p(story, S["note"],
       "<b>Atajo:</b> si algo falla → "
       "<font face='Courier'>git switch mock-only</font> y vuelve a "
       "<font face='Courier'>pip install</font> + "
       "<font face='Courier'>check_setup.py</font>. "
       "No te quedes atrás por Docker.")
    story.append(PageBreak())

    # ========== BLOQUE 1 ==========
    _p(story, S["h1"], "Bloque 1 · Elastic Cloud y el índice")
    _p(story, S["time"], "⏱ ~12 min · TODO #1 · Archivos: .env + src/schema.py")
    _branch_banner(story, S, "<font face='Courier'>main</font>")
    _rule(story)
    _p(story, S["body"],
       "<b>Objetivo:</b> dejar un lugar donde vivan los eventos del LLM "
       "(índice <font face='Courier'>llm-observability</font>). "
       "Si no alcanzas Elastic, sigues en <b>mock</b> — misma interfaz en el código.")
    _why(story, S["why"],
         "Sin un índice (real o mock) no hay dashboard. "
         "Las credenciales en <font face='Courier'>.env</font> son el puente "
         "entre tu Python y Elastic Cloud. "
         "<b>Nunca</b> pegues Cloud ID ni API Key en el chat ni en git.")

    _p(story, S["note"],
       "<b>Importante — tipo de deployment:</b> el código del taller usa "
       "<b>Cloud ID</b>, que existe en deployments <b>Hosted</b>. "
       "Si el asistente te lleva a Serverless Observability, busca el enlace "
       "<i>«Looking to try Elastic Cloud Hosted?»</i> o crea un Hosted desde "
       "cloud.elastic.co. En las capturas verás ambos caminos; al final necesitas "
       "la pantalla de Overview con <b>Cloud ID</b>.")

    # --- pantallazos Elastic ---
    _p(story, S["h2"], "Paso 1 — Cuenta / login de Elastic")
    _p(story, S["step"],
       "Entra a <font face='Courier'>https://cloud.elastic.co</font> "
       "(o el link del trial que te pasen). Completa nombre y organización → Continue.")
    _screenshot(story, S, "elastic-login.png",
                "Pantalla de setup: datos de cuenta → Continue", max_h=2.6 * inch)

    _p(story, S["h2"], "Paso 2 — Tipo de producto (Observability)")
    _p(story, S["step"],
       "Si te ofrece <b>Elastic for Observability</b>, puedes seguir el flujo del trial "
       "(incluye Elasticsearch). Pulsa <b>Next</b>. "
       "Recuerda: al final debes terminar en un deployment <b>Hosted</b> con Cloud ID.")
    _screenshot(story, S, "elastic-tipo-despliegue.png",
                "Card «Elastic for Observability» → Next", max_h=2.8 * inch)

    _p(story, S["h2"], "Paso 3 — Región y Launch")
    _p(story, S["step"],
       "Elige región (ej. GCP Iowa) → <b>Launch</b>. "
       "Si ves «Looking to try Elastic Cloud Hosted?», ábrelo para ir a Hosted.")
    _screenshot(story, S, "elastic-servidor-cloud.png",
                "Dónde guardar los datos / región → Launch", max_h=2.5 * inch)

    _p(story, S["h2"], "Paso 4 — Espera a que quede listo")
    _p(story, S["step"],
       "Verás pantallas de progreso («We're launching…» / Finished). "
       "Espera a que el deployment esté verde / healthy.")
    _screenshot(story, S, "elastic-launched.png",
                "Launch en progreso", max_h=2.0 * inch)
    _screenshot(story, S, "elastic-finished.png",
                "Deployment listo (Finished)", max_h=2.2 * inch)
    story.append(PageBreak())

    _p(story, S["h2"], "Paso 5 — Copiar el Cloud ID (Hosted)")
    _p(story, S["step"],
       "En <b>Hosted deployments</b> → tu deployment (ej. "
       "<font face='Courier'>taller_pycon</font>) → Overview. "
       "Copia el <b>Cloud ID</b> (icono de copiar). "
       "<b>Usa el tuyo</b>, no el del proyector.")
    _screenshot(story, S, "elastic-copiar-cloud-id.png",
                "Overview Hosted: Application endpoints + Cloud ID", max_h=3.0 * inch)

    _p(story, S["h2"], "Paso 6 — Crear API Key en Kibana")
    _p(story, S["step"],
       "Abre <b>Kibana</b> desde el deployment → "
       "<b>Stack Management</b> → <b>Security</b> → <b>API keys</b> → Create. "
       "Nombre ej. <font face='Courier'>pycon-taller</font>, tipo "
       "<b>User API key</b> → Create API key. "
       "Copia el valor <b>una sola vez</b> (no se vuelve a mostrar).")
    _screenshot(story, S, "elastic-crear-api-key.png",
                "Create API key: User API key → Create API key", max_h=2.9 * inch)

    _p(story, S["h2"], "TODO #1 · Pegar credenciales en .env")
    _p(story, S["step"],
       "Abre <font face='Courier'>.env</font> (ya lo copiaste del ejemplo) y pega:")
    _p(story, S["code"],
       "ELASTIC_CLOUD_ID=pega_aqui_tu_cloud_id<br/>"
       "ELASTIC_API_KEY=pega_aqui_tu_api_key<br/>"
       "ELASTIC_INDEX=llm-observability")
    _why(story, S["why"],
         "<font face='Courier'>get_client()</font> en "
         "<font face='Courier'>elastic_client.py</font> lee esas variables. "
         "Si están vacías → cliente <b>mock</b> en memoria. "
         "Si están llenas → cliente real contra Elastic. "
         "El resto del código no pregunta: solo llama "
         "<font face='Courier'>ensure_index()</font> e "
         "<font face='Courier'>index_event()</font>.")

    _p(story, S["h2"], "Esquema canónico (no lo renombres)")
    _p(story, S["body"],
       "Abre <font face='Courier'>src/schema.py</font>. Ahí están los nombres de campo "
       "que usarán el backend, el motor y Kibana. "
       "Si renombras un campo, se rompe el dashboard.")
    _p(story, S["code"],
       "model, provider, prompt_tokens, completion_tokens, total_tokens,<br/>"
       "cost_usd, latency_ms, user_id, has_pii, pii_types,<br/>"
       "quality_flag, cost_alert, latency_alert, prompt, response, timestamp")

    _check(story, S["check"],
           "con Elastic: al correr la simulación más adelante verás "
           "<font face='Courier'>[elastic] Credenciales detectadas</font> "
           "e índice creado. Sin Elastic: "
           "<font face='Courier'>[mock] Sin credenciales…</font> y sigues igual.")
    _p(story, S["note"],
       "<b>Atajo (12 min se acaban fácil):</b> deja .env sin Cloud ID/API Key y sigue. "
       "En Bloque 4 miras el dashboard del ponente o importas cuando puedas.")
    story.append(PageBreak())

    # ========== BLOQUE 2 ==========
    _p(story, S["h1"], "Bloque 2 · Backend que captura")
    _p(story, S["time"], "⏱ ~22 min · TODO #2 y #3 · Archivo: src/observer.py")
    _branch_banner(story, S, "<font face='Courier'>main</font> · abre observer.py")
    _rule(story)
    _p(story, S["body"],
       "<b>Objetivo:</b> envolver la llamada al LLM, medir tokens/costo y armar el "
       "documento del esquema canónico. <b>No reescribes</b> el modelo: lo observas.")
    _why(story, S["why"],
         "Sangrado #1 (tokens/dinero) solo se ve si calculas "
         "<font face='Courier'>cost_usd</font>. "
         "Sin el documento indexado, Kibana no tiene nada que graficar.")

    _p(story, S["h2"], "Concepto (el ponente lo proyecta ~3–4 min)")
    _bullets(story, S["bullet"], [
        "<font face='Courier'>llm_simulator.simulate()</font> — un punto de cambio "
        "de provider (mock / Ollama). Tú no lo modificas.",
        "<font face='Courier'>pricing.estimate_cost()</font> — "
        "factura = (tok_in/1000)×precio_in + (tok_out/1000)×precio_out.",
        "<font face='Courier'>Observer.observe()</font> — decorador: "
        "corre el LLM y luego llama a <font face='Courier'>process()</font>.",
        "<font face='Courier'>run_simulation.py</font> — cableado: "
        "<font face='Courier'>observed_simulate = observer.observe(simulate)</font>.",
    ])
    _p(story, S["code"],
       "# Flujo mental<br/>"
       "prompt → simulate() → LLMResponse<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;→ process() mide tokens/costo<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;→ engine.evaluate() (Bloque 3)<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;→ dict canónico → index_event()")

    _p(story, S["h2"], "TODO #2 · Tokens y costo (en process)")
    _p(story, S["step"],
       "En <font face='Courier'>src/observer.py</font>, método "
       "<font face='Courier'>process</font>, reemplaza los ceros:")
    _p(story, S["code"],
       "# Está así al empezar (main):<br/>"
       "prompt_tokens = 0<br/>"
       "completion_tokens = 0<br/>"
       "total_tokens = 0<br/>"
       "cost_usd = 0.0<br/><br/>"
       "# Debes dejar algo equivalente a:<br/>"
       "prompt_tokens = result.prompt_tokens or count_tokens(result.prompt)<br/>"
       "completion_tokens = result.completion_tokens or count_tokens(result.response)<br/>"
       "total_tokens = prompt_tokens + completion_tokens<br/>"
       "cost_usd = estimate_cost(<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;result.provider, result.model,<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;prompt_tokens, completion_tokens<br/>"
       ")")
    _why(story, S["why"],
         "Si el mock no reporta tokens, <font face='Courier'>count_tokens</font> "
         "estima ~4 caracteres por token. "
         "Así enseñas: más texto → más tokens → más costo.")

    _p(story, S["h2"], "TODO #3 · Documento canónico (+ indexado)")
    _p(story, S["step"],
       "Más abajo en el mismo <font face='Courier'>process</font>, el "
       "<font face='Courier'>doc</font> ya tiene model/provider/tokens. "
       "Completa los campos que vienen del motor "
       "(aunque el motor lo llenes en Bloque 3, el cableado es ahora):")
    _p(story, S["code"],
       '"has_pii": decision.has_pii,<br/>'
       '"pii_types": decision.pii_types,<br/>'
       '"quality_flag": decision.quality_flag,<br/>'
       '"cost_alert": decision.cost_alert,<br/>'
       '"latency_alert": decision.latency_alert,<br/>'
       '"prompt": decision.redacted_prompt,&nbsp;&nbsp;# NUNCA el prompt crudo con PII<br/>'
       "# Luego (ya está en el archivo):<br/>"
       "self.client.index_event(doc)")
    _why(story, S["why"],
         "Guardar el prompt <b>redactado</b> evita persistir datos personales. "
         "Es el puente hacia el sangrado #3 (seguridad).")

    _p(story, S["h2"], "Probar")
    _p(story, S["code"], "python src/run_simulation.py")
    _check(story, S["check"],
           "líneas con <font face='Courier'>cost &gt; $0</font> "
           "(mock usa precios x1000 didácticos). "
           "Con Elastic: eventos en el índice. Sin Elastic: "
           "<font face='Courier'>[mock] Evento #…</font>. "
           "Si ves <font face='Courier'>cost=$0.00000</font>, falta TODO #2.")
    _p(story, S["note"],
       "<b>Atajo:</b> <font face='Courier'>git switch solution</font> → "
       "mira <font face='Courier'>observer.py</font> → vuelve a "
       "<font face='Courier'>main</font> y copia la idea (no copies a ciegas: "
       "entiende tokens → costo → doc).")
    story.append(PageBreak())

    # ========== BLOQUE 3 ==========
    _p(story, S["h1"], "Bloque 3 · Motor de decisión (corazón del taller)")
    _p(story, S["time"], "⏱ ~22 min · TODO #4 #5 #6 · Archivo: src/decision_engine.py")
    _branch_banner(story, S, "<font face='Courier'>main</font> · abre decision_engine.py")
    _rule(story)
    _p(story, S["body"],
       "<b>Objetivo:</b> Python no solo observa: <b>decide y actúa</b>. "
       "Aquí se cumple el título: «Python puede pararlo».")
    _why(story, S["why"],
         "Observar la herida no la cierra. Cada regla produce un campo que viaja "
         "al índice y aparece como flecha "
         "<font face='Courier'>→ [PII]</font> / "
         "<font face='Courier'>→ [COSTO]</font> en consola — y luego en Kibana.")

    _p(story, S["h2"], "Concepto (el ponente recorre evaluate ~4–5 min)")
    _table(story, [
        ["TODO", "Sangrado", "Regla → acción → campo"],
        ["#4", "#1 Tokens", "costo acumulado ≥ umbral → cost_alert=True"],
        ["#5", "#3 Seguridad", "regex PII → has_pii + REDACTAR prompt"],
        ["#6", "#2 Fallos", "latencia alta / respuesta pobre → flags"],
    ], widths=[0.65 * inch, 1.15 * inch, 4.35 * inch])
    _p(story, S["body"],
       "Umbrales en <font face='Courier'>.env</font>: "
       "<font face='Courier'>COST_ALERT_THRESHOLD_USD</font> "
       "(recomendado 5.0 con precios mock del taller) y "
       "<font face='Courier'>LATENCY_ALERT_MS</font> (ej. 3000).")

    _p(story, S["h2"], "TODO #4 · Alerta de costo acumulado")
    _p(story, S["step"],
       "Dentro de <font face='Courier'>evaluate()</font>, suma y compara:")
    _p(story, S["code"],
       "self.cumulative_cost += cost_usd<br/>"
       "if self.cumulative_cost &gt;= settings.cost_alert_threshold_usd:<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;decision.cost_alert = True")
    _why(story, S["why"],
         "El estado vive entre requests. Un request barato puede disparar "
         "<font face='Courier'>[COSTO]</font> porque la cuenta ya cruzó el umbral. "
         "Así modelas un presupuesto de API, no solo el costo unitario.")

    _p(story, S["h2"], "TODO #5 · Detectar PII y redactar")
    _p(story, S["step"],
       "Recorre <font face='Courier'>_PII_PATTERNS</font> (email, phone, cedula):")
    _p(story, S["code"],
       "redacted = result.prompt<br/>"
       "for pii_type, pattern in _PII_PATTERNS.items():<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;if pattern.search(redacted):<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;decision.pii_types.append(pii_type)<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;redacted = pattern.sub(<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;"
       "f\"[{pii_type.upper()}_REDACTED]\", redacted)<br/>"
       "decision.has_pii = bool(decision.pii_types)<br/>"
       "decision.redacted_prompt = redacted")
    _why(story, S["why"],
         "No basta detectar: hay que <b>actuar</b> (redactar) antes de indexar. "
         "En producción usarías Presidio u otro servicio; aquí regex didáctico "
         "sobre datos sintéticos.")

    _p(story, S["h2"], "TODO #6 · Latencia y calidad")
    _p(story, S["code"],
       "if result.latency_ms &gt; settings.latency_alert_ms:<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;decision.latency_alert = True<br/>"
       "if self._looks_low_quality(result.response):<br/>"
       "&nbsp;&nbsp;&nbsp;&nbsp;decision.quality_flag = \"suspect_low_quality\"")
    _why(story, S["why"],
         "Marcas el request problemático en el momento. "
         "p95 de latencia lo verás agregado en Kibana sobre muchos "
         "<font face='Courier'>latency_ms</font>.")

    _p(story, S["h2"], "Probar")
    _p(story, S["code"], "python src/run_simulation.py")
    _check(story, S["check"],
           "en consultas problemáticas aparecen flechas "
           "<font face='Courier'>→ [PII] bloqueado y redactado: …</font>, "
           "<font face='Courier'>→ [LATENCIA]</font>, "
           "<font face='Courier'>→ [CALIDAD]</font> y eventualmente "
           "<font face='Courier'>→ [COSTO]</font>. "
           "En el resumen: flags de PII / latencia / calidad &gt; 0.")
    _p(story, S["note"],
       "<b>Atajo:</b> <font face='Courier'>git switch solution</font> → "
       "<font face='Courier'>decision_engine.py</font>. "
       "El checkpoint no es «corrió sin error»: es <b>ver las acciones</b>.")
    story.append(PageBreak())

    # ========== BLOQUE 4 ==========
    _p(story, S["h1"], "Bloque 4 · Dashboard en Kibana")
    _p(story, S["time"], "⏱ ~22 min · Sin TODO de código · Rama: main (o solution si usaste atajo)")
    _branch_banner(story, S,
                   "misma rama donde corriste la simulación · datos ya indexados")
    _rule(story)
    _p(story, S["body"],
       "<b>Objetivo:</b> cerrar el círculo del taller: lo que Python midió y decidió, "
       "lo ves en paneles (costo, tokens, latencia, PII/calidad).")
    _why(story, S["why"],
         "El dashboard es la prueba social del concepto: "
         "negocio ve la factura, seguridad ve PII, ops ve latencia.")
    _p(story, S["note"],
       "Si solo usaste mock (sin Elastic), este bloque es visual con el proyector "
       "del ponente. Si tienes Elastic + TODO #1, sigue los pasos.")

    _p(story, S["h2"], "Antes · Asegura datos frescos")
    _p(story, S["code"],
       "# Con .env apuntando a Elastic y TODOs hechos (o en solution):<br/>"
       "python src/run_simulation.py<br/>"
       "# Opcional (ponente / solution): python src/reset_index.py --seed")

    _p(story, S["h2"], "Paso A · Data view (una vez)")
    _bullets(story, S["bullet"], [
        "Kibana → <b>Stack Management</b> → <b>Data Views</b> → Create data view.",
        "Name / Index pattern: <b>llm-observability</b>.",
        "Timestamp field: <b>timestamp</b> (no @timestamp).",
        "Save → <b>Discover</b> → rango <b>Last 24 hours</b> → confirma documentos.",
        "Si acabas de recrear el índice: en el Data view → <b>Refresh field list</b>.",
    ])
    _check(story, S["check"],
           "en Discover ves filas con <font face='Courier'>cost_usd</font>, "
           "<font face='Courier'>has_pii</font>, "
           "<font face='Courier'>latency_ms</font>, etc.")

    _p(story, S["h2"], "Paso B · Importar el dashboard (ruta rápida)")
    _bullets(story, S["bullet"], [
        "Stack Management → <b>Saved Objects</b> → Import.",
        "Archivo del repo: "
        "<font face='Courier'>dashboards/llm_observability.ndjson</font>.",
        "Activa overlap / <b>Overwrite</b> si pregunta.",
        "Abre el dashboard <b>Observabilidad de LLM - NowBit</b> "
        "(no crees uno vacío desde cero si el import funcionó).",
    ])
    _p(story, S["body"],
       "Detalle: <font face='Courier'>dashboards/README.md</font>. "
       "Si el import falla: arma paneles con Lens "
       "(<font face='Courier'>dashboards/CREAR_AHORA.md</font>).")

    _p(story, S["h2"], "Qué paneles deberías reconocer")
    _bullets(story, S["bullet"], [
        "Costo total / costo en el tiempo → sangrado #1 "
        "(<font face='Courier'>cost_usd</font>, "
        "<font face='Courier'>cost_alert</font>).",
        "Tokens por modelo → "
        "<font face='Courier'>total_tokens</font>.",
        "Latencia (p95) → sangrado #2 "
        "(<font face='Courier'>latency_ms</font>).",
        "Flags PII / calidad → sangrado #3 y #2 "
        "(<font face='Courier'>has_pii</font>, "
        "<font face='Courier'>quality_flag</font>).",
    ])
    _check(story, S["check"],
           "el dashboard (o Discover) muestra <b>tus</b> eventos de la simulación "
           "con costo &gt; 0 y al menos algún flag de PII o latencia. "
           "Eso cierra el taller: mediste, decidiste y visualizaste.")
    story.append(PageBreak())

    # ========== ATAJOS / ERRORES ==========
    _p(story, S["h1"], "Atajos de seguridad de tiempo")
    _rule(story)
    _table(story, [
        ["Si vas atrasado en…", "Atajo"],
        ["Clonar / ambiente", "Pide el zip o git clone del proyector; mock-only"],
        ["Bloque 1 (Elastic)", "Quédate en mock; no bloquea 2 y 3"],
        ["Bloque 2 (backend)", "git switch solution · mira observer.py"],
        ["Bloque 3 (motor)", "git switch solution · decision_engine.py"],
        ["Bloque 4 (dashboard)", "Import .ndjson + Data view timestamp"],
        ["Todo el lab", "Rama solution + consola/Kibana del ponente"],
    ], widths=[2.1 * inch, 4.1 * inch])

    _p(story, S["h1"], "Errores comunes")
    _rule(story)
    _table(story, [
        ["Síntoma", "Solución"],
        ["No tengo el repo", f"git clone {REPO_URL}"],
        ["Estoy en solution sin querer", "git switch main"],
        ["ModuleNotFoundError", "Activa .venv + pip install -r requirements.txt"],
        ["No conecta Elastic", "Hosted + Cloud ID; o sigue en mock"],
        ["cost_usd = 0", "Completa TODO #2 en observer.py"],
        ["No detecta PII / sin flechas →", "Completa TODO #5 (y #4 #6) en decision_engine.py"],
        ["Dashboard vacío", "Data view + Last 24h + Refresh fields + volver a simular"],
        ["indexPatternLoad…", "Falta Data view; créalo y reimporta o usa Lens"],
    ], widths=[2.15 * inch, 4.05 * inch])

    _p(story, S["h1"], "Parte 4 · De laboratorio a producción")
    _rule(story)
    _bullets(story, S["bullet"], [
        "Cambiar mock → OpenAI / Anthropic / Bedrock / Ollama = "
        "<font face='Courier'>LLM_PROVIDER</font> en .env.",
        "En producción: secretos, retención, volumen, APM + OpenTelemetry.",
        "El patrón del decorador se mantiene: observar sin reescribir el LLM.",
    ])
    story.append(Spacer(1, 0.2 * inch))
    _p(story, S["subtitle"], "Hoy dejaste de operar a ciegas.")
    _p(story, S["center"],
       f"Repo: <font face='Courier'>{REPO_URL}</font>")

    _render(story)
    return OUTPUT


def _render(story):
    doc = BaseDocTemplate(
        OUTPUT, pagesize=LETTER,
        leftMargin=0.7 * inch, rightMargin=0.7 * inch,
        topMargin=0.8 * inch, bottomMargin=0.8 * inch,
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
