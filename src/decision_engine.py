"""Bloque 3 - El motor de decision que frena el sangrado.

No solo observa: actua. Evalua cada request y decide si dispara alertas de
costo, marca PII (y redacta el prompt), o senala latencia/calidad sospechosa.
Cada decision viaja al indice como un campo mas -> trazabilidad de la accion.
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
        decision = Decision(redacted_prompt=result.prompt)

        # --- TODO #4: regla de costo acumulado ---
        self.cumulative_cost += cost_usd
        if self.cumulative_cost >= settings.cost_alert_threshold_usd:
            decision.cost_alert = True

        # --- TODO #5: deteccion de PII + redaccion del prompt ---
        redacted = result.prompt
        for pii_type, pattern in _PII_PATTERNS.items():
            if pattern.search(redacted):
                decision.pii_types.append(pii_type)
                redacted = pattern.sub(f"[{pii_type.upper()}_REDACTED]", redacted)
        decision.has_pii = bool(decision.pii_types)
        decision.redacted_prompt = redacted

        # --- TODO #6: flags de latencia alta y respuesta de baja calidad ---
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
