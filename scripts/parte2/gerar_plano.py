"""Lê o catálogo PostgreSQL, salva o plano JSON e regenera o mapa em Markdown."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mongo_common import ROOT, caminho_plano, conectar_pg

from app.mongo.catalogo import carregar
from app.mongo.mapeamento import montar_plano, registro_fks


def escrever_documentacao(plano: dict) -> None:
    linhas = [
        "# Mapeamento PostgreSQL para MongoDB", "",
        "Plano gerado do catálogo do schema `universidade` pelo script `scripts/parte2/gerar_plano.py`.", "",
        "| Tabela | PK PostgreSQL | Campo Mongo | Tipo SQL | Obrigatório | Coleção |",
        "|---|---|---|---|---:|---|",
    ]
    for tabela, item in sorted(plano.items()):
        for c in item["colunas"]:
            campo = "_id" if item["id_natural"] and c["coluna"] == item["pk"][0] else c["coluna"]
            linhas.append(f"| `{tabela}` | `{', '.join(item['pk'])}` | `{campo}` | `{c['tipo_sql']}` | {'sim' if c['not_null'] else 'não'} | `{tabela}` |")
    linhas += ["", "## Chaves estrangeiras", "", "| Filha | Restrição | Colunas | Pai | Colunas referenciadas | ON DELETE | ON UPDATE |", "|---|---|---|---|---|---|---|"]
    for fk in registro_fks(plano):
        linhas.append(f"| `{fk['filha']}` | `{fk['nome']}` | `{', '.join(fk['colunas'])}` | `{fk['pai']}` | `{', '.join(fk['colunas_pai'])}` | {fk['on_delete']} | {fk['on_update']} |")
    linhas += ["", "## Índices MongoDB", "", "As definições abaixo são geradas do catálogo, incluindo índices únicos parciais para preservar a semântica de `NULL` do PostgreSQL.", ""]
    for tabela, item in sorted(plano.items()):
        linhas.append(f"- `{tabela}`: " + ", ".join(f"`{i['nome']}`" for i in item["indices"]))
    (ROOT / "docs" / "parte2" / "mapeamento_mongo.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")


def main() -> int:
    with conectar_pg() as conn:
        plano = montar_plano(carregar(conn))
    destino = caminho_plano()
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(plano, ensure_ascii=False, indent=2), encoding="utf-8")
    escrever_documentacao(plano)
    print(f"Plano criado: {destino} ({len(plano)} coleções, {len(registro_fks(plano))} FKs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
