"""DTOs estritos da API MongoDB."""
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

CpfMongo = Annotated[str, StringConstraints(pattern=r"^\d{11,13}$")]
MatriculaMongo = Annotated[str, StringConstraints(min_length=1, max_length=7)]


class EntradaMongo(BaseModel):
    model_config = ConfigDict(extra="forbid")


class UsuarioCriar(EntradaMongo):
    cpf: CpfMongo
    nome: Annotated[str, StringConstraints(min_length=1, max_length=100)]
    data_nascimento: date | None = None
    email: list[str] | None = None
    telefone: list[str] | None = None
    login: Annotated[str, StringConstraints(max_length=45)] | None = None
    senha: Annotated[str, StringConstraints(max_length=32)] | None = None


class UsuarioPatch(EntradaMongo):
    cpf: CpfMongo | None = None
    nome: Annotated[str, StringConstraints(min_length=1, max_length=100)] | None = None
    data_nascimento: date | None = None
    email: list[str] | None = None
    telefone: list[str] | None = None
    login: Annotated[str, StringConstraints(max_length=45)] | None = None
    senha: Annotated[str, StringConstraints(max_length=32)] | None = None


class EstudanteCriar(EntradaMongo):
    mat_estudante: MatriculaMongo
    cpf: CpfMongo | None = None
    mc: int | None = Field(default=None, ge=-99, le=99)
    ano_ingresso: int | None = None
    usuario: UsuarioCriar | None = None


class EstudantePatch(EntradaMongo):
    mat_estudante: MatriculaMongo | None = None
    cpf: CpfMongo | None = None
    mc: int | None = Field(default=None, ge=-99, le=99)
    ano_ingresso: int | None = None


class VinculoCriar(EntradaMongo):
    mat_estudante: MatriculaMongo | None = None
    curso: int | None = None
    data_entrada: date | None = None
    status: Literal["Ativo", "Cancelada", "Formando", "Graduado"] | None = None
    data_saida: date | None = None


class VinculoPatch(EntradaMongo):
    idvinculo: int | None = None
    mat_estudante: MatriculaMongo | None = None
    curso: int | None = None
    data_entrada: date | None = None
    status: Literal["Ativo", "Cancelada", "Formando", "Graduado"] | None = None
    data_saida: date | None = None


class CursoCriar(EntradaMongo):
    nome: Annotated[str, StringConstraints(min_length=1, max_length=100)]
    grau: Literal["Bacharelado", "Licenciatura Plena"] | None = None
    turno: Literal["Matutino", "Vespertino", "Noturno", "Turno Indefinido"]
    campus: Annotated[str, StringConstraints(max_length=100)] | None = None
    nivel: Literal["Graduação", "Mestrado", "Doutorado", "Lato"] | None = None


class CursoPatch(EntradaMongo):
    idcurso: int | None = None
    nome: Annotated[str, StringConstraints(min_length=1, max_length=100)] | None = None
    grau: Literal["Bacharelado", "Licenciatura Plena"] | None = None
    turno: Literal["Matutino", "Vespertino", "Noturno", "Turno Indefinido"] | None = None
    campus: Annotated[str, StringConstraints(max_length=100)] | None = None
    nivel: Literal["Graduação", "Mestrado", "Doutorado", "Lato"] | None = None
