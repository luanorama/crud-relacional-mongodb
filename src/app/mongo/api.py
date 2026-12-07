"""Dependências compartilhadas pelas rotas MongoDB."""
from fastapi import HTTPException, Request

from app.mongo.config_mongo import mongo_settings
from app.mongo.repositorios.base import EstudanteMongoRepositorio, MongoRepositorio


def obter_contexto(request: Request):
    cliente = getattr(request.app.state, "mongo_client", None)
    db = getattr(request.app.state, "mongo_db", None)
    plano = getattr(request.app.state, "mongo_plan", None)
    if cliente is None or db is None:
        raise HTTPException(status_code=503, detail="MongoDB não configurado")
    if not plano:
        raise HTTPException(status_code=503, detail=f"Plano Mongo ausente: {mongo_settings.plano_path}")
    return cliente, db, plano


def obter_repositorio(request: Request, tabela: str):
    cliente, db, plano = obter_contexto(request)
    classe = EstudanteMongoRepositorio if tabela == "estudante" else MongoRepositorio
    return classe(cliente, db, plano, tabela)


def obter_filtros(request: Request, repo) -> dict:
    controles = {"limit", "offset"}
    chaves = set(request.query_params.keys()) - controles
    if len(chaves) > 10 or chaves - repo.campos or "senha" in chaves:
        raise HTTPException(status_code=422, detail="Filtro fora da lista permitida")
    return {chave: request.query_params[chave] for chave in chaves}
