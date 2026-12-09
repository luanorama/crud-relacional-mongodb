from fastapi import APIRouter, Depends, Query, Request, status

from app.mongo.api import obter_filtros, obter_repositorio
from app.mongo.esquemas import CursoCriar, CursoPatch
from app.mongo.repositorios.base import MongoRepositorio
from app.rotas.comum import ou_404
from app.seguranca import exigir_api_key

router = APIRouter(prefix="/mongo/cursos", tags=["Parte 2 · Cursos (MongoDB)"], dependencies=[Depends(exigir_api_key)])


def repo(request: Request) -> MongoRepositorio:
    return obter_repositorio(request, "curso")


@router.post("", status_code=status.HTTP_201_CREATED)
def criar(body: CursoCriar, repositorio: MongoRepositorio = Depends(repo)):
    return repositorio.inserir(body.model_dump())


@router.get("")
def listar(request: Request, limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0), repositorio: MongoRepositorio = Depends(repo)):
    return repositorio.listar(obter_filtros(request, repositorio), limit, offset)


@router.get("/{idcurso}")
def buscar(idcurso: int, repositorio: MongoRepositorio = Depends(repo)):
    return ou_404(repositorio.buscar(idcurso), "Curso não encontrado")


@router.patch("/{idcurso}")
def atualizar(idcurso: int, body: CursoPatch, repositorio: MongoRepositorio = Depends(repo)):
    return ou_404(repositorio.atualizar(idcurso, body.model_dump(exclude_unset=True)), "Curso não encontrado")


@router.delete("/{idcurso}")
def remover(idcurso: int, repositorio: MongoRepositorio = Depends(repo)):
    return ou_404(repositorio.remover(idcurso), "Curso não encontrado")
