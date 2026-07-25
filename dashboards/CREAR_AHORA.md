# Crear el dashboard AHORA (datos ya están en Elastic)

Diagnóstico: el índice `llm-observability` tiene los eventos
(`cost_usd`, `latency_ms`, `total_tokens`). Si los paneles salen vacíos,
Kibana no está leyendo el Data view bien (casi siempre: **campos sin refrescar**
después de `reset_index`, o visualizaciones importadas rotas).

## Paso 0 — No uses el dashboard importado roto

1. Dashboards → abre el que está vacío.
2. **Exit edit** si hace falta → menú → **Delete** ese dashboard  
   (o borra todos los paneles en blanco).
3. Las viz de la librería que digan `indexPatternLoad` / queden blancas:  
   Stack Management → Saved Objects → bórralas (Costo total, Latencia p95, etc.).

## Paso 1 — Refrescar el Data view (crítico)

1. **Stack Management → Data Views**
2. Abre `llm-observability` (si no existe, Create: pattern `llm-observability`, time field `timestamp`)
3. Botón **Refresh field list** (icono circular)
4. Busca y confirma que existen:
   - `cost_usd` (number)
   - `latency_ms` (number)
   - `total_tokens` (number)
   - `model` (keyword)
   - `has_pii` (boolean)
   - `quality_flag` (keyword)
   - `timestamp` (date)
5. Save si te lo pide

## Paso 2 — Verificar en Discover (30 s)

1. **Discover** → data view `llm-observability`
2. Tiempo: **Last 24 hours**
3. Debes ver **10** documentos (o los que hayas sembrado)
4. Abre un doc: `cost_usd` debe ser > 0 (ej. 1.95)

Si Discover está vacío → mal data view o mal rango de tiempo.  
Si Discover tiene datos y `cost_usd` → sigue al Paso 3.

## Paso 3 — Dashboard nuevo con Lens (fiable)

1. **Dashboards → Create dashboard**
2. Título: `Observabilidad de LLM - NowBit`
3. Tiempo del dashboard: **Last 24 hours** → Save (store time with dashboard)

### 3.1 Cuatro métricas (fila de arriba)

Para cada una: **Add panel → Lens** → visualización **Metric** → data view `llm-observability`

| Título del panel | Campo / fórmula |
| --- | --- |
| Costo total (USD) | `Sum of cost_usd` |
| Tokens totales | `Sum of total_tokens` |
| Latencia p95 (ms) | `Percentile 95 of latency_ms` (o Average si no hay percentile) |
| Requests | `Count of records` |

Color de acento NowBit: `#42BAC3`.  
**Save to library** o solo Save to dashboard. Arrástralos en una fila.

### 3.2 Costo en el tiempo

Lens → **Area** (o Line):

- Vertical axis: `Sum of cost_usd`
- Horizontal axis: `timestamp` (date histogram, Auto)
- Color serie: `#42BAC3`
- Título: `Costo en el tiempo`

Si sigue vacío: en Lens, arriba a la derecha, confirma data view = `llm-observability` y tiempo = Last 24 hours.

### 3.3 Tokens por modelo

Lens → **Bar**:

- Vertical: `Sum of total_tokens`  ← **Sum**, no Count
- Horizontal / break down: `model`
- Título: `Tokens por modelo`
- Color: `#42BAC3` / segunda serie `#644594`

### 3.4 Flags

Lens → **Table** (o Aggregation-based Data table):

- Rows: `quality_flag`, `has_pii`, `cost_alert`
- Metric: `Count`

### 3.5 Guardar

**Save** el dashboard completo.

## Paso 4 — Si aún un panel sale vacío

1. Edita ese panel en Lens.
2. Mira la esquina: ¿data view correcto?
3. ¿El campo aparece en el picker? Si no → vuelve al Paso 1 (Refresh field list).
4. Cambia temporalmente a **Count of records**: si Count pinta y Sum `cost_usd` no, el campo no está en el data view.

## Re-sembrar datos (si hace falta)

```powershell
cd observabilidad
git switch solution
python src/reset_index.py --seed
```

Luego **otra vez** Paso 1 (Refresh field list) — obligatorio tras borrar el índice.

## Qué NO hacer

- No reimportes el `.ndjson` hasta que Lens funcione (el import en tu Kibana deja paneles huérfanos).
- No crees paneles desde “Add from library” con viz viejas rotas.
- No uses solo “Last 15 minutes” si sembraste hace más rato (usa 24h).
