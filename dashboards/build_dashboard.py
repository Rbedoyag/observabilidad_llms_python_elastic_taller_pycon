"""Genera el dashboard de Kibana (llm_observability.ndjson).

Layout tipo overview:
  Fila 1 — 4 metric cards (costo total, tokens, p95, conteo PII)
  Fila 2 — costo en el tiempo (area) + tokens por modelo (bar)
  Fila 3 — flags de seguridad/calidad (tabla)

Uso:
    python dashboards/build_dashboard.py

Si el import deja paneles vacios: crea el Data view a mano y sigue
dashboards/README.md (ruta Lens recomendada).
"""

from __future__ import annotations

import json
import os

INDEX_ID = "llm-observability"
INDEX_TITLE = "llm-observability"
TIME_FIELD = "timestamp"
CORE_VERSION = "8.15.1"
INDEX_REF_NAME = "kibanaSavedObjectMeta.searchSourceJSON.index"

# Paleta NowBit (referencia para quien arme en Lens a mano).
NOWBIT = {
    "teal": "#42BAC3",
    "purple": "#644594",
    "teal_dark": "#007079",
    "gray": "#36454F",
}

_SEARCH_SOURCE = json.dumps(
    {
        "indexRefName": INDEX_REF_NAME,
        "query": {"query": "", "language": "kuery"},
        "filter": [],
    }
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
            "title": INDEX_TITLE,
            "name": INDEX_TITLE,
            "timeFieldName": TIME_FIELD,
            "fields": "[]",
            "runtimeFieldMap": "{}",
            "allowNoIndex": True,
        },
    }


def _index_ref() -> dict:
    return {"name": INDEX_REF_NAME, "type": "index-pattern", "id": INDEX_ID}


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
        "references": [_index_ref()],
    }


def _metric(vis_id: str, title: str, agg_type: str, field: str | None, **extra) -> dict:
    params: dict = {"customLabel": title}
    if field:
        params["field"] = field
    params.update(extra)
    state = {
        "type": "metric",
        "aggs": [
            {
                "id": "1",
                "enabled": True,
                "type": agg_type,
                "schema": "metric",
                "params": params,
            }
        ],
        "params": {
            "addTooltip": True,
            "addLegend": False,
            "type": "metric",
            "metric": {
                "percentageMode": False,
                "useRanges": False,
                "colorSchema": "Greens",
                "metricColorMode": "None",
                "style": {
                    "bgColor": False,
                    "labelColor": False,
                    "fontSize": 48,
                },
            },
        },
    }
    return _visualization(vis_id, title, state)


def _visualizations() -> list[dict]:
    cards = [
        _metric("llm-metric-cost", "Costo total (USD)", "sum", "cost_usd"),
        _metric("llm-metric-tokens", "Tokens totales", "sum", "total_tokens"),
        _metric(
            "llm-metric-latency",
            "Latencia p95 (ms)",
            "percentiles",
            "latency_ms",
            percents=[95],
        ),
        _metric("llm-metric-count", "Requests", "count", None),
    ]

    cost_over_time = _visualization(
        "llm-cost-over-time",
        "Costo en el tiempo",
        {
            "type": "area",
            "aggs": [
                {
                    "id": "1",
                    "enabled": True,
                    "type": "sum",
                    "schema": "metric",
                    "params": {"field": "cost_usd", "customLabel": "Costo USD"},
                },
                {
                    "id": "2",
                    "enabled": True,
                    "type": "date_histogram",
                    "schema": "segment",
                    "params": {
                        "field": TIME_FIELD,
                        "interval": "auto",
                        "customLabel": "Tiempo",
                    },
                },
            ],
            "params": {
                "type": "area",
                "addLegend": True,
                "addTooltip": True,
                "addTimeMarker": False,
                "categoryAxes": [],
                "valueAxes": [],
                "seriesParams": [
                    {
                        "data": {"id": "1", "label": "Costo USD"},
                        "drawLinesBetweenPoints": True,
                        "mode": "normal",
                        "show": True,
                        "showCircles": True,
                        "type": "area",
                        "valueAxis": "ValueAxis-1",
                    }
                ],
            },
        },
    )

    tokens_by_model = _visualization(
        "llm-tokens-by-model",
        "Tokens por modelo",
        {
            "type": "histogram",
            "aggs": [
                {
                    "id": "1",
                    "enabled": True,
                    "type": "sum",
                    "schema": "metric",
                    "params": {"field": "total_tokens", "customLabel": "Tokens"},
                },
                {
                    "id": "2",
                    "enabled": True,
                    "type": "terms",
                    "schema": "segment",
                    "params": {
                        "field": "model",
                        "size": 10,
                        "order": "desc",
                        "orderBy": "1",
                        "customLabel": "Modelo",
                    },
                },
            ],
            "params": {"addLegend": True, "addTooltip": True, "type": "histogram"},
        },
    )

    flags = _visualization(
        "llm-security-flags",
        "Flags de seguridad y calidad",
        {
            "type": "table",
            "aggs": [
                {"id": "1", "enabled": True, "type": "count", "schema": "metric", "params": {}},
                {
                    "id": "2",
                    "enabled": True,
                    "type": "terms",
                    "schema": "bucket",
                    "params": {
                        "field": "quality_flag",
                        "size": 5,
                        "order": "desc",
                        "orderBy": "1",
                    },
                },
                {
                    "id": "3",
                    "enabled": True,
                    "type": "terms",
                    "schema": "bucket",
                    "params": {
                        "field": "has_pii",
                        "size": 5,
                        "order": "desc",
                        "orderBy": "1",
                    },
                },
                {
                    "id": "4",
                    "enabled": True,
                    "type": "terms",
                    "schema": "bucket",
                    "params": {
                        "field": "cost_alert",
                        "size": 5,
                        "order": "desc",
                        "orderBy": "1",
                    },
                },
            ],
            "params": {"perPage": 10, "showTotal": True, "showToolbar": False},
        },
    )

    return cards + [cost_over_time, tokens_by_model, flags]


def _dashboard(vis_ids: list[str]) -> dict:
    # Grid 48 cols: 4 metrics (12 each) + 2 charts (24) + table full width.
    layouts = [
        (0, 0, 12, 8),
        (12, 0, 12, 8),
        (24, 0, 12, 8),
        (36, 0, 12, 8),
        (0, 8, 24, 16),
        (24, 8, 24, 16),
        (0, 24, 48, 14),
    ]
    panels = []
    references = []
    for i, (vis_id, (x, y, w, h)) in enumerate(zip(vis_ids, layouts)):
        panel_ref = f"panel_{i}"
        panels.append(
            {
                "version": CORE_VERSION,
                "type": "visualization",
                "gridData": {"x": x, "y": y, "w": w, "h": h, "i": panel_ref},
                "panelIndex": panel_ref,
                "embeddableConfig": {},
                "panelRefName": panel_ref,
            }
        )
        references.append({"name": panel_ref, "type": "visualization", "id": vis_id})

    return {
        "id": "llm-observability-dashboard",
        "type": "dashboard",
        "typeMigrationVersion": "10.2.0",
        "coreMigrationVersion": CORE_VERSION,
        "managed": False,
        "attributes": {
            "title": "Observabilidad de LLM - NowBit",
            "description": (
                "Overview: costo, tokens, latencia y flags. "
                "Data view llm-observability · time field timestamp. "
                f"Colores NowBit: teal {NOWBIT['teal']} / morado {NOWBIT['purple']}."
            ),
            "panelsJSON": json.dumps(panels),
            "optionsJSON": json.dumps(
                {"useMargins": True, "hidePanelTitles": False, "syncColors": True}
            ),
            "timeRestore": True,
            "timeFrom": "now-24h",
            "timeTo": "now",
            "kibanaSavedObjectMeta": {"searchSourceJSON": _SEARCH_SOURCE},
        },
        "references": references + [_index_ref()],
    }


def build() -> str:
    objects: list[dict] = [_index_pattern()]
    visualizations = _visualizations()
    objects.extend(visualizations)
    objects.append(_dashboard([v["id"] for v in visualizations]))
    lines = [json.dumps(obj, ensure_ascii=False) for obj in objects]
    lines.append(
        json.dumps(
            {
                "exportedCount": len(objects),
                "missingRefCount": 0,
                "missingReferences": [],
            },
            ensure_ascii=False,
        )
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    output = os.path.join(os.path.dirname(__file__), "llm_observability.ndjson")
    with open(output, "w", encoding="utf-8") as fh:
        fh.write(build())
    print(f"Dashboard generado: {output}")
    print("Layout: 4 metrics + costo area + tokens bar + tabla flags.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
