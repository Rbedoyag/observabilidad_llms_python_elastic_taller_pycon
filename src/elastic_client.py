"""Rama mock-only - Cliente de eventos SIN dependencias pesadas.

Plan B para quien no pudo configurar Elastic: todo corre en memoria. Mantiene
la MISMA interfaz que la rama principal (ensure_index / index_event), asi que
el resto del codigo no cambia.
"""

from __future__ import annotations

from typing import Any, Protocol

from config import settings


class EventClient(Protocol):
    """Contrato minimo que usan el observer y el motor de decision."""

    def ensure_index(self) -> None: ...

    def index_event(self, doc: dict[str, Any]) -> None: ...


class MockElasticClient:
    """Cliente en memoria: guarda eventos y los muestra."""

    def __init__(self, index: str) -> None:
        self.index = index
        self.events: list[dict[str, Any]] = []

    def ensure_index(self) -> None:
        print(f"[mock] Indice '{self.index}' listo (en memoria).")

    def index_event(self, doc: dict[str, Any]) -> None:
        self.events.append(doc)
        print(
            f"[mock] Evento #{len(self.events):>3} indexado | "
            f"{doc['provider']}/{doc['model']} | "
            f"tokens={doc['total_tokens']} | cost=${doc['cost_usd']:.5f} | "
            f"pii={doc['has_pii']} | lat={doc['latency_ms']:.0f}ms"
        )


def get_client() -> EventClient:
    """En la rama mock-only siempre se usa el cliente en memoria.

    >>> Abrir en el taller (Bloque 1, plan B): misma interfaz que main
        (ensure_index / index_event). El resto del codigo no pregunta si hay Elastic.
    """
    print("[mock] Rama mock-only: usando cliente en memoria (sin Elastic).")
    return MockElasticClient(settings.elastic_index)
