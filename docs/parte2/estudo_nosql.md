# Estudo de SGBDs NoSQL e escolha do mapeamento

## Modelos NoSQL

| Modelo | Exemplos | Organização dos dados |
|---|---|---|
| Chave-valor | Redis, DynamoDB | Valor opaco acessado apenas pela chave |
| Documento | MongoDB, CouchDB | Documentos JSON/BSON com campos, arrays e subdocumentos |
| Colunar | Cassandra, HBase | Linhas agrupadas em famílias de colunas flexíveis |
| Grafo | Neo4j | Vértices e arestas, com relacionamentos como primeira classe |

O MongoDB, definido pelo enunciado, é do modelo de documentos. Ele oferece validação de esquema (`$jsonSchema`), índices únicos parciais e transações multidocumento em replica set, que são os recursos usados para reproduzir as restrições do esquema relacional.

## Métodos de mapeamento

Ao converter um esquema relacional para documentos, a decisão central é, para cada relacionamento, **embutir** o filho no documento pai ou **referenciá-lo** por chave.

- **Regras por cardinalidade** (Ceresnak et al., 2021): relacionamentos 1:1 e 1:N podem ser embutidos quando o filho só existe junto ao pai; N:M e entidades consultadas isoladamente pedem referência.
- **Comparação embutir × referenciar** (Yassine e Awad, 2018): estruturas embutidas e referenciadas avaliadas em consultas de leitura, contra o MySQL.
- **Validação pós-migração**: comparação dos dados migrados com a origem, exaustiva ou por amostragem.

## Escolha

Foi adotado o **mapeamento direto com referências**: uma coleção por tabela, com os mesmos nomes de campos, e as chaves estrangeiras como campos que guardam a chave do pai.

- Várias FKs usam `ON DELETE SET NULL` (por exemplo, `vinculo → curso`): o filho precisa sobreviver à remoção do pai, o que não é possível com documento embutido.
- `cursa` e `leciona` têm PK composta e cascatas; `alocacao` tem PK composta e nenhuma FK.
- O CRUD e o ETL da Parte 3 leem cada entidade isoladamente.

A validação da carga é exaustiva (todas as 238 linhas, campo a campo), já que o volume é pequeno.

## Referências

- CERESNAK, R.; DUDAS, A.; MATIASKO, K.; KVET, M. Mapping rules for schema transformation: SQL to NoSQL and back. IDT, IEEE, 2021. DOI: 10.1109/IDT52577.2021.9497629.
- YASSINE, F.; AWAD, M. A. Migrating from SQL to NoSQL Database: Practices and Analysis. IIT, IEEE, 2018. DOI: 10.1109/INNOVATIONS.2018.8606019.
