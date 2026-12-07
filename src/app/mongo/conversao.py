"""Conversão entre linhas PostgreSQL e documentos MongoDB."""
from datetime import date, datetime, timezone
from decimal import Decimal

from app.mongo.mapeamento import tipo_coluna


def converter_valor(col: dict, valor):
    if valor is None:
        return None
    spec = tipo_coluna(col)
    if col.get("dominio") == "tipo_cpf":
        return str(int(valor)).zfill(11)
    if spec["tipo"] == "int":
        if isinstance(valor, Decimal) and valor != valor.to_integral_value():
            raise ValueError(f"{col['tabela']}.{col['coluna']}: {valor} não é inteiro")
        return int(valor)
    if spec["tipo"] == "double":
        return float(valor)
    if spec["tipo"] == "date":
        if isinstance(valor, datetime):
            raise TypeError("Esperava date, recebeu datetime")
        return datetime(valor.year, valor.month, valor.day, tzinfo=timezone.utc)
    if spec["tipo"] == "array":
        return [str(x) for x in valor]
    return valor


def linha_para_documento(plano_tabela: dict, linha: dict) -> dict:
    colunas = {c["coluna"]: c for c in plano_tabela["colunas"]}
    documento = {}
    for nome, valor in linha.items():
        convertido = converter_valor(colunas[nome], valor)
        if plano_tabela["id_natural"] and nome == plano_tabela["pk"][0]:
            documento["_id"] = convertido
        else:
            documento[nome] = convertido
    documento.setdefault("_v", 0)
    return documento


def documento_para_linha(plano_tabela: dict, documento: dict) -> dict:
    out = {}
    for col in plano_tabela["colunas"]:
        nome = col["coluna"]
        chave = "_id" if plano_tabela["id_natural"] and nome == plano_tabela["pk"][0] else nome
        valor = documento.get(chave)
        if isinstance(valor, datetime):
            valor = valor.date()
        if col.get("dominio") == "tipo_cpf" and valor is not None:
            valor = Decimal(str(valor))
        out[nome] = valor
    return out
