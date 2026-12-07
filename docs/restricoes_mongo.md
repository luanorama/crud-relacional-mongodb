# Restrições PostgreSQL e sua representação no MongoDB

O plano em `docs/mapeamento_mongo.md` é gerado de `pg_catalog`; ele é a lista coluna a coluna. Este documento resume o mecanismo e seus limites.

| Restrição | PostgreSQL | MongoDB | Garantia | Limite |
|---|---|---|---|---|
| Chave primária simples | `PRIMARY KEY` | `_id` natural | Servidor | A coluna original é renomeada para `_id` no documento e restaurada nas respostas da API. |
| Chave primária composta | PK de várias colunas | Campos originais e índice único nomeado; `_id` ObjectId | Servidor | A consulta de uma chave composta precisa compor os campos; CRUD da Parte 2 usa chaves simples. |
| UNIQUE anulável | `UNIQUE` permite repetição quando algum componente é NULL | Índice único parcial incluindo apenas documentos cujas colunas anuláveis são do tipo BSON esperado | Servidor | T-idx deve confirmar a criação do índice parcial e casos nulos na versão Mongo escolhida. |
| NOT NULL, tipo, enum, tamanho | Declarativo | `$jsonSchema`, `required`, `bsonType`, `enum`, `maxLength` | Servidor | Subconjunto de draft 4; não suporta `format` ou `default`. Depende de `validationLevel: strict` e `validationAction: error`. |
| CHECK | `ck_orcamento`, `ck_creditos` | `minimum`, `maximum`, limites exclusivos em `$jsonSchema` | Servidor | CHECK desconhecido faz a geração do plano falhar; o servidor precisa passar T-val. |
| FK e MATCH SIMPLE | Declarativa | Registro gerado do catálogo e validação transacional na API | Aplicação e transação | Shell, Hop ou outro serviço podem ignorar o motor e criar órfãos. |
| ON DELETE | `CASCADE`, `SET NULL`, `NO ACTION` | Cascata recursiva, update nulo ou verificação pós-delete na mesma transação | Aplicação e transação | `SET NULL` em coluna NOT NULL é rejeitado antes da escrita, retorna 422 citando a coluna e reverte a transação, como `plano.mat_estudante`. |
| ON UPDATE | `CASCADE` | Atualiza referências na mesma transação; PK `_id` é trocada por cópia+delete | Aplicação e transação | A atualização de `_id` não é nativa; T-rechavear verifica atomicidade e todas as relações. |
| SERIAL/ID gerado | Sequência PostgreSQL | `_contadores` e `$inc` fora da transação de negócio | Aplicação/servidor | Lacunas são esperadas. `_contadores` é auxiliar e não está entre as 16 tabelas. |

## Correspondência com o catálogo

- [T] O banco contém 17 FKs. O registro é gerado pelo catálogo e guia o motor, inclusive a FK composta de `turma(ano, semestre)` e `MATCH SIMPLE`.
- [T] `alocacao` não possui FK; o motor não inventa uma.
- [T] `plano.mat_estudante` participa da PK e sua FK tem `ON DELETE SET NULL`. O motor retorna 422 com `plano.mat_estudante` e a transação preserva estudante e plano sem efeitos parciais.
- [T] UNIQUE anulável inclui `professor.cpf`, `estudante.cpf`, `usuario.login`, `curso(nome, turno, campus, nivel)`, `turma(cod_disc, numero, semestre, ano)` e `alocacao(id_horario, id_sala)`.

O PostgreSQL mantém as restrições no servidor para qualquer cliente. No MongoDB, apenas índices e `$jsonSchema` têm essa posição. Integridade referencial é garantida somente quando toda escrita passa pela API e pelo motor; parent-touch tenta serializar operações concorrentes, mas seu comportamento precisa ser medido em T-conc.
