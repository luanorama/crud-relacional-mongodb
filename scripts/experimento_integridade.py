"""Mede concorrência check/touch em banco isolado, nunca no banco da avaliação."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
import platform
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mongo_common import ROOT, caminho_plano, conectar_mongo
from criar_colecoes import preparar_colecoes

from bson import ObjectId
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError, PyMongoError
from app.mongo.config_mongo import mongo_settings
from app.mongo.erros_mongo import FkViolada
from app.mongo.integridade import MotorIntegridade, campo

N = 200


def percentil(valores: list[float], p: float) -> float:
    ordenados = sorted(valores)
    if not ordenados:
        return 0.0
    return ordenados[min(len(ordenados) - 1, int((len(ordenados) - 1) * p))] * 1000


def documento(plano: dict, tabela: str, ident, **valores) -> dict:
    item = plano[tabela]
    doc = {"_v": 0}
    for col in item["colunas"]:
        nome = col["coluna"]
        destino = "_id" if item["id_natural"] and nome == item["pk"][0] else nome
        doc[destino] = None
    if item["id_natural"]:
        doc["_id"] = ident
    else:
        doc["_id"] = ObjectId()
    doc.update(valores)
    if tabela == "usuario":
        doc["nome"] = "Usuário de experimento"
    if tabela == "disciplina":
        doc["nome"] = "Disciplina de experimento"
    if tabela == "curso":
        doc["nome"] = "Curso de experimento"
        doc["turno"] = "Noturno"
    if tabela == "turma":
        doc["cod_disc"] = valores.get("cod_disc")
    return doc


def inserir_direto(db, plano, tabela, ident, **valores):
    db[tabela].insert_one(documento(plano, tabela, ident, **valores))


def esperar_motor(cliente, db, plano, modo, callback):
    motor = MotorIntegridade(db, plano, modo)
    inicio = time.perf_counter()
    try:
        motor.transacao(cliente, lambda sessao: callback(motor, sessao))
        erro = None
    except (DuplicateKeyError, FkViolada) as exc:
        erro = exc
    except PyMongoError as exc:
        erro = exc
    return time.perf_counter() - inicio, erro, motor


def rodada_s1(cliente, db, plano, modo, variante, rodada):
    token = f"{modo[0]}{variante[0]}{rodada:04d}"
    if variante == "cpf":
        ids = [f"9{rodada:010d}", f"9{rodada:010d}"]
        docs = [documento(plano, "usuario", ident) for ident in ids]
    elif variante == "login":
        ids = [f"8{rodada:010d}a", f"8{rodada:010d}b"]
        docs = [documento(plano, "usuario", ident, login=f"{token}@exemplo.org") for ident in ids]
    else:
        ids = [int(f"7{rodada:06d}1"), int(f"7{rodada:06d}2")]
        cod_disc = f"X{rodada:07d}"
        db["disciplina"].insert_one(documento(plano, "disciplina", cod_disc, nome="Disciplina experimento"))
        db["semestre"].insert_one({"_id": ObjectId(), "ano": 2040, "semestre": 1,
                                   "data_inicio": None, "data_fom": None, "_v": 0})
        docs = [documento(plano, "turma", ident, cod_disc=cod_disc, numero=rodada,
                          semestre=1, ano=2040) for ident in ids]
    tabela = "turma" if variante == "turma" else "usuario"

    def tentativa(doc):
        return esperar_motor(cliente, db, plano, modo, lambda motor, s: motor.inserir(tabela, doc, s))

    comeco = time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        resultados = list(pool.map(tentativa, docs))
    if variante == "cpf":
        encontrados = db[tabela].count_documents({"_id": ids[0]})
        db[tabela].delete_one({"_id": ids[0]})
    elif variante == "login":
        encontrados = db[tabela].count_documents({"login": docs[0]["login"]})
        db[tabela].delete_many({"_id": {"$in": ids}})
    else:
        encontrados = db[tabela].count_documents({"cod_disc": cod_disc, "numero": rodada, "semestre": 1, "ano": 2040})
        db[tabela].delete_many({"_id": {"$in": ids}})
        db["disciplina"].delete_one({"_id": cod_disc})
        db["semestre"].delete_one({"ano": 2040, "semestre": 1})
    erros = sum(1 for _, erro, _ in resultados if erro is not None)
    ok = encontrados == 1 and erros == 1
    return {"ok": ok, "latencias": [x[0] for x in resultados], "segundos": time.perf_counter() - comeco,
            "erros": erros, "retry_callbacks": sum(max(0, x[2].tentativas - 1) for x in resultados),
            "transient_errors": sum(x[2].erros_transitorios for x in resultados)}


def rodada_s2(cliente, db, plano, modo, rodada):
    sufixo = f"{modo[0]}{rodada:04d}"
    cod = f"S{rodada:06d}"
    estudante = f"E{sufixo}"
    turma = 700000 + rodada
    inserir_direto(db, plano, "disciplina", cod, cod_disc=cod)
    inserir_direto(db, plano, "estudante", estudante)
    inserir_direto(db, plano, "turma", turma, cod_disc=cod, numero=rodada, ano=None, semestre=None)
    vinculo_doc = documento(plano, "cursa", ObjectId(), mat_estudante=estudante, id_turma=turma, nota=None)

    def filho():
        return esperar_motor(cliente, db, plano, modo, lambda motor, s: motor.inserir("cursa", vinculo_doc, s))

    def pai():
        return esperar_motor(cliente, db, plano, modo, lambda motor, s: motor.remover("turma", turma, s))

    inicio = time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        a, b = pool.submit(filho), pool.submit(pai)
        resultados = [a.result(), b.result()]
    orfaos = db["cursa"].count_documents({"id_turma": turma})
    # A cascata pode preservar o filho apenas se o pai ainda existir, o que não é esperado após DELETE.
    pai_existe = db["turma"].count_documents({"_id": turma}) > 0
    db["cursa"].delete_many({"id_turma": turma})
    db["turma"].delete_one({"_id": turma})
    db["estudante"].delete_one({"_id": estudante})
    db["disciplina"].delete_one({"_id": cod})
    erros = sum(1 for _, erro, _ in resultados if erro is not None)
    return {"ok": orfaos == 0 and not pai_existe, "orphans": orfaos,
            "latencias": [x[0] for x in resultados], "segundos": time.perf_counter() - inicio,
            "erros": erros, "retry_callbacks": sum(max(0, x[2].tentativas - 1) for x in resultados),
            "transient_errors": sum(x[2].erros_transitorios for x in resultados)}


def rodada_s3(cliente, db, plano, modo, rodada):
    curso = 800000 + rodada
    inserir_direto(db, plano, "curso", curso, grau=None, turno="Noturno", campus=None, nivel=None)
    vinculo = documento(plano, "vinculo", 900000 + rodada,
                       mat_estudante=None, curso=curso, data_entrada=None, status=None, data_saida=None)

    def filho():
        return esperar_motor(cliente, db, plano, modo, lambda motor, s: motor.inserir("vinculo", vinculo, s))

    def pai():
        return esperar_motor(cliente, db, plano, modo, lambda motor, s: motor.remover("curso", curso, s))

    inicio = time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        a, b = pool.submit(filho), pool.submit(pai)
        resultados = [a.result(), b.result()]
    orfaos = db["vinculo"].count_documents({"curso": curso})
    pai_existe = db["curso"].count_documents({"_id": curso}) > 0
    db["vinculo"].delete_many({"_id": vinculo["_id"]})
    db["curso"].delete_one({"_id": curso})
    erros = sum(1 for _, erro, _ in resultados if erro is not None)
    return {"ok": orfaos == 0 and not pai_existe, "orphans": orfaos,
            "latencias": [x[0] for x in resultados], "segundos": time.perf_counter() - inicio,
            "erros": erros, "retry_callbacks": sum(max(0, x[2].tentativas - 1) for x in resultados),
            "transient_errors": sum(x[2].erros_transitorios for x in resultados)}


def executar_cenario(cliente, db, plano, modo, nome, funcao):
    resultados = [funcao(cliente, db, plano, modo, i) for i in range(1, N + 1)]
    latencias = [valor for item in resultados for valor in item["latencias"]]
    segundos = sum(item["segundos"] for item in resultados)
    return {
        "cenario": nome, "modo": modo, "rodadas": N,
        "falhas_invariante": sum(not item["ok"] for item in resultados),
        "orfaos": sum(item.get("orphans", 0) for item in resultados),
        "erros": sum(item["erros"] for item in resultados),
        "retries_callback": sum(item["retry_callbacks"] for item in resultados),
        "erros_transitorios": sum(item.get("transient_errors", 0) for item in resultados),
        "p50_ms": round(percentil(latencias, .50), 3),
        "p95_ms": round(percentil(latencias, .95), 3),
        "p99_ms": round(percentil(latencias, .99), 3),
        "vazao_rodadas_s": round(N / segundos, 3) if segundos else 0,
    }


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--confirmar-apagar", action="store_true")
    args = parser.parse_args()
    base = os.getenv("MONGO_EXPERIMENT_DB", "")
    if not base.startswith("universidade_mongo_experimento"):
        parser.error("MONGO_EXPERIMENT_DB deve começar com universidade_mongo_experimento")
    if not args.confirmar_apagar:
        parser.error("O script apaga somente o banco experimental escolhido; confirme com --confirmar-apagar")
    with caminho_plano().open(encoding="utf-8") as arquivo:
        plano = json.load(arquivo)
    cliente = conectar_mongo()
    try:
        versao = cliente.server_info().get("version", "desconhecida")
        resultados = []
        for modo in ("check", "touch"):
            nome_db = f"{base}_{modo}"
            cliente.drop_database(nome_db)
            db = cliente[nome_db]
            preparar_colecoes(db, plano)
            resultados.extend([
                executar_cenario(cliente, db, plano, modo, "S1-cpf", lambda c, d, p, m, i: rodada_s1(c, d, p, m, "cpf", i)),
                executar_cenario(cliente, db, plano, modo, "S1-login", lambda c, d, p, m, i: rodada_s1(c, d, p, m, "login", i)),
                executar_cenario(cliente, db, plano, modo, "S1-uq_turma", lambda c, d, p, m, i: rodada_s1(c, d, p, m, "turma", i)),
                executar_cenario(cliente, db, plano, modo, "S2-cursa_x_turma", rodada_s2),
                executar_cenario(cliente, db, plano, modo, "S3-vinculo_x_curso", rodada_s3),
            ])
        por_cenario = {(r["cenario"], r["modo"]): r for r in resultados}
        for r in resultados:
            if r["modo"] == "touch":
                vazao_check = por_cenario[(r["cenario"], "check")]["vazao_rodadas_s"]
                r["queda_vazao_touch_pct"] = round((1 - r["vazao_rodadas_s"] / vazao_check) * 100, 2) if vazao_check else None
            else:
                r["queda_vazao_touch_pct"] = None
        os_data = {
            "gerado_em_utc": datetime.now(timezone.utc).isoformat(),
            "mongo_version": versao,
            "python": platform.python_version(),
            "sistema": platform.platform(),
            "regiao": os.getenv("AWS_REGION", os.getenv("REGIAO_AWS", "não informada")),
            "maxPoolSize": int(os.getenv("MONGO_MAX_POOL", "20")),
            "rodadas_por_cenario_modo": N,
            "resultados": resultados,
            "limite_retry": "Conta callback reexecutado observado; retries ocorridos apenas no commit podem não aparecer nessa contagem.",
        }
        destino_json = ROOT / "docs" / "experimento_integridade_resultados.json"
        destino_json.write_text(json.dumps(os_data, ensure_ascii=False, indent=2), encoding="utf-8")
        linhas = ["# Experimento de integridade concorrente", "", "Ambiente registrado pelo script; banco experimental isolado.", "",
            f"- MongoDB: `{versao}`", f"- Python: `{os_data['python']}`", f"- Região: `{os_data['regiao']}`",
            f"- maxPoolSize: {os_data['maxPoolSize']}", f"- Rodadas por cenário/modo: {N}", "",
            "| Cenário | Modo | Invariantes falhas | Órfãos | Erros | Erros transitórios | Reexecuções de callback | p50 ms | p95 ms | p99 ms | rodadas/s | Queda touch |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for r in resultados:
            linhas.append(f"| {r['cenario']} | {r['modo']} | {r['falhas_invariante']} | {r['orfaos']} | {r['erros']} | {r['erros_transitorios']} | {r['retries_callback']} | {r['p50_ms']} | {r['p95_ms']} | {r['p99_ms']} | {r['vazao_rodadas_s']} | {r['queda_vazao_touch_pct']}% |")
        linhas += ["", "## Hipóteses [J] definidas antes da medição", "",
            "S1 deve passar nos dois modos por causa dos índices. S2/S3 podem produzir órfãos em `check` e esperamos zero em `touch`. `touch` pode reduzir a vazão por serializar operações no pai. Estas são hipóteses, não resultados.", "",
            "A medição registra erros transitórios observados no callback. A contagem de reexecução não inclui retries que ocorram somente durante o commit.", ""]
        (ROOT / "docs" / "experimento_integridade.md").write_text("\n".join(linhas), encoding="utf-8")
        print(f"Resultados gravados em {destino_json}")
    finally:
        cliente.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
