"""Script principal: corre la simulacion completa de observabilidad del LLM.

Flujo: crea el cliente (Elastic o mock) -> asegura el indice -> envuelve el
simulador con el observer -> corre consultas normales y problematicas ->
imprime un resumen. Cada evento queda indexado con sus decisiones.

Uso:
    python src/run_simulation.py
    python src/run_simulation.py --normal 8   (cantidad de consultas normales)
"""

from __future__ import annotations

import argparse
import random

from decision_engine import DecisionEngine
from elastic_client import get_client
from llm_simulator import NORMAL_PROMPTS, PROBLEMATIC_PROMPTS, simulate
from observer import Observer


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Simulacion de observabilidad de LLM.")
    parser.add_argument(
        "--normal", type=int, default=8, help="Numero de consultas normales a generar."
    )
    parser.add_argument(
        "--seed", type=int, default=42, help="Semilla para reproducibilidad."
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    random.seed(args.seed)

    print("== Simulacion de observabilidad de LLM ==\n")

    client = get_client()
    client.ensure_index()
    engine = DecisionEngine()
    observer = Observer(client, engine)

    # El observer envuelve al simulador sin cambiar su logica (captura no intrusiva).
    observed_simulate = observer.observe(simulate)

    docs = []

    print("\n-- Consultas normales --")
    for _ in range(args.normal):
        prompt = random.choice(NORMAL_PROMPTS)
        docs.append(observed_simulate(prompt))

    print("\n-- Consultas problematicas (inyectadas) --")
    for case in PROBLEMATIC_PROMPTS:
        docs.append(observed_simulate(case["prompt"], scenario=case["scenario"]))

    _print_summary(docs, engine)
    return 0


def _print_summary(docs: list[dict], engine: DecisionEngine) -> None:
    total_cost = sum(d["cost_usd"] for d in docs)
    total_tokens = sum(d["total_tokens"] for d in docs)
    pii_hits = sum(1 for d in docs if d["has_pii"])
    latency_hits = sum(1 for d in docs if d["latency_alert"])
    low_quality = sum(1 for d in docs if d["quality_flag"] != "ok")
    cost_alerts = sum(1 for d in docs if d["cost_alert"])

    print("\n== Resumen ==")
    print(f"Eventos indexados : {len(docs)}")
    print(f"Tokens totales    : {total_tokens}")
    print(f"Costo total       : ${total_cost:.5f}")
    print(f"Costo acumulado   : ${engine.cumulative_cost:.5f}")
    print(f"Flags de PII      : {pii_hits}")
    print(f"Flags de latencia : {latency_hits}")
    print(f"Baja calidad      : {low_quality}")
    print(f"Alertas de costo  : {cost_alerts}")
    print(
        "\nCheckpoint: deberias ver eventos indexados y al menos 1 flag de PII, "
        "1 de latencia y 1 de baja calidad."
    )


if __name__ == "__main__":
    raise SystemExit(main())
