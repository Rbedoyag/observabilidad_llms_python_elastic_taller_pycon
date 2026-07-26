# Tu LLM está sangrando dinero — y Python puede pararlo

Repositorio del taller de **PyCon Colombia** (ponente: Roberto Bedoya · NowBit).

Construyes un backend en Python que **captura** lo que hace un LLM, lo **indexa en Elastic**, lo **visualiza en Kibana** y **frena el sangrado** (costo, PII y latencia) con un motor de decisión.

> Un LLM en producción sangra dinero de 3 formas —tokens desperdiciados, fallos silenciosos y riesgos de seguridad— y **Python + Elastic son el torniquete**.

## Cómo está organizado el taller (120 min)

| Parte | Tiempo | Qué pasa | Tu rol |
| --- | --- | --- | --- |
| 1. Teoría | ~12 min | Diagnóstico de negocio + decorador Python | Escuchas |
| 2. Demo | ~10 min | El ponente corre un LLM local (`llama3.2:3b`) y Kibana | Observas |
| 3. Hands-on | ~83 min (~70%) | Completas los `# TODO` con **mock** (+ Elastic opcional) | Construyes |
| 4. Cierre | ~15 min | Q&A y camino a producción | Preguntas |

**No necesitas instalar Ollama.** La demo con LLM real la hace el ponente; tú trabajas en modo `mock`.

Guía paso a paso del hands-on: **[TUTORIAL.pdf](TUTORIAL.pdf)** (la misma la sigue el ponente en pantalla).

## Clonar y rama

```bash
git clone https://github.com/Rbedoyag/observabilidad_llms_python_elastic_taller_pycon.git
cd observabilidad_llms_python_elastic_taller_pycon
git switch main
```

Trabajas en **`main`** (código con `# TODO`). Si te trabas: `git switch solution`. Plan B sin deps pesadas: `git switch mock-only`.

## Mapa del hands-on (Parte 3)

| Bloque | Min | Archivo clave | TODO |
| --- | --- | --- | --- |
| 0 · Ambiente | 5 | `check_setup.py` | — |
| 1 · Elastic + índice | 12 | `.env` + `schema.py` | #1 |
| 2 · Backend que captura | 22 | `observer.py` | #2 y #3 |
| 3 · Motor de decisión | 22 | `decision_engine.py` | #4 #5 #6 |
| 4 · Dashboard Kibana | 22 | `dashboards/llm_observability.ndjson` | — |

## Qué vas a construir

```
Simulador LLM ──▶ Backend Python ──▶ Elastic Cloud / mock
(mock)            (captura+decide)   (índice + Kibana)
                        │
                        ▼
                 Motor de decisión
          (alerta costo · bloqueo PII · flag latencia)
```

## Inicio rápido

```bash
# 0. Repo en rama main (ver arriba)

# 1. Entorno
python -m venv .venv
# Windows PowerShell:  .\.venv\Scripts\Activate.ps1
# macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

# 2. Config (mock no necesita credenciales)
cp .env.example .env
# PowerShell: Copy-Item .env.example .env

# 3. Verificar
python check_setup.py
```

Todo el taller **funciona en modo `mock`** sin credenciales, sin Ollama y sin Elastic. Elastic Cloud es opcional (recomendado para el Bloque 4 / dashboard); el detalle con pantallas está en el **TUTORIAL.pdf**.

## Estructura

| Ruta | Qué es |
| --- | --- |
| `check_setup.py` | Verificación de ambiente (Bloque 0) |
| `src/llm_simulator.py` | Simulador de LLM (mock + Ollama opcional) |
| `src/observer.py` | Decorador que captura cada request (TODO #2, #3) |
| `src/elastic_client.py` | Conexión e indexado (mock o Elastic) |
| `src/decision_engine.py` | Motor que frena el sangrado (TODO #4–#6) |
| `src/pricing.py` | Tabla de precios multi-proveedor |
| `src/schema.py` | Esquema canónico del índice |
| `src/run_simulation.py` | Script principal del hands-on |
| `dashboards/llm_observability.ndjson` | Dashboard de Kibana (import directo) |
| `dashboards/README.md` | Cómo importar el dashboard y crear el Data view |
| `TUTORIAL.pdf` | Guía paso a paso (entregable clave) |
| `brand/` | Identidad visual NowBit |

## Ramas

| Rama | Para qué |
| --- | --- |
| `main` | Código con `# TODO` para completar en el taller |
| `mock-only` | Plan B sin dependencias pesadas |
| `solution` | Proyecto terminado de referencia |

Si te atrasas: `git switch solution` y sigue el hilo visual. Detalle de atajos en el **TUTORIAL.pdf**.

## De laboratorio a producción

Cambiar a un LLM real (OpenAI, Anthropic, Bedrock, Ollama) es cambiar el `provider` en `.env`. En producción cambian el volumen, la seguridad de credenciales, la retención de datos y conviene APM nativo + OpenTelemetry. El patrón del decorador se mantiene.

## Regenerar documentación

```bash
python docs/build_diagram.py   # diagrama de arquitectura (si aplica)
python docs/build_tutorial.py  # TUTORIAL.pdf
```
