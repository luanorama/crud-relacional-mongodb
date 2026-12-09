"""Cria ou atualiza validadores e índices das coleções do plano."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mongo_common import banco_mongo, carregar_plano, conectar_mongo


def preparar_colecoes(db, plano: dict) -> None:
    for tabela, item in sorted(plano.items()):
        if tabela not in db.list_collection_names():
            db.create_collection(tabela, validator=item["validador"], validationLevel="strict", validationAction="error")
        else:
            db.command({"collMod": tabela, "validator": item["validador"], "validationLevel": "strict", "validationAction": "error"})
        colecao = db[tabela]
        for ix in item["indices"]:
            opcoes = {"name": ix["nome"], "unique": ix["unique"]}
            if "partialFilterExpression" in ix:
                opcoes["partialFilterExpression"] = ix["partialFilterExpression"]
            colecao.create_index([(nome, direcao) for nome, direcao in ix["chaves"]], **opcoes)
    db.create_collection("_contadores") if "_contadores" not in db.list_collection_names() else None


def main() -> int:
    cliente = conectar_mongo()
    try:
        preparar_colecoes(banco_mongo(cliente), carregar_plano())
        print("Coleções, validadores e índices prontos.")
    finally:
        cliente.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
