"""Erros de domínio e tradução de exceções PyMongo para HTTP."""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pymongo.errors import (
    DuplicateKeyError,
    ExecutionTimeout,
    PyMongoError,
    ServerSelectionTimeoutError,
    WriteError,
)


class FkViolada(Exception):
    def __init__(self, fk: dict):
        self.fk = fk
        super().__init__(fk["nome"])


class SetNullViolariaObrigatorio(Exception):
    def __init__(self, fk: dict, colunas: list[str]):
        self.fk = fk
        self.colunas = colunas
        campos = ", ".join(f"{fk['filha']}.{coluna}" for coluna in colunas)
        super().__init__(campos)


class DocumentoAusente(Exception):
    pass


class EntradaMongoInvalida(Exception):
    pass


async def erro_fk(_: Request, exc: FkViolada) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": "Operação conflita com registro relacionado", "constraint": exc.fk["nome"]})


async def erro_set_null(_: Request, exc: SetNullViolariaObrigatorio) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "detail": f"ON DELETE SET NULL violaria NOT NULL em {exc}",
            "constraint": exc.fk["nome"],
        },
    )


async def erro_pymongo(_: Request, exc: PyMongoError) -> JSONResponse:
    if isinstance(exc, DuplicateKeyError):
        detalhe = getattr(exc, "details", None) or {}
        nome = detalhe.get("index") or detalhe.get("keyPattern")
        return JSONResponse(status_code=409, content={"detail": "Registro já existe ou viola unicidade", "constraint": nome})
    if isinstance(exc, WriteError) and exc.code == 121:
        return JSONResponse(status_code=422, content={"detail": "Valor viola o validador MongoDB", "constraint": "jsonSchema"})
    if isinstance(exc, ExecutionTimeout):
        return JSONResponse(status_code=504, content={"detail": "Tempo máximo de consulta excedido"})
    if isinstance(exc, ServerSelectionTimeoutError):
        return JSONResponse(status_code=503, content={"detail": "MongoDB indisponível"})
    if exc.has_error_label("TransientTransactionError"):
        return JSONResponse(status_code=409, headers={"Retry-After": "1"}, content={"detail": "Conflito transitório de transação"})
    return JSONResponse(status_code=503, content={"detail": "Falha ao acessar MongoDB"})


async def erro_ausente(_: Request, __: DocumentoAusente) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": "Registro não encontrado"})


async def erro_entrada(_: Request, exc: EntradaMongoInvalida) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": str(exc) or "Requisição inválida"})


def instalar_erros_mongo(app: FastAPI) -> None:
    app.add_exception_handler(FkViolada, erro_fk)
    app.add_exception_handler(SetNullViolariaObrigatorio, erro_set_null)
    app.add_exception_handler(DocumentoAusente, erro_ausente)
    app.add_exception_handler(EntradaMongoInvalida, erro_entrada)
    app.add_exception_handler(PyMongoError, erro_pymongo)
