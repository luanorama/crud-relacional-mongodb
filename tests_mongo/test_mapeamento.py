from datetime import date
from decimal import Decimal

import pytest

from app.mongo.conversao import converter_valor, linha_para_documento, documento_para_linha
from app.mongo.mapeamento import montar_plano, tipo_coluna
from app.mongo.validador_mini import validar


def coluna(tabela, nome, tipo, *, not_null=False, dominio=None, enum=None):
    return {"tabela": tabela, "coluna": nome, "tipo_sql": tipo, "not_null": not_null,
            "dominio": dominio, "valores_enum": enum, "ordem": 1}


def restr(tabela, nome, tipo, cols, **outros):
    return {"tabela": tabela, "nome": nome, "tipo": tipo, "colunas": cols, **outros}


def catalogo_exemplo():
    return {
        "colunas": [
            coluna("usuario", "cpf", "numeric(13,0)", not_null=True, dominio="tipo_cpf"),
            coluna("usuario", "nome", "character varying(100)", not_null=True),
            coluna("usuario", "login", "character varying(45)"),
            coluna("curso", "idcurso", "integer", not_null=True),
            coluna("curso", "nome", "character varying(100)", not_null=True),
            coluna("curso", "turno", "character varying(20)", not_null=True, enum=["Noturno", "Matutino"]),
            coluna("curso", "campus", "character varying(100)"),
            coluna("curso", "nivel", "character varying(20)", enum=["Graduação", "Mestrado"]),
        ],
        "restricoes": [
            restr("usuario", "pk_usuario", "p", ["cpf"]),
            restr("usuario", "usuario_login_key", "u", ["login"]),
            restr("curso", "pk_curso", "p", ["idcurso"]),
            restr("curso", "uq_curso", "u", ["nome", "turno", "campus"]),
        ],
    }


def test_tipos_catalogo_e_semantica_null():
    spec = tipo_coluna(coluna("usuario", "cpf", "numeric(13,0)", dominio="tipo_cpf"))
    assert spec["tipo"] == "string"
    assert spec["extra"]["pattern"] == r"^[0-9]{11,13}$"
    plano = montar_plano(catalogo_exemplo())
    assert plano["usuario"]["validador"]["$jsonSchema"]["properties"]["login"]["bsonType"] == ["string", "null"]
    assert plano["usuario"]["indices"][0]["partialFilterExpression"] == {"$and": [{"login": {"$type": "string"}}]}
    assert plano["curso"]["validador"]["$jsonSchema"]["properties"]["nivel"]["enum"] == ["Graduação", "Mestrado", None]


def test_pk_simples_vira_id_e_campos_nullable_sao_required():
    plano = montar_plano(catalogo_exemplo())
    schema = plano["usuario"]["validador"]["$jsonSchema"]
    assert "_id" in schema["required"]
    assert "login" in schema["required"]
    assert schema["properties"]["_id"]["pattern"] == r"^[0-9]{11,13}$"


def test_converter_cpf_data_e_decimal():
    cpf_col = coluna("usuario", "cpf", "numeric(13,0)", dominio="tipo_cpf")
    data_col = coluna("usuario", "data_nascimento", "date")
    mc_col = coluna("estudante", "mc", "numeric(2,0)")
    assert converter_valor(cpf_col, Decimal("11111111100")) == "11111111100"
    assert converter_valor(data_col, date(2024, 2, 3)).isoformat() == "2024-02-03T00:00:00+00:00"
    with pytest.raises(ValueError):
        converter_valor(mc_col, Decimal("9.7"))


def test_ida_e_volta_preserva_cpf_data_e_array():
    catalogo = {
        "colunas": [
            coluna("usuario", "cpf", "numeric(13,0)", not_null=True, dominio="tipo_cpf"),
            coluna("usuario", "nome", "character varying(100)", not_null=True),
            coluna("usuario", "data_nascimento", "date"),
            coluna("usuario", "email", "character varying[]"),
        ],
        "restricoes": [restr("usuario", "pk_usuario", "p", ["cpf"])],
    }
    plano = montar_plano(catalogo)["usuario"]
    original = {"cpf": Decimal("11111111100"), "nome": "Ana", "data_nascimento": date(2000, 1, 2), "email": ["a@exemplo.org"]}
    documento = linha_para_documento(plano, original)
    assert documento_para_linha(plano, documento) == original


def test_check_desconhecido_interrompe_plano():
    catalogo = catalogo_exemplo()
    catalogo["restricoes"].append(restr("curso", "ck_novo", "c", ["nome"], definicao="CHECK (true)"))
    with pytest.raises(ValueError, match="CHECK sem regra"):
        montar_plano(catalogo)


def test_validador_mini_cobre_somente_regras_de_teste():
    plano = montar_plano(catalogo_exemplo())
    schema = plano["curso"]["validador"]
    valido = {"_id": 1, "nome": "Computação", "turno": "Noturno", "campus": None, "nivel": None, "_v": 0}
    assert validar(valido, schema) == []
    invalido = {**valido, "campo_extra": True, "turno": "Madrugada"}
    assert "additionalProperties:campo_extra" in validar(invalido, schema)
    assert "enum:turno" in validar(invalido, schema)
