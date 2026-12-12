function required(name) {
  const value = process.env[name];
  if (value === undefined || String(value).trim() === "") {
    throw new Error("Missing environment variable " + name);
  }
  return String(value).trim();
}

function pgConfig(database) {
  return {
    user: required("PGUSER"),
    password: required("PGPASSWORD"),
    host: (process.env.PGHOST || "localhost").trim(),
    port: Number(process.env.PGPORT || 5432),
    database: database,
  };
}

module.exports = { pgConfig };
