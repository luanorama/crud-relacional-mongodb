# Evidências do CRUD MongoDB (Parte 2)

API Mongo: `http://host.docker.internal:18008`
Banco Mongo: `universidade_mongo_demo`

As seções abaixo registram pedido, status, snapshots antes/depois e efeito referencial. Para usuário, a comparação usa a rota da Parte 1 quando `P1_API_URL` está definida e confirma o estado por SELECT direto. Para estudante, curso e vínculo, a comparação executa SQL diretamente no PostgreSQL com `DEMO_PG_CONNINFO` ou `DB_*`.

## 1. `curso.insert`

- **HTTP Mongo:** 201
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** OK (1 linha(s))
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'curso': 5}` → `{'curso': 6}`

### Pedido
```json
{
  "method": "POST",
  "path": "/mongo/cursos",
  "body": {
    "nome": "Demo 1796616178507072057",
    "turno": "Noturno",
    "campus": null,
    "grau": null,
    "nivel": null
  }
}
```

### Antes
**MongoDB**
```json
null
```
**PostgreSQL**
```json
null
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "nome": "Demo 1796616178507072057",
    "grau": null,
    "turno": "Noturno",
    "campus": null,
    "nivel": null,
    "idcurso": 6
  },
  "resposta": {
    "nome": "Demo 1796616178507072057",
    "grau": null,
    "turno": "Noturno",
    "campus": null,
    "nivel": null,
    "idcurso": 6
  }
}
```
**PostgreSQL**
```json
{
  "idcurso": 6,
  "nome": "Demo 1796616178507072057",
  "grau": null,
  "turno": "Noturno",
  "campus": null,
  "nivel": null
}
```

## 2. `curso.read`

- **HTTP Mongo:** 200
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** SELECT direto
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'curso': 6}` → `{'curso': 6}`

### Pedido
```json
{
  "method": "GET",
  "path": "/mongo/cursos/6",
  "body": null
}
```

### Antes
**MongoDB**
```json
{
  "nome": "Demo 1796616178507072057",
  "grau": null,
  "turno": "Noturno",
  "campus": null,
  "nivel": null,
  "idcurso": 6
}
```
**PostgreSQL**
```json
{
  "idcurso": 6,
  "nome": "Demo 1796616178507072057",
  "grau": null,
  "turno": "Noturno",
  "campus": null,
  "nivel": null
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "nome": "Demo 1796616178507072057",
    "grau": null,
    "turno": "Noturno",
    "campus": null,
    "nivel": null,
    "idcurso": 6
  },
  "resposta": {
    "nome": "Demo 1796616178507072057",
    "grau": null,
    "turno": "Noturno",
    "campus": null,
    "nivel": null,
    "idcurso": 6
  }
}
```
**PostgreSQL**
```json
{
  "idcurso": 6,
  "nome": "Demo 1796616178507072057",
  "grau": null,
  "turno": "Noturno",
  "campus": null,
  "nivel": null
}
```

## 3. `curso.update`

- **HTTP Mongo:** 200
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** OK (1 linha(s))
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'curso': 6}` → `{'curso': 6}`

### Pedido
```json
{
  "method": "PATCH",
  "path": "/mongo/cursos/6",
  "body": {
    "nome": "Demo 1796616178507072057 atualizado"
  }
}
```

### Antes
**MongoDB**
```json
{
  "nome": "Demo 1796616178507072057",
  "grau": null,
  "turno": "Noturno",
  "campus": null,
  "nivel": null,
  "idcurso": 6
}
```
**PostgreSQL**
```json
{
  "idcurso": 6,
  "nome": "Demo 1796616178507072057",
  "grau": null,
  "turno": "Noturno",
  "campus": null,
  "nivel": null
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "nome": "Demo 1796616178507072057 atualizado",
    "grau": null,
    "turno": "Noturno",
    "campus": null,
    "nivel": null,
    "idcurso": 6
  },
  "resposta": {
    "nome": "Demo 1796616178507072057 atualizado",
    "grau": null,
    "turno": "Noturno",
    "campus": null,
    "nivel": null,
    "idcurso": 6
  }
}
```
**PostgreSQL**
```json
{
  "idcurso": 6,
  "nome": "Demo 1796616178507072057 atualizado",
  "grau": null,
  "turno": "Noturno",
  "campus": null,
  "nivel": null
}
```

## 4. `vinculo.insert`

- **HTTP Mongo:** 201
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** OK (1 linha(s))
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'vinculo': 13}` → `{'vinculo': 14}`

### Pedido
```json
{
  "method": "POST",
  "path": "/mongo/vinculos",
  "body": {
    "curso": 6,
    "mat_estudante": null,
    "data_entrada": null,
    "status": "Ativo",
    "data_saida": null
  }
}
```

### Antes
**MongoDB**
```json
null
```
**PostgreSQL**
```json
null
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "mat_estudante": null,
    "curso": 6,
    "data_entrada": null,
    "status": "Ativo",
    "data_saida": null,
    "idvinculo": 14
  },
  "resposta": {
    "mat_estudante": null,
    "curso": 6,
    "data_entrada": null,
    "status": "Ativo",
    "data_saida": null,
    "idvinculo": 14
  }
}
```
**PostgreSQL**
```json
{
  "idvinculo": 14,
  "mat_estudante": null,
  "curso": 6,
  "data_entrada": null,
  "status": "Ativo",
  "data_saida": null
}
```

## 5. `vinculo.read`

- **HTTP Mongo:** 200
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** SELECT direto
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'vinculo': 14}` → `{'vinculo': 14}`

### Pedido
```json
{
  "method": "GET",
  "path": "/mongo/vinculos/14",
  "body": null
}
```

### Antes
**MongoDB**
```json
{
  "mat_estudante": null,
  "curso": 6,
  "data_entrada": null,
  "status": "Ativo",
  "data_saida": null,
  "idvinculo": 14
}
```
**PostgreSQL**
```json
{
  "idvinculo": 14,
  "mat_estudante": null,
  "curso": 6,
  "data_entrada": null,
  "status": "Ativo",
  "data_saida": null
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "mat_estudante": null,
    "curso": 6,
    "data_entrada": null,
    "status": "Ativo",
    "data_saida": null,
    "idvinculo": 14
  },
  "resposta": {
    "mat_estudante": null,
    "curso": 6,
    "data_entrada": null,
    "status": "Ativo",
    "data_saida": null,
    "idvinculo": 14
  }
}
```
**PostgreSQL**
```json
{
  "idvinculo": 14,
  "mat_estudante": null,
  "curso": 6,
  "data_entrada": null,
  "status": "Ativo",
  "data_saida": null
}
```

## 6. `vinculo.update`

- **HTTP Mongo:** 200
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** OK (1 linha(s))
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'vinculo': 14}` → `{'vinculo': 14}`

### Pedido
```json
{
  "method": "PATCH",
  "path": "/mongo/vinculos/14",
  "body": {
    "status": "Formando"
  }
}
```

### Antes
**MongoDB**
```json
{
  "mat_estudante": null,
  "curso": 6,
  "data_entrada": null,
  "status": "Ativo",
  "data_saida": null,
  "idvinculo": 14
}
```
**PostgreSQL**
```json
{
  "idvinculo": 14,
  "mat_estudante": null,
  "curso": 6,
  "data_entrada": null,
  "status": "Ativo",
  "data_saida": null
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "mat_estudante": null,
    "curso": 6,
    "data_entrada": null,
    "status": "Formando",
    "data_saida": null,
    "idvinculo": 14
  },
  "resposta": {
    "mat_estudante": null,
    "curso": 6,
    "data_entrada": null,
    "status": "Formando",
    "data_saida": null,
    "idvinculo": 14
  }
}
```
**PostgreSQL**
```json
{
  "idvinculo": 14,
  "mat_estudante": null,
  "curso": 6,
  "data_entrada": null,
  "status": "Formando",
  "data_saida": null
}
```

## 7. `vinculo.delete`

- **HTTP Mongo:** 200
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** OK (1 linha(s))
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'vinculo': 14}` → `{'vinculo': 13}`

### Pedido
```json
{
  "method": "DELETE",
  "path": "/mongo/vinculos/14",
  "body": null
}
```

### Antes
**MongoDB**
```json
{
  "mat_estudante": null,
  "curso": 6,
  "data_entrada": null,
  "status": "Formando",
  "data_saida": null,
  "idvinculo": 14
}
```
**PostgreSQL**
```json
{
  "idvinculo": 14,
  "mat_estudante": null,
  "curso": 6,
  "data_entrada": null,
  "status": "Formando",
  "data_saida": null
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": null,
  "resposta": {
    "mat_estudante": null,
    "curso": 6,
    "data_entrada": null,
    "status": "Formando",
    "data_saida": null,
    "idvinculo": 14
  }
}
```
**PostgreSQL**
```json
null
```

## 8. `vinculo.insert_etl`

- **HTTP Mongo:** 201
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** OK (1 linha(s))
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** associação válida mantida para a Parte 3
- **Contagens Mongo:** `{'vinculo': 13}` → `{'vinculo': 14}`

### Pedido
```json
{
  "method": "POST",
  "path": "/mongo/vinculos",
  "body": {
    "curso": 6,
    "mat_estudante": null,
    "data_entrada": null,
    "status": "Ativo",
    "data_saida": null
  }
}
```

### Antes
**MongoDB**
```json
null
```
**PostgreSQL**
```json
null
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "mat_estudante": null,
    "curso": 6,
    "data_entrada": null,
    "status": "Ativo",
    "data_saida": null,
    "idvinculo": 15
  },
  "resposta": {
    "mat_estudante": null,
    "curso": 6,
    "data_entrada": null,
    "status": "Ativo",
    "data_saida": null,
    "idvinculo": 15
  }
}
```
**PostgreSQL**
```json
{
  "idvinculo": 15,
  "mat_estudante": null,
  "curso": 6,
  "data_entrada": null,
  "status": "Ativo",
  "data_saida": null
}
```

## 9. `curso.insert_set_null`

- **HTTP Mongo:** 201
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** OK (1 linha(s))
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'curso': 6}` → `{'curso': 7}`

### Pedido
```json
{
  "method": "POST",
  "path": "/mongo/cursos",
  "body": {
    "nome": "Demo 1796616178507072057 SET NULL",
    "turno": "Noturno",
    "campus": null,
    "grau": null,
    "nivel": null
  }
}
```

### Antes
**MongoDB**
```json
null
```
**PostgreSQL**
```json
null
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "nome": "Demo 1796616178507072057 SET NULL",
    "grau": null,
    "turno": "Noturno",
    "campus": null,
    "nivel": null,
    "idcurso": 7
  },
  "resposta": {
    "nome": "Demo 1796616178507072057 SET NULL",
    "grau": null,
    "turno": "Noturno",
    "campus": null,
    "nivel": null,
    "idcurso": 7
  }
}
```
**PostgreSQL**
```json
{
  "idcurso": 7,
  "nome": "Demo 1796616178507072057 SET NULL",
  "grau": null,
  "turno": "Noturno",
  "campus": null,
  "nivel": null
}
```

## 10. `vinculo.insert_set_null`

- **HTTP Mongo:** 201
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** OK (1 linha(s))
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'vinculo': 14}` → `{'vinculo': 15}`

### Pedido
```json
{
  "method": "POST",
  "path": "/mongo/vinculos",
  "body": {
    "curso": 7,
    "mat_estudante": null,
    "data_entrada": null,
    "status": null,
    "data_saida": null
  }
}
```

### Antes
**MongoDB**
```json
null
```
**PostgreSQL**
```json
null
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "mat_estudante": null,
    "curso": 7,
    "data_entrada": null,
    "status": null,
    "data_saida": null,
    "idvinculo": 16
  },
  "resposta": {
    "mat_estudante": null,
    "curso": 7,
    "data_entrada": null,
    "status": null,
    "data_saida": null,
    "idvinculo": 16
  }
}
```
**PostgreSQL**
```json
{
  "idvinculo": 16,
  "mat_estudante": null,
  "curso": 7,
  "data_entrada": null,
  "status": null,
  "data_saida": null
}
```

## 11. `curso.delete_set_null`

- **HTTP Mongo:** 200
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** OK (1 linha(s))
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** FK fk_curso atualiza vinculo.curso para NULL
- **Contagens Mongo:** `{'curso': 7, 'vinculo': 15}` → `{'curso': 6, 'vinculo': 15}`

### Pedido
```json
{
  "method": "DELETE",
  "path": "/mongo/cursos/7",
  "body": null
}
```

### Antes
**MongoDB**
```json
{
  "nome": "Demo 1796616178507072057 SET NULL",
  "grau": null,
  "turno": "Noturno",
  "campus": null,
  "nivel": null,
  "idcurso": 7
}
```
**PostgreSQL**
```json
{
  "idcurso": 7,
  "nome": "Demo 1796616178507072057 SET NULL",
  "grau": null,
  "turno": "Noturno",
  "campus": null,
  "nivel": null
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": null,
  "resposta": {
    "nome": "Demo 1796616178507072057 SET NULL",
    "grau": null,
    "turno": "Noturno",
    "campus": null,
    "nivel": null,
    "idcurso": 7
  }
}
```
**PostgreSQL**
```json
null
```

### Dependentes e efeito referencial
```json
{
  "mongo_antes": {
    "vinculo": {
      "mat_estudante": null,
      "curso": null,
      "data_entrada": null,
      "status": null,
      "data_saida": null,
      "idvinculo": 16
    }
  },
  "mongo_depois": {
    "vinculo": {
      "mat_estudante": null,
      "curso": null,
      "data_entrada": null,
      "status": null,
      "data_saida": null,
      "idvinculo": 16
    }
  },
  "sql_antes": {
    "vinculo": {
      "idvinculo": 16,
      "mat_estudante": null,
      "curso": 7,
      "data_entrada": null,
      "status": null,
      "data_saida": null
    }
  },
  "sql_depois": {
    "vinculo": {
      "idvinculo": 16,
      "mat_estudante": null,
      "curso": null,
      "data_entrada": null,
      "status": null,
      "data_saida": null
    }
  }
}
```

## 12. `efeito curso SET NULL`

- **HTTP Mongo:** observado
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** SELECT direto após FK
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** curso excluído; vínculo permanece com curso NULL
- **Contagens Mongo:** `None` → `None`

### Pedido
```json
{
  "method": "observação direta",
  "path": null,
  "body": null
}
```

### Antes
**MongoDB**
```json
{
  "mat_estudante": null,
  "curso": 7,
  "data_entrada": null,
  "status": null,
  "data_saida": null,
  "idvinculo": 16
}
```
**PostgreSQL**
```json
{
  "idvinculo": 16,
  "mat_estudante": null,
  "curso": 7,
  "data_entrada": null,
  "status": null,
  "data_saida": null
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "mat_estudante": null,
    "curso": null,
    "data_entrada": null,
    "status": null,
    "data_saida": null,
    "idvinculo": 16
  },
  "resposta": null
}
```
**PostgreSQL**
```json
{
  "idvinculo": 16,
  "mat_estudante": null,
  "curso": null,
  "data_entrada": null,
  "status": null,
  "data_saida": null
}
```

## 13. `estudante.insert`

- **HTTP Mongo:** 201
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** OK (1 linha(s))
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** criação atômica de estudante e usuário
- **Contagens Mongo:** `{'estudante': 13, 'usuario': 28}` → `{'estudante': 14, 'usuario': 29}`

### Pedido
```json
{
  "method": "POST",
  "path": "/mongo/estudantes",
  "body": {
    "mat_estudante": "M066442",
    "cpf": "83148745191",
    "mc": 9,
    "ano_ingresso": 2026,
    "usuario": {
      "cpf": "83148745191",
      "nome": "Demo 1796616178507072057 estudante",
      "login": "Demo 1796616178507072057",
      "senha": "[omitida]"
    }
  }
}
```

### Antes
**MongoDB**
```json
null
```
**PostgreSQL**
```json
null
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "cpf": "83148745191",
    "mc": 9,
    "ano_ingresso": 2026,
    "mat_estudante": "M066442"
  },
  "resposta": {
    "cpf": "83148745191",
    "mc": 9,
    "ano_ingresso": 2026,
    "mat_estudante": "M066442"
  }
}
```
**PostgreSQL**
```json
{
  "mat_estudante": "M066442",
  "cpf": "83148745191",
  "mc": 9,
  "ano_ingresso": 2026
}
```

### Dependentes e efeito referencial
```json
{
  "mongo_antes": {
    "usuario": {
      "nome": "Demo 1796616178507072057 estudante",
      "data_nascimento": null,
      "email": null,
      "telefone": null,
      "login": "Demo 1796616178507072057",
      "cpf": "83148745191"
    }
  },
  "mongo_depois": {
    "usuario": {
      "nome": "Demo 1796616178507072057 estudante",
      "data_nascimento": null,
      "email": null,
      "telefone": null,
      "login": "Demo 1796616178507072057",
      "cpf": "83148745191"
    }
  },
  "sql_antes": {
    "usuario": null
  },
  "sql_depois": {
    "usuario": {
      "cpf": "83148745191",
      "nome": "Demo 1796616178507072057 estudante",
      "data_nascimento": null,
      "email": null,
      "telefone": null,
      "login": "Demo 1796616178507072057"
    }
  }
}
```

## 14. `estudante.read`

- **HTTP Mongo:** 200
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** SELECT direto
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'estudante': 14}` → `{'estudante': 14}`

### Pedido
```json
{
  "method": "GET",
  "path": "/mongo/estudantes/M066442",
  "body": null
}
```

### Antes
**MongoDB**
```json
{
  "cpf": "83148745191",
  "mc": 9,
  "ano_ingresso": 2026,
  "mat_estudante": "M066442"
}
```
**PostgreSQL**
```json
{
  "mat_estudante": "M066442",
  "cpf": "83148745191",
  "mc": 9,
  "ano_ingresso": 2026
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "cpf": "83148745191",
    "mc": 9,
    "ano_ingresso": 2026,
    "mat_estudante": "M066442"
  },
  "resposta": {
    "cpf": "83148745191",
    "mc": 9,
    "ano_ingresso": 2026,
    "mat_estudante": "M066442"
  }
}
```
**PostgreSQL**
```json
{
  "mat_estudante": "M066442",
  "cpf": "83148745191",
  "mc": 9,
  "ano_ingresso": 2026
}
```

## 15. `estudante.update`

- **HTTP Mongo:** 200
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** OK (1 linha(s))
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'estudante': 14}` → `{'estudante': 14}`

### Pedido
```json
{
  "method": "PATCH",
  "path": "/mongo/estudantes/M066442",
  "body": {
    "mc": 10
  }
}
```

### Antes
**MongoDB**
```json
{
  "cpf": "83148745191",
  "mc": 9,
  "ano_ingresso": 2026,
  "mat_estudante": "M066442"
}
```
**PostgreSQL**
```json
{
  "mat_estudante": "M066442",
  "cpf": "83148745191",
  "mc": 9,
  "ano_ingresso": 2026
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "cpf": "83148745191",
    "mc": 10,
    "ano_ingresso": 2026,
    "mat_estudante": "M066442"
  },
  "resposta": {
    "cpf": "83148745191",
    "mc": 10,
    "ano_ingresso": 2026,
    "mat_estudante": "M066442"
  }
}
```
**PostgreSQL**
```json
{
  "mat_estudante": "M066442",
  "cpf": "83148745191",
  "mc": 10,
  "ano_ingresso": 2026
}
```

## 16. `estudante.delete_com_plano`

- **HTTP Mongo:** 422
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** SQLSTATE 23502: null value in column "mat_estudante" of relation "plano" violates not-null constraint
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** delete deve falhar e manter estudante/plano; SQL direto compara o SQLSTATE
- **Contagens Mongo:** `{'estudante': 14, 'plano': 7}` → `{'estudante': 14, 'plano': 7}`

### Pedido
```json
{
  "method": "DELETE",
  "path": "/mongo/estudantes/M066442",
  "body": null
}
```

### Antes
**MongoDB**
```json
{
  "cpf": "83148745191",
  "mc": 10,
  "ano_ingresso": 2026,
  "mat_estudante": "M066442"
}
```
**PostgreSQL**
```json
{
  "mat_estudante": "M066442",
  "cpf": "83148745191",
  "mc": 10,
  "ano_ingresso": 2026
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "cpf": "83148745191",
    "mc": 10,
    "ano_ingresso": 2026,
    "mat_estudante": "M066442"
  },
  "resposta": {
    "detail": "ON DELETE SET NULL violaria NOT NULL em plano.mat_estudante",
    "constraint": "fk_mat_estudante"
  }
}
```
**PostgreSQL**
```json
{
  "mat_estudante": "M066442",
  "cpf": "83148745191",
  "mc": 10,
  "ano_ingresso": 2026
}
```

### Dependentes e efeito referencial
```json
{
  "mongo_antes": {
    "plano": [
      {
        "_id": "6b162ff3bc676f102883cc95",
        "id_projeto": 10005,
        "mat_professor": null,
        "mat_estudante": "M066442",
        "ano": 2026,
        "_v": 0
      }
    ]
  },
  "mongo_depois": {
    "plano": [
      {
        "_id": "6b162ff3bc676f102883cc95",
        "id_projeto": 10005,
        "mat_professor": null,
        "mat_estudante": "M066442",
        "ano": 2026,
        "_v": 0
      }
    ]
  },
  "sql_antes": {
    "plano": [
      {
        "id_projeto": 10005,
        "mat_professor": null,
        "mat_estudante": "M066442",
        "ano": 2026
      }
    ]
  },
  "sql_depois": {
    "plano": [
      {
        "id_projeto": 10005,
        "mat_professor": null,
        "mat_estudante": "M066442",
        "ano": 2026
      }
    ]
  }
}
```

## 17. `estudante.insert_temp`

- **HTTP Mongo:** 201
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** OK (1 linha(s))
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'estudante': 14, 'usuario': 29}` → `{'estudante': 15, 'usuario': 30}`

### Pedido
```json
{
  "method": "POST",
  "path": "/mongo/estudantes",
  "body": {
    "mat_estudante": "N356941",
    "cpf": "95252291766",
    "mc": 8,
    "ano_ingresso": 2026,
    "usuario": {
      "cpf": "95252291766",
      "nome": "Demo 1796616178507072057 estudante temporário",
      "login": "Demo 1796616178507072057d",
      "senha": "[omitida]"
    }
  }
}
```

### Antes
**MongoDB**
```json
null
```
**PostgreSQL**
```json
null
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "cpf": "95252291766",
    "mc": 8,
    "ano_ingresso": 2026,
    "mat_estudante": "N356941"
  },
  "resposta": {
    "cpf": "95252291766",
    "mc": 8,
    "ano_ingresso": 2026,
    "mat_estudante": "N356941"
  }
}
```
**PostgreSQL**
```json
{
  "mat_estudante": "N356941",
  "cpf": "95252291766",
  "mc": 8,
  "ano_ingresso": 2026
}
```

### Dependentes e efeito referencial
```json
{
  "mongo_antes": {
    "usuario": {
      "nome": "Demo 1796616178507072057 estudante temporário",
      "data_nascimento": null,
      "email": null,
      "telefone": null,
      "login": "Demo 1796616178507072057d",
      "cpf": "95252291766"
    }
  },
  "mongo_depois": {
    "usuario": {
      "nome": "Demo 1796616178507072057 estudante temporário",
      "data_nascimento": null,
      "email": null,
      "telefone": null,
      "login": "Demo 1796616178507072057d",
      "cpf": "95252291766"
    }
  },
  "sql_antes": {
    "usuario": null
  },
  "sql_depois": {
    "usuario": {
      "cpf": "95252291766",
      "nome": "Demo 1796616178507072057 estudante temporário",
      "data_nascimento": null,
      "email": null,
      "telefone": null,
      "login": "Demo 1796616178507072057d"
    }
  }
}
```

## 18. `estudante.delete_temp`

- **HTTP Mongo:** 200
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** OK (1 linha(s))
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** exclusão concluída
- **Contagens Mongo:** `{'estudante': 15, 'usuario': 30}` → `{'estudante': 14, 'usuario': 30}`

### Pedido
```json
{
  "method": "DELETE",
  "path": "/mongo/estudantes/N356941",
  "body": null
}
```

### Antes
**MongoDB**
```json
{
  "cpf": "95252291766",
  "mc": 8,
  "ano_ingresso": 2026,
  "mat_estudante": "N356941"
}
```
**PostgreSQL**
```json
{
  "mat_estudante": "N356941",
  "cpf": "95252291766",
  "mc": 8,
  "ano_ingresso": 2026
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": null,
  "resposta": {
    "cpf": "95252291766",
    "mc": 8,
    "ano_ingresso": 2026,
    "mat_estudante": "N356941"
  }
}
```
**PostgreSQL**
```json
null
```

### Dependentes e efeito referencial
```json
{
  "mongo_antes": {
    "usuario": {
      "nome": "Demo 1796616178507072057 estudante temporário",
      "data_nascimento": null,
      "email": null,
      "telefone": null,
      "login": "Demo 1796616178507072057d",
      "cpf": "95252291766"
    }
  },
  "mongo_depois": {
    "usuario": {
      "nome": "Demo 1796616178507072057 estudante temporário",
      "data_nascimento": null,
      "email": null,
      "telefone": null,
      "login": "Demo 1796616178507072057d",
      "cpf": "95252291766"
    }
  },
  "sql_antes": {
    "usuario": {
      "cpf": "95252291766",
      "nome": "Demo 1796616178507072057 estudante temporário",
      "data_nascimento": null,
      "email": null,
      "telefone": null,
      "login": "Demo 1796616178507072057d"
    }
  },
  "sql_depois": {
    "usuario": {
      "cpf": "95252291766",
      "nome": "Demo 1796616178507072057 estudante temporário",
      "data_nascimento": null,
      "email": null,
      "telefone": null,
      "login": "Demo 1796616178507072057d"
    }
  }
}
```

## 19. `usuario.delete_aninhado`

- **HTTP Mongo:** 200
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** OK (1 linha(s))
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'usuario': 30}` → `{'usuario': 29}`

### Pedido
```json
{
  "method": "DELETE",
  "path": "/mongo/usuarios/95252291766",
  "body": null
}
```

### Antes
**MongoDB**
```json
{
  "nome": "Demo 1796616178507072057 estudante temporário",
  "data_nascimento": null,
  "email": null,
  "telefone": null,
  "login": "Demo 1796616178507072057d",
  "cpf": "95252291766"
}
```
**PostgreSQL**
```json
{
  "cpf": "95252291766",
  "nome": "Demo 1796616178507072057 estudante temporário",
  "data_nascimento": null,
  "email": null,
  "telefone": null,
  "login": "Demo 1796616178507072057d"
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": null,
  "resposta": {
    "nome": "Demo 1796616178507072057 estudante temporário",
    "data_nascimento": null,
    "email": null,
    "telefone": null,
    "login": "Demo 1796616178507072057d",
    "cpf": "95252291766"
  }
}
```
**PostgreSQL**
```json
null
```

## 20. `usuario.insert`

- **HTTP Mongo:** 201
- **HTTP Parte 1:** 201
- **SQL direto:** via API Parte 1 HTTP 201
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'usuario': 29}` → `{'usuario': 30}`

### Pedido
```json
{
  "method": "POST",
  "path": "/mongo/usuarios",
  "body": {
    "cpf": "78223257199",
    "nome": "Demo 1796616178507072057 usuário",
    "login": "Demo 1796616178507072057u",
    "senha": "[omitida]"
  }
}
```

### Antes
**MongoDB**
```json
null
```
**PostgreSQL**
```json
null
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "nome": "Demo 1796616178507072057 usuário",
    "data_nascimento": null,
    "email": null,
    "telefone": null,
    "login": "Demo 1796616178507072057u",
    "cpf": "78223257199"
  },
  "resposta": {
    "nome": "Demo 1796616178507072057 usuário",
    "data_nascimento": null,
    "email": null,
    "telefone": null,
    "login": "Demo 1796616178507072057u",
    "cpf": "78223257199"
  }
}
```
**PostgreSQL**
```json
{
  "cpf": "78223257199",
  "nome": "Demo 1796616178507072057 usuário",
  "data_nascimento": null,
  "email": null,
  "telefone": null,
  "login": "Demo 1796616178507072057u"
}
```

## 21. `usuario.read`

- **HTTP Mongo:** 200
- **HTTP Parte 1:** 200
- **SQL direto:** via API Parte 1 HTTP 200
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'usuario': 30}` → `{'usuario': 30}`

### Pedido
```json
{
  "method": "GET",
  "path": "/mongo/usuarios/78223257199",
  "body": null
}
```

### Antes
**MongoDB**
```json
{
  "nome": "Demo 1796616178507072057 usuário",
  "data_nascimento": null,
  "email": null,
  "telefone": null,
  "login": "Demo 1796616178507072057u",
  "cpf": "78223257199"
}
```
**PostgreSQL**
```json
{
  "cpf": "78223257199",
  "nome": "Demo 1796616178507072057 usuário",
  "data_nascimento": null,
  "email": null,
  "telefone": null,
  "login": "Demo 1796616178507072057u"
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "nome": "Demo 1796616178507072057 usuário",
    "data_nascimento": null,
    "email": null,
    "telefone": null,
    "login": "Demo 1796616178507072057u",
    "cpf": "78223257199"
  },
  "resposta": {
    "nome": "Demo 1796616178507072057 usuário",
    "data_nascimento": null,
    "email": null,
    "telefone": null,
    "login": "Demo 1796616178507072057u",
    "cpf": "78223257199"
  }
}
```
**PostgreSQL**
```json
{
  "cpf": "78223257199",
  "nome": "Demo 1796616178507072057 usuário",
  "data_nascimento": null,
  "email": null,
  "telefone": null,
  "login": "Demo 1796616178507072057u"
}
```

## 22. `usuario.update`

- **HTTP Mongo:** 200
- **HTTP Parte 1:** 200
- **SQL direto:** via API Parte 1 HTTP 200
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'usuario': 30}` → `{'usuario': 30}`

### Pedido
```json
{
  "method": "PATCH",
  "path": "/mongo/usuarios/78223257199",
  "body": {
    "nome": "Demo 1796616178507072057 atualizado"
  }
}
```

### Antes
**MongoDB**
```json
{
  "nome": "Demo 1796616178507072057 usuário",
  "data_nascimento": null,
  "email": null,
  "telefone": null,
  "login": "Demo 1796616178507072057u",
  "cpf": "78223257199"
}
```
**PostgreSQL**
```json
{
  "cpf": "78223257199",
  "nome": "Demo 1796616178507072057 usuário",
  "data_nascimento": null,
  "email": null,
  "telefone": null,
  "login": "Demo 1796616178507072057u"
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "nome": "Demo 1796616178507072057 atualizado",
    "data_nascimento": null,
    "email": null,
    "telefone": null,
    "login": "Demo 1796616178507072057u",
    "cpf": "78223257199"
  },
  "resposta": {
    "nome": "Demo 1796616178507072057 atualizado",
    "data_nascimento": null,
    "email": null,
    "telefone": null,
    "login": "Demo 1796616178507072057u",
    "cpf": "78223257199"
  }
}
```
**PostgreSQL**
```json
{
  "cpf": "78223257199",
  "nome": "Demo 1796616178507072057 atualizado",
  "data_nascimento": null,
  "email": null,
  "telefone": null,
  "login": "Demo 1796616178507072057u"
}
```

## 23. `usuario.duplicate_pk`

- **HTTP Mongo:** 409
- **HTTP Parte 1:** 409
- **SQL direto:** via API Parte 1 HTTP 409
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'usuario': 30}` → `{'usuario': 30}`

### Pedido
```json
{
  "method": "POST",
  "path": "/mongo/usuarios",
  "body": {
    "cpf": "78223257199",
    "nome": "Demo 1796616178507072057 usuário",
    "login": "Demo 1796616178507072057u",
    "senha": "[omitida]"
  }
}
```

### Antes
**MongoDB**
```json
{
  "nome": "Demo 1796616178507072057 atualizado",
  "data_nascimento": null,
  "email": null,
  "telefone": null,
  "login": "Demo 1796616178507072057u",
  "cpf": "78223257199"
}
```
**PostgreSQL**
```json
{
  "cpf": "78223257199",
  "nome": "Demo 1796616178507072057 atualizado",
  "data_nascimento": null,
  "email": null,
  "telefone": null,
  "login": "Demo 1796616178507072057u"
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": {
    "nome": "Demo 1796616178507072057 atualizado",
    "data_nascimento": null,
    "email": null,
    "telefone": null,
    "login": "Demo 1796616178507072057u",
    "cpf": "78223257199"
  },
  "resposta": {
    "detail": "Registro já existe ou viola unicidade",
    "constraint": {
      "_id": 1
    }
  }
}
```
**PostgreSQL**
```json
{
  "cpf": "78223257199",
  "nome": "Demo 1796616178507072057 atualizado",
  "data_nascimento": null,
  "email": null,
  "telefone": null,
  "login": "Demo 1796616178507072057u"
}
```

## 24. `usuario.duplicate_login`

- **HTTP Mongo:** 409
- **HTTP Parte 1:** 409
- **SQL direto:** via API Parte 1 HTTP 409
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'usuario': 30}` → `{'usuario': 30}`

### Pedido
```json
{
  "method": "POST",
  "path": "/mongo/usuarios",
  "body": {
    "cpf": "69540661312",
    "nome": "Login duplicado",
    "login": "Demo 1796616178507072057u"
  }
}
```

### Antes
**MongoDB**
```json
null
```
**PostgreSQL**
```json
null
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": null,
  "resposta": {
    "detail": "Registro já existe ou viola unicidade",
    "constraint": {
      "login": 1
    }
  }
}
```
**PostgreSQL**
```json
null
```

## 25. `curso.invalid_turno`

- **HTTP Mongo:** 422
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** SQLSTATE 22P02: invalid input value for enum universidade.tipo_turno: "Madrugada"
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'curso': 6}` → `{'curso': 6}`

### Pedido
```json
{
  "method": "POST",
  "path": "/mongo/cursos",
  "body": {
    "nome": "Demo 1796616178507072057 inválido",
    "turno": "Madrugada"
  }
}
```

### Antes
**MongoDB**
```json
null
```
**PostgreSQL**
```json
null
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": null,
  "resposta": {
    "detail": "Requisição inválida",
    "errors": [
      {
        "loc": [
          "body",
          "turno"
        ],
        "msg": "Valor não permitido",
        "type": "literal_error"
      }
    ]
  }
}
```
**PostgreSQL**
```json
null
```

## 26. `vinculo.fk_inexistente`

- **HTTP Mongo:** 409
- **HTTP Parte 1:** sem rota equivalente
- **SQL direto:** SQLSTATE 23503: insert or update on table "vinculo" violates foreign key constraint "fk_curso"
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** nenhum
- **Contagens Mongo:** `{'vinculo': 15}` → `{'vinculo': 15}`

### Pedido
```json
{
  "method": "POST",
  "path": "/mongo/vinculos",
  "body": {
    "curso": 2147000000
  }
}
```

### Antes
**MongoDB**
```json
null
```
**PostgreSQL**
```json
null
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": null,
  "resposta": {
    "detail": "Operação conflita com registro relacionado",
    "constraint": "fk_curso"
  }
}
```
**PostgreSQL**
```json
null
```

## 27. `usuario.delete`

- **HTTP Mongo:** 200
- **HTTP Parte 1:** 200
- **SQL direto:** via API Parte 1 HTTP 200
- **Estado Mongo × SQL:** antes=igual; depois=igual
- **Efeito:** limpeza da linha temporária
- **Contagens Mongo:** `{'usuario': 30}` → `{'usuario': 29}`

### Pedido
```json
{
  "method": "DELETE",
  "path": "/mongo/usuarios/78223257199",
  "body": null
}
```

### Antes
**MongoDB**
```json
{
  "nome": "Demo 1796616178507072057 atualizado",
  "data_nascimento": null,
  "email": null,
  "telefone": null,
  "login": "Demo 1796616178507072057u",
  "cpf": "78223257199"
}
```
**PostgreSQL**
```json
{
  "cpf": "78223257199",
  "nome": "Demo 1796616178507072057 atualizado",
  "data_nascimento": null,
  "email": null,
  "telefone": null,
  "login": "Demo 1796616178507072057u"
}
```

### Depois
**MongoDB / resposta**
```json
{
  "estado": null,
  "resposta": {
    "nome": "Demo 1796616178507072057 atualizado",
    "data_nascimento": null,
    "email": null,
    "telefone": null,
    "login": "Demo 1796616178507072057u",
    "cpf": "78223257199"
  }
}
```
**PostgreSQL**
```json
null
```

## Comparação

Operações registradas: **27**.
Estados Mongo × PostgreSQL iguais: antes **27/27**; depois **27/27**.
O SQLSTATE de uma falha PostgreSQL não é um código HTTP; compare o motivo e o estado persistido antes/depois. Quando não existe rota Parte 1, a seção mostra o SQL executado diretamente e seu estado resultante.

## Linhas mantidas para a Parte 3

`--preservar-para-etl` foi usado; os documentos abaixo permanecem no MongoDB e no PostgreSQL para leitura pelo ETL:

```json
[
  {
    "colecao": "curso",
    "_id": 6,
    "finalidade": "curso de demonstração para ETL"
  },
  {
    "colecao": "vinculo",
    "_id": 15,
    "finalidade": "vínculo válido para ETL"
  },
  {
    "colecao": "vinculo",
    "_id": 16,
    "finalidade": "efeito SET NULL para ETL"
  },
  {
    "colecao": "estudante",
    "_id": "M066442",
    "finalidade": "estudante de demonstração para ETL"
  },
  {
    "colecao": "usuario",
    "_id": "83148745191",
    "finalidade": "usuário associado ao estudante"
  }
]
```
