"""Bloque 1 - Conexion a Elastic e indexado de eventos.

Expone una interfaz unica (get_client / ensure_index / index_event) que funciona
en dos modos:
  - Real: contra Elastic Cloud, si hay credenciales en .env (TODO #1).
  - Mock: en memoria, para trabajar sin credenciales (ruta a prueba de principiantes).
"""

from __future__ import annotations

from typing import Any, Protocol

from config import settings
from schema import INDEX_MAPPING


class EventClient(Protocol):
    """Contrato minimo que usan el observer y el motor de decision."""

    def ensure_index(self) -> None: ...

    def index_event(self, doc: dict[str, Any]) -> None: ...


class MockElasticClient:
    """Cliente en memoria: guarda eventos y los muestra. Sin dependencias externas."""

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


class RealElasticClient:
    """Cliente contra Elastic Cloud usando Cloud ID + API Key."""

    def __init__(self, index: str) -> None:
        from elasticsearch import Elasticsearch

        self.index = index
        self.client = Elasticsearch(
            cloud_id=settings.elastic_cloud_id,
            api_key=settings.elastic_api_key,
            request_timeout=30,
        )

    def ensure_index(self) -> None:
        """Crea el indice con el mapping canonico si aun no existe (idempotente)."""
        if self.client.indices.exists(index=self.index):
            print(f"[elastic] Indice '{self.index}' ya existe.")
            return
        self.client.indices.create(index=self.index, body=INDEX_MAPPING)
        print(f"[elastic] Indice '{self.index}' creado con el mapping canonico.")

    def index_event(self, doc: dict[str, Any]) -> None:
        self.client.index(index=self.index, document=doc)


def get_client() -> EventClient:
    """Devuelve el cliente real si Elastic esta configurado; si no, el mock.

    >>> Abrir en el taller (Bloque 1): esta funcion es el plan B automatico.
        Misma interfaz (ensure_index / index_event) en ambos modos.
        El resto del codigo NO pregunta si hay Elastic: solo llama al cliente.
    """
    if settings.elastic_configured:
        print("[elastic] Credenciales detectadas: usando Elastic Cloud.")
        return RealElasticClient(settings.elastic_index)
    print("[mock] Sin credenciales de Elastic: usando cliente en memoria.")
    return MockElasticClient(settings.elastic_index)
