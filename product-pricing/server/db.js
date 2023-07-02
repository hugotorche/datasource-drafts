const Pool = require("pg").Pool;
const fs = require('fs');
const passwordFilePath = '/Users/hugotorche/KeyVault/db_pass.txt';
const password = fs.readFileSync(passwordFilePath, 'utf8');

const pool = new Pool({
    user: 'hugotorche',
    password: password,
    host: 'localhost',
    port: 5432,
    database: 'DWH'
});

module.exports = pool; 
