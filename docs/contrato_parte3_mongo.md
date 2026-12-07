# Contrato MongoDB para a Parte 3

- Banco: `universidade_mongo`; coleções: as 16 tabelas e `_contadores`. O ETL ignora `_contadores`.
- Usuário de leitura: `hop_reader`, papel `read` e SCRAM-SHA-1, sujeito à confirmação no Hop utilizado na avaliação.
- Chave: PK simples em `_id` com o nome original da PK. Coleções com PK composta mantêm os componentes originais e usam `_id` ObjectId.
- A API omite `senha` e `_v`; o Hop deve projetar `{"senha": 0, "_v": 0}`. `senha` nunca entra em relatórios de resposta.
- Chaves relacionais continuam com os nomes PostgreSQL (`mat_estudante`, `id_turma`, `curso`). Normalize CPF nos dois lados antes de unir: Mongo usa string com pelo menos 11 dígitos, PostgreSQL entrega NUMERIC.
- Datas são BSON Date em UTC à meia-noite. Verifique se a JVM do Hop não altera o dia; se alterar, use texto ISO `YYYY-MM-DD` como revisão documentada.
- Instale o plugin MongoDB Input pelo marketplace do Hop. Para estruturas com array, use saída JSON única ou caminhos JSON (`$._id`, `$.nome`, `$.email[*]`). Confirme os nomes e a interface na versão da avaliação.
- As linhas adicionais do CRUD estão em `evidencias/mongo_linhas_inseridas.json`. O seed original continua disponível até a migração explicitamente confirmada.
- Armadilhas herdadas: nomes de professor repetidos, DCOMP/DCOM2 com o mesmo nome, chave composta em `semestre` e diferenças de caixa/acentuação nos CSVs.

## Critério de compatibilidade

O contrato só é considerado verificado após T-hop: conectar com `hop_reader`, ler `usuario` e `curso`, confirmar projeção, arrays e datas, e guardar a versão/plugin usados. Até lá, conexão e fuso estão marcados como [ ? ].
