"""Leitura do catálogo PostgreSQL do schema universidade."""

Q_COLUNAS = """
SELECT json_agg(t ORDER BY t.tabela, t.ordem) FROM (
  SELECT c.relname AS tabela, a.attname AS coluna, a.attnum AS ordem,
         a.attnotnull AS not_null,
         CASE WHEN ty.typtype = 'd' THEN format_type(ty.typbasetype, ty.typtypmod)
              ELSE format_type(a.atttypid, a.atttypmod) END AS tipo_sql,
         CASE WHEN ty.typtype = 'd' THEN ty.typname END AS dominio,
         (SELECT json_agg(e.enumlabel ORDER BY e.enumsortorder)
            FROM pg_enum e WHERE e.enumtypid = a.atttypid) AS valores_enum,
         pg_get_expr(d.adbin, d.adrelid) AS padrao
  FROM pg_attribute a
  JOIN pg_class c ON c.oid = a.attrelid
  JOIN pg_namespace n ON n.oid = c.relnamespace
  JOIN pg_type ty ON ty.oid = a.atttypid
  LEFT JOIN pg_attrdef d ON d.adrelid = a.attrelid AND d.adnum = a.attnum
  WHERE n.nspname = 'universidade' AND c.relkind = 'r'
    AND a.attnum > 0 AND NOT a.attisdropped
) t
"""

Q_RESTRICOES = """
SELECT json_agg(t ORDER BY t.tabela, t.tipo, t.nome) FROM (
  SELECT c.relname AS tabela, con.conname AS nome, con.contype AS tipo,
         (SELECT json_agg(a.attname ORDER BY k.ord)
            FROM unnest(con.conkey) WITH ORDINALITY k(attnum, ord)
            JOIN pg_attribute a ON a.attrelid = con.conrelid AND a.attnum = k.attnum) AS colunas,
         rc.relname AS tabela_ref,
         (SELECT json_agg(a.attname ORDER BY k.ord)
            FROM unnest(con.confkey) WITH ORDINALITY k(attnum, ord)
            JOIN pg_attribute a ON a.attrelid = con.confrelid AND a.attnum = k.attnum) AS colunas_ref,
         con.confdeltype AS on_delete, con.confupdtype AS on_update,
         con.confmatchtype AS match, pg_get_constraintdef(con.oid) AS definicao
  FROM pg_constraint con
  JOIN pg_class c ON c.oid = con.conrelid
  LEFT JOIN pg_class rc ON rc.oid = con.confrelid
  WHERE con.connamespace = 'universidade'::regnamespace
) t
"""

ACAO = {"a": "NO ACTION", "r": "RESTRICT", "c": "CASCADE", "n": "SET NULL", "d": "SET DEFAULT"}


def carregar(conn) -> dict:
    """Recebe uma conexão psycopg 3 e retorna colunas e restrições do catálogo."""
    def resultado(sql):
        linha = conn.execute(sql).fetchone()
        if isinstance(linha, dict):
            valor = next(iter(linha.values()))
        else:
            valor = linha[0]
        return valor or []

    colunas = resultado(Q_COLUNAS)
    restricoes = resultado(Q_RESTRICOES)
    return {"colunas": colunas, "restricoes": restricoes}
