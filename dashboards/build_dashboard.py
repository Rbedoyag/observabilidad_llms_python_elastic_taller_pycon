"""Genera el dashboard de Kibana (llm_observability.ndjson) de forma reproducible.

Produce los objetos guardados de Kibana 8.x: una data view sobre el indice
'llm-observability' + 4 visualizaciones (agregaciones clasicas, robustas para
importar) + un dashboard que las agrupa.

Uso:
    python dashboards/build_dashboard.py

Nota: valida el import en tu Kibana durante el ensayo. Si tu version rechaza
las visualizaciones clasicas, construye los 4 paneles en vivo (ruta principal
del taller); este .ndjson es el atajo de tiempo.
"""

from __future__ import annotations

import json
import os

INDEX_ID = "llm-observability"
INDEX_TITLE = "llm-observability"
TIME_FIELD = "timestamp"
CORE_VERSION = "8.15.1"

_SEARCH_SOURCE = json.dumps(
    {"query": {"query": "", "language": "kuery"}, "filter": []}
)


def _index_pattern() -> dict:
    return {
        "id": INDEX_ID,
        "type": "index-pattern",
        "typeMigrationVersion": "8.0.0",
        "coreMigrationVersion": CORE_VERSION,
        "managed": False,
        "references": [],
        "attributes": {
            "name": INDEX_TITLE,
            "title": INDEX_TITLE,
            "timeFieldName": TIME_FIELD,
        },
    }


def _visualization(vis_id: str, title: str, vis_state: dict) -> dict:
    return {
        "id": vis_id,
        "type": "visualization",
        "typeMigrationVersion": "8.5.0",
        "coreMigrationVersion": CORE_VERSION,
        "managed": False,
        "attributes": {
            "title": title,
            "visState": json.dumps({**vis_state, "title": title}),
            "uiStateJSON": "{}",
            "description": "",
            "kibanaSavedObjectMeta": {"searchSourceJSON": _SEARCH_SOURCE},
        },
        "references": [
            {
                "name": "kibanaSavedObjectMeta.searchSourceJSON.index",
                "type": "index-pattern",
                "id": INDEX_ID,
            }
        ],
    }


def _visualizations() -> list[dict]:
    cost_over_time = {
        "type": "line",
        "aggs": [
            {"id": "1", "enabled": True, "type": "sum", "schema": "metric",
             "params": {"field": "cost_usd"}},
            {"id": "2", "enabled": True, "type": "date_histogram", "schema": "segment",
             "params": {"field": TIME_FIELD, "interval": "auto"}},
        ],
        "params": {"addLegend": True, "addTimeMarker": False, "categoryAxes": []},
    }
    tokens_by_model = {
        "type": "histogram",
        "aggs": [
            {"id": "1", "enabled": True, "type": "sum", "schema": "metric",
             "params": {"field": "total_tokens"}},
            {"id": "2", "enabled": True, "type": "terms", "schema": "segment",
             "params": {"field": "model", "size": 10, "order": "desc", "orderBy": "1"}},
        ],
        "params": {"addLegend": True},
    }
    latency_p95 = {
        "type": "metric",
        "aggs": [
            {"id": "1", "enabled": True, "type": "percentiles", "schema": "metric",
             "params": {"field": "latency_ms", "percents": [95]}},
        ],
        "params": {},
    }
    security_quality_flags = {
        "type": "table",
        "aggs": [
            {"id": "1", "enabled": True, "type": "count", "schema": "metric", "params": {}},
            {"id": "2", "enabled": True, "type": "terms", "schema": "bucket",
             "params": {"field": "quality_flag", "size": 5, "order": "desc", "orderBy": "1"}},
            {"id": "3", "enabled": True, "type": "terms", "schema": "bucket",
             "params": {"field": "pii_types", "size": 10, "order": "desc", "orderBy": "1"}},
        ],
        "params": {"perPage": 10, "showTotal": True},
    }
    return [
        _visualization("llm-cost-over-time", "Costo en el tiempo", cost_over_time),
        _visualization("llm-tokens-by-model", "Tokens por modelo", tokens_by_model),
        _visualization("llm-latency-p95", "Latencia p95 (ms)", latency_p95),
        _visualization("llm-security-flags", "Flags de seguridad y calidad", security_quality_flags),
    ]


def _dashboard(vis_ids: list[str]) -> dict:
    panels = []
    references = []
    # Distribucion en grilla de 48 columnas (2 arriba, 2 abajo).
    layout = [(0, 0, 24, 15), (24, 0, 24, 15), (0, 15, 12, 15), (12, 15, 36, 15)]
    for i, (vis_id, (x, y, w, h)) in enumerate(zip(vis_ids, layout)):
        panel_ref = f"panel_{i}"
        panels.append({
            "version": CORE_VERSION,
            "type": "visualization",
            "gridData": {"x": x, "y": y, "w": w, "h": h, "i": panel_ref},
            "panelIndex": panel_ref,
            "embeddableConfig": {},
            "panelRefName": panel_ref,
        })
        references.append({"name": panel_ref, "type": "visualization", "id": vis_id})

    return {
        "id": "llm-observability-dashboard",
        "type": "dashboard",
        "typeMigrationVersion": "10.2.0",
        "coreMigrationVersion": CORE_VERSION,
        "managed": False,
        "attributes": {
            "title": "Observabilidad de LLM - NowBit",
            "description": "Costo, tokens, latencia y flags de seguridad/calidad del LLM.",
            "panelsJSON": json.dumps(panels),
            "optionsJSON": json.dumps({"useMargins": True, "hidePanelTitles": False}),
            "timeRestore": False,
            "kibanaSavedObjectMeta": {"searchSourceJSON": _SEARCH_SOURCE},
        },
        "references": references,
    }


def build() -> str:
    objects: list[dict] = [_index_pattern()]
    visualizations = _visualizations()
    objects.extend(visualizations)
    objects.append(_dashboard([v["id"] for v in visualizations]))

    lines = [json.dumps(obj, ensure_ascii=False) for obj in objects]
    # Linea final de resumen que Kibana agrega a los exports.
    summary = {"exportedCount": len(objects), "missingRefCount": 0, "missingReferences": []}
    lines.append(json.dumps(summary, ensure_ascii=False))
    return "\n".join(lines) + "\n"


def main() -> int:
    output = os.path.join(os.path.dirname(__file__), "llm_observability.ndjson")
    with open(output, "w", encoding="utf-8") as fh:
        fh.write(build())
    print(f"Dashboard generado: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
