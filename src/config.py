"""Configuracion central del taller.

Lee variables desde el archivo .env (si existe) y expone constantes unicas.
Regla de oro: cualquier valor configurable vive AQUI, no disperso por el codigo.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    # python-dotenv es opcional: si no esta, se usan variables de entorno del sistema.
    pass


def _get_float(name: str, default: float) -> float:
    """Lee una variable de entorno como float, con valor por defecto seguro."""
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    try:
        return float(raw)
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    """Ajustes del taller. Inmutable: se construye una sola vez."""

    # Modo de ejecucion: mock | openai | anthropic | bedrock | ollama
    provider: str = os.getenv("LLM_PROVIDER", "mock").strip().lower()

    # Elastic Cloud (opcional para la ruta mock)
    elastic_cloud_id: str = os.getenv("ELASTIC_CLOUD_ID", "").strip()
    elastic_api_key: str = os.getenv("ELASTIC_API_KEY", "").strip()
    elastic_index: str = os.getenv("ELASTIC_INDEX", "llm-observability").strip()

    # Ollama (opcional)
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").strip()
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.2:1b").strip()

    # Umbrales del motor de decision.
    # El umbral de costo es bajo a proposito para que el demo lo dispare;
    # en produccion se ajusta a tu presupuesto real (p. ej. 50 USD/dia).
    cost_alert_threshold_usd: float = _get_float("COST_ALERT_THRESHOLD_USD", 0.01)
    latency_alert_ms: float = _get_float("LATENCY_ALERT_MS", 3000.0)

    @property
    def elastic_configured(self) -> bool:
        """True si hay credenciales suficientes para conectarse a Elastic."""
        return bool(self.elastic_cloud_id and self.elastic_api_key)


# Instancia unica que importa el resto del proyecto.
settings = Settings()
