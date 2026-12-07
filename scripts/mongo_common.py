"""Utilitários de conexão usados pelos scripts da Parte 2."""
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import psycopg
from psycopg.rows import dict_row
from pymongo import MongoClient

from app.config import settings as pg_settings


def conectar_pg():
    conninfo = os.getenv("MONGO_SOURCE_CONNINFO", "") or pg_settings.conninfo
    return psycopg.connect(conninfo, row_factory=dict_row)


def conectar_mongo():
    uri = os.getenv("MONGO_URI", "")
    if not uri:
        raise RuntimeError("Defina MONGO_URI no ambiente")
    cliente = MongoClient(
        uri,
        appname="crud-universidade-parte2-scripts",
        maxPoolSize=int(os.getenv("MONGO_MAX_POOL", "20")),
        serverSelectionTimeoutMS=int(os.getenv("MONGO_SERVER_SELECTION_MS", "5000")),
    )
    cliente.admin.command("ping")
    return cliente


def banco_mongo(cliente):
    return cliente[os.getenv("MONGO_DB", "universidade_mongo")]


def caminho_plano() -> Path:
    return Path(os.getenv("MONGO_PLAN_PATH", str(ROOT / "evidencias" / "plano_mapeamento.json")))


def carregar_plano() -> dict:
    import json
    with caminho_plano().open(encoding="utf-8") as arquivo:
        return json.load(arquivo)
