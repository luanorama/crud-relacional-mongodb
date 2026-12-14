# CRUD Universidade — Partes 1 e 2

> [!IMPORTANT]
> ## Professor, este é o vídeo atualizado da apresentação
>
> O vídeo abaixo substitui a versão enviada anteriormente. Ele mostra todas as operações do CRUD da Parte 1 (PostgreSQL no RDS) e da Parte 2 (MongoDB na EC2).
>
> [![Vídeo atualizado da apresentação](https://img.youtube.com/vi/ybC2krfGeU8/maxresdefault.jpg)](https://youtu.be/ybC2krfGeU8)
>
> **Link direto: https://youtu.be/ybC2krfGeU8**

Trabalho prático de Engenharia de Dados (DCOMP/UFS). Uma única API em Python/FastAPI atende as duas partes:

- **Parte 1 — CRUD relacional:** PostgreSQL no Amazon RDS, com CRUD de `usuario`, `professor`, `turma` e `leciona`.
- **Parte 2 — MongoDB:** as 16 tabelas do script `universidade` mapeadas para coleções num MongoDB em uma EC2, com CRUD de `usuario`, `estudante`, `vinculo` e `curso`.

No Swagger (`/docs`), as rotas aparecem agrupadas como "Parte 1 · ..." e "Parte 2 · ...". As rotas da Parte 2 usam o prefixo `/mongo`.

## Estrutura

```text
src/app/              API (FastAPI)
├── rotas/            Parte 1: rotas do PostgreSQL
├── repositorios/     Parte 1: SQL de cada entidade
└── mongo/            Parte 2: mapeamento, validação, integridade referencial e rotas /mongo
sql/                  Parte 1: script universidade.sql (original) e scripts de preparação do RDS
scripts/parte1/       Parte 1: carga inicial no RDS e demonstração do CRUD
scripts/parte2/       Parte 2: geração do mapeamento, criação das coleções, migração e validação
docs/parte2/          Parte 2: estudo NoSQL, mapeamento das coleções, restrições e evidências
infra/mongo/          Parte 2: MongoDB em Docker para a EC2
tests/                Parte 1: testes da API relacional
tests_mongo/          Parte 2: testes do mapeamento e da integridade
evidencias/           plano de mapeamento gerado (usado pela API) e registros mantidos para o ETL
```

## Parte 1 — PostgreSQL (RDS)

### Preparar o banco

1. Crie uma instância RDS for PostgreSQL com o database `universidade_db` e libere a porta 5432 no Security Group apenas para os IPs que vão acessar.
2. Defina no terminal `DB_HOST`, `DB_ADMIN_USER`, `DB_ADMIN_PASSWORD`, `APP_PASSWORD`, `HOP_READER_PASSWORD` e `HOP_ETL_PASSWORD`.
3. Rode a carga uma única vez:

```bash
bash scripts/parte1/carga_inicial.sh
```

O script executa o `sql/universidade.sql` original (sem alterações), ajusta as sequências de `turma`, `curso` e `vinculo` (o script insere IDs fixos), cria os usuários `app_crud` (API), `hop_reader` e `hop_etl` (Parte 3) e o database vazio `dw_turmas`. Uma segunda execução é recusada; `--recriar` apaga e recarrega o schema.

### Rotas

| Recurso | Rotas |
|---|---|
| Usuários | `POST/GET /usuarios`; `GET/PATCH/DELETE /usuarios/{cpf}` |
| Professores | `POST/GET /professores`; `GET/PATCH/DELETE /professores/{mat_professor}` |
| Turmas | `POST/GET /turmas`; `GET/PATCH/DELETE /turmas/{id_turma}` (filtros `ano`, `semestre`, `cod_disc`) |
| Leciona | `POST/GET /leciona`; `GET/PATCH/DELETE /leciona/{id_turma}/{mat_professor}` |
| Auxiliares | `GET /departamentos`, `GET /disciplinas`, `GET /semestres`, `POST /semestres` |

- O CPF trafega como texto.
- A senha é gravada, mas nunca é devolvida pela API.
- `POST /professores` aceita um `cpf` existente ou um `usuario` novo, criado na mesma transação.
- As restrições ficam no banco (PK, UNIQUE, FK, CHECK, NOT NULL). Violações viram HTTP 409 (chave ou FK) ou 422 (domínio).

## Parte 2 — MongoDB (EC2)

### Mapeamento

Cada tabela vira uma coleção de mesmo nome, e as chaves estrangeiras viram campos de referência:

- PK simples vira `_id`; PK composta mantém os campos com índice único.
- UNIQUE vira índice único parcial, que ignora documentos com componente nulo, como no PostgreSQL.
- Tipos, domínios, enums, CHECKs e NOT NULL viram um validador `$jsonSchema` em cada coleção.
- As 17 chaves estrangeiras e suas ações (`CASCADE`, `SET NULL`, `NO ACTION`) são aplicadas pela API, dentro de transações.

Detalhes em [`docs/parte2`](docs/parte2): [estudo NoSQL](docs/parte2/estudo_nosql.md), [mapeamento coluna a coluna](docs/parte2/mapeamento_mongo.md), [restrições](docs/parte2/restricoes_mongo.md), [validação da migração](docs/parte2/validacao_migracao.md) e [efeito de cada operação do CRUD](docs/parte2/evidencias_crud.md).

### Subir o MongoDB e carregar os dados

A instalação na EC2 está em [`infra/mongo/README_aws.md`](infra/mongo/README_aws.md). Com o MongoDB no ar e `MONGO_URI` apontando para o usuário `migrador`:

```bash
bash scripts/parte2/carga_inicial_mongo.sh --confirmar-apagar
```

A carga gera o plano de mapeamento a partir do catálogo do PostgreSQL, recria as 16 coleções com validadores e índices, copia os dados do RDS e compara tudo campo a campo (238 linhas, 0 diferenças).

### Rotas

| Recurso | Rotas |
|---|---|
| Usuários | `POST/GET /mongo/usuarios`; `GET/PATCH/DELETE /mongo/usuarios/{cpf}` |
| Estudantes | `POST/GET /mongo/estudantes`; `GET/PATCH/DELETE /mongo/estudantes/{mat_estudante}` |
| Vínculos | `POST/GET /mongo/vinculos`; `GET/PATCH/DELETE /mongo/vinculos/{idvinculo}` |
| Cursos | `POST/GET /mongo/cursos`; `GET/PATCH/DELETE /mongo/cursos/{idcurso}` |

## Executar a API

Copie `.env.example` para `.env` e preencha a conexão com o RDS (`DB_*`), com o MongoDB (`MONGO_URI`, usuário `app_crud`) e uma `API_KEY`. Depois:

```bash
docker compose up --build -d
```

A API fica em `http://localhost:8000/docs`. Use **Authorize** com o valor de `API_KEY`.

Sem Docker:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src uvicorn app.main:app --port 8000
```

## Testes

Os testes rodam em bancos locais descartáveis, nunca no RDS ou na EC2.

```bash
# Parte 1
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit --exit-code-from tests
docker compose -f docker-compose.test.yml down --volumes

# Parte 2 (usa o PostgreSQL de teste da Parte 1 como origem)
docker compose -f docker-compose.test.yml up -d postgres-test
docker compose -f docker-compose.mongo.test.yml up --build --abort-on-container-exit --exit-code-from tests-mongo
docker compose -f docker-compose.mongo.test.yml down --volumes
docker compose -f docker-compose.test.yml down --volumes
```
