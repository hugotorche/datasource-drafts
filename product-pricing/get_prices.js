// Setting modules and variables
const puppeteer = require('puppeteer');
const fs = require('fs');
const { Client } = require('pg');
const passwordFilePath = '/Users/hugotorche/KeyVault/db_pass.txt';
const password = fs.readFileSync(passwordFilePath, 'utf8');

(async () => {
  // Set up Puppeteer
  const browser = await puppeteer.launch({ headless: true });
  const page = await browser.newPage();
  await page.setViewport({ width: 1400, height: 1400 });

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
    FROM public.f_website_urls
    WHERE brand = 'chanel'
    AND country = 'japan';
  `;
  const dbResult = await client.query(sql);
  const urls = dbResult.rows.filter(row => row.loc.includes('/p/') && !row.loc.includes('look'));

  // Init target Array
  const data = [];

  // Scrape product and price : urls.length
  for (let i = 0; i < 100; i++) {
    console.log(i);
    const url = urls[i].loc;
    await page.goto(url);

    try {
      const priceElement = await page.waitForSelector('.product-details__price', { visible: true }, {timeout: 2000});
      const price = await page.evaluate(element => element.textContent, priceElement);
      // Only keeping numerical characters from price variable
      pricenum = parseFloat(price.replace(/[^0-9.]/g, ""));
    } catch (error) {
      pricenum = 'Not identified';
    }
    if (pricenum !== 'Not identified') {
      data.push({ product: url, pricenum })};
  }

  // Print the result
  // console.log(data);

  // Insert data into the "f_website_prices" table
  for (const item of data) {
  const query = `
    INSERT INTO public.f_website_prices (product, price)
    VALUES ($1, $2)
    ON CONFLICT (product)
    DO UPDATE SET price = EXCLUDED.price;
  `;
  const values = [item.product, item.pricenum];

  client.query(query, values, (error, result) => {
    if (error) {
      console.error('Error inserting data:', error);
    } else {
      console.log('Data inserted or updated successfully');
    }
  });
  }

  // Close browser and db connection
  await browser.close();
  client.end();
})();