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


# Estructura: PRICING[provider][model] = Price(input, output).
# Cada proveedor incluye un modelo "barato" y uno "caro" para ilustrar el contraste.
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
    # El simulador mock reutiliza precios de referencia baratos.
    "mock": {
        "mock-small": Price(0.00015, 0.00060),
        "mock-large": Price(0.00250, 0.01000),
    },
    # Ollama corre local: sin costo de API (se mide igual para comparar).
    "ollama": {
        "llama3": Price(0.0, 0.0),
        "llama3.2:1b": Price(0.0, 0.0),
        "llama3.2:3b": Price(0.0, 0.0),
    },
}

# Precio de respaldo si no se encuentra el modelo (evita romper la simulacion).
_FALLBACK_PRICE = Price(0.00015, 0.00060)


def get_price(provider: str, model: str) -> Price:
    """Devuelve el precio de un modelo; usa un respaldo si no esta en la tabla."""
    return PRICING.get(provider, {}).get(model, _FALLBACK_PRICE)


def estimate_cost(
    provider: str,
    model: str,
    prompt_tokens: int,
    completion_tokens: int,
) -> float:
    """Costo estimado en USD de un request segun tokens de entrada y salida."""
    price = get_price(provider, model)
    cost = (prompt_tokens / 1000.0) * price.input_per_1k
    cost += (completion_tokens / 1000.0) * price.output_per_1k
    return round(cost, 6)
