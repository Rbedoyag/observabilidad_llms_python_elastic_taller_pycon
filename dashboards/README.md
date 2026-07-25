# Dashboard Kibana — costo visible + overview NowBit

> **Si los paneles salen vacíos ahora:** sigue **[`CREAR_AHORA.md`](CREAR_AHORA.md)**  
> (los datos ya están en Elastic; hay que refrescar el Data view y armar con Lens).

## 1. Datos limpios (recomendado)

En la laptop del ponente (`solution`, `.env` con Elastic Hosted):

```powershell
cd observabilidad
# En .env: COST_ALERT_THRESHOLD_USD=5.0
python src/reset_index.py --seed
```

Luego en Kibana: Data view `llm-observability` → **Refresh field list** → Discover 24h.

Eso:
1. Borra el índice (docs viejos con `cost=0` / `pii=None`).
2. Lo recrea con el mapping.
3. Siembra ~10 eventos mock con **costo legible** y timestamps repartidos (curva).

Luego en Kibana:
- Recrea o refresca el **Data view** `llm-observability` (timestamp).
- Discover → **Last 24 hours** → confirma `cost_usd` > 0.

## 2. Por qué antes el costo se veía vacío

1. Con **Ollama**, el precio real es 0 (ahora se calcula un **costo equivalente** gpt-4o).
2. Con mock a precios reales, un request salía ~`$0.0002` (casi invisible en el chart).
3. Los paneles importados a veces quedan sin Data view (`indexPatternLoad`).

Mock ahora usa precios **x1000** solo para el taller (ver `pricing.py`).

## 3. Armar el dashboard bonito (ruta fiable — Lens)

No dependas solo del `.ndjson`. Crea un dashboard nuevo:

**Nombre:** `Observabilidad de LLM - NowBit`

### Fila 1 — Metric cards (4 paneles chicos)

| Título | Agregación |
| --- | --- |
| Costo total (USD) | Sum of `cost_usd` |
| Tokens totales | Sum of `total_tokens` |
| Latencia p95 (ms) | Percentile 95 of `latency_ms` |
| Requests | Count |

En Lens → estilo métrica grande. Color de acento: **`#42BAC3`** (turquesa NowBit).

### Fila 2 — Charts

| Panel | Tipo | Config |
| --- | --- | --- |
| Costo en el tiempo | Area / Line | Vertical: Sum `cost_usd` · Horizontal: `@timestamp` / `timestamp` |
| Tokens por modelo | Bar horizontal o vertical | Sum `total_tokens` · Breakdown: `model` |

Colores de serie: primario `#42BAC3`, secundario `#644594`.

### Fila 3 — Tabla

Breakdown: `quality_flag` + `has_pii` + `cost_alert` · Metric: Count.

### Time range por defecto

**Last 24 hours** (Save y “Store time with dashboard”).

## 4. Atajo .ndjson (opcional)

```bash
python dashboards/build_dashboard.py
```

Import: Stack Management → Saved Objects → `llm_observability.ndjson` (overwrite ON).  
Abre **Observabilidad de LLM - NowBit** (7 paneles: 4 metrics + 2 charts + tabla).

Si costo/latencia salen en blanco otra vez → borra esos paneles y recrea con la tabla del §3 (Lens).

## 5. Checklist visual del “aha”

- [ ] Metric de costo total > 0  
- [ ] Area/line de costo con varios puntos en el tiempo  
- [ ] Barra de tokens (mock-small vs mock-large o llama)  
- [ ] Al menos 1 fila con `has_pii: true`  
- [ ] p95 de latencia visible  

## Elastic Hosted

Cloud ID + API Key de un deployment **Hosted**, no Serverless Observability.
