"""Migra o schema universidade completo para MongoDB. A remoção exige confirmação explícita."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mongo_common import ROOT, banco_mongo, carregar_plano, conectar_mongo, conectar_pg
from criar_colecoes import preparar_colecoes

from app.mongo.catalogo import carregar
from app.mongo.conversao import linha_para_documento
from app.mongo.mapeamento import montar_plano


def migrar(pg, db, plano: dict) -> None:
    nomes = sorted(plano)
    print("Serão apagadas e recriadas as coleções: " + ", ".join(nomes + ["_contadores"]))
    for tabela in nomes + ["_contadores"]:
        if tabela in db.list_collection_names():
            db.drop_collection(tabela)
    preparar_colecoes(db, plano)
    for tabela in nomes:
        item = plano[tabela]
        with pg.cursor() as cur:
            cur.execute(f'SELECT * FROM universidade."{tabela}"')
            while lote := cur.fetchmany(500):
                db[tabela].insert_many([linha_para_documento(item, dict(linha)) for linha in lote], ordered=True)
    for tabela, coluna in (("curso", "idcurso"), ("vinculo", "idvinculo"), ("turma", "id_turma")):
        maximo = db[tabela].find_one(sort=[("_id", -1)])
        db["_contadores"].replace_one({"_id": f"{tabela}.{coluna}"},
            {"_id": f"{tabela}.{coluna}", "seq": 0 if maximo is None else maximo["_id"]}, upsert=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--confirmar-apagar", action="store_true")
    args = parser.parse_args()
    if not args.confirmar_apagar:
        parser.error("A migração apaga dados existentes; repita com --confirmar-apagar após revisar as coleções.")
    cliente = conectar_mongo()
    try:
        with conectar_pg() as pg:
            plano = montar_plano(carregar(pg))
            destino = Path(os.getenv("MONGO_PLAN_PATH", str(ROOT / "evidencias" / "plano_mapeamento.json")))
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(json.dumps(plano, ensure_ascii=False, indent=2), encoding="utf-8")
            migrar(pg, banco_mongo(cliente), plano)
        resultado = subprocess.run([sys.executable, str(ROOT / "scripts" / "parte2" / "validar_migracao.py")], cwd=ROOT, check=False)
        return resultado.returncode
    finally:
        cliente.close()


if __name__ == "__main__":
    raise SystemExit(main())
