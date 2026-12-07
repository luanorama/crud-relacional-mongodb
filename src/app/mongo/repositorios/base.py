"""Implementação MongoDB do contrato Repositorio compartilhado."""
from datetime import date, datetime, timezone
from typing import Any

from pymongo import ReturnDocument
from pymongo.errors import PyMongoError

from app.mongo.config_mongo import mongo_settings
from app.mongo.conversao import converter_valor
from app.mongo.erros_mongo import EntradaMongoInvalida
from app.mongo.integridade import MotorIntegridade, campo
from app.repositorios.base import Chave, Linha, Repositorio


def rejeitar_chaves_perigosas(valor: Any) -> None:
    if isinstance(valor, dict):
        for chave, filho in valor.items():
            if not isinstance(chave, str) or chave.startswith("$") or "." in chave:
                raise EntradaMongoInvalida("Nome de campo inválido")
            rejeitar_chaves_perigosas(filho)
    elif isinstance(valor, list):
        for filho in valor:
            rejeitar_chaves_perigosas(filho)


class MongoRepositorio(Repositorio):
    def __init__(self, cliente, db, plano: dict, tabela: str):
        self.cliente = cliente
        self.db = db
        self.plano = plano
        self.tabela = tabela
        self.metadados = plano[tabela]
        self.campos = {c["coluna"] for c in self.metadados["colunas"]}
        self.colunas = {c["coluna"]: c for c in self.metadados["colunas"]}
        self.pk = self.metadados["pk"]
        self.motor = MotorIntegridade(db, plano, mongo_settings.modo_integridade)

    def _converter(self, nome: str, valor):
        if valor is None:
            return None
        coluna = self.colunas[nome]
        try:
            tipo = converter_valor(coluna, valor)
        except (TypeError, ValueError) as exc:
            raise EntradaMongoInvalida("Tipo de filtro ou campo inválido") from exc
        if coluna["tipo_sql"] == "date" and isinstance(valor, date) and not isinstance(valor, datetime):
            return datetime(valor.year, valor.month, valor.day, tzinfo=timezone.utc)
        if coluna.get("dominio") == "tipo_cpf":
            return str(int(valor)).zfill(11)
        return tipo

    def _documento(self, dados: dict, *, incluir_nulos: bool = True) -> dict:
        rejeitar_chaves_perigosas(dados)
        desconhecidos = set(dados) - self.campos
        if desconhecidos:
            raise EntradaMongoInvalida("Campo desconhecido")
        documento = {}
        for nome, coluna in self.colunas.items():
            if self.metadados["id_natural"] and nome == self.pk[0]:
                continue
            if nome in dados:
                documento[nome] = self._converter(nome, dados[nome])
            elif incluir_nulos:
                documento[nome] = None
        if self.metadados["id_natural"]:
            if self.pk[0] in dados:
                documento["_id"] = self._converter(self.pk[0], dados[self.pk[0]])
        elif "_id" not in documento:
            from bson import ObjectId
            documento["_id"] = ObjectId()
        documento["_v"] = 0
        return documento

    def _chave(self, chave: Chave):
        if isinstance(chave, tuple):
            return chave
        nome = self.pk[0]
        spec = self.colunas[nome]
        if spec["tipo_sql"] in ("integer", "smallint"):
            return int(chave)
        if spec.get("dominio") == "tipo_cpf":
            return str(chave).zfill(11)
        return str(chave)

    def _resposta(self, documento: dict | None) -> Linha | None:
        if documento is None:
            return None
        saida = {k: v for k, v in documento.items() if k not in {"senha", "_v"}}
        if self.metadados["id_natural"]:
            saida[self.pk[0]] = saida.pop("_id")
        for chave, valor in list(saida.items()):
            if isinstance(valor, datetime):
                saida[chave] = valor.date()
        return saida

    def _proximo_id(self) -> int:
        nome = f"{self.tabela}.{self.pk[0]}"
        contador = self.db["_contadores"].find_one_and_update(
            {"_id": nome}, {"$inc": {"seq": 1}}, upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return int(contador["seq"])

    def _inserir_na_sessao(self, dados: dict, sessao) -> dict:
        dados = dict(dados)
        if self.tabela in {"curso", "vinculo", "turma"}:
            if self.pk[0] not in dados:
                dados[self.pk[0]] = self._proximo_id()
        documento = self._documento(dados)
        return self.motor.inserir(self.tabela, documento, sessao)

    def inserir(self, dados: Linha) -> Linha:
        rejeitar_chaves_perigosas(dados)
        resultado = self.motor.transacao(
            self.cliente, lambda sessao: self._inserir_na_sessao(dados, sessao)
        )
        return self._resposta(resultado)

    def buscar(self, chave: Chave) -> Linha | None:
        ident = self._chave(chave)
        cursor = self.db[self.tabela].find({"_id": ident}, {"senha": 0, "_v": 0}).max_time_ms(mongo_settings.max_time_ms)
        return self._resposta(next(cursor, None))

    def listar(self, filtros: dict[str, Any], limit: int, offset: int) -> list[Linha]:
        if not 1 <= limit <= 100 or offset < 0:
            raise EntradaMongoInvalida("Paginação fora do limite")
        rejeitar_chaves_perigosas(filtros)
        filtro = {}
        for nome, valor in filtros.items():
            if nome not in self.campos or valor is None:
                raise EntradaMongoInvalida("Filtro não permitido")
            campo_doc = campo(self.plano, self.tabela, nome)
            filtro[campo_doc] = self._converter(nome, valor)
        ordenacao = [(campo(self.plano, self.tabela, nome), 1) for nome in self.pk]
        cursor = (self.db[self.tabela].find(filtro, {"senha": 0, "_v": 0})
                  .sort(ordenacao).skip(offset).limit(limit).max_time_ms(mongo_settings.max_time_ms))
        return [self._resposta(doc) for doc in cursor]

    def atualizar(self, chave: Chave, campos: dict[str, Any]) -> Linha | None:
        rejeitar_chaves_perigosas(campos)
        if set(campos) - self.campos:
            raise EntradaMongoInvalida("Campo desconhecido")
        ident = self._chave(chave)
        atual = self.db[self.tabela].find_one({"_id": ident}, {"_id": 1})
        if atual is None:
            return None
        modificacoes = {}
        for nome, valor in campos.items():
            campo_doc = campo(self.plano, self.tabela, nome)
            convertido = self._converter(nome, valor)
            if campo_doc == "_id" and convertido == ident:
                continue
            modificacoes[campo_doc] = convertido
        if not modificacoes:
            return self.buscar(ident)
        resultado = self.motor.transacao(
            self.cliente,
            lambda sessao: self.motor.atualizar(self.tabela, ident, modificacoes, sessao),
        )
        return self._resposta(resultado)

    def remover(self, chave: Chave) -> Linha | None:
        ident = self._chave(chave)
        resultado = self.motor.transacao(
            self.cliente, lambda sessao: self.motor.remover(self.tabela, ident, sessao)
        )
        return self._resposta(resultado)


class EstudanteMongoRepositorio(MongoRepositorio):
    def inserir(self, dados: Linha) -> Linha:
        dados = dict(dados)
        usuario = dados.pop("usuario", None)
        cpf = dados.get("cpf")
        if usuario is not None and cpf is not None and str(usuario.get("cpf")) != str(cpf):
            raise EntradaMongoInvalida("CPF de estudante e usuário aninhado precisam coincidir")

        def operacao(sessao):
            if usuario is not None:
                repo_usuario = MongoRepositorio(self.cliente, self.db, self.plano, "usuario")
                documento_usuario = repo_usuario._inserir_na_sessao(usuario, sessao)
                dados["cpf"] = documento_usuario["_id"]
            return self._inserir_na_sessao(dados, sessao)

        return self._resposta(self.motor.transacao(self.cliente, operacao))
