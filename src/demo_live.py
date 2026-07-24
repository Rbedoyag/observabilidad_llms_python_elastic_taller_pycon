"""Demo controlada del ponente (Parte 2 del taller).

Corre 5 prompts curados (normal + PII + prompt inflado + baja calidad + latencia)
para mostrar en vivo: captura -> motor de decision -> indice / Kibana.

Uso (desde la raiz del repo, preferible en la rama `solution`):
    # Con Ollama ya levantado y el modelo bajado:
    #   en .env: LLM_PROVIDER=ollama  OLLAMA_MODEL=llama3
    python src/demo_live.py

    # Fallback seguro (si Ollama falla o no esta):
    python src/demo_live.py --force-mock

Los asistentes NO ejecutan este script en el taller: ellos van por mock + hands-on.
"""

from __future__ import annotations

import argparse
import os
import sys

# Asegura que los imports de src/ funcionen al correr desde la raiz.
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


# Cinco escenas: una por mensaje clave de la narrativa.
DEMO_CASES: tuple[dict, ...] = (
    {
        "title": "1. Request normal (baseline)",
        "prompt": "Resume en una frase que es la observabilidad de LLMs.",
        "scenario": None,
        "say": "Esto es un request sano: tokens, costo y latencia bajo control.",
    },
    {
        "title": "2. Sangrado #3 — PII en el prompt",
        "prompt": (
            "Mi correo es ana.lopez@ejemplo.com y mi cedula es 1.023.456.789. "
            "Agenda una cita."
        ),
        "scenario": "pii_email",
        "say": "El motor marca has_pii, lista pii_types y REDACTA el prompt antes de indexar.",
    },
    {
        "title": "3. Sangrado #1 — Prompt inflado (tokens)",
        "prompt": "Explica la teoria de la relatividad " + ("con mucho detalle " * 40),
        "scenario": "inflated_prompt",
        "say": "Mismo valor de negocio, muchos mas tokens. Aqui se ve el desperdicio.",
    },
    {
        "title": "4. Sangrado #2 — Baja calidad",
        "prompt": "Necesito un analisis financiero completo de mi empresa.",
        "scenario": "low_quality_response",
        "say": "Respuesta evasiva: quality_flag = suspect_low_quality.",
    },
    {
        "title": "5. Sangrado #2 — Latencia alta",
        "prompt": "Genera un reporte extenso del mercado colombiano.",
        "scenario": "high_latency",
        "say": "Latencia por encima del umbral: latency_alert = True.",
    },
)


def main() -> int:
    args = parse_args()
    # Importante: fijar el provider ANTES de importar config/settings.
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
        print("Ollama local: cada llamada es un LLM real (latencia y tokens reales).")
    else:
        print("Modo mock: misma captura y mismas reglas, sin LLM real.")
    print("Los asistentes NO necesitan Ollama: ellos haran el hands-on en mock.\n")

    client = get_client()
    client.ensure_index()
    engine = DecisionEngine()
    observer = Observer(client, engine)

    docs = []
    for case in DEMO_CASES:
        print(f"\n-- {case['title']} --")
        print(f"   Guion: {case['say']}")
        # Con Ollama el 'scenario' no altera la respuesta del modelo, pero
        # con mock si; se pasa igual para que el fallback conserve el efecto.
        doc = observer.process(simulate(case["prompt"], scenario=case["scenario"]))
        docs.append(doc)
        print(
            f"   -> tokens={doc['total_tokens']} | cost=${doc['cost_usd']:.5f} | "
            f"pii={doc['has_pii']} {doc['pii_types']} | "
            f"lat={doc['latency_ms']:.0f}ms alert={doc['latency_alert']} | "
            f"quality={doc['quality_flag']} | cost_alert={doc['cost_alert']}"
        )

    print("\n== Resumen de la demo ==")
    print(f"Eventos: {len(docs)} | Costo acum: ${engine.cumulative_cost:.5f}")
    print(
        f"PII: {sum(1 for d in docs if d['has_pii'])} | "
        f"Latencia: {sum(1 for d in docs if d['latency_alert'])} | "
        f"Baja calidad: {sum(1 for d in docs if d['quality_flag'] != 'ok')} | "
        f"Alertas costo: {sum(1 for d in docs if d['cost_alert'])}"
    )
    print(
        "\nCheckpoint (ponente): abre Kibana, refresca el data view "
        f"'{settings.elastic_index}' y senala costo / PII / latencia / calidad."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
