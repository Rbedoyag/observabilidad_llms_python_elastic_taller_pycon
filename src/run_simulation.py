"""Script principal: corre la simulacion completa de observabilidad del LLM.

Flujo: crea el cliente (Elastic o mock) -> asegura el indice -> envuelve el
simulador con el observer -> corre consultas normales y problematicas ->
imprime un resumen. Cada evento queda indexado con sus decisiones.

>>> Abrir en el taller (Bloques 2 y 3): este es el "cableado" del sistema.
    Señalar la linea: observed_simulate = observer.observe(simulate)
    Luego: las flechas "->" en consola = acciones del motor (no solo metricas).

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

    # 1) Destino de datos: Elastic Cloud o cliente en memoria (mismo contrato).
    client = get_client()
    client.ensure_index()
    # 2) Motor que DECIDE (estado: costo acumulado entre requests).
    engine = DecisionEngine()
    # 3) Observador que CAPTURA y pide decisiones al motor.
    observer = Observer(client, engine)

    # 4) Captura no intrusiva: simulate() no se reescribe; se envuelve.
    #    observed_simulate(prompt) = simulate(prompt) + process(...) + index.
    observed_simulate = observer.observe(simulate)

    docs = []

    print("\n-- Consultas normales --")
    for _ in range(args.normal):
        prompt = random.choice(NORMAL_PROMPTS)
        doc = observed_simulate(prompt)
        docs.append(doc)
        _print_request(doc)

    print("\n-- Consultas problematicas (inyectadas) --")
    for case in PROBLEMATIC_PROMPTS:
        doc = observed_simulate(case["prompt"], scenario=case["scenario"])
        docs.append(doc)
        _print_request(doc)

    _print_summary(docs, engine)
    return 0


def _describe_actions(doc: dict) -> list[str]:
    """Traduce los campos de decision a las ACCIONES que tomo el motor.

    Aqui se hace visible el corazon de la charla: Python no solo observo,
    DECIDIO y actuo. Cada accion corresponde a uno de los 3 sangrados.
    """
    actions: list[str] = []
    if doc.get("cost_alert"):
        actions.append("[COSTO]    alerta: costo acumulado supera el umbral")
    if doc.get("has_pii"):
        tipos = ", ".join(doc.get("pii_types") or []) or "desconocido"
        actions.append(f"[PII]      bloqueado y redactado: {tipos}")
    if doc.get("latency_alert"):
        actions.append(f"[LATENCIA] alerta: {doc.get('latency_ms')} ms")
    quality = doc.get("quality_flag")
    if quality and quality != "ok":
        actions.append(f"[CALIDAD]  {quality}")
    return actions


def _print_request(doc: dict) -> None:
    """Imprime una linea por request y, debajo, las acciones del motor."""
    model = doc.get("model", "?")
    tokens = doc.get("total_tokens", 0)
    cost = doc.get("cost_usd", 0.0) or 0.0
    latency = doc.get("latency_ms", 0)
    print(f"  [{model}] {tokens} tok - ${cost:.5f} - {latency} ms")
    for action in _describe_actions(doc):
        print(f"      -> {action}")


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
