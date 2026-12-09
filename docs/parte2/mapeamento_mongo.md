# Mapeamento PostgreSQL para MongoDB

Plano gerado do catálogo do schema `universidade` pelo script `scripts/parte2/gerar_plano.py`.

| Tabela | PK PostgreSQL | Campo Mongo | Tipo SQL | Obrigatório | Coleção |
|---|---|---|---|---:|---|
| `alocacao` | `id_turma, id_horario` | `id_turma` | `integer` | sim | `alocacao` |
| `alocacao` | `id_turma, id_horario` | `id_horario` | `integer` | sim | `alocacao` |
| `alocacao` | `id_turma, id_horario` | `id_sala` | `integer` | não | `alocacao` |
| `cursa` | `mat_estudante, id_turma` | `mat_estudante` | `character varying(7)` | sim | `cursa` |
| `cursa` | `mat_estudante, id_turma` | `id_turma` | `integer` | sim | `cursa` |
| `cursa` | `mat_estudante, id_turma` | `nota` | `real` | não | `cursa` |
| `curso` | `idcurso` | `_id` | `integer` | sim | `curso` |
| `curso` | `idcurso` | `nome` | `character varying(100)` | sim | `curso` |
| `curso` | `idcurso` | `grau` | `universidade.tipo_grau` | não | `curso` |
| `curso` | `idcurso` | `turno` | `universidade.tipo_turno` | sim | `curso` |
| `curso` | `idcurso` | `campus` | `character varying(100)` | não | `curso` |
| `curso` | `idcurso` | `nivel` | `universidade.tipo_nivel` | não | `curso` |
| `departamento` | `cod_depto` | `_id` | `character varying(5)` | sim | `departamento` |
| `departamento` | `cod_depto` | `nome` | `character varying(50)` | sim | `departamento` |
| `departamento` | `cod_depto` | `chefe` | `character varying(7)` | não | `departamento` |
| `departamento` | `cod_depto` | `orcamento` | `real` | não | `departamento` |
| `departamento` | `cod_depto` | `comissal` | `double precision` | não | `departamento` |
| `disciplina` | `cod_disc` | `_id` | `character varying(8)` | sim | `disciplina` |
| `disciplina` | `cod_disc` | `nome` | `character varying(40)` | sim | `disciplina` |
| `disciplina` | `cod_disc` | `pre_req` | `character varying(8)` | não | `disciplina` |
| `disciplina` | `cod_disc` | `creditos` | `smallint` | não | `disciplina` |
| `disciplina` | `cod_disc` | `depto_responsavel` | `character varying(5)` | não | `disciplina` |
| `estudante` | `mat_estudante` | `_id` | `character varying(7)` | sim | `estudante` |
| `estudante` | `mat_estudante` | `cpf` | `numeric(13,0)` | não | `estudante` |
| `estudante` | `mat_estudante` | `mc` | `numeric(2,0)` | não | `estudante` |
| `estudante` | `mat_estudante` | `ano_ingresso` | `integer` | não | `estudante` |
| `horario` | `id_horario` | `_id` | `integer` | sim | `horario` |
| `horario` | `id_horario` | `dia` | `character varying(15)` | sim | `horario` |
| `horario` | `id_horario` | `slot` | `smallint` | sim | `horario` |
| `leciona` | `id_turma, mat_professor` | `id_turma` | `integer` | sim | `leciona` |
| `leciona` | `id_turma, mat_professor` | `mat_professor` | `character varying(7)` | sim | `leciona` |
| `plano` | `mat_estudante, ano` | `id_projeto` | `integer` | não | `plano` |
| `plano` | `mat_estudante, ano` | `mat_professor` | `character varying(7)` | não | `plano` |
| `plano` | `mat_estudante, ano` | `mat_estudante` | `character varying(7)` | sim | `plano` |
| `plano` | `mat_estudante, ano` | `ano` | `integer` | sim | `plano` |
| `professor` | `mat_professor` | `_id` | `character varying(7)` | sim | `professor` |
| `professor` | `mat_professor` | `cpf` | `numeric(13,0)` | não | `professor` |
| `professor` | `mat_professor` | `departamento` | `character varying(5)` | não | `professor` |
| `professor` | `mat_professor` | `formacao` | `universidade.tipo_formacao` | não | `professor` |
| `professor` | `mat_professor` | `data_admissao` | `date` | não | `professor` |
| `professor` | `mat_professor` | `tipo_jornada_trabalho` | `universidade.tipo_jornada` | não | `professor` |
| `professor` | `mat_professor` | `salario` | `double precision` | não | `professor` |
| `projeto` | `id_projeto` | `_id` | `integer` | sim | `projeto` |
| `projeto` | `id_projeto` | `descricao` | `character varying` | não | `projeto` |
| `sala` | `id_sala` | `_id` | `integer` | sim | `sala` |
| `sala` | `id_sala` | `descricao` | `character varying` | não | `sala` |
| `semestre` | `ano, semestre` | `ano` | `smallint` | sim | `semestre` |
| `semestre` | `ano, semestre` | `semestre` | `smallint` | sim | `semestre` |
| `semestre` | `ano, semestre` | `data_inicio` | `date` | não | `semestre` |
| `semestre` | `ano, semestre` | `data_fom` | `date` | não | `semestre` |
| `turma` | `id_turma` | `_id` | `integer` | sim | `turma` |
| `turma` | `id_turma` | `cod_disc` | `character varying(8)` | sim | `turma` |
| `turma` | `id_turma` | `numero` | `integer` | não | `turma` |
| `turma` | `id_turma` | `ano` | `smallint` | não | `turma` |
| `turma` | `id_turma` | `semestre` | `smallint` | não | `turma` |
| `usuario` | `cpf` | `_id` | `numeric(13,0)` | sim | `usuario` |
| `usuario` | `cpf` | `nome` | `character varying(100)` | sim | `usuario` |
| `usuario` | `cpf` | `data_nascimento` | `date` | não | `usuario` |
| `usuario` | `cpf` | `email` | `character varying[]` | não | `usuario` |
| `usuario` | `cpf` | `telefone` | `character varying[]` | não | `usuario` |
| `usuario` | `cpf` | `login` | `character varying(45)` | não | `usuario` |
| `usuario` | `cpf` | `senha` | `character varying(32)` | não | `usuario` |
| `vinculo` | `idvinculo` | `_id` | `integer` | sim | `vinculo` |
| `vinculo` | `idvinculo` | `mat_estudante` | `character varying(7)` | não | `vinculo` |
| `vinculo` | `idvinculo` | `curso` | `integer` | não | `vinculo` |
| `vinculo` | `idvinculo` | `data_entrada` | `date` | não | `vinculo` |
| `vinculo` | `idvinculo` | `status` | `universidade.status_estudante` | não | `vinculo` |
| `vinculo` | `idvinculo` | `data_saida` | `date` | não | `vinculo` |

## Chaves estrangeiras

| Filha | Restrição | Colunas | Pai | Colunas referenciadas | ON DELETE | ON UPDATE |
|---|---|---|---|---|---|---|
| `cursa` | `fk_estudante` | `mat_estudante` | `estudante` | `mat_estudante` | CASCADE | CASCADE |
| `cursa` | `fk_turma` | `id_turma` | `turma` | `id_turma` | CASCADE | CASCADE |
| `departamento` | `fk_chefia` | `chefe` | `professor` | `mat_professor` | SET NULL | CASCADE |
| `disciplina` | `fk_pre_req` | `pre_req` | `disciplina` | `cod_disc` | SET NULL | CASCADE |
| `disciplina` | `fk_responsavel` | `depto_responsavel` | `departamento` | `cod_depto` | SET NULL | CASCADE |
| `estudante` | `fk_usuario` | `cpf` | `usuario` | `cpf` | SET NULL | CASCADE |
| `leciona` | `fk_professor` | `mat_professor` | `professor` | `mat_professor` | CASCADE | CASCADE |
| `leciona` | `fk_turma` | `id_turma` | `turma` | `id_turma` | CASCADE | CASCADE |
| `plano` | `fk_mat_estudante` | `mat_estudante` | `estudante` | `mat_estudante` | SET NULL | CASCADE |
| `plano` | `fk_professor` | `mat_professor` | `professor` | `mat_professor` | SET NULL | CASCADE |
| `plano` | `fk_projeto` | `id_projeto` | `projeto` | `id_projeto` | CASCADE | CASCADE |
| `professor` | `fk_alocacao` | `departamento` | `departamento` | `cod_depto` | SET NULL | CASCADE |
| `professor` | `fk_usuario` | `cpf` | `usuario` | `cpf` | SET NULL | CASCADE |
| `turma` | `fk_disciplina` | `cod_disc` | `disciplina` | `cod_disc` | CASCADE | CASCADE |
| `turma` | `fk_semestre` | `ano, semestre` | `semestre` | `ano, semestre` | NO ACTION | CASCADE |
| `vinculo` | `fk_curso` | `curso` | `curso` | `idcurso` | SET NULL | CASCADE |
| `vinculo` | `fk_estudabte` | `mat_estudante` | `estudante` | `mat_estudante` | SET NULL | CASCADE |

## Índices MongoDB

As definições abaixo são geradas do catálogo, incluindo índices únicos parciais para preservar a semântica de `NULL` do PostgreSQL.

- `alocacao`: `pk_alocacao`, `uq_alocacao`
- `cursa`: `pk_cursa`, `ix_cursa_fk_turma`
- `curso`: `uq_curso`
- `departamento`: `ix_departamento_fk_chefia`
- `disciplina`: `ix_disciplina_fk_pre_req`, `ix_disciplina_fk_responsavel`
- `estudante`: `uq_cpf`, `ix_estudante_fk_usuario`
- `horario`: 
- `leciona`: `pk_leciona`, `ix_leciona_fk_professor`
- `plano`: `pk_plano`, `ix_plano_fk_professor`, `ix_plano_fk_projeto`
- `professor`: `professor_cpf_key`, `ix_professor_fk_alocacao`, `ix_professor_fk_usuario`
- `projeto`: 
- `sala`: 
- `semestre`: `pk_semestre`
- `turma`: `uq_turma`, `ix_turma_fk_disciplina`, `ix_turma_fk_semestre`
- `usuario`: `usuario_login_key`
- `vinculo`: `ix_vinculo_fk_curso`, `ix_vinculo_fk_estudabte`
