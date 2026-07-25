"""Bloque 3 - El motor de decision que frena el sangrado.

Este es el corazon del taller y del titulo: "Python puede pararlo".

    El decorador (Bloque 2) OBSERVA.  Este motor DECIDE y ACTUA.

Observar no basta: mirar la herida no la cierra. El motor evalua cada request
y aplica 3 reglas, una por cada sangrado, con una accion concreta:

    Sangrado #1  Tokens      costo acumulado >= umbral   -> cost_alert
    Sangrado #2  Fallos      latencia alta / mala calidad -> latency_alert + quality_flag
    Sangrado #3  Seguridad   regex detecta PII           -> has_pii + REDACTA el prompt

Cada decision viaja al indice como un campo mas: no es solo una alerta en
consola, queda registrada -> trazabilidad de la accion (quien, cuando, por que).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from config import settings
from llm_simulator import LLMResponse

# Regex de PII (ejemplos didacticos sobre datos SINTETICOS).
_PII_PATTERNS: dict[str, re.Pattern[str]] = {
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "phone": re.compile(r"\b3\d{9}\b"),  # celular colombiano: 10 digitos, inicia en 3
    "cedula": re.compile(r"\b\d{1,3}(?:\.\d{3}){2,3}\b"),  # ej: 1.023.456.789
}


@dataclass
class Decision:
    """Resultado de evaluar un request."""

    has_pii: bool = False
    pii_types: list[str] = field(default_factory=list)
    cost_alert: bool = False
    latency_alert: bool = False
    quality_flag: str = "ok"
    redacted_prompt: str = ""


class DecisionEngine:
    """Aplica las reglas que frenan el sangrado y mantiene el costo acumulado."""

    def __init__(self) -> None:
        self.cumulative_cost: float = 0.0

    def evaluate(self, result: LLMResponse, cost_usd: float) -> Decision:
        """3 reglas -> 3 acciones. Cada accion se escribe en la Decision y luego
        viaja al indice como un campo (trazabilidad)."""
        decision = Decision(redacted_prompt=result.prompt)

        # --- Sangrado #1 (TODO #4): costo acumulado -> alerta de costo ---
        # El motor lleva la cuenta entre requests; al cruzar el umbral, actua.
        self.cumulative_cost += cost_usd
        if self.cumulative_cost >= settings.cost_alert_threshold_usd:
            decision.cost_alert = True

        # --- Sangrado #3 (TODO #5): PII -> marca, clasifica y REDACTA ---
        # No basta con detectar: el prompt se reescribe redactado antes de
        # indexarlo, para no persistir datos personales (Ley 1581 / OWASP LLM02).
        redacted = result.prompt
        for pii_type, pattern in _PII_PATTERNS.items():
            if pattern.search(redacted):
                decision.pii_types.append(pii_type)
                redacted = pattern.sub(f"[{pii_type.upper()}_REDACTED]", redacted)
        decision.has_pii = bool(decision.pii_types)
        decision.redacted_prompt = redacted

        # --- Sangrado #2 (TODO #6): latencia alta / baja calidad -> flags ---
        if result.latency_ms > settings.latency_alert_ms:
            decision.latency_alert = True
        if self._looks_low_quality(result.response):
            decision.quality_flag = "suspect_low_quality"

        return decision

    @staticmethod
    def _looks_low_quality(response: str) -> bool:
        """Heuristica simple: respuestas vacias, muy cortas o evasivas."""
        text = (response or "").strip().lower()
        if len(text) < 15:
            return True
        return text in {"no se.", "no se", "no lo se."}
