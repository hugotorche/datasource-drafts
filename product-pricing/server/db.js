const Pool = require("pg").Pool;
const { pgConfig } = require("../pg_env");

const pool = new Pool(pgConfig("DWH"));

module.exports = pool;
