# MongoDB na AWS

## EC2 com MongoDB 7.0

O compose define um replica set de um membro, autenticação interna por keyfile e usuário raiz para administração inicial. O keyfile é adequado apenas à demonstração e ao desenvolvimento; para produção, prefira autenticação interna por X.509 e gestão de segredos dedicada.

1. Crie uma EC2 Linux `t3.small` ou maior e associe um Elastic IP ou DNS estável.
2. No Security Group, permita TCP 27017 somente para os IPs/SGs da API, do Hop e do grupo. Restrinja SSH 22 ao IP de administração. Nunca use `0.0.0.0/0`.
3. Instale Docker e Compose. Copie `infra/mongo/` e prepare o `.env` fora do Git com `MONGO_ROOT_USER`, `MONGO_ROOT_PASSWORD`, `MONGO_APP_PASSWORD`, `MONGO_HOP_PASSWORD`, `MONGO_MIGRADOR_PASSWORD` e `MONGO_DB`.
4. Gere a chave e restrinja suas permissões:

```bash
openssl rand -base64 756 > infra/mongo/keyfile
chmod 400 infra/mongo/keyfile
sudo chown 999:999 infra/mongo/keyfile
docker compose --env-file .env -f infra/mongo/docker-compose.mongo.yml up -d
```

Confirme o UID do usuário Mongo na imagem antes do `chown`. Inicialize o replica set usando o DNS/Elastic IP anunciado para os clientes (não `localhost` nem nome interno do contêiner):

```bash
docker exec -it <container> mongosh -u "$MONGO_ROOT_USER" -p "$MONGO_ROOT_PASSWORD" \
  --authenticationDatabase admin --eval \
  'rs.initiate({_id:"rs0",members:[{_id:0,host:"<DNS-ESTAVEL>:27017"}]})'
```

Crie os usuários por `mongosh` carregando `criar_usuarios.js`. As senhas vêm do ambiente; `app_crud` recebe apenas `readWrite`, `hop_reader` apenas `read`, e `migrador` recebe privilégios de migração no banco da disciplina.

Configure TLS com certificado de servidor, CA na API (`tlsCAFile`) e truststore da JVM do Apache Hop. Se a demonstração optar por TLS desligado, registre a exceção e mantenha o Security Group estrito. Faça backup do volume e confirme recuperação antes da avaliação.

Com um certificado PEM já instalado em `infra/mongo/tls/server.pem`, ative o overlay TLS:

```bash
docker compose --env-file .env -f infra/mongo/docker-compose.mongo.yml \
  -f infra/mongo/docker-compose.mongo.tls.yml up -d
```

## Alternativa: MongoDB Atlas em região AWS

Crie um cluster Atlas hospedado em AWS, restrinja a lista de acesso por IP e separe usuários por função. Antes de usar um tier compartilhado, teste replica set/transações, `$jsonSchema`, índices parciais, taxa de operações e autenticação SCRAM-SHA-1 do Hop na região e tier escolhidos. Não trate a compatibilidade do Amazon DocumentDB como equivalente sem executar os mesmos testes.

## Variáveis da aplicação

Configure `MONGO_URI`, `MONGO_DB`, `MONGO_MAX_POOL`, `MONGO_SERVER_SELECTION_MS`, `MONGO_MAX_TIME_MS`, `MONGO_PLAN_PATH` e `INTEGRIDADE_MODO` no ambiente da API. A URI contém credenciais e não deve entrar no Git ou nos logs.
