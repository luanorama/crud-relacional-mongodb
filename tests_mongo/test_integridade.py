import json
import os
from pathlib import Path

from bson import ObjectId
from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError, WriteError

from app.mongo.integridade import MotorIntegridade
from app.mongo.erros_mongo import FkViolada, instalar_erros_mongo
from app.mongo.rotas import cursos as cursos_router
from app.mongo.rotas import estudantes as estudantes_router
from scripts.parte2.criar_colecoes import preparar_colecoes

ROOT = Path(__file__).resolve().parents[1]
PLAN_PATH = ROOT / "evidencias" / "plano_mapeamento.json"


def documento(plano, tabela, chave, **valores):
    item = plano[tabela]
    doc = {"_v": 0}
    for col in item["colunas"]:
        nome = col["coluna"]
        campo = "_id" if item["id_natural"] and nome == item["pk"][0] else nome
        doc[campo] = None
    doc["_id"] = chave if item["id_natural"] else ObjectId()
    doc.update(valores)
    if tabela == "usuario":
        doc["nome"] = valores.get("nome", "Teste")
    if tabela == "curso":
        doc["nome"] = valores.get("nome", "Curso teste")
        doc["turno"] = valores.get("turno", "Noturno")
    if tabela == "disciplina":
        doc["nome"] = valores.get("nome", "Disciplina teste")
    return doc


@pytest.fixture(scope="module")
def mongo_client():
    uri = os.getenv("MONGO_URI")
    if not uri:
        pytest.skip("Defina MONGO_URI para executar testes com MongoDB real")
    cliente = MongoClient(uri, serverSelectionTimeoutMS=5000)
    cliente.admin.command("ping")
    yield cliente
    cliente.close()


@pytest.fixture
def banco(mongo_client):
    caminho = os.getenv("MONGO_PLAN_PATH", str(PLAN_PATH))
    if not Path(caminho).is_file():
        pytest.skip("Gere o plano de mapeamento a partir do catálogo PostgreSQL")
    with Path(caminho).open(encoding="utf-8") as arquivo:
        plano = json.load(arquivo)
    nome = os.getenv("MONGO_TEST_DB", "universidade_mongo_test")
    mongo_client.drop_database(nome)
    db = mongo_client[nome]
    preparar_colecoes(db, plano)
    yield db, plano
    mongo_client.drop_database(nome)


def test_replica_set_transacao_multi_documento(banco, mongo_client):
    db, _ = banco
    with mongo_client.start_session() as session:
        session.with_transaction(lambda s: db["_contadores"].insert_one({"_id": "t0", "seq": 1}, session=s))
    assert db["_contadores"].find_one({"_id": "t0"})["seq"] == 1


def test_16_colecoes_e_indices_planejados(banco):
    db, plano = banco
    assert set(plano) <= set(db.list_collection_names())
    assert sum(len(item["indices"]) for item in plano.values()) == 25
    for tabela, item in plano.items():
        nomes = {index["name"] for index in db[tabela].list_indexes()}
        assert {ix["nome"] for ix in item["indices"]} <= nomes


def test_validador_e_indice_unico_parcial(banco):
    db, plano = banco
    for ident in ("PTEST1", "PTEST2"):
        db["professor"].insert_one(documento(plano, "professor", ident, cpf=None))
    with pytest.raises(WriteError) as erro:
        db["disciplina"].insert_one(documento(plano, "disciplina", "BAD00001", creditos=12))
    assert erro.value.code == 121
    user = documento(plano, "usuario", "11111111100", login="login-unico")
    db["usuario"].insert_one(user)
    with pytest.raises(DuplicateKeyError):
        db["usuario"].insert_one(documento(plano, "usuario", "11111111101", login="login-unico"))
    db["curso"].insert_one(documento(plano, "curso", 980001, campus=None, nivel=None))
    db["curso"].insert_one(documento(plano, "curso", 980002, campus=None, nivel=None))


def test_validador_reproduz_check_tipo_enum_tamanho_e_campos_extra(banco):
    db, plano = banco
    casos = [
        ("departamento", documento(plano, "departamento", "DTEST", nome="Depto teste", orcamento=0.0)),
        ("estudante", documento(plano, "estudante", "E100000", mc=100)),
        ("curso", documento(plano, "curso", 981001, turno="Madrugada")),
        ("curso", {**documento(plano, "curso", 981002), "campo_extra": "não permitido"}),
        ("curso", {**documento(plano, "curso", 981003), "nome": None}),
    ]
    for tabela, doc in casos:
        with pytest.raises(WriteError) as erro:
            db[tabela].insert_one(doc)
        assert erro.value.code == 121
    db["departamento"].insert_one(documento(plano, "departamento", "DNULL", nome="Depto null", orcamento=None))
    db["estudante"].insert_one(documento(plano, "estudante", "E000099", mc=99))
    db["disciplina"].insert_one(documento(plano, "disciplina", "OK000011", creditos=11))


def test_unq_turma_permite_repetir_quando_colunas_nullable_sao_null(banco):
    db, plano = banco
    db["disciplina"].insert_one(documento(plano, "disciplina", "TEST0001"))
    for ident in (982001, 982002):
        db["turma"].insert_one(documento(plano, "turma", ident, cod_disc="TEST0001", numero=1, semestre=None, ano=None))


def test_motor_rejeita_fk_e_aplica_set_null(banco, mongo_client):
    db, plano = banco
    motor = MotorIntegridade(db, plano, "touch")
    invalido = documento(plano, "vinculo", 991001, curso=123456)
    with pytest.raises(FkViolada, match="fk_curso"):
        motor.transacao(mongo_client, lambda session: motor.inserir("vinculo", invalido, session))

    curso = documento(plano, "curso", 991002, campus=None, nivel=None)
    db["curso"].insert_one(curso)
    vinculo = documento(plano, "vinculo", 991003, curso=991002)
    motor.transacao(mongo_client, lambda session: motor.inserir("vinculo", vinculo, session))
    motor.transacao(mongo_client, lambda session: motor.remover("curso", 991002, session))
    assert db["vinculo"].find_one({"_id": 991003})["curso"] is None


def test_set_null_em_pk_not_null_aborta_toda_transacao(banco, mongo_client):
    db, plano = banco
    estudante = documento(plano, "estudante", "EPLAN1")
    db["estudante"].insert_one(estudante)
    db["projeto"].insert_one(documento(plano, "projeto", 990001, descricao="Projeto"))
    db["plano"].insert_one({"_id": ObjectId(), "id_projeto": 990001, "mat_professor": None,
                            "mat_estudante": "EPLAN1", "ano": 2026, "_v": 0})
    app = FastAPI()
    app.include_router(estudantes_router.router)
    instalar_erros_mongo(app)
    app.state.mongo_client = mongo_client
    app.state.mongo_db = db
    app.state.mongo_plan = plano
    with TestClient(app) as client:
        resposta = client.delete(
            "/mongo/estudantes/EPLAN1",
            headers={"X-API-Key": os.getenv("API_KEY", "test-api-key")},
        )
    assert resposta.status_code == 422
    assert "plano.mat_estudante" in resposta.json()["detail"]
    assert db["estudante"].find_one({"_id": "EPLAN1"}) is not None
    assert db["plano"].find_one({"mat_estudante": "EPLAN1"}) is not None


def test_rechavear_usuario_propaga_para_professor_e_estudante(banco, mongo_client):
    db, plano = banco
    db["usuario"].insert_one(documento(plano, "usuario", "11111111110", login="login-rechavear"))
    db["professor"].insert_one(documento(plano, "professor", "PKEY1", cpf="11111111110"))
    db["estudante"].insert_one(documento(plano, "estudante", "EKEY1", cpf="11111111110"))
    motor = MotorIntegridade(db, plano, "touch")
    motor.transacao(mongo_client, lambda session: motor.atualizar("usuario", "11111111110", {"_id": "11111111111"}, session))
    assert db["usuario"].find_one({"_id": "11111111110"}) is None
    assert db["professor"].find_one({"_id": "PKEY1"})["cpf"] == "11111111111"
    assert db["estudante"].find_one({"_id": "EKEY1"})["cpf"] == "11111111111"
    usuario_novo = db["usuario"].find_one({"_id": "11111111111"})
    assert usuario_novo["login"] == "login-rechavear"
    assert usuario_novo["_v"] == 1


def test_rechavear_estudante_com_cpf_preserva_unique(banco, mongo_client):
    db, plano = banco
    cpf = "11111111122"
    db["usuario"].insert_one(documento(plano, "usuario", cpf, login="login-estudante"))
    db["estudante"].insert_one(documento(
        plano, "estudante", "EKEY2", cpf=cpf, mc=9, ano_ingresso=2020
    ))
    motor = MotorIntegridade(db, plano, "touch")

    motor.transacao(
        mongo_client,
        lambda session: motor.atualizar("estudante", "EKEY2", {"_id": "EKEY3"}, session),
    )

    assert db["estudante"].find_one({"_id": "EKEY2"}) is None
    estudante = db["estudante"].find_one({"_id": "EKEY3"})
    assert estudante["cpf"] == cpf
    assert db["estudante"].count_documents({"cpf": cpf}) == 1
    assert estudante["_v"] == 1


def test_api_rejeita_sem_chave_campos_extras_e_filtro_desconhecido(banco, mongo_client):
    db, plano = banco
    app = FastAPI()
    app.include_router(cursos_router.router)
    instalar_erros_mongo(app)
    app.state.mongo_client = mongo_client
    app.state.mongo_db = db
    app.state.mongo_plan = plano
    with TestClient(app) as client:
        assert client.get("/mongo/cursos").status_code == 401
        headers = {"X-API-Key": os.getenv("API_KEY", "test-api-key")}
        assert client.get("/mongo/cursos?campo_estranho=x", headers=headers).status_code == 422
        invalid = client.post("/mongo/cursos", headers=headers,
                              json={"nome": "Teste", "turno": "Noturno", "$ne": None})
        assert invalid.status_code == 422


def test_api_nao_retorna_senha(banco, mongo_client):
    db, plano = banco
    app = FastAPI()
    from app.mongo.rotas import usuarios as usuarios_router
    app.include_router(usuarios_router.router)
    instalar_erros_mongo(app)
    app.state.mongo_client = mongo_client
    app.state.mongo_db = db
    app.state.mongo_plan = plano
    with TestClient(app) as client:
        headers = {"X-API-Key": os.getenv("API_KEY", "test-api-key")}
        resposta = client.post("/mongo/usuarios", headers=headers, json={
            "cpf": "12345678901", "nome": "Teste", "senha": "nao-retornar"
        })
        assert resposta.status_code == 201
        assert "senha" not in resposta.json()
        assert client.get("/mongo/usuarios/12345678901", headers=headers).json().get("senha") is None
