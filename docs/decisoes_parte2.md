# Decisões da Parte 2

## Legenda de evidência

- **[A]** artigo do conjunto indicado pelo grupo, conforme o conteúdo fornecido no enunciado. Cada afirmação abaixo fica limitada ao contexto medido pelo artigo.
- **[W]** documentação oficial ou fonte pública citada e conferida no material de requisitos.
- **[J]** julgamento de engenharia sem fonte externa.
- **[T]** resultado executado no stack local indicado em “Verificações concluídas”; a evidência não representa implantação AWS.
- **[?]** depende de um MongoDB real ou da instalação do Apache Hop e ainda não foi verificado neste ambiente.

## Decisões

| ID | Decisão | Evidência e limite |
|---|---|---|
| M1 | Uma tabela por coleção; campos preservam os nomes PostgreSQL e as relações usam chaves. | [J] O enunciado exige mapear 16 tabelas. Ranjan e Sachdeva 2025, Yassine e Awad 2018, Tandya e Azizah 2023 e Ceresnak et al. 2021 comparam estratégias de mapeamento em outros cenários; não medem CRUD com cascatas neste projeto. |
| M2 | `vinculo` permanece em coleção própria. | [T] As referências para estudante e curso aceitam `SET NULL`; a entidade sobrevive ao apagamento do pai. Embutir perderia esse comportamento. |
| M3 | PK simples vira `_id`; PK composta mantém seus campos e ganha índice único nomeado. | [J] Reduz conversões de chave natural e não depende da ordem de chaves em subdocumentos. |
| M4 | UNIQUE vira índice único; chaves anuláveis usam índice parcial por `$type`. | [W] A documentação MongoDB descreve índices parciais e a unicidade limitada aos documentos que atendem ao filtro. O conjunto de 25 índices, incluindo índices parciais, foi criado no MongoDB local [T-idx]. |
| M5 | NOT NULL, domínio, enum, tamanho e CHECK viram `$jsonSchema` estrito. | [W] MongoDB documenta um subconjunto de JSON Schema draft 4. Os validadores gerados foram aceitos pelo servidor local; enum anulável, valores inválidos e campos extras foram exercitados [T-val]. |
| M6 | FKs, `ON DELETE` e `ON UPDATE` são executados por um motor genérico alimentado pelo catálogo e dentro de transações. | [A] Yedilkhan 2023 e Faraj 2022 contextualizam a ausência de FKs declarativas em NoSQL. [W] Bailis et al. discutem limites de validações de associação na aplicação sob concorrência. Rejeição de FK, `SET NULL`, rollback e rechaveamento selecionados passaram; a matriz de 19 casos e concorrência seguem pendentes. |
| M7 | Transações usam replica set, callback `with_transaction`, `snapshot` e `majority`. | [W] A documentação citada descreve transações em replica sets e retries na API de callback. Uma transação multi-documento passou no replica set local de um nó [T0]; conflitos concorrentes continuam pendentes [T-conc]. |
| M8 | Contadores fora das transações de negócio para os IDs serializados. | [T] O seed deixa as sequências PostgreSQL em 1 apesar de IDs explícitos. [J] `_contadores` conserva a lacuna e a não transacionalidade de sequências. |
| M9 | Validação de migração exaustiva, campo a campo, com chaves, órfãos e UNIQUE. | [A] Goyal et al. propõem Bloom filters para volumes grandes, com falsos positivos; a comparação exaustiva de 238 linhas da carga limpa passou, sem diferenças nem violações [T-migr]. |
| M10 | Nomes de coluna não são encurtados. | [A] Kanojia 2025 discute erros de nomes em outro contexto de armazenamento; [J] o contrato do Hop e a legibilidade pesam mais para este seed pequeno. |
| M11 | PyMongo síncrono, cliente único por processo criado no lifespan; `MONGO_MAX_POOL=20` é apenas o padrão configurável deste projeto. | [W] A documentação PyMongo descreve cliente thread-safe e pool interno. O valor 20 é uma escolha inicial [J], não recomendação medida nem regra de dimensionamento. |
| M12 | DTOs estritos, filtros por lista branca, paginação até 100, `maxTimeMS`, API key, projeção sem `senha`/`_v`, URI por ambiente e Security Group restrito. | [A] Os artigos de segurança citados no enunciado sustentam defesa em camadas nos contextos avaliados; [W] OWASP API Security Top 10 orienta validação e controles de API. Testes locais confirmaram rejeição sem chave, filtro/campo extra e ausência de senha na resposta; revisão de implantação AWS continua pendente. |
| M13 | Datas civis viram BSON Date em 00:00 UTC; CPF vira string numérica com zero-padding mínimo de 11; REAL/FLOAT vira double. | [J] Mantém tipos simples para o Hop. Deslocamento de fuso no Hop e leitura do valor decimal precisam de T-hop/T-migr. |
| M14 | EC2 com `mongod` em Docker é a configuração documentada; Atlas em AWS é alternativa. | [J] O grupo escolhe a plataforma. Limites de tier Atlas variam e devem ser conferidos no tier/na região escolhidos. |
| M15 | Apache Hop usa usuário somente leitura e plugin MongoDB Input instalado à parte. | [W] O manual citado descreve o plugin do marketplace. Mecanismo SCRAM-SHA-1 e leitura sem mudança de fuso aguardam T-hop. |

## Verificações concluídas

- MongoDB 7.0.48 em replica set local de um nó; transação multi-documento confirmada (T0).
- 17 testes de integração passaram. Foram exercitados os 16 validadores de coleção e 25 índices, incluindo índices parciais, ENUM anulável, rechaveamento com UNIQUE não nulo e rejeição de documentos inválidos (T-val/T-idx/T-rechavear).
- Testes selecionados de FK, `SET NULL`, rollback de transação, rechaveamento de usuário e controles das rotas passaram (parte de T-B/T-rechavear).
- A migração da carga SQL limpa comparou 238 linhas em 16 tabelas, com zero diferenças, chaves repetidas, órfãos ou UNIQUE duplicado (T-migr). O relatório está em `docs/validacao_migracao.md`.
- A demonstração CRUD foi executada sobre cópia migrada. SQL direto e MongoDB tiveram estados iguais antes/depois em todas as operações; SQLSTATEs `23502`, `22P02` e `23503` corresponderam aos conflitos/validações Mongo. As rotas de usuário também coincidiram com a Parte 1. Cinco registros foram mantidos para ETL em `evidencias/mongo_linhas_inseridas.json`; evidência por operação em `docs/relatorio_crud_mongo.md`.
- A suíte PostgreSQL da Parte 1 passou com 30 testes.

## Verificações pendentes

A matriz completa de 19 casos de integridade e o experimento S1–S3 com 200 rodadas ainda não foram executados (T-B/T-conc). O teste de leitura pelo Apache Hop e a implantação/configuração AWS também permanecem pendentes (T-hop). Os resultados locais não substituem validação no endpoint AWS escolhido.
