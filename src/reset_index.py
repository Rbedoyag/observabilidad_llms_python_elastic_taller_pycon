"""Borra el indice del lab y (opcional) vuelve a sembrarlo con la demo.

Uso (rama solution, con Elastic en .env):
    python src/reset_index.py           # solo borra + recrea mapping
    python src/reset_index.py --seed    # borra, recrea y corre demo_live --force-mock
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys

_SRC = os.path.dirname(__file__)
_ROOT = os.path.dirname(_SRC)
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Reset del indice llm-observability.")
    parser.add_argument(
        "--seed",
        action="store_true",
        help="Despues de recrear el indice, corre demo_live --force-mock.",
    )
    return parser.parse_args()


def main() -> int:
    os.chdir(_ROOT)
    args = parse_args()

    from config import settings

    if not settings.elastic_configured:
        print("Sin credenciales Elastic en .env. Nada que resetear.")
        return 1

    from elasticsearch import Elasticsearch

    from elastic_client import RealElasticClient

    client = Elasticsearch(
        cloud_id=settings.elastic_cloud_id,
        api_key=settings.elastic_api_key,
        request_timeout=30,
    )
    idx = settings.elastic_index
    if client.indices.exists(index=idx):
        client.indices.delete(index=idx)
        print(f"[elastic] Indice '{idx}' eliminado.")
    else:
        print(f"[elastic] Indice '{idx}' no existia.")

    RealElasticClient(idx).ensure_index()
    print(
        f"[elastic] Indice '{idx}' recreado. "
        "En Kibana: refresca o recrea el Data view (campo timestamp)."
    )

    if args.seed:
        print("\n== Sembrando con demo_live --force-mock ==\n")
        return subprocess.call(
            [sys.executable, os.path.join(_SRC, "demo_live.py"), "--force-mock"],
            cwd=_ROOT,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
