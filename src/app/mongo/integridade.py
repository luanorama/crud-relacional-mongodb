"""Motor referencial dirigido pelo registro de FKs derivado do catálogo."""
from collections import defaultdict

from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern
from pymongo.errors import PyMongoError

from app.mongo.config_mongo import mongo_settings
from app.mongo.erros_mongo import FkViolada, SetNullViolariaObrigatorio

MAX_PROFUNDIDADE = 20


def campo(plano: dict, tabela: str, coluna: str) -> str:
    item = plano[tabela]
    return "_id" if item["id_natural"] and item["pk"][0] == coluna else coluna


class MotorIntegridade:
    def __init__(self, db, plano: dict, modo: str = "touch"):
        self.db = db
        self.plano = plano
        self.modo = modo
        self.tentativas = 0
        self.erros_transitorios = 0
        self.fks_filha = defaultdict(list)
        self.fks_pai = defaultdict(list)
        for tabela, item in plano.items():
            for fk in item.get("fks", []):
                self.fks_filha[tabela].append(fk)
                self.fks_pai[fk["pai"]].append(fk)

    def colecao(self, tabela: str):
        return self.db[tabela]

    def _tocar(self, tabela: str, chave, sessao) -> None:
        self.colecao(tabela).update_one({"_id": chave}, {"$inc": {"_v": 1}}, session=sessao)

    def _valores_fk(self, tabela: str, doc: dict, fk: dict) -> list:
        return [doc.get(campo(self.plano, tabela, c)) for c in fk["colunas"]]

    def _filtro_pai(self, fk: dict, valores: list) -> dict:
        return {campo(self.plano, fk["pai"], c): v for c, v in zip(fk["colunas_pai"], valores)}

    def _validar_fks(self, tabela: str, doc: dict, sessao, *, tocar: bool = True) -> None:
        for fk in self.fks_filha[tabela]:
            valores = self._valores_fk(tabela, doc, fk)
            if any(v is None for v in valores):
                continue  # MATCH SIMPLE
            pai = self.colecao(fk["pai"]).find_one(
                self._filtro_pai(fk, valores), session=sessao,
                max_time_ms=mongo_settings.max_time_ms,
            )
            if pai is None:
                raise FkViolada(fk)
            if tocar and self.modo == "touch":
                self._tocar(fk["pai"], pai["_id"], sessao)

    def inserir(self, tabela: str, documento: dict, sessao) -> dict:
        self._validar_fks(tabela, documento, sessao)
        self.colecao(tabela).insert_one(documento, session=sessao)
        return documento

    def remover(self, tabela: str, chave, sessao) -> dict | None:
        visitados: set[tuple[str, object]] = set()
        adiadas = []

        def percorrer(nome: str, ident, profundidade: int = 0):
            if profundidade > MAX_PROFUNDIDADE:
                raise RuntimeError("Profundidade máxima de cascata excedida")
            try:
                marcador = (nome, ident)
                if marcador in visitados:
                    return None
                visitados.add(marcador)
            except TypeError:
                marcador = (nome, repr(ident))
                if marcador in visitados:
                    return None
                visitados.add(marcador)
            colecao = self.colecao(nome)
            doc = colecao.find_one({"_id": ident}, session=sessao,
                                   max_time_ms=mongo_settings.max_time_ms)
            if doc is None:
                return None
            if self.modo == "touch":
                self._tocar(nome, ident, sessao)
            pendentes = []
            for fk in self.fks_pai[nome]:
                valores = [doc.get(campo(self.plano, nome, c)) for c in fk["colunas_pai"]]
                if any(v is None for v in valores):
                    continue
                filtro = {campo(self.plano, fk["filha"], c): v for c, v in zip(fk["colunas"], valores)}
                filhos = self.colecao(fk["filha"])
                acao = fk["on_delete"]
                if acao == "CASCADE":
                    for filho in filhos.find(filtro, session=sessao).max_time_ms(mongo_settings.max_time_ms):
                        percorrer(fk["filha"], filho["_id"], profundidade + 1)
                elif acao == "SET NULL":
                    obrigatorias = {
                        coluna["coluna"]
                        for coluna in self.plano[fk["filha"]]["colunas"]
                        if coluna.get("not_null")
                    }
                    violadas = sorted(obrigatorias.intersection(fk["colunas"]))
                    if violadas and filhos.find_one(filtro, {"_id": 1}, session=sessao):
                        raise SetNullViolariaObrigatorio(fk, violadas)
                    filhos.update_many(
                        filtro,
                        {"$set": {campo(self.plano, fk["filha"], c): None for c in fk["colunas"]}},
                        session=sessao,
                    )
                else:
                    pendentes.append((fk, filtro))
            colecao.delete_one({"_id": ident}, session=sessao)
            for fk, filtro in pendentes:
                if self.colecao(fk["filha"]).find_one(
                    filtro, session=sessao, max_time_ms=mongo_settings.max_time_ms
                ):
                    raise FkViolada(fk)
            return doc

        return percorrer(tabela, chave)

    def atualizar(self, tabela: str, chave, campos: dict, sessao) -> dict | None:
        colecao = self.colecao(tabela)
        atual = colecao.find_one({"_id": chave}, session=sessao,
                                 max_time_ms=mongo_settings.max_time_ms)
        if atual is None:
            return None
        novo = {**atual, **campos}
        novo_id = novo.get("_id")
        id_mudou = novo_id != chave
        self._validar_fks(tabela, novo, sessao)
        if not id_mudou:
            colecao.update_one({"_id": chave}, {"$set": campos}, session=sessao)
            return {**novo}

        # _id é imutável: a troca de chave e o ON UPDATE CASCADE são atômicos na transação.
        if self.modo == "touch":
            self._tocar(tabela, chave, sessao)
        versao = novo.get("_v", 0) + (1 if self.modo == "touch" else 0)
        copia = {**novo, "_v": versao}
        # Remover primeiro libera índices UNIQUE mantidos pela própria linha. A
        # transação garante que a troca inteira seja revertida se algo falhar.
        colecao.delete_one({"_id": chave}, session=sessao)
        colecao.insert_one(copia, session=sessao)
        for fk in self.fks_pai[tabela]:
            valores_antigos = [atual.get(campo(self.plano, tabela, c)) for c in fk["colunas_pai"]]
            valores_novos = [novo.get(campo(self.plano, tabela, c)) for c in fk["colunas_pai"]]
            if valores_antigos == valores_novos:
                continue
            filtro = {campo(self.plano, fk["filha"], c): v for c, v in zip(fk["colunas"], valores_antigos)}
            if fk["on_update"] in ("NO ACTION", "RESTRICT"):
                if self.colecao(fk["filha"]).find_one(
                    filtro, session=sessao, max_time_ms=mongo_settings.max_time_ms
                ):
                    raise FkViolada(fk)
            elif fk["on_update"] == "SET NULL":
                self.colecao(fk["filha"]).update_many(filtro, {"$set": {campo(self.plano, fk["filha"], c): None for c in fk["colunas"]}}, session=sessao)
            else:
                updates = {campo(self.plano, fk["filha"], c): v for c, v in zip(fk["colunas"], valores_novos)}
                self.colecao(fk["filha"]).update_many(filtro, {"$set": updates}, session=sessao)
        return copia

    def transacao(self, cliente, callback):
        def executar(sessao):
            self.tentativas += 1
            try:
                return callback(sessao)
            except PyMongoError as exc:
                if exc.has_error_label("TransientTransactionError"):
                    self.erros_transitorios += 1
                raise

        with cliente.start_session() as sessao:
            return sessao.with_transaction(
                executar, read_concern=ReadConcern("snapshot"), write_concern=WriteConcern("majority")
            )
