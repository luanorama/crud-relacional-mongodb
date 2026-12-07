"""Mini-validador exclusivo de testes; o validador do servidor MongoDB é a garantia real."""
from datetime import datetime
import re
from typing import Any


def _tipo_bson(valor: Any, tipo: str) -> bool:
    if tipo == "null":
        return valor is None
    if tipo == "string":
        return isinstance(valor, str)
    if tipo in {"int", "long"}:
        return isinstance(valor, int) and not isinstance(valor, bool)
    if tipo == "double":
        return isinstance(valor, (int, float)) and not isinstance(valor, bool)
    if tipo == "date":
        return isinstance(valor, datetime)
    if tipo == "array":
        return isinstance(valor, list)
    if tipo == "object":
        return isinstance(valor, dict)
    if tipo == "objectId":
        return valor.__class__.__name__ == "ObjectId"
    if tipo == "bool":
        return isinstance(valor, bool)
    return False


def validar(documento: dict, validador: dict) -> list[str]:
    """Devolve problemas encontrados no subconjunto de `$jsonSchema` usado pelo plano."""
    schema = validador.get("$jsonSchema", validador)
    erros = []
    if not _tipo_bson(documento, schema.get("bsonType", "object")):
        return ["bsonType"]
    for nome in schema.get("required", []):
        if nome not in documento:
            erros.append(f"required:{nome}")
    properties = schema.get("properties", {})
    if schema.get("additionalProperties") is False:
        erros.extend(f"additionalProperties:{nome}" for nome in documento if nome not in properties)
    for nome, regra in properties.items():
        if nome not in documento:
            continue
        valor = documento[nome]
        tipos = regra.get("bsonType")
        if tipos is not None:
            tipos = tipos if isinstance(tipos, list) else [tipos]
            if not any(_tipo_bson(valor, t) for t in tipos):
                erros.append(f"bsonType:{nome}")
                continue
        if "enum" in regra and valor not in regra["enum"]:
            erros.append(f"enum:{nome}")
        if isinstance(valor, (int, float)) and not isinstance(valor, bool):
            if "minimum" in regra:
                limite = regra["minimum"]
                if valor < limite or (valor == limite and regra.get("exclusiveMinimum") is True):
                    erros.append(f"minimum:{nome}")
            if "maximum" in regra:
                limite = regra["maximum"]
                if valor > limite or (valor == limite and regra.get("exclusiveMaximum") is True):
                    erros.append(f"maximum:{nome}")
        if isinstance(valor, str):
            if len(valor) > regra.get("maxLength", len(valor)):
                erros.append(f"maxLength:{nome}")
            if "pattern" in regra and not re.search(regra["pattern"], valor):
                erros.append(f"pattern:{nome}")
        if isinstance(valor, list) and "items" in regra:
            item_regra = regra["items"]
            if any(not _tipo_bson(item, item_regra["bsonType"]) for item in valor):
                erros.append(f"items:{nome}")
    return erros
