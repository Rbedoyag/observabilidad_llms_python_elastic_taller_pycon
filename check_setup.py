"""Bloque 0 - Verificacion de ambiente.

Comprueba, con checkpoints claros, que tienes todo listo para el taller:
Python, dependencias, y (opcional) conexion a Elastic y a Ollama.

Uso:
    python check_setup.py
"""

from __future__ import annotations

import os
import sys

# Permite importar los modulos de src/ al correr desde la raiz del repo.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

MIN_PYTHON = (3, 11)


def _c(color: str) -> str:
    """Devuelve un codigo de color ANSI si colorama esta disponible, si no vacio."""
    try:
        import colorama

        colorama.just_fix_windows_console()
        return {
            "green": colorama.Fore.GREEN,
            "red": colorama.Fore.RED,
            "yellow": colorama.Fore.YELLOW,
            "cyan": colorama.Fore.CYAN,
            "reset": colorama.Style.RESET_ALL,
        }[color]
    except Exception:
        return ""


def ok(msg: str) -> None:
    print(f"{_c('green')}[ OK ]{_c('reset')} {msg}")


def warn(msg: str) -> None:
    print(f"{_c('yellow')}[WARN]{_c('reset')} {msg}")


def fail(msg: str) -> None:
    print(f"{_c('red')}[FALLA]{_c('reset')} {msg}")


def check_python() -> bool:
    version = sys.version_info
    if version >= MIN_PYTHON:
        ok(f"Python {version.major}.{version.minor}.{version.micro}")
        return True
    fail(f"Python {version.major}.{version.minor}: se requiere >= {MIN_PYTHON[0]}.{MIN_PYTHON[1]}")
    return False


def check_dependencies() -> bool:
    """Verifica dependencias del nucleo (obligatorias) y opcionales."""
    core = {"dotenv": "python-dotenv", "colorama": "colorama"}
    optional = {
        "elasticsearch": "elasticsearch",
        "requests": "requests",
        "reportlab": "reportlab",
        "matplotlib": "matplotlib",
    }
    all_core_ok = True
    for module, package in core.items():
        if _module_available(module):
            ok(f"Dependencia del nucleo: {package}")
        else:
            fail(f"Falta {package}. Instala con: pip install -r requirements.txt")
            all_core_ok = False
    for module, package in optional.items():
        if _module_available(module):
            ok(f"Dependencia opcional: {package}")
        else:
            warn(f"Opcional no instalada: {package} (no bloquea la ruta mock)")
    return all_core_ok


def _module_available(module: str) -> bool:
    import importlib.util

    return importlib.util.find_spec(module) is not None


def check_elastic() -> None:
    """Verifica la conexion a Elastic solo si hay credenciales configuradas."""
    from config import settings

    if not settings.elastic_configured:
        warn("Elastic no configurado (ELASTIC_CLOUD_ID / ELASTIC_API_KEY vacios).")
        warn("Es opcional: el taller funciona en modo mock. Lo completas en el Bloque 1.")
        return
    try:
        from elasticsearch import Elasticsearch

        client = Elasticsearch(
            cloud_id=settings.elastic_cloud_id,
            api_key=settings.elastic_api_key,
            request_timeout=10,
        )
        if client.ping():
            ok("Conexion a Elastic Cloud verificada.")
        else:
            fail("No se pudo hacer ping a Elastic. Revisa Cloud ID / API Key.")
    except Exception as exc:  # noqa: BLE001 - queremos un mensaje amable
        fail(f"Error conectando a Elastic: {exc}")


def check_ollama() -> None:
    """Verifica Ollama solo si el provider es ollama."""
    from config import settings

    if settings.provider != "ollama":
        return
    try:
        import requests

        resp = requests.get(f"{settings.ollama_base_url}/api/tags", timeout=5)
        if resp.ok:
            ok(f"Ollama disponible en {settings.ollama_base_url}")
        else:
            warn("Ollama respondio con error; usa provider=mock si falla.")
    except Exception:
        warn("Ollama no responde; usa provider=mock si no lo necesitas.")


def main() -> int:
    print(f"{_c('cyan')}== Verificacion de ambiente del taller =={_c('reset')}")
    from config import settings

    print(f"Provider actual: {settings.provider}\n")

    core_ok = check_python() and check_dependencies()
    check_elastic()
    check_ollama()

    print()
    if core_ok:
        ok("Checkpoint: ambiente listo. Deberias ver [ OK ] en Python y dependencias del nucleo.")
        return 0
    fail("Faltan dependencias del nucleo. Corre: pip install -r requirements.txt")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
