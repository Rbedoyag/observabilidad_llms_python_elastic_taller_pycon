"""Bloque 2 - El observador no intrusivo.

Envuelve la llamada al LLM y captura TODO automaticamente: tokens, costo,
decisiones de seguridad/calidad y arma el documento que se indexa en Elastic.
No cambia la logica del LLM; solo la observa.

>>> Abrir en el taller (Bloque 2): este archivo es el "decorador que observa".
    Explicar en voz alta: observe() envuelve; process() mide, decide e indexa.
    Completa los TODO #2 y #3.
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
    """Estimacion simple de tokens (~4 caracteres por token). Suficiente para el lab.

    En produccion usarias el tokenizer real del modelo (tiktoken, etc.).
    Aqui basta para enseñar la idea: mas texto => mas tokens => mas costo.
    """
    if not text:
        return 0
    return max(1, len(text) // 4)


class Observer:
    """Captura cada request del LLM y lo envia al cliente de eventos.

    Flujo mental (decir esto al publico):
      1) Corre la funcion del LLM (sin tocarla).
      2) Cuenta tokens y calcula costo.          <- TODO #2
      3) Pasa el resultado al motor de decision.
      4) Arma el documento e indexa.             <- TODO #3
    """

    def __init__(self, client: EventClient, engine: DecisionEngine) -> None:
        self.client = client
        self.engine = engine

    def observe(self, func: Callable[..., LLMResponse]) -> Callable[..., dict[str, Any]]:
        """Decorador: envuelve una funcion que devuelve LLMResponse.

        Equivalente a:  observed = observer.observe(simulate)
        Luego:          observed(prompt)  -> dict indexado

        La logica de negocio (simulate) no se reescribe.
        """

        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> dict[str, Any]:
            # 1) Ejecuta el LLM / mock tal cual (sin instrumentacion adentro).
            result = func(*args, **kwargs)
            # 2) Instrumenta el resultado (tokens, decision, indexado).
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
        #          Formula: cost = (tok_in/1000)*precio_in + (tok_out/1000)*precio_out.
        #          Checkpoint: al correr run_simulation.py deberias ver cost > 0.
        prompt_tokens = 0        # <- reemplaza
        completion_tokens = 0    # <- reemplaza
        total_tokens = 0         # <- reemplaza
        cost_usd = 0.0           # <- reemplaza

        # --- Bloque 3: el motor DECIDE y ACTUA (no solo observa) --------------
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
