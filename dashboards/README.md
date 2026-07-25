# Dashboard Kibana — cómo importarlo sin dolores

Archivo: `llm_observability.ndjson` (generado con `python dashboards/build_dashboard.py`).

## Orden correcto (imprescindible)

1. **Indexar datos** (`python src/demo_live.py` o `python src/run_simulation.py`)  
   Debes ver `[elastic] Indice 'llm-observability' creado...` o eventos indexados.

2. **Crear el Data view a mano** (hazlo siempre; no dependas solo del import):
   - Kibana → **Stack Management → Data Views → Create data view**
   - Name / Index pattern: `llm-observability`
   - Timestamp field: **`timestamp`**
   - Save

3. **Verificar en Discover**
   - Discover → elige el data view `llm-observability`
   - Rango: **Last 24 hours** (no solo 15 minutes)
   - Deberías ver documentos (`provider`, `cost_usd`, `has_pii`, …)

4. **Importar el atajo** (opcional)
   - **Stack Management → Saved Objects → Import**
   - Archivo: `dashboards/llm_observability.ndjson`
   - Marca **Automatically overwrite conflicting objects** si aparece
   - Abre el dashboard **Observabilidad de LLM - NowBit** (no crees uno vacío “New Dashboard”)

## Si ves este error

> `indexPatternLoad requires the 'id' argument`  
> o paneles en rojo / vacíos

Causa: las visualizaciones no tienen Data view enlazado.

**Arreglo rápido:**
1. Confirma el Data view del paso 2.
2. No uses “Add from library” sobre un dashboard nuevo con viz rotas.
3. **Plan B (ruta principal del taller):** arma los 4 paneles a mano:

| Panel | Tipo | Configuración |
| --- | --- | --- |
| Costo en el tiempo | Line | Metric: Sum `cost_usd` · Bucket: Date histogram `timestamp` |
| Tokens por modelo | Bar | Metric: Sum `total_tokens` · Bucket: Terms `model` |
| Latencia p95 (ms) | Metric | Percentiles 95 de `latency_ms` |
| Flags seguridad/calidad | Table | Count · Terms `quality_flag` · Terms `has_pii` |

Data view en todos: `llm-observability`. Guarda como dashboard.

## Elastic: Hosted vs Serverless

El lab usa **Cloud ID + API Key** → deployment **Hosted** (Elasticsearch + Kibana), no un proyecto Serverless de Observability. En Serverless normalmente no hay Cloud ID clásico.

## Regenerar el .ndjson

```bash
python dashboards/build_dashboard.py
```
