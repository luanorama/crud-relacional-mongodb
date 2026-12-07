"""Cliente Mongo compartilhado pelo processo e encerrado no lifespan da API."""
import json
from pathlib import Path

from pymongo import MongoClient

from app.mongo.config_mongo import mongo_settings


def criar_cliente() -> MongoClient | None:
    if not mongo_settings.uri:
        return None
    return MongoClient(
        mongo_settings.uri,
        appname="crud-universidade-parte2",
        maxPoolSize=mongo_settings.max_pool,
        serverSelectionTimeoutMS=mongo_settings.server_selection_ms,
        retryWrites=True,
    )


def carregar_plano() -> dict | None:
    caminho = Path(mongo_settings.plano_path)
    if not caminho.is_absolute() and not caminho.is_file():
        caminho = Path(__file__).resolve().parents[3] / caminho
    if not caminho.is_file():
        return None
    with caminho.open(encoding="utf-8") as arquivo:
        return json.load(arquivo)
