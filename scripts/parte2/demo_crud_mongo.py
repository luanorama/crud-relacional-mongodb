"""Executa a demonstração CRUD e registra snapshots MongoDB/PostgreSQL."""
import argparse
from datetime import date, datetime
from decimal import Decimal
import json
import os
from pathlib import Path
import secrets
import time

import httpx
import psycopg
from psycopg.rows import dict_row
from pymongo import MongoClient
from bson import ObjectId

from app.config import settings as pg_settings

ROOT = Path(__file__).resolve().parents[2]
PK = {"usuario": "cpf", "estudante": "mat_estudante", "curso": "idcurso", "vinculo": "idvinculo"}
SELECTS = {
    "usuario": "SELECT cpf::text AS cpf,nome,data_nascimento,email,telefone,login FROM universidade.usuario WHERE cpf=%s",
    "estudante": "SELECT mat_estudante,cpf::text AS cpf,mc,ano_ingresso FROM universidade.estudante WHERE mat_estudante=%s",
    "curso": "SELECT idcurso,nome,grau::text AS grau,turno::text AS turno,campus,nivel::text AS nivel FROM universidade.curso WHERE idcurso=%s",
    "vinculo": "SELECT idvinculo,mat_estudante,curso,data_entrada,status::text AS status,data_saida FROM universidade.vinculo WHERE idvinculo=%s",
}


def normalizar(valor):
    if isinstance(valor, datetime):
        return valor.date().isoformat()
    if isinstance(valor, date):
        return valor.isoformat()
    if isinstance(valor, Decimal):
        return int(valor) if valor == valor.to_integral_value() else float(valor)
    if isinstance(valor, ObjectId):
        return str(valor)
    if isinstance(valor, dict):
        return {k: normalizar(v) for k, v in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [normalizar(v) for v in valor]
    return valor


def sem_segredo(documento):
    if documento is None:
        return None
    return {k: v for k, v in documento.items() if k not in {"senha", "_v"}}


def snapshot_mongo(tabela, documento):
    if documento is None:
        return None
    saida = normalizar(sem_segredo(documento))
    chave = saida.pop("_id", None)
    saida.setdefault(PK[tabela], chave)
    return saida


def ocultar_senhas(valor):
    if isinstance(valor, dict):
        return {k: ("[omitida]" if k == "senha" else ocultar_senhas(v)) for k, v in valor.items()}
    if isinstance(valor, list):
        return [ocultar_senhas(v) for v in valor]
    return normalizar(valor)


class SqlEspelho:
    """Aplica SQL equivalente e captura o estado persistido no PostgreSQL."""

    def __init__(self, conexao):
        self.conexao = conexao

    def ler(self, tabela, chave):
        if tabela not in SELECTS or chave is None:
            return None
        with self.conexao.transaction():
            linha = self.conexao.execute(SELECTS[tabela], (chave,)).fetchone()
        return normalizar(dict(linha)) if linha else None

    def ler_planos(self, matricula):
        sql = "SELECT id_projeto,mat_professor,mat_estudante,ano FROM universidade.plano WHERE mat_estudante=%s ORDER BY ano"
        with self.conexao.transaction():
            linhas = self.conexao.execute(sql, (matricula,)).fetchall()
        return normalizar([dict(linha) for linha in linhas])

    def proximo(self, tabela, coluna):
        permitidas = {("curso", "idcurso"), ("vinculo", "idvinculo"), ("projeto", "id_projeto")}
        if (tabela, coluna) not in permitidas:
            raise ValueError("Chave SQL não permitida")
        with self.conexao.transaction():
            valor = self.conexao.execute(
                f"SELECT COALESCE(MAX({coluna}),0)+10000 AS proximo FROM universidade.{tabela}"
            ).fetchone()["proximo"]
        return int(valor)

    def avancar_sequence(self, tabela, coluna, minimo):
        with self.conexao.transaction():
            sequencia = self.conexao.execute(
                "SELECT pg_get_serial_sequence(%s,%s) AS nome", (f"universidade.{tabela}", coluna)
            ).fetchone()["nome"]
            if not sequencia:
                return
            while True:
                valor = self.conexao.execute(
                    "SELECT nextval(%s::regclass) AS valor", (sequencia,)
                ).fetchone()["valor"]
                if valor >= minimo:
                    break

    def executar(self, operacoes):
        try:
            with self.conexao.transaction():
                cursor = None
                for sql, parametros in operacoes:
                    cursor = self.conexao.execute(sql, parametros)
            linhas = cursor.rowcount if cursor is not None else 0
            return f"OK ({linhas} linha(s))"
        except psycopg.Error as exc:
            sqlstate = exc.sqlstate or "desconhecido"
            mensagem = getattr(getattr(exc, "diag", None), "message_primary", None)
            return f"SQLSTATE {sqlstate}" + (f": {mensagem}" if mensagem else "")

    def preparar_plano(self, projeto_id, matricula):
        return self.executar([
            ("INSERT INTO universidade.projeto(id_projeto,descricao) VALUES (%s,%s)",
             (projeto_id, "Projeto temporário da demonstração")),
            ("INSERT INTO universidade.plano(id_projeto,mat_estudante,ano) VALUES (%s,%s,%s)",
             (projeto_id, matricula, 2026)),
        ])

    def aplicar(self, nome, payload, corpo, chave, contexto):
        p = payload or {}
        if nome in {"curso.insert", "curso.insert_set_null"}:
            status = self.executar([(
                "INSERT INTO universidade.curso(idcurso,nome,grau,turno,campus,nivel) VALUES (%s,%s,%s,%s,%s,%s)",
                (corpo["idcurso"], p["nome"], p.get("grau"), p["turno"], p.get("campus"), p.get("nivel")),
            )])
            if status.startswith("OK"):
                self.avancar_sequence("curso", "idcurso", corpo["idcurso"])
            return status
        if nome == "curso.read":
            return "SELECT direto"
        if nome == "curso.update":
            campos = {k: v for k, v in p.items() if k in {"nome", "grau", "turno", "campus", "nivel"}}
            sql = ",".join(f"{k}=%s" for k in campos)
            return self.executar([(f"UPDATE universidade.curso SET {sql} WHERE idcurso=%s", (*campos.values(), chave))])
        if nome in {"vinculo.insert", "vinculo.insert_etl", "vinculo.insert_set_null"}:
            status = self.executar([(
                "INSERT INTO universidade.vinculo(idvinculo,mat_estudante,curso,data_entrada,status,data_saida) VALUES (%s,%s,%s,%s,%s,%s)",
                (corpo["idvinculo"], p.get("mat_estudante"), p.get("curso"), p.get("data_entrada"), p.get("status"), p.get("data_saida")),
            )])
            if status.startswith("OK"):
                self.avancar_sequence("vinculo", "idvinculo", corpo["idvinculo"])
            return status
        if nome == "vinculo.read":
            return "SELECT direto"
        if nome == "vinculo.update":
            campos = {k: v for k, v in p.items() if k in {"mat_estudante", "curso", "data_entrada", "status", "data_saida"}}
            sql = ",".join(f"{k}=%s" for k in campos)
            return self.executar([(f"UPDATE universidade.vinculo SET {sql} WHERE idvinculo=%s", (*campos.values(), chave))])
        if nome in {"vinculo.delete", "vinculo.cleanup"}:
            return self.executar([("DELETE FROM universidade.vinculo WHERE idvinculo=%s", (chave,))])
        if nome in {"curso.delete_set_null", "curso.cleanup"}:
            return self.executar([("DELETE FROM universidade.curso WHERE idcurso=%s", (chave,))])
        if nome in {"estudante.insert", "estudante.insert_temp"}:
            u = p.get("usuario") or {}
            return self.executar([
                ("INSERT INTO universidade.usuario(cpf,nome,login,senha) VALUES (%s,%s,%s,%s)",
                 (u.get("cpf"), u.get("nome"), u.get("login"), u.get("senha"))),
                ("INSERT INTO universidade.estudante(mat_estudante,cpf,mc,ano_ingresso) VALUES (%s,%s,%s,%s)",
                 (p["mat_estudante"], p.get("cpf"), p.get("mc"), p.get("ano_ingresso"))),
            ])
        if nome == "estudante.read":
            return "SELECT direto"
        if nome == "estudante.update":
            campos = {k: v for k, v in p.items() if k in {"cpf", "mc", "ano_ingresso"}}
            sql = ",".join(f"{k}=%s" for k in campos)
            return self.executar([(f"UPDATE universidade.estudante SET {sql} WHERE mat_estudante=%s", (*campos.values(), chave))])
        if nome in {"estudante.delete", "estudante.delete_temp"}:
            return self.executar([("DELETE FROM universidade.estudante WHERE mat_estudante=%s", (chave,))])
        if nome == "estudante.delete_com_plano":
            return self.executar([("DELETE FROM universidade.estudante WHERE mat_estudante=%s", (chave,))])
        if nome in {"usuario.insert", "usuario.insert_fallback"}:
            return self.executar([(
                "INSERT INTO universidade.usuario(cpf,nome,login,senha) VALUES (%s,%s,%s,%s)",
                (p["cpf"], p["nome"], p.get("login"), p.get("senha")),
            )])
        if nome == "usuario.read":
            return "SELECT direto"
        if nome == "usuario.update":
            campos = {k: v for k, v in p.items() if k in {"nome", "data_nascimento", "email", "telefone", "login", "senha"}}
            sql = ",".join(f"{k}=%s" for k in campos)
            return self.executar([(f"UPDATE universidade.usuario SET {sql} WHERE cpf=%s", (*campos.values(), chave))])
        if nome in {"usuario.duplicate_pk", "usuario.duplicate_login", "usuario.delete_aninhado", "usuario.delete"}:
            if nome == "usuario.delete_aninhado" or nome == "usuario.delete":
                return self.executar([("DELETE FROM universidade.usuario WHERE cpf=%s", (chave,))])
            return self.executar([(
                "INSERT INTO universidade.usuario(cpf,nome,login,senha) VALUES (%s,%s,%s,%s)",
                (p["cpf"], p["nome"], p.get("login"), p.get("senha")),
            )])
        if nome == "curso.invalid_turno":
            ident = self.proximo("curso", "idcurso")
            return self.executar([(
                "INSERT INTO universidade.curso(idcurso,nome,turno) VALUES (%s,%s,%s)",
                (ident, p["nome"], p["turno"]),
            )])
        if nome == "vinculo.fk_inexistente":
            ident = self.proximo("vinculo", "idvinculo")
            return self.executar([(
                "INSERT INTO universidade.vinculo(idvinculo,curso) VALUES (%s,%s)",
                (ident, p["curso"]),
            )])
        return "sem operação SQL equivalente"


def mongo_dependente(db, tabela, chave, contexto):
    if tabela == "plano" and chave is not None:
        return normalizar([dict(d) for d in db[tabela].find(chave)])
    if chave is None:
        return None
    return snapshot_mongo(tabela, db[tabela].find_one({"_id": chave}))


def sql_dependente(sql, tabela, chave, contexto):
    if tabela == "plano" and chave is not None:
        return sql.ler_planos(chave.get("mat_estudante"))
    if chave is None:
        return None
    return sql.ler(tabela, chave)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--preservar-para-etl", action="store_true",
        help="mantém curso, vínculo(s), estudante e usuário de demonstração para leitura pela Parte 3",
    )
    args = parser.parse_args()

    api_url = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
    api_key = os.getenv("API_KEY", "")
    mongo_uri = os.getenv("MONGO_URI", "")
    db_name = os.getenv("MONGO_DB", "universidade_mongo")
    if not api_key or not mongo_uri:
        raise SystemExit("Defina API_KEY e MONGO_URI antes de executar a demonstração.")

    cliente_mongo = MongoClient(mongo_uri, appname="demo-crud-mongo", serverSelectionTimeoutMS=5000)
    db = cliente_mongo[db_name]
    cliente_http = httpx.Client(base_url=api_url, headers={"X-API-Key": api_key}, timeout=10)
    api_pg_url = os.getenv("P1_API_URL", "").rstrip("/")
    cliente_pg = httpx.Client(base_url=api_pg_url, headers={"X-API-Key": api_key}, timeout=10) if api_pg_url else None
    pg_conninfo = os.getenv("DEMO_PG_CONNINFO", "") or pg_settings.conninfo
    conexao_pg = psycopg.connect(pg_conninfo, row_factory=dict_row)
    sql = SqlEspelho(conexao_pg)

    cpf = str(70_000_000_000 + secrets.randbelow(9_999_999_999))
    cpf_estudante = str(80_000_000_000 + secrets.randbelow(9_999_999_999))
    cpf_delete = str(90_000_000_000 + secrets.randbelow(9_999_999_999))
    cpf_dup = str(60_000_000_000 + secrets.randbelow(9_999_999_999))
    matricula = "M" + f"{time.time_ns() % 1_000_000:06d}"
    matricula_delete = "N" + f"{(time.time_ns() // 3) % 1_000_000:06d}"
    prefixo = f"Demo {time.time_ns()}"
    passos = []

    def contagens(tabelas):
        return {t: db[t].count_documents({}) for t in tabelas}

    def registrar(nome, method, path, payload=None, *, tabela=None, chave=None,
                  dependentes=(), chaves_dependentes=None, contexto=None, efeito="nenhum"):
        contexto = contexto or {}
        chaves_dependentes = chaves_dependentes or {}
        colecoes = tuple(dict.fromkeys(([tabela] if tabela else []) + list(dependentes)))
        mongo_antes = snapshot_mongo(tabela, db[tabela].find_one({"_id": chave})) if tabela and chave is not None else None
        contagem_antes = contagens(colecoes)
        resposta = cliente_http.request(method, path, json=payload)
        try:
            corpo = resposta.json()
        except ValueError:
            corpo = resposta.text
        if isinstance(corpo, dict):
            corpo = {k: v for k, v in corpo.items() if k != "senha"}
            if chave is None and tabela in PK:
                chave = corpo.get(PK[tabela])

        sql_antes = sql.ler(tabela, chave) if tabela and chave is not None else None
        mongo_deps_antes = {
            dep: mongo_dependente(db, dep, chaves_dependentes.get(dep), contexto)
            for dep in dependentes
        }
        sql_deps_antes = {
            dep: sql_dependente(sql, dep, chaves_dependentes.get(dep), contexto)
            for dep in dependentes
        }

        status_parte1 = "sem rota equivalente"
        nomes_usuario = {
            "usuario.insert", "usuario.read", "usuario.update", "usuario.duplicate_pk",
            "usuario.duplicate_login", "usuario.delete",
        }
        if cliente_pg is not None and nome in nomes_usuario:
            try:
                resposta_pg = cliente_pg.request(method, path.replace("/mongo", ""), json=payload)
                status_parte1 = str(resposta_pg.status_code)
                status_sql = f"via API Parte 1 HTTP {status_parte1}"
            except httpx.RequestError as exc:
                status_parte1 = f"falha de conexão ({type(exc).__name__})"
                status_sql = "API Parte 1 indisponível"
        else:
            if nome in nomes_usuario:
                status_parte1 = "não configurada"
            status_sql = sql.aplicar(nome, payload, corpo if isinstance(corpo, dict) else {}, chave, contexto)

        mongo_depois = snapshot_mongo(tabela, db[tabela].find_one({"_id": chave})) if tabela and chave is not None else None
        sql_depois = sql.ler(tabela, chave) if tabela and chave is not None else None
        mongo_deps_depois = {
            dep: mongo_dependente(db, dep, chaves_dependentes.get(dep), contexto)
            for dep in dependentes
        }
        sql_deps_depois = {
            dep: sql_dependente(sql, dep, chaves_dependentes.get(dep), contexto)
            for dep in dependentes
        }
        passos.append({
            "nome": nome, "method": method, "path": path,
            "pedido": ocultar_senhas(payload), "status_mongo": resposta.status_code,
            "resposta_mongo": normalizar(corpo), "status_parte1": status_parte1,
            "status_sql": status_sql, "mongo_antes": mongo_antes,
            "mongo_depois": mongo_depois, "sql_antes": sql_antes,
            "sql_depois": sql_depois, "dependentes_mongo_antes": mongo_deps_antes,
            "dependentes_mongo_depois": mongo_deps_depois,
            "dependentes_sql_antes": sql_deps_antes,
            "dependentes_sql_depois": sql_deps_depois,
            "contagens_antes": contagem_antes, "contagens_depois": contagens(colecoes),
            "igual_antes": normalizar(mongo_antes) == normalizar(sql_antes),
            "igual_depois": normalizar(mongo_depois) == normalizar(sql_depois),
            "efeito": efeito,
        })
        return resposta, corpo

    def guardar_dependente(tabela, chave):
        return {
            "mongo": snapshot_mongo(tabela, db[tabela].find_one({"_id": chave})),
            "sql": sql.ler(tabela, chave),
        }

    try:
        payload_curso = {"nome": prefixo, "turno": "Noturno", "campus": None, "grau": None, "nivel": None}
        resposta, curso = registrar("curso.insert", "POST", "/mongo/cursos", payload_curso, tabela="curso")
        if resposta.status_code != 201:
            raise RuntimeError(f"POST curso falhou: {resposta.status_code} {curso}")
        id_curso = curso["idcurso"]
        registrar("curso.read", "GET", f"/mongo/cursos/{id_curso}", tabela="curso", chave=id_curso)
        registrar("curso.update", "PATCH", f"/mongo/cursos/{id_curso}", {"nome": prefixo + " atualizado"}, tabela="curso", chave=id_curso)

        payload_vinculo = {"curso": id_curso, "mat_estudante": None, "data_entrada": None, "status": "Ativo", "data_saida": None}
        resposta, vinculo = registrar("vinculo.insert", "POST", "/mongo/vinculos", payload_vinculo, tabela="vinculo")
        if resposta.status_code != 201:
            raise RuntimeError(f"POST vínculo falhou: {resposta.status_code} {vinculo}")
        id_vinculo = vinculo["idvinculo"]
        registrar("vinculo.read", "GET", f"/mongo/vinculos/{id_vinculo}", tabela="vinculo", chave=id_vinculo)
        registrar("vinculo.update", "PATCH", f"/mongo/vinculos/{id_vinculo}", {"status": "Formando"}, tabela="vinculo", chave=id_vinculo)
        registrar("vinculo.delete", "DELETE", f"/mongo/vinculos/{id_vinculo}", tabela="vinculo", chave=id_vinculo)

        resposta, vinculo_etl = registrar(
            "vinculo.insert_etl", "POST", "/mongo/vinculos", payload_vinculo,
            tabela="vinculo", efeito="associação válida mantida para a Parte 3" if args.preservar_para_etl else "linha temporária; será removida",
        )
        if resposta.status_code != 201:
            raise RuntimeError(f"POST vínculo ETL falhou: {resposta.status_code} {vinculo_etl}")
        id_vinculo_etl = vinculo_etl["idvinculo"]

        payload_curso_null = {**payload_curso, "nome": prefixo + " SET NULL"}
        resposta, curso_null = registrar("curso.insert_set_null", "POST", "/mongo/cursos", payload_curso_null, tabela="curso")
        if resposta.status_code != 201:
            raise RuntimeError(f"POST curso SET NULL falhou: {resposta.status_code} {curso_null}")
        id_curso_null = curso_null["idcurso"]
        payload_vinculo_null = {**payload_vinculo, "curso": id_curso_null, "status": None}
        resposta, vinculo_null = registrar("vinculo.insert_set_null", "POST", "/mongo/vinculos", payload_vinculo_null, tabela="vinculo")
        if resposta.status_code != 201:
            raise RuntimeError(f"POST vínculo SET NULL falhou: {resposta.status_code} {vinculo_null}")
        id_vinculo_null = vinculo_null["idvinculo"]
        antes_set_null = guardar_dependente("vinculo", id_vinculo_null)
        registrar(
            "curso.delete_set_null", "DELETE", f"/mongo/cursos/{id_curso_null}",
            tabela="curso", chave=id_curso_null, dependentes=("vinculo",),
            chaves_dependentes={"vinculo": id_vinculo_null},
            efeito="FK fk_curso atualiza vinculo.curso para NULL",
        )
        depois_set_null = guardar_dependente("vinculo", id_vinculo_null)
        passos.append({
            "nome": "efeito curso SET NULL", "method": "observação direta", "path": None,
            "pedido": None, "status_mongo": "observado", "resposta_mongo": None,
            "status_parte1": "sem rota equivalente", "status_sql": "SELECT direto após FK",
            "mongo_antes": antes_set_null["mongo"], "mongo_depois": depois_set_null["mongo"],
            "sql_antes": antes_set_null["sql"], "sql_depois": depois_set_null["sql"],
            "dependentes_mongo_antes": {}, "dependentes_mongo_depois": {},
            "dependentes_sql_antes": {}, "dependentes_sql_depois": {},
            "contagens_antes": None, "contagens_depois": None,
            "igual_antes": normalizar(antes_set_null["mongo"]) == normalizar(antes_set_null["sql"]),
            "igual_depois": normalizar(depois_set_null["mongo"]) == normalizar(depois_set_null["sql"]),
            "efeito": "curso excluído; vínculo permanece com curso NULL",
        })

        payload_estudante = {
            "mat_estudante": matricula, "cpf": cpf_estudante, "mc": 9, "ano_ingresso": 2026,
            "usuario": {"cpf": cpf_estudante, "nome": prefixo + " estudante", "login": prefixo[:35], "senha": "segredo-demo"},
        }
        resposta, estudante = registrar(
            "estudante.insert", "POST", "/mongo/estudantes", payload_estudante,
            tabela="estudante", chave=matricula, dependentes=("usuario",),
            chaves_dependentes={"usuario": cpf_estudante},
            efeito="criação atômica de estudante e usuário",
        )
        if resposta.status_code != 201:
            raise RuntimeError(f"POST estudante falhou: {resposta.status_code} {estudante}")
        registrar("estudante.read", "GET", f"/mongo/estudantes/{matricula}", tabela="estudante", chave=matricula)
        registrar("estudante.update", "PATCH", f"/mongo/estudantes/{matricula}", {"mc": 10}, tabela="estudante", chave=matricula)

        projeto_id = sql.proximo("projeto", "id_projeto")
        db["projeto"].insert_one({"_id": projeto_id, "descricao": "Projeto temporário da demonstração", "_v": 0})
        plano_id = ObjectId()
        db["plano"].insert_one({"_id": plano_id, "id_projeto": projeto_id, "mat_professor": None,
                                "mat_estudante": matricula, "ano": 2026, "_v": 0})
        status_setup_sql = sql.preparar_plano(projeto_id, matricula)
        if not status_setup_sql.startswith("OK"):
            raise RuntimeError(f"SQL direto não preparou o cenário SET NULL: {status_setup_sql}")
        registrar(
            "estudante.delete_com_plano", "DELETE", f"/mongo/estudantes/{matricula}",
            tabela="estudante", chave=matricula, dependentes=("plano",),
            chaves_dependentes={"plano": {"mat_estudante": matricula}},
            efeito="delete deve falhar e manter estudante/plano; SQL direto compara o SQLSTATE",
        )
        db["projeto"].delete_one({"_id": projeto_id})
        status_cleanup_sql = sql.executar([("DELETE FROM universidade.projeto WHERE id_projeto=%s", (projeto_id,))])
        if not status_cleanup_sql.startswith("OK"):
            raise RuntimeError(f"SQL direto não limpou o projeto temporário: {status_cleanup_sql}")

        if args.preservar_para_etl:
            matricula_del = matricula_delete
            payload_delete = {
                "mat_estudante": matricula_del, "cpf": cpf_delete, "mc": 8, "ano_ingresso": 2026,
                "usuario": {"cpf": cpf_delete, "nome": prefixo + " estudante temporário", "login": prefixo[:34] + "d", "senha": "segredo-demo"},
            }
            resposta, estudante_del = registrar(
                "estudante.insert_temp", "POST", "/mongo/estudantes", payload_delete,
                tabela="estudante", chave=matricula_del, dependentes=("usuario",),
                chaves_dependentes={"usuario": cpf_delete},
            )
            if resposta.status_code != 201:
                raise RuntimeError(f"POST estudante temporário falhou: {resposta.status_code} {estudante_del}")
            registrar("estudante.delete_temp", "DELETE", f"/mongo/estudantes/{matricula_del}",
                      tabela="estudante", chave=matricula_del, dependentes=("usuario",),
                      chaves_dependentes={"usuario": cpf_delete}, efeito="exclusão concluída")
            registrar("usuario.delete_aninhado", "DELETE", f"/mongo/usuarios/{cpf_delete}", tabela="usuario", chave=cpf_delete)
        else:
            registrar("estudante.delete", "DELETE", f"/mongo/estudantes/{matricula}",
                      tabela="estudante", chave=matricula, dependentes=("usuario",),
                      chaves_dependentes={"usuario": cpf_estudante}, efeito="limpeza da linha temporária")
            registrar("usuario.delete_aninhado", "DELETE", f"/mongo/usuarios/{cpf_estudante}", tabela="usuario", chave=cpf_estudante)

        payload_usuario = {"cpf": cpf, "nome": prefixo + " usuário", "login": prefixo[:35] + "u", "senha": "segredo-demo"}
        resposta, usuario = registrar("usuario.insert", "POST", "/mongo/usuarios", payload_usuario, tabela="usuario", chave=cpf)
        if resposta.status_code != 201:
            raise RuntimeError(f"POST usuário falhou: {resposta.status_code} {usuario}")
        registrar("usuario.read", "GET", f"/mongo/usuarios/{cpf}", tabela="usuario", chave=cpf)
        registrar("usuario.update", "PATCH", f"/mongo/usuarios/{cpf}", {"nome": prefixo + " atualizado"}, tabela="usuario", chave=cpf)
        registrar("usuario.duplicate_pk", "POST", "/mongo/usuarios", payload_usuario, tabela="usuario", chave=cpf)
        registrar("usuario.duplicate_login", "POST", "/mongo/usuarios",
                  {"cpf": cpf_dup, "nome": "Login duplicado", "login": payload_usuario["login"]},
                  tabela="usuario", chave=cpf_dup)
        registrar("curso.invalid_turno", "POST", "/mongo/cursos",
                  {"nome": prefixo + " inválido", "turno": "Madrugada"}, tabela="curso")
        registrar("vinculo.fk_inexistente", "POST", "/mongo/vinculos", {"curso": 2_147_000_000}, tabela="vinculo")
        registrar("usuario.delete", "DELETE", f"/mongo/usuarios/{cpf}", tabela="usuario", chave=cpf,
                  efeito="limpeza da linha temporária")

        if args.preservar_para_etl:
            linhas = [
                {"colecao": "curso", "_id": id_curso, "finalidade": "curso de demonstração para ETL"},
                {"colecao": "vinculo", "_id": id_vinculo_etl, "finalidade": "vínculo válido para ETL"},
                {"colecao": "vinculo", "_id": id_vinculo_null, "finalidade": "efeito SET NULL para ETL"},
                {"colecao": "estudante", "_id": matricula, "finalidade": "estudante de demonstração para ETL"},
                {"colecao": "usuario", "_id": cpf_estudante, "finalidade": "usuário associado ao estudante"},
            ]
        else:
            registrar("vinculo.cleanup", "DELETE", f"/mongo/vinculos/{id_vinculo_etl}", tabela="vinculo", chave=id_vinculo_etl,
                      efeito="limpeza da linha temporária")
            registrar("vinculo.cleanup", "DELETE", f"/mongo/vinculos/{id_vinculo_null}", tabela="vinculo", chave=id_vinculo_null,
                      efeito="limpeza da linha temporária")
            registrar("curso.cleanup", "DELETE", f"/mongo/cursos/{id_curso}", tabela="curso", chave=id_curso,
                      efeito="limpeza da linha temporária")
            linhas = []

        saida = [
            "# Evidências do CRUD MongoDB (Parte 2)", "",
            f"API Mongo: `{api_url}`", f"Banco Mongo: `{db_name}`", "",
            "As seções abaixo registram pedido, status, snapshots antes/depois e efeito referencial. "
            "Para usuário, a comparação usa a rota da Parte 1 quando `P1_API_URL` está definida e confirma o estado por SELECT direto. "
            "Para estudante, curso e vínculo, a comparação executa SQL diretamente no PostgreSQL com `DEMO_PG_CONNINFO` ou `DB_*`.", "",
        ]
        for indice, passo in enumerate(passos, 1):
            saida += [f"## {indice}. `{passo['nome']}`", "",
                      f"- **HTTP Mongo:** {passo['status_mongo']}",
                      f"- **HTTP Parte 1:** {passo['status_parte1']}",
                      f"- **SQL direto:** {passo['status_sql']}",
                      f"- **Estado Mongo × SQL:** antes={'igual' if passo['igual_antes'] else 'divergente'}; depois={'igual' if passo['igual_depois'] else 'divergente'}",
                      f"- **Efeito:** {passo['efeito']}",
                      f"- **Contagens Mongo:** `{passo['contagens_antes']}` → `{passo['contagens_depois']}`", "",
                      "### Pedido", "```json", json.dumps({"method": passo["method"], "path": passo["path"], "body": passo["pedido"]}, ensure_ascii=False, indent=2), "```", "",
                      "### Antes", "**MongoDB**", "```json", json.dumps(passo["mongo_antes"], ensure_ascii=False, indent=2), "```",
                      "**PostgreSQL**", "```json", json.dumps(passo["sql_antes"], ensure_ascii=False, indent=2), "```", "",
                      "### Depois", "**MongoDB / resposta**", "```json", json.dumps({"estado": passo["mongo_depois"], "resposta": passo["resposta_mongo"]}, ensure_ascii=False, indent=2), "```",
                      "**PostgreSQL**", "```json", json.dumps(passo["sql_depois"], ensure_ascii=False, indent=2), "```"]
            if passo["dependentes_mongo_antes"] or passo["dependentes_mongo_depois"]:
                saida += ["", "### Dependentes e efeito referencial", "```json", json.dumps({
                    "mongo_antes": passo["dependentes_mongo_antes"],
                    "mongo_depois": passo["dependentes_mongo_depois"],
                    "sql_antes": passo["dependentes_sql_antes"],
                    "sql_depois": passo["dependentes_sql_depois"],
                }, ensure_ascii=False, indent=2), "```"]
            saida += [""]

        iguais_antes = sum(passo["igual_antes"] for passo in passos)
        iguais_depois = sum(passo["igual_depois"] for passo in passos)
        saida += ["## Comparação", "",
                  f"Operações registradas: **{len(passos)}**.",
                  f"Estados Mongo × PostgreSQL iguais: antes **{iguais_antes}/{len(passos)}**; depois **{iguais_depois}/{len(passos)}**.",
                  "O SQLSTATE de uma falha PostgreSQL não é um código HTTP; compare o motivo e o estado persistido antes/depois. "
                  "Quando não existe rota Parte 1, a seção mostra o SQL executado diretamente e seu estado resultante.", "",
                  "## Linhas mantidas para a Parte 3", "",
                  ("`--preservar-para-etl` foi usado; os documentos abaixo permanecem no MongoDB e no PostgreSQL para leitura pelo ETL:" if args.preservar_para_etl else "Sem `--preservar-para-etl`, todas as linhas temporárias foram removidas."), "",
                  "```json", json.dumps(linhas, ensure_ascii=False, indent=2), "```", ""]
        (ROOT / "docs" / "parte2" / "evidencias_crud.md").write_text("\n".join(saida), encoding="utf-8")
        (ROOT / "evidencias" / "mongo_linhas_inseridas.json").write_text(json.dumps(linhas, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Relatório escrito em {ROOT / 'docs' / 'parte2' / 'evidencias_crud.md'}")
        print(f"Linhas preservadas para ETL: {len(linhas)}")
    finally:
        conexao_pg.close()
        cliente_http.close()
        if cliente_pg is not None:
            cliente_pg.close()
        cliente_mongo.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
