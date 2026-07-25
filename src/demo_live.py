"""Demo controlada del ponente (Parte 2 del taller).

Genera una serie con curva de costo visible + casos de sangrado (PII, tokens,
calidad, latencia) para el dashboard de Kibana.

>>> Guion de cierre (despues de correr): leer el "== Resumen de la demo =="
    y contrastar con Kibana. Ver roadmap: "Conclusiones de la demo Ollama".

Uso (rama `solution`):
    python src/demo_live.py --force-mock
    python src/demo_live.py              # con Ollama si .env lo dice

Opcional: limpiar el indice antes para un dashboard limpio:
    python src/reset_index.py --seed
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime, timedelta, timezone

_SRC = os.path.dirname(__file__)
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Demo controlada del taller PyCon.")
    parser.add_argument(
        "--force-mock",
        action="store_true",
        help="Ignora LLM_PROVIDER y usa mock (plan B de la demo).",
    )
    return parser.parse_args()


# Serie para la curva de costo (varios requests "normales" antes de los problematicos).
COST_CURVE: tuple[dict, ...] = tuple(
    {
        "title": f"0.{i} Baseline de costo",
        "prompt": prompt,
        "scenario": None,
        "say": "Llenando la curva de costo / tokens en el tiempo.",
    }
    for i, prompt in enumerate(
        (
            "Resume en una frase que es la observabilidad de LLMs.",
            "Dame tres ideas para reducir el costo de tokens.",
            "Explica que es un span en una traza.",
            "Que diferencia hay entre latencia p95 y p99?",
            "Traduce 'hello world' al espanol.",
            "Lista metricas clave de un LLM en produccion.",
        ),
        start=1,
    )
)

# Cada caso = un sangrado. Al correr, leer en voz alta el campo "say".
# Con Ollama: tokens y latency_ms son REALES del modelo; el motor aplica las
# mismas reglas que en mock (PII sobre el prompt, umbrales de .env).
DEMO_CASES: tuple[dict, ...] = (
    {
        "title": "1. Sangrado #3 — PII en el prompt",
        "prompt": (
            "Mi correo es ana.lopez@ejemplo.com y mi cedula es 1.023.456.789. "
            "Agenda una cita."
        ),
        "scenario": "pii_email",
        "say": "El motor marca has_pii, lista pii_types y REDACTA el prompt.",
    },
    {
        "title": "2. Sangrado #1 — Prompt inflado (tokens)",
        "prompt": "Explica la teoria de la relatividad " + ("con mucho detalle " * 40),
        "scenario": "inflated_prompt",
        "say": "Muchos mas tokens: se ve el pico en costo y en el bar de tokens.",
    },
    {
        "title": "3. Sangrado #2 — Baja calidad",
        "prompt": "Necesito un analisis financiero completo de mi empresa.",
        "scenario": "low_quality_response",
        "say": "Respuesta evasiva: quality_flag = suspect_low_quality.",
    },
    {
        "title": "4. Sangrado #2 — Latencia alta",
        "prompt": "Genera un reporte extenso del mercado colombiano.",
        "scenario": "high_latency",
        "say": "Latencia por encima del umbral: latency_alert = True.",
    },
)


def main() -> int:
    args = parse_args()
    if args.force_mock:
        os.environ["LLM_PROVIDER"] = "mock"

    from config import settings
    from decision_engine import DecisionEngine
    from elastic_client import get_client
    from llm_simulator import simulate
    from observer import Observer

    print("== DEMO EN VIVO — Parte 2 ==")
    print(f"Provider: {settings.provider} | Indice: {settings.elastic_index}\n")
    if settings.provider == "ollama":
        print("Ollama: tokens/latencia reales + costo equivalente (referencia gpt-4o).")
    else:
        print("Modo mock: precios x1000 para que el panel de costo se lea claro.")
    print("Los asistentes NO necesitan Ollama: ellos haran el hands-on en mock.\n")

    client = get_client()
    client.ensure_index()
    engine = DecisionEngine()
    observer = Observer(client, engine)

    all_cases = list(COST_CURVE) + list(DEMO_CASES)
    docs = []
    # Reparte timestamps en la ultima hora para que el line chart tenga forma.
    now = datetime.now(timezone.utc)
    n = len(all_cases)

    for i, case in enumerate(all_cases):
        print(f"\n-- {case['title']} --")
        print(f"   Guion: {case['say']}")
        stamp = (now - timedelta(minutes=(n - i) * 4)).isoformat()
        doc = observer.process(
            simulate(case["prompt"], scenario=case["scenario"]),
            timestamp=stamp,
        )
        docs.append(doc)
        print(
            f"   -> tokens={doc['total_tokens']} | cost=${doc['cost_usd']:.4f} | "
            f"pii={doc['has_pii']} {doc['pii_types']} | "
            f"lat={doc['latency_ms']:.0f}ms alert={doc['latency_alert']} | "
            f"quality={doc['quality_flag']} | cost_alert={doc['cost_alert']}"
        )

    print("\n== Resumen de la demo ==")
    print(f"Eventos: {len(docs)} | Costo acum: ${engine.cumulative_cost:.4f}")
    print(
        f"PII: {sum(1 for d in docs if d['has_pii'])} | "
        f"Latencia: {sum(1 for d in docs if d['latency_alert'])} | "
        f"Baja calidad: {sum(1 for d in docs if d['quality_flag'] != 'ok')} | "
        f"Alertas costo: {sum(1 for d in docs if d['cost_alert'])}"
    )
    print(
        "\nCheckpoint: Kibana - Data view llm-observability - Last 24 hours. "
        "Deberias ver curva de costo, tokens por modelo, p95 y flags."
    )
    print("Si el indice tenia basura: python src/reset_index.py --seed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
