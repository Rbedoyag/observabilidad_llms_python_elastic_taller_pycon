"""Bloque 2 - El observador no intrusivo.

Envuelve la llamada al LLM y captura TODO automaticamente: tokens, costo,
decisiones de seguridad/calidad y arma el documento que se indexa en Elastic.
No cambia la logica del LLM; solo la observa.
"""

from __future__ import annotations

import functools
from datetime import datetime, timezone
from typing import Any, Callable

from decision_engine import DecisionEngine
from elastic_client import EventClient
from llm_simulator import LLMResponse
from pricing import estimate_cost


def count_tokens(text: str) -> int:
    """Estimacion simple de tokens (~4 caracteres por token). Suficiente para el lab."""
    if not text:
        return 0
    return max(1, len(text) // 4)


class Observer:
    """Captura cada request del LLM y lo envia al cliente de eventos."""

    def __init__(self, client: EventClient, engine: DecisionEngine) -> None:
        self.client = client
        self.engine = engine

    def observe(self, func: Callable[..., LLMResponse]) -> Callable[..., dict[str, Any]]:
        """Decorador: envuelve una funcion que devuelve LLMResponse."""

        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> dict[str, Any]:
            result = func(*args, **kwargs)
            return self.process(result)

        return wrapper

    def process(
        self,
        result: LLMResponse,
        *,
        timestamp: str | None = None,
    ) -> dict[str, Any]:
        """Instrumenta un resultado del LLM y lo indexa. Devuelve el documento."""
        # TODO #2: calcula prompt_tokens, completion_tokens, total_tokens y cost_usd.
        #          Pista: usa count_tokens(...) para el mock y estimate_cost(provider,
        #          model, prompt_tokens, completion_tokens) de pricing.
        #          Si el proveedor ya reporta tokens (result.prompt_tokens), usalos.
        #          Checkpoint: al correr run_simulation.py deberias ver cost > 0.
        prompt_tokens = 0        # <- reemplaza
        completion_tokens = 0    # <- reemplaza
        total_tokens = 0         # <- reemplaza
        cost_usd = 0.0           # <- reemplaza

        # --- Bloque 3: decisiones que frenan el sangrado ---
        decision = self.engine.evaluate(result, cost_usd)

        # TODO #3: arma el documento con el ESQUEMA CANONICO (ver schema.py) a partir
        #          de result y decision, y luego indexalo con self.client.index_event.
        #          Reemplaza los None mapeando los campos de 'decision'.
        #          Usa decision.redacted_prompt como campo 'prompt' (PII redactada).
        #          Checkpoint: deberias ver los eventos llegar a Elastic/al mock.
        doc: dict[str, Any] = {
            "model": result.model,
            "provider": result.provider,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total_tokens,
            "cost_usd": cost_usd,
            "latency_ms": round(result.latency_ms, 2),
            "user_id": result.user_id,
            "has_pii": None,          # <- de decision
            "pii_types": None,        # <- de decision
            "quality_flag": None,     # <- de decision
            "cost_alert": None,       # <- de decision
            "latency_alert": None,    # <- de decision
            "prompt": None,           # <- usa decision.redacted_prompt
            "response": result.response,
            "timestamp": timestamp or datetime.now(timezone.utc).isoformat(),
        }
        self.client.index_event(doc)
        return doc
