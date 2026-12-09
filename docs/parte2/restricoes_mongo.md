# Restrições do PostgreSQL no MongoDB

O mapeamento coluna a coluna está em [`mapeamento_mongo.md`](mapeamento_mongo.md), gerado do catálogo do PostgreSQL por `scripts/parte2/gerar_plano.py`.

| Restrição | PostgreSQL | MongoDB | Quem garante |
|---|---|---|---|
| Chave primária simples | `PRIMARY KEY` | `_id` do documento | Servidor |
| Chave primária composta | PK de várias colunas | Campos originais + índice único; `_id` ObjectId | Servidor |
| UNIQUE | `UNIQUE` (permite repetir quando há componente nulo) | Índice único parcial, aplicado só quando os componentes estão preenchidos | Servidor |
| NOT NULL | `NOT NULL` | Campo em `required`, com tipo que não admite `null` | Servidor |
| Domínio e tipo | tipos, domínios, `ENUM` | `bsonType`, `maxLength`, `pattern`, `enum` | Servidor |
| CHECK | `ck_orcamento`, `ck_creditos` | `minimum` / `maximum` (com limites exclusivos) | Servidor |
| Chave estrangeira | `FOREIGN KEY` | API confere o pai antes de gravar (HTTP 409 se não existir) | API + transação |
| `ON DELETE` | `CASCADE`, `SET NULL`, `NO ACTION` | Cascata, atribuição de `null` ou verificação, na mesma transação | API + transação |
| `ON UPDATE` | `CASCADE` | Atualiza as referências na mesma transação; troca de `_id` por cópia + remoção | API + transação |
| Sequência (`SERIAL`) | sequência | Coleção `_contadores` com `$inc` | Servidor |

Os validadores usam `validationLevel: strict`, `validationAction: error` e `additionalProperties: false`: documentos com tipo errado, valor fora do domínio, campo obrigatório nulo ou campo desconhecido são rejeitados pelo próprio servidor.

## Casos especiais

- **FK composta**: `turma(ano, semestre) → semestre`, com `ON DELETE NO ACTION`.
- **`SET NULL` em coluna que é PK**: `plano.mat_estudante` faz parte da PK e tem `ON DELETE SET NULL`. A remoção de um estudante referenciado em `plano` é rejeitada com HTTP 422 e nada é alterado.
- **`alocacao`**: não tem FK no script, e o mapeamento não cria nenhuma.

## Limites

A integridade referencial vale para escritas feitas pela API; um cliente que grave direto no banco pode criar documentos órfãos. Por isso o usuário do Apache Hop (`hop_reader`) só tem leitura. Sob concorrência, a API escreve também no documento pai ao inserir um filho (modo `touch`), para que duas transações conflitantes disputem o mesmo documento.
