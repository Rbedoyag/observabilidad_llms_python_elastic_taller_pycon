"""Bloque 2 - El observador no intrusivo.

Envuelve la llamada al LLM y captura TODO automaticamente: tokens, costo,
decisiones de seguridad/calidad y arma el documento que se indexa en Elastic.
No cambia la logica del LLM; solo la observa.

>>> Abrir en el taller (Bloque 2): este archivo es el "decorador que observa".
    Explicar en voz alta: observe() envuelve; process() mide, decide e indexa.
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
      2) Cuenta tokens y calcula costo.
      3) Pasa el resultado al motor de decision (que ACTUA).
      4) Arma el documento del esquema canonico e indexa.
    """

    def __init__(self, client: EventClient, engine: DecisionEngine) -> None:
        self.client = client
        self.engine = engine

    def observe(self, func: Callable[..., LLMResponse]) -> Callable[..., dict[str, Any]]:
        """Decorador: envuelve una funcion que devuelve LLMResponse.

        Equivalente a:  observed = observer.observe(simulate)
        Luego:          observed(prompt)  -> dict indexado

        Python aplica el decorador asi:
            wrapper = observe(simulate)
            # wrapper llama a simulate(...) y luego a process(...)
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
        """Instrumenta un resultado del LLM y lo indexa. Devuelve el documento.

        Este metodo es el "torniquete" en accion: medir -> decidir -> registrar.
        """
        # --- TODO #2: tokens y costo -----------------------------------------
        # Si el proveedor ya reporta tokens (Ollama/OpenAI), los usamos.
        # Si no (mock), estimamos con count_tokens.
        prompt_tokens = result.prompt_tokens or count_tokens(result.prompt)
        completion_tokens = result.completion_tokens or count_tokens(result.response)
        total_tokens = prompt_tokens + completion_tokens
        # La factura = (tokens_in/1000)*precio_in + (tokens_out/1000)*precio_out
        cost_usd = estimate_cost(
            result.provider, result.model, prompt_tokens, completion_tokens
        )

        # --- Bloque 3: el motor DECIDE y ACTUA (no solo observa) --------------
        # evaluate() puede marcar cost_alert, has_pii, latency_alert, quality_flag
        # y además REDACTA el prompt si hay PII.
        decision = self.engine.evaluate(result, cost_usd)

        # --- TODO #3: armar el documento (esquema canonico) e indexar ---------
        # Los nombres de campo son FIJOS (ver schema.py). Si cambias uno aqui,
        # se rompe el dashboard de Kibana. Por eso "esquema canonico".
        doc: dict[str, Any] = {
            "model": result.model,
            "provider": result.provider,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total_tokens,
            "cost_usd": cost_usd,
            "latency_ms": round(result.latency_ms, 2),
            "user_id": result.user_id,
            # Campos que vienen del MOTOR (acciones tomadas):
            "has_pii": decision.has_pii,
            "pii_types": decision.pii_types,
            "quality_flag": decision.quality_flag,
            "cost_alert": decision.cost_alert,
            "latency_alert": decision.latency_alert,
            # Importante: guardamos el prompt REDACTADO, nunca el original con PII.
            "prompt": decision.redacted_prompt,
            "response": result.response,
            "timestamp": timestamp or datetime.now(timezone.utc).isoformat(),
        }
        self.client.index_event(doc)
        return doc
