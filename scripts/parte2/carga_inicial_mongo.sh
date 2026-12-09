#!/usr/bin/env bash
set -euo pipefail

if [[ "${1:-}" != "--confirmar-apagar" ]]; then
  echo "Esta carga apaga as coleções de destino. Leia a lista e execute com --confirmar-apagar somente após conferir o banco selecionado." >&2
  exit 2
fi

python scripts/parte2/gerar_plano.py
python scripts/parte2/migrar_pg_para_mongo.py --confirmar-apagar
