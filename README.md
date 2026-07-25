# Tu LLM está sangrando dinero — y Python puede pararlo

Repositorio del taller de **PyCon Colombia** (ponente: Roberto Bedoya). Construyes un backend en Python que **captura** lo que hace un LLM, lo **indexa en Elastic**, lo **visualiza en Kibana** y **frena el sangrado** (costo, PII y latencia) con un motor de decisión.

> La narrativa: un LLM en producción sangra dinero de 3 formas —tokens desperdiciados, fallos silenciosos y riesgos de seguridad— y Python + Elastic son el torniquete.

## Cómo está organizado el taller (120 min)

| Parte | Qué pasa | Tu rol |
| --- | --- | --- |
| 1. Teoría (~32 min) | Presentación: diagnóstico de los 3 sangrados | Escuchas |
| 2. Demo (~8 min) | El ponente corre un LLM local y lo muestra en Kibana | Observas |
| 3. Hands-on (~65 min) | Completas los `# TODO` con **mock** (+ Elastic opcional) | Construyes |
| 4. Cierre (~15 min) | Q&A y camino a producción | Preguntas |

**No necesitas instalar Ollama** para el taller. La demo con LLM real la hace el ponente; tú trabajas en modo `mock`.

## Qué vas a construir

```
Simulador LLM ──▶ Backend Python ──▶ Elastic Cloud
(mock / Ollama)   (captura+decide)   (índice + Kibana)
                        │
                        ▼
                 Motor de decisión
              (alerta costo · bloqueo PII · flag latencia)
```

## Inicio rápido

```bash
# 1. Crear entorno e instalar dependencias
python -m venv .venv
# Windows:  .venv\Scripts\activate    |  macOS/Linux:  source .venv/bin/activate
pip install -r requirements.txt

# 2. Configurar (para la ruta mock no necesitas credenciales)
cp .env.example .env

# 3. Verificar el ambiente
python check_setup.py
```

Todo el taller **funciona en modo `mock`** sin credenciales, sin Ollama y sin Elastic. Elastic Cloud y Ollama son mejoras opcionales.

## Estructura

| Ruta | Qué es |
| --- | --- |
| `check_setup.py` | Verificación de ambiente (Bloque 0) |
| `src/llm_simulator.py` | Simulador de LLM (mock + Ollama opcional) |
| `src/observer.py` | Decorador que captura cada request |
| `src/elastic_client.py` | Conexión e indexado en Elastic |
| `src/decision_engine.py` | Motor que frena el sangrado |
| `src/run_simulation.py` | Script principal |
| `dashboards/llm_observability.ndjson` | Dashboard de Kibana pre-armado |
| `dashboards/README.md` | Cómo importar el dashboard y crear el Data view |
| `TUTORIAL.pdf` | Guía paso a paso (entregable clave) |
| `docs/` | Generadores del tutorial/diagramas y recursos |
| `brand/` | Identidad visual NowBit |

## Ramas

| Rama | Para qué |
| --- | --- |
| `main` | Código con `# TODO` para completar en el taller |
| `mock-only` | Plan B sin dependencias pesadas |
| `solution` | Proyecto terminado de referencia |

## De laboratorio a producción

Cambiar a un LLM real (OpenAI, Anthropic, Bedrock) es cambiar **una sola función** del simulador. En producción cambian el volumen, la seguridad de credenciales, la retención de datos y conviene APM nativo + OpenTelemetry.

## Guía paso a paso

El **TUTORIAL.pdf** (en la raíz) te lleva bloque por bloque, a prueba de principiantes, con capturas y checkpoints.

Para regenerar los artefactos de documentación:

```bash
python docs/build_diagram.py    # diagrama de arquitectura
python dashboards/build_dashboard.py  # dashboard de Kibana (.ndjson)
python docs/build_tutorial.py   # TUTORIAL.pdf
```
