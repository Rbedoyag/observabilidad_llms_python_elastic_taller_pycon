"""Bloque 3 - El motor de decision que frena el sangrado.

Este es el corazon del taller y del titulo: "Python puede pararlo".

    El decorador (Bloque 2) OBSERVA.  Este motor DECIDE y ACTUA.

Observar no basta: mirar la herida no la cierra. El motor evalua cada request
y aplica 3 reglas, una por cada sangrado, con una accion concreta:

    Sangrado #1  Tokens      costo acumulado >= umbral    -> cost_alert
    Sangrado #2  Fallos      latencia alta / mala calidad -> latency_alert + quality_flag
    Sangrado #3  Seguridad   regex detecta PII            -> has_pii + REDACTA el prompt

Cada decision viaja al indice como un campo mas: no es solo una alerta en
consola, queda registrada -> trazabilidad de la accion (quien, cuando, por que).

Aqui completas los TODO #4, #5 y #6.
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

        # --- Sangrado #1: costo acumulado -> alerta de costo ---
        # TODO #4: regla de costo. Acumula cost_usd en self.cumulative_cost y, si
        #          supera settings.cost_alert_threshold_usd, pon decision.cost_alert = True.
        #          Checkpoint: al pasar el umbral, "Alertas de costo" en el resumen sube.

        # --- Sangrado #3: PII -> marca, clasifica y REDACTA el prompt ---
        # TODO #5: detecta PII recorriendo _PII_PATTERNS sobre result.prompt.
        #          Por cada patron que aparezca: agrega el tipo a decision.pii_types y
        #          redacta el texto (pattern.sub(...)). Luego set has_pii y redacted_prompt.
        #          Checkpoint: las consultas con email/telefono/cedula marcan has_pii=True.

        # --- Sangrado #2: latencia alta / baja calidad -> flags ---
        # TODO #6: si result.latency_ms > settings.latency_alert_ms -> latency_alert = True.
        #          Si _looks_low_quality(result.response) -> quality_flag = "suspect_low_quality".
        #          Checkpoint: la consulta lenta marca latency_alert y la evasiva, baja calidad.

        return decision

    @staticmethod
    def _looks_low_quality(response: str) -> bool:
        """Heuristica simple: respuestas vacias, muy cortas o evasivas."""
        text = (response or "").strip().lower()
        if len(text) < 15:
            return True
        return text in {"no se.", "no se", "no lo se."}
