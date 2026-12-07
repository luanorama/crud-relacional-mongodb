# Experimento de integridade concorrente

## Hipóteses [J], registradas antes da medição

- S1: os índices únicos devem escolher um vencedor nos modos `check` e `touch`.
- S2 e S3: duas transações que escrevem em documentos diferentes podem observar snapshots concorrentes em `check`; o resultado pode conter órfão. Em `touch`, o INSERT filho e o DELETE pai escrevem o mesmo pai, então esperamos conflito e nova tentativa, sem órfão.
- `touch` deve reduzir a vazão quando muitos filhos apontam ao mesmo pai. O custo e o efeito real são desconhecidos antes do experimento.

## Procedimento

`scripts/experimento_integridade.py` executa 200 rodadas por cenário em cada modo. O script exige `MONGO_EXPERIMENT_DB`, que deve apontar para um banco descartável no replica set; não usa o banco da avaliação. Registra versão do servidor, URI sem credenciais, região informada pelo operador, pool, latências p50/p95/p99, vazão e resultados observados. O script limpa apenas o banco experimental especificado.

| Cenário | Duas operações concorrentes | Invariante após cada rodada |
|---|---|---|
| S1 | Inserções com mesma chave/UNIQUE | Um documento e uma violação de unicidade |
| S2 | INSERT `cursa` × DELETE `turma` | Nenhuma `cursa` aponta para turma ausente |
| S3 | INSERT `vinculo` × DELETE `curso` | Nenhum `vinculo.curso` aponta para curso ausente |

## Resultados

**Pendente de execução.** Não há resultado de MongoDB neste ambiente. O script grava a medição depois que o replica set e o banco experimental estiverem disponíveis; não substitua os valores medidos pelas hipóteses acima.
