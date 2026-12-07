# Estudo de SGBDs NoSQL e métodos de mapeamento

## 1. Modelos NoSQL

| Modelo | Organização típica | Ajuste ao trabalho |
|---|---|---|
| Chave-valor | Chave opaca e valor recuperado por chave | Não expressa diretamente as 16 relações, filtros por atributo e documentos que o Hop precisa ler. |
| Documento | Documentos JSON/BSON com campos e arrays | MongoDB foi fixado no enunciado. Arrays para `email` e `telefone`, validadores e índices se alinham às entidades e ao CRUD. |
| Família de colunas | Linhas com famílias de colunas flexíveis | Útil em outros padrões de escala e leitura; não é a tecnologia escolhida para a Parte 2. |
| Grafo | Vértices e arestas com relações como primeira classe | Pode representar redes complexas; o enunciado pede mapeamento para MongoDB e integração com Hop. |

[A] Easwaramoorthy et al. 2026 comparam Oracle, Neo4j, Redis, Cassandra e MongoDB por cenário; os autores destacam bancos relacionais para dados estruturados e consistência, como registros acadêmicos, e NoSQL para escala ou dados não estruturados. [A] Chango et al. 2025 medem uma aplicação de biblioteca em microsserviços: carga inicial de 1,2 s no MongoDB e 2,7 s no Redis, e latência de 7 ms no Redis e 50 ms no MongoDB. Esses números são do contexto estudado e não são benchmark deste projeto.

## 2. Métodos de mapeamento

| Método | O que orienta a estrutura | Evidência e limite |
|---|---|---|
| Regras por cardinalidade | Relacionamentos 1:1, 1:N e M:N; associações, herança e agregação | [A] Ceresnak et al. 2021 descrevem regras e um caso de 14 tabelas para 16 coleções; não mede esta API. |
| Direcionado à carga | Frequência de atualização e consultas para escolher embutir ou referenciar | [A] Tandya e Azizah 2023 usam UAF/MAF e estimam cargas; não é medição deste CRUD. |
| Comparação empírica de embedding/referência | Consultas e espaço em cenários concretos | [A] Yassine e Awad 2018 comparam cinco consultas em MySQL/MongoDB. [A] Ranjan e Sachdeva 2025 usam leitura analítica TPC-H: híbrido teve menor tempo médio de consulta; embedding total ocupou menos espaço e migrou mais rápido nos tamanhos medidos. Nenhum estudo mede deletes referenciais deste projeto. |
| Ferramentas e ETL | Conversão de esquema, consultas, tipos ou fluxo de migração | [A] MigDB, transformação em R, CSV/JSON, mapeamento objeto-relacional e snapshot/fluxo ao vivo usam ferramentas e bancos distintos. Servem como taxonomia, não como garantia do nosso conversor Python. |
| Planejamento e risco | Custo, erro humano e validação de regras | [A] Namdeo e Suman 2022 propõem modelo de custo; [A] Kanojia 2025 faz levantamento de erros em migração semiautomática e recomenda validação de esquema por regras. |
| Validação pós-migração | Comparação de conjuntos e amostragem probabilística | [A] Goyal et al. 2016 propõem Bloom filter com espaço constante e falsos positivos; o estudo reporta p=0,01 nos testes. Nosso conjunto é pequeno, então a comparação exaustiva é adotada. |

## 3. Escolha do grupo

M1 escolhe mapeamento direto, uma tabela por coleção, porque o roteiro de avaliação e o Apache Hop precisam localizar as 16 entidades. M2 deixa `vinculo` separado para preservar sua independência quando estudante ou curso são apagados. Essa decisão segue o contrato relacional observado [T] e é um julgamento de engenharia [J]; os trabalhos sobre embedding medem principalmente leituras analíticas ou consultas em contextos distintos.

O esquema e os índices são gerados do catálogo PostgreSQL. `$jsonSchema` traduz tipos, enum, tamanhos, CHECK e não-nulo. Índices únicos parciais tentam conservar a semântica de `NULL`. FKs e ações referenciais precisam do motor transacional da aplicação, o que reduz a garantia quando outro cliente escreve diretamente no MongoDB.

## 4. Resultados publicados usados apenas como contexto

- [A] Bose et al. 2025 usam cerca de 500 mil registros em computador pessoal e comparam operação cliente/servidor: inserção MongoDB 1358 ms versus PostgreSQL 2353 ms; remoção MongoDB 1401 ms versus PostgreSQL 25,4 ms; atualização 3 ms versus 28,5 ms. O artigo mistura categorias de comparação, então os valores não são transferidos para nosso seed.
- [A] Vellaipandiyan e Ethirajan 2025 medem consultas em idiomas indianos. Para ORDER BY (Q8), MongoDB reporta 118,0 ms em bengali e 100,1 ms em inglês, contra 21,7–28,5 ms no PostgreSQL. Os autores não testam a hipótese de gargalo de ordenação sem índice.
- [A] Jung et al. 2015 e Yedilkhan et al. 2023 avaliam volumes grandes e ambientes próprios; não são referência de desempenho para 238 linhas.

## 5. O que muda neste caso

O MongoDB representa `email` e `telefone` como arrays BSON, sem tradução de array SQL para texto. Em contrapartida, o servidor não oferece as mesmas FKs e CHECKs declarativas do PostgreSQL; o motor da API e suas transações ficam responsáveis pelas relações. [A] Montolalu 2023 discute o custo de mapeamento em operações aninhadas, junções e agregações, mas ignora documentos embutidos. Este projeto referencia os registros e, portanto, não usa aquele trabalho como medição direta de consultas.

Nenhum resultado de desempenho local é reportado até que a carga, o teste e o ambiente sejam executados e registrados.
