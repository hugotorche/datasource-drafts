// Import modules
const fs = require('fs');
const { Client } = require('pg');
const passwordFilePath = '/Users/hugotorche/KeyVault/db_pass.txt';
const password = fs.readFileSync(passwordFilePath, 'utf8');
const yaml = require('js-yaml');

// Get YAML properties
const configPath = 'config-dev.yml';
const configData = fs.readFileSync(configPath, 'utf8');
const config = yaml.load(configData);
const properties = config['server'];
// throw new Error("Stop!");

// Define the properties
const {
    db
  } = properties;

// Connect to db
const client = new Client({
    user: 'hugotorche',
    password: password,
    host: 'localhost',
    port: 5432,
    database: db
});
client.connect();

async function product_urls(country, brand) {

    // Send db query
    const sql = `
    SELECT *
    FROM public.f_website_urls url
    INNER JOIN public.f_annual_rates ra ON url.country = ra.country
    WHERE url.brand = '${brand}'
    AND url.country = '${country}'
    ORDER BY RANDOM();
    `;
    const dbResult = await client.query(sql);

    // Filter on product urls
    if (brand == 'jomalone') {
        // Match urls with product/digits/digits pattern 
        const regex = /.*\/product\/[0-9]+\/[0-9]+\/.*/;
        urls = dbResult.rows.filter(row => regex.test(row.loc));
    } else if (brand == 'dior'){
        urls = dbResult.rows.filter(row => row.loc.includes('/products/'));
    } else if (brand == 'chanel'){
        urls = dbResult.rows.filter(row => row.loc.includes('/p/') && !row.loc.includes('look'));
    } else if (brand == 'lancome'){
        urls = dbResult.rows.filter(row => row.loc.includes('.html') && !row.loc.includes('loyalty-program'));
    }
    console.log('Urls retrieved successfully');
    return urls;
};

  async function send_prices(data) {
    
    try {
        // Insert data into the "f_website_prices" table
        for (const item of data) {
            const query = `
            INSERT INTO public.f_website_prices (url, product_url, category_url, product, price, category, loading_date_price, price_eur)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
            ON CONFLICT (url)
            DO UPDATE SET product = EXCLUDED.product, price = EXCLUDED.price, category = EXCLUDED.category, loading_date_price = EXCLUDED.loading_date_price, price_eur = EXCLUDED.price_eur;
            `;
            const values = [item.url, item.product_url, item.category_url, item.product, item.pricenum, item.category, item.loading_date_price, item.price_eur];

            client.query(query, values);
            }
        console.log('Data inserted or updated successfully');
    } catch (error) {
        console.log(`Error inserting data: ${error}`);
    }
};

async function close_db() {
    await client.end();
    };

module.exports = {
    product_urls,
    send_prices,
    close_db
  };


