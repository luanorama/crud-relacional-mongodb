from fastapi import APIRouter, Depends, Query, Request, status

from app.mongo.api import obter_filtros, obter_repositorio
from app.mongo.esquemas import EstudanteCriar, EstudantePatch, MatriculaMongo
from app.mongo.repositorios.base import EstudanteMongoRepositorio
from app.rotas.comum import ou_404
from app.seguranca import exigir_api_key

router = APIRouter(prefix="/mongo/estudantes", tags=["Parte 2 · Estudantes (MongoDB)"], dependencies=[Depends(exigir_api_key)])


def repo(request: Request) -> EstudanteMongoRepositorio:
    return obter_repositorio(request, "estudante")


@router.post("", status_code=status.HTTP_201_CREATED)
def criar(body: EstudanteCriar, repositorio: EstudanteMongoRepositorio = Depends(repo)):
    return repositorio.inserir(body.model_dump(exclude_none=True))


@router.get("")
def listar(request: Request, limit: int = Query(50, ge=1, le=100), offset: int = Query(0, ge=0), repositorio: EstudanteMongoRepositorio = Depends(repo)):
    return repositorio.listar(obter_filtros(request, repositorio), limit, offset)


@router.get("/{mat_estudante}")
def buscar(mat_estudante: MatriculaMongo, repositorio: EstudanteMongoRepositorio = Depends(repo)):
    return ou_404(repositorio.buscar(mat_estudante), "Estudante não encontrado")


@router.patch("/{mat_estudante}")
def atualizar(mat_estudante: MatriculaMongo, body: EstudantePatch, repositorio: EstudanteMongoRepositorio = Depends(repo)):
    return ou_404(repositorio.atualizar(mat_estudante, body.model_dump(exclude_unset=True)), "Estudante não encontrado")


@router.delete("/{mat_estudante}")
def remover(mat_estudante: MatriculaMongo, repositorio: EstudanteMongoRepositorio = Depends(repo)):
    return ou_404(repositorio.remover(mat_estudante), "Estudante não encontrado")
