"""Tabla de precios multi-proveedor y calculo de costo por request.

Precios en USD por 1.000 tokens (prompt / completion).
Fuente: paginas oficiales de precios de cada proveedor. Referencia: 2026-07.
Los precios cambian: si algo no cuadra, actualiza SOLO esta tabla.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Price:
    """Precio por 1.000 tokens de un modelo."""

    input_per_1k: float
    output_per_1k: float


# Precios REALES (USD / 1K tokens) — OpenAI, Anthropic, Bedrock.
# Mock: x1000 respecto a OpenAI para que el dashboard del taller se lea a simple vista
# (un request de ~200 tokens no quede en $0.0002 invisible). En produccion usa la tabla real.
PRICING: dict[str, dict[str, Price]] = {
    "openai": {
        "gpt-4o-mini": Price(0.00015, 0.00060),
        "gpt-4o": Price(0.00250, 0.01000),
    },
    "anthropic": {
        "claude-3-5-haiku": Price(0.00080, 0.00400),
        "claude-3-5-sonnet": Price(0.00300, 0.01500),
    },
    "bedrock": {
        "amazon.nova-lite": Price(0.00006, 0.00024),
        "anthropic.claude-3-5-sonnet": Price(0.00300, 0.01500),
    },
    "mock": {
        "mock-small": Price(0.15, 0.60),    # ~x1000 vs gpt-4o-mini
        "mock-large": Price(2.50, 10.00),   # ~x1000 vs gpt-4o
    },
    # Ollama: sin factura real; estimate_cost aplica un "costo equivalente" de referencia.
    "ollama": {
        "llama3": Price(0.0, 0.0),
        "llama3.2:1b": Price(0.0, 0.0),
        "llama3.2:3b": Price(0.0, 0.0),
    },
}

# Precio de respaldo si no se encuentra el modelo (evita romper la simulacion).
_FALLBACK_PRICE = Price(0.00015, 0.00060)

# Si el LLM es local (precio 0), el dashboard usa este equivalente de nube para ilustrar costo.
_OLLAMA_SHADOW_PRICE = PRICING["openai"]["gpt-4o"]


def get_price(provider: str, model: str) -> Price:
    """Devuelve el precio de un modelo; usa un respaldo si no esta en la tabla."""
    return PRICING.get(provider, {}).get(model, _FALLBACK_PRICE)


def estimate_cost(
    provider: str,
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
) -> float:
    """Costo estimado en USD de un request segun tokens de entrada y salida.

    Formula (decirla en voz alta en el Bloque 2):
        cost = (prompt_tokens/1000) * precio_input
             + (completion_tokens/1000) * precio_output

    Ollama no factura de verdad: usamos un costo equivalente (gpt-4o) para que
    el panel de Kibana muestre curva de gasto. En la demo dilo: "tokens/latencia
    son reales; el costo es de referencia para ilustrar".
    """
    price = get_price(provider, model)
    # Proveedor local o precio 0 -> sombra de nube para el dashboard.
    if provider == "ollama" or (
        price.input_per_1k == 0.0 and price.output_per_1k == 0.0
    ):
        price = _OLLAMA_SHADOW_PRICE
    cost = (prompt_tokens / 1000.0) * price.input_per_1k
    cost += (completion_tokens / 1000.0) * price.output_per_1k
    return round(cost, 6)
