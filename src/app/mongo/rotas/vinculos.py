from fastapi import APIRouter, Depends, Query, Request, status

from app.mongo.api import obter_filtros, obter_repositorio
from app.mongo.esquemas import VinculoCriar, VinculoPatch
from app.mongo.repositorios.base import MongoRepositorio
from app.rotas.comum import ou_404
from app.seguranca import exigir_api_key

router = APIRouter(prefix="/mongo/vinculos", tags=["Parte 2 · Vínculos (MongoDB)"], dependencies=[Depends(exigir_api_key)])


def repo(request: Request) -> MongoRepositorio:
    return obter_repositorio(request, "vinculo")


@router.post("", status_code=status.HTTP_201_CREATED)
def criar(body: VinculoCriar, repositorio: MongoRepositorio = Depends(repo)):
    return repositorio.inserir(body.model_dump())


@router.get("")
def listar(request: Request, limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0), repositorio: MongoRepositorio = Depends(repo)):
    return repositorio.listar(obter_filtros(request, repositorio), limit, offset)


@router.get("/{idvinculo}")
def buscar(idvinculo: int, repositorio: MongoRepositorio = Depends(repo)):
    return ou_404(repositorio.buscar(idvinculo), "Vínculo não encontrado")


@router.patch("/{idvinculo}")
def atualizar(idvinculo: int, body: VinculoPatch, repositorio: MongoRepositorio = Depends(repo)):
    return ou_404(repositorio.atualizar(idvinculo, body.model_dump(exclude_unset=True)), "Vínculo não encontrado")


@router.delete("/{idvinculo}")
def remover(idvinculo: int, repositorio: MongoRepositorio = Depends(repo)):
    return ou_404(repositorio.remover(idvinculo), "Vínculo não encontrado")
