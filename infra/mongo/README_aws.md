# MongoDB na EC2 (Parte 2)

O MongoDB 7.0 roda em Docker numa instância EC2, como replica set de um nó (necessário para as transações usadas pela integridade referencial).

## 1. Instância

- Ubuntu, `t3.small` ou maior (com `t3.micro`, crie um swap de 2 GB).
- Security Group: porta 22 (SSH) e 27017 (MongoDB) liberadas só para os IPs que vão acessar.
- Associe um **Elastic IP**: sem ele, o IP público muda a cada Stop/Start.

## 2. Subir o MongoDB

Na EC2, com Docker instalado, copie esta pasta e crie um `.env` (fora do Git) com `MONGO_ROOT_USER`, `MONGO_ROOT_PASSWORD`, `MONGO_APP_PASSWORD`, `MONGO_HOP_PASSWORD`, `MONGO_MIGRADOR_PASSWORD` e `MONGO_DB=universidade_mongo`.

```bash
openssl rand -base64 756 > infra/mongo/keyfile
chmod 400 infra/mongo/keyfile
sudo chown 999:999 infra/mongo/keyfile
docker compose --env-file .env -f infra/mongo/docker-compose.mongo.yml up -d
```

Inicie o replica set com o membro `localhost:27017`. Como todos os clientes conectam em modo direto (`directConnection=true`), esse endereço não precisa mudar quando o IP da EC2 mudar:

```bash
docker exec -it <container> mongosh -u "$MONGO_ROOT_USER" -p "$MONGO_ROOT_PASSWORD" --authenticationDatabase admin \
  --eval 'rs.initiate({_id: "rs0", members: [{_id: 0, host: "localhost:27017"}]})'
```

## 3. Usuários

Carregue `criar_usuarios.js` pelo `mongosh` (com as variáveis do `.env` no ambiente). Ele cria, no banco `universidade_mongo`:

| Usuário | Papel | Uso |
|---|---|---|
| `app_crud` | `readWrite` | API |
| `hop_reader` | `read` (SCRAM-SHA-1) | Apache Hop (Parte 3) |
| `migrador` | `readWrite` + `dbAdmin` | carga a partir do PostgreSQL |

## 4. Conexão

```text
mongodb://app_crud:SENHA@IP_DA_EC2:27017/universidade_mongo?directConnection=true
```

O TLS não está habilitado; a proteção é a restrição de IPs no Security Group. Para usar TLS, instale um certificado em `infra/mongo/tls/server.pem` e suba também `docker-compose.mongo.tls.yml`.
