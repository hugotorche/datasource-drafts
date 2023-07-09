// Import modules
const fs = require('fs');
const { Client } = require('pg');
const passwordFilePath = '/Users/hugotorche/KeyVault/db_pass.txt';
const password = fs.readFileSync(passwordFilePath, 'utf8');

async function product_urls(country, brand) {
    
    // Connect to DB
    const client = new Client({
        user: 'hugotorche',
        password: password,
        host: 'localhost',
        port: 5432,
        database: 'DWH'
    });
    await client.connect();

    // Send DB query
    const sql = `
    SELECT *
    FROM public.f_website_urls url
    INNER JOIN public.f_annual_rates ra ON url.country = ra.country
    WHERE url.brand = '${brand}'
    AND url.country = '${country}'
    ORDER BY RANDOM();
    `;
    const dbResult = await client.query(sql);

    // Filter on Product urls
    if (brand == 'jomalone') {
        // Match urls with product/digits/digits pattern 
        const regex = /.*\/product\/[0-9]+\/[0-9]+\/.*/;
        urls = dbResult.rows.filter(row => regex.test(row.loc));
    } else if (brand == 'dior'){
        urls = dbResult.rows.filter(row => row.loc.includes('/products/'));
    } else if (brand == 'chanel'){
        urls = dbResult.rows.filter(row => row.loc.includes('/p/') && !row.loc.includes('look'));
    }

    return urls;
  };

module.exports = product_urls;


