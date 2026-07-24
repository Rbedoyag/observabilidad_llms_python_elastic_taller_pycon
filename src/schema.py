"""Esquema canonico del indice de eventos del LLM.

Fuente unica de verdad de los nombres de campo. El backend, el motor de
decision, el dashboard de Kibana y el tutorial deben usar EXACTAMENTE estos
nombres. No inventes variantes.
"""

from __future__ import annotations

# Mapping de Elasticsearch para el indice de observabilidad.
INDEX_MAPPING: dict = {
    "mappings": {
        "properties": {
            "model": {"type": "keyword"},
            "provider": {"type": "keyword"},
            "prompt_tokens": {"type": "integer"},
            "completion_tokens": {"type": "integer"},
            "total_tokens": {"type": "integer"},
            "cost_usd": {"type": "float"},
            "latency_ms": {"type": "float"},
            "user_id": {"type": "keyword"},
            "has_pii": {"type": "boolean"},
            "pii_types": {"type": "keyword"},
            "quality_flag": {"type": "keyword"},
            "cost_alert": {"type": "boolean"},
            "latency_alert": {"type": "boolean"},
            "prompt": {"type": "text"},
            "response": {"type": "text"},
            "timestamp": {"type": "date"},
        }
    }
}

# Lista de campos para validaciones / documentacion.
FIELDS: tuple[str, ...] = tuple(INDEX_MAPPING["mappings"]["properties"].keys())
