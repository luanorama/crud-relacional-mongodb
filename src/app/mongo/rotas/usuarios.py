from fastapi import APIRouter, Depends, Query, Request, status

from app.mongo.api import obter_filtros, obter_repositorio
from app.mongo.esquemas import CpfMongo, UsuarioCriar, UsuarioPatch
from app.mongo.repositorios.base import MongoRepositorio
from app.rotas.comum import ou_404
from app.seguranca import exigir_api_key

router = APIRouter(prefix="/mongo/usuarios", tags=["Parte 2 · Usuários (MongoDB)"], dependencies=[Depends(exigir_api_key)])


def repo(request: Request) -> MongoRepositorio:
    return obter_repositorio(request, "usuario")


@router.post("", status_code=status.HTTP_201_CREATED)
def criar(body: UsuarioCriar, repositorio: MongoRepositorio = Depends(repo)):
    return repositorio.inserir(body.model_dump())


@router.get("")
def listar(request: Request, limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0), repositorio: MongoRepositorio = Depends(repo)):
    return repositorio.listar(obter_filtros(request, repositorio), limit, offset)


@router.get("/{cpf}")
def buscar(cpf: CpfMongo, repositorio: MongoRepositorio = Depends(repo)):
    return ou_404(repositorio.buscar(cpf), "Usuário não encontrado")


@router.patch("/{cpf}")
def atualizar(cpf: CpfMongo, body: UsuarioPatch, repositorio: MongoRepositorio = Depends(repo)):
    return ou_404(repositorio.atualizar(cpf, body.model_dump(exclude_unset=True)), "Usuário não encontrado")


@router.delete("/{cpf}")
def remover(cpf: CpfMongo, repositorio: MongoRepositorio = Depends(repo)):
    return ou_404(repositorio.remover(cpf), "Usuário não encontrado")
