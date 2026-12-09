"""Validação exaustiva PostgreSQL ↔ MongoDB: contagens, linhas, FKs e UNIQUE."""
from collections import defaultdict
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mongo_common import ROOT, banco_mongo, carregar_plano, conectar_mongo, conectar_pg

from app.mongo.catalogo import carregar
from app.mongo.conversao import converter_valor, documento_para_linha
from app.mongo.mapeamento import registro_fks


def campo_doc(plano, tabela, nome):
    item = plano[tabela]
    return "_id" if item["id_natural"] and item["pk"][0] == nome else nome


def chave_linha(item, linha):
    colunas = {col["coluna"]: col for col in item["colunas"]}
    valores = tuple(converter_valor(colunas[c], linha[c]) for c in item["pk"])
    return valores[0] if len(valores) == 1 else valores


def chave_doc(plano, tabela, doc):
    item = plano[tabela]
    valores = tuple(doc.get(campo_doc(plano, tabela, c)) for c in item["pk"])
    return valores[0] if len(valores) == 1 else valores


def validar(pg, db, plano: dict) -> tuple[list[dict], list[str]]:
    relatorio, problemas = [], []
    linhas_pg = {}
    docs_mongo = {}
    for tabela, item in sorted(plano.items()):
        with pg.cursor() as cur:
            cur.execute(f'SELECT * FROM universidade."{tabela}"')
            linhas = cur.fetchall()
        documentos = list(db[tabela].find({}, {"_v": 0}))
        linhas_pg[tabela] = linhas
        docs_mongo[tabela] = documentos
        por_chave = {chave_doc(plano, tabela, d): d for d in documentos}
        docs_idx = por_chave
        if len(por_chave) != len(documentos):
            problemas.append(f"{tabela}: chave repetida na coleção")
        if len(linhas) != len(documentos):
            problemas.append(f"{tabela}: contagem PostgreSQL={len(linhas)} MongoDB={len(documentos)}")
        esperado = {chave_linha(item, r): r for r in linhas}
        if set(esperado) != set(docs_idx):
            problemas.append(f"{tabela}: conjunto de chaves diferente")
        for chave in set(esperado) & set(docs_idx):
            conversao = documento_para_linha(item, docs_idx[chave])
            linha = esperado[chave]
            for nome in linha:
                if linha[nome] != conversao[nome]:
                    problemas.append(f"{tabela}[{chave!r}].{nome}: PostgreSQL={linha[nome]!r}; MongoDB={conversao[nome]!r}")
                    if len(problemas) >= 100:
                        break
            if len(problemas) >= 100:
                break
        relatorio.append({"tabela": tabela, "postgresql": len(linhas), "mongodb": len(documentos)})

    chaves_pai = {}
    for tabela, item in plano.items():
        chaves_pai[tabela] = {tuple(d.get(campo_doc(plano, tabela, c)) for c in item["pk"]) for d in docs_mongo[tabela]}
    for fk in registro_fks(plano):
        for doc in docs_mongo[fk["filha"]]:
            valores = tuple(doc.get(campo_doc(plano, fk["filha"], c)) for c in fk["colunas"])
            if any(v is None for v in valores):
                continue
            if valores not in chaves_pai[fk["pai"]]:
                problemas.append(f"Órfão {fk['nome']}: {fk['filha']} {valores!r}")

    for tabela, item in plano.items():
        for ix in item["indices"]:
            if not ix["unique"]:
                continue
            vistos = set()
            for doc in docs_mongo[tabela]:
                valores = tuple(doc.get(campo_doc(plano, tabela, c)) for c, _ in ix["chaves"])
                if any(v is None for v in valores):
                    continue  # UNIQUE PostgreSQL permite repetição se qualquer coluna for NULL.
                if valores in vistos:
                    problemas.append(f"UNIQUE duplicado {tabela}.{ix['nome']}: {valores!r}")
                vistos.add(valores)
    return relatorio, problemas


def gravar_relatorio(relatorio: list[dict], problemas: list[str]) -> None:
    linhas = ["# Validação da migração PostgreSQL para MongoDB", "", "Relatório gerado por `scripts/parte2/validar_migracao.py`.", "",
        "| Tabela | PostgreSQL | MongoDB |", "|---|---:|---:|"]
    linhas.extend(f"| `{r['tabela']}` | {r['postgresql']} | {r['mongodb']} |" for r in relatorio)
    linhas += ["", f"Linhas comparadas: **{sum(r['postgresql'] for r in relatorio)}**.", f"Diferenças e violações: **{len(problemas)}**.", ""]
    if problemas:
        linhas += ["## Problemas", ""] + [f"- {p}" for p in problemas]
    else:
        linhas.append("Nenhuma diferença campo a campo, chave repetida, órfão ou UNIQUE duplicado foi encontrada.")
    (ROOT / "docs" / "parte2" / "validacao_migracao.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main() -> int:
    plano = carregar_plano()
    cliente = conectar_mongo()
    try:
        with conectar_pg() as pg:
            relatorio, problemas = validar(pg, banco_mongo(cliente), plano)
    finally:
        cliente.close()
    gravar_relatorio(relatorio, problemas)
    print(f"Comparadas {sum(x['postgresql'] for x in relatorio)} linhas; {len(problemas)} diferença(s).")
    return 1 if problemas else 0


if __name__ == "__main__":
    raise SystemExit(main())
