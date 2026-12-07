"""Converte o catálogo relacional em validadores, índices e registro de FKs."""
import re

from app.mongo.catalogo import ACAO

CHECKS = {
    "ck_orcamento": ("orcamento", {"minimum": 0, "exclusiveMinimum": True}),
    "ck_creditos": ("creditos", {"minimum": 1, "maximum": 12, "exclusiveMaximum": True}),
}


def tipo_coluna(col: dict) -> dict:
    t, dom = col["tipo_sql"], col.get("dominio")
    if col.get("valores_enum"):
        return {"tipo": "string", "extra": {"enum": col["valores_enum"]}, "alias": "string"}
    if dom == "tipo_cpf":
        return {"tipo": "string", "extra": {"pattern": r"^[0-9]{11,13}$"}, "alias": "string"}
    m = re.fullmatch(r"character varying\((\d+)\)", t)
    if m:
        return {"tipo": "string", "extra": {"maxLength": int(m.group(1))}, "alias": "string"}
    if t == "character varying":
        return {"tipo": "string", "extra": {}, "alias": "string"}
    if t == "character varying[]":
        return {"tipo": "array", "extra": {"items": {"bsonType": "string"}}, "alias": "array"}
    if t in ("integer", "smallint"):
        return {"tipo": "int", "extra": {}, "alias": "int"}
    if t in ("real", "double precision"):
        return {"tipo": "double", "extra": {}, "alias": "double"}
    if t == "date":
        return {"tipo": "date", "extra": {}, "alias": "date"}
    m = re.fullmatch(r"numeric\((\d+),0\)", t)
    if m:
        limit = 10 ** int(m.group(1)) - 1
        return {"tipo": "int", "extra": {"minimum": -limit, "maximum": limit}, "alias": "int"}
    raise ValueError(f"Tipo sem regra de mapeamento: {t} ({col['tabela']}.{col['coluna']})")


def _propriedade(col: dict) -> dict:
    spec = tipo_coluna(col)
    prop = {"bsonType": spec["tipo"] if col["not_null"] else [spec["tipo"], "null"]}
    extra = dict(spec["extra"])
    if not col["not_null"] and "enum" in extra:
        extra["enum"] = [*extra["enum"], None]
    prop.update(extra)
    return prop


def montar_plano(catalogo: dict) -> dict:
    plano: dict[str, dict] = {}
    restricoes = catalogo["restricoes"]
    for coluna in catalogo["colunas"]:
        plano.setdefault(coluna["tabela"], {"colunas": [], "fks": []})["colunas"].append(coluna)

    for tabela, item in plano.items():
        colunas = {c["coluna"]: c for c in item["colunas"]}
        restr = [r for r in restricoes if r["tabela"] == tabela]
        pk_info = next((r for r in restr if r["tipo"] == "p"), None)
        if not pk_info:
            raise ValueError(f"Tabela sem chave primária: {tabela}")
        pk = pk_info["colunas"]
        id_natural = len(pk) == 1
        props, required, indices = {}, [], []
        for col in item["colunas"]:
            nome = "_id" if id_natural and col["coluna"] == pk[0] else col["coluna"]
            props[nome] = _propriedade({**col, "not_null": True} if nome == "_id" else col)
            required.append(nome)
        if not id_natural:
            props["_id"] = {"bsonType": "objectId"}
        props["_v"] = {"bsonType": "int", "minimum": 0}

        for r in restr:
            if r["tipo"] == "c":
                if r["nome"] not in CHECKS:
                    raise ValueError(f"CHECK sem regra: {r['nome']} ({r['definicao']})")
                campo, regras = CHECKS[r["nome"]]
                props[campo].update(regras)
            if r["tipo"] == "u" or (r["tipo"] == "p" and not id_natural):
                nullable = [name for name in r["colunas"] if not colunas[name]["not_null"]]
                ix = {"nome": r["nome"], "chaves": [[name, 1] for name in r["colunas"]], "unique": True}
                if nullable:
                    ix["partialFilterExpression"] = {"$and": [
                        {name: {"$type": tipo_coluna(colunas[name])["alias"]}} for name in nullable
                    ]}
                indices.append(ix)
            if r["tipo"] == "f":
                item["fks"].append({
                    "nome": r["nome"], "filha": tabela, "colunas": r["colunas"],
                    "pai": r["tabela_ref"], "colunas_pai": r["colunas_ref"],
                    "on_delete": ACAO[r["on_delete"]], "on_update": ACAO[r["on_update"]],
                    "match": r["match"],
                })
        item.update({
            "pk": pk, "id_natural": id_natural, "indices": indices,
            "validador": {"$jsonSchema": {"bsonType": "object", "required": required,
                "properties": props, "additionalProperties": False}},
        })

    for tabela, item in plano.items():
        for fk in item["fks"]:
            n = len(fk["colunas"])
            covered = any(ix["chaves"][:n] == [[c, 1] for c in fk["colunas"]]
                          for ix in item["indices"] if "partialFilterExpression" not in ix)
            if not covered:
                item["indices"].append({"nome": f"ix_{tabela}_{fk['nome']}",
                    "chaves": [[c, 1] for c in fk["colunas"]], "unique": False})
    return plano


def registro_fks(plano: dict) -> list[dict]:
    return sorted((fk for p in plano.values() for fk in p["fks"]), key=lambda x: (x["filha"], x["nome"]))
