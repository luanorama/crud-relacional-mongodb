const dbName = process.env.MONGO_DB || "universidade_mongo";
const appDb = db.getSiblingDB(dbName);

function ensureUser(name, password, roles, mechanisms) {
  if (!password) throw new Error(`Defina a variável de ambiente para ${name}`);
  const existing = appDb.getUser(name);
  const options = mechanisms ? { mechanisms } : {};
  if (existing) appDb.updateUser(name, { pwd: password, roles, ...options });
  else appDb.createUser({ user: name, pwd: password, roles, ...options });
}

ensureUser("app_crud", process.env.MONGO_APP_PASSWORD,
  [{ role: "readWrite", db: dbName }]);
ensureUser("hop_reader", process.env.MONGO_HOP_PASSWORD,
  [{ role: "read", db: dbName }], ["SCRAM-SHA-1"]);
ensureUser("migrador", process.env.MONGO_MIGRADOR_PASSWORD,
  [{ role: "readWrite", db: dbName }, { role: "dbAdmin", db: dbName }]);
