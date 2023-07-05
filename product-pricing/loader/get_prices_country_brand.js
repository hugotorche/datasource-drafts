// Setting modules and variables
const puppeteer = require('puppeteer');
const fs = require('fs');
const yaml = require('js-yaml');
const { Client } = require('pg');
const passwordFilePath = '/Users/hugotorche/KeyVault/db_pass.txt';
const password = fs.readFileSync(passwordFilePath, 'utf8');
const loading_date_price = require('./delta.js');
const country = process.argv[2];
const brand = process.argv[3];

// Get YAML properties
const configPath = 'config.yml';
const configData = fs.readFileSync(configPath, 'utf8');
const config = yaml.load(configData);
const properties = config[brand];

// Define the properties
const url_pattern_product = properties.url_pattern_product;
const product_element = properties.product_element;
const price_element = properties.price_element;

(async () => {
  // Set up Puppeteer
  const browser = await puppeteer.launch({ headless: false });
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
    FROM public.f_website_urls url
    INNER JOIN public.f_annual_rates ra ON url.country = ra.country
    WHERE url.brand = '${brand}'
    AND url.country = '${country}'
    ORDER BY RANDOM();
  `;
  const dbResult = await client.query(sql);

  // Filter on Product urls
  const rows_product = dbResult.rows.filter(row => row.loc.includes('/p/') ||  row.loc.includes('/products/'));
  const urls = rows_product.filter(row => !row.loc.includes('look'));

  const delay = (milliseconds) => new Promise((resolve) => setTimeout(resolve, milliseconds));

  // Init target Array
  const data = [];

  // Scrape data
  for (let i = 0; i < 10; i++) {
    console.log('Product ',i);
    const url = urls[i].loc;
    const decoded_url = brand == 'dior' ? decodeURI(url) : url;
    // Get Product for url
    const product_url = decoded_url.match(eval(url_pattern_product))[1];

    // Get Category for url
    let category_url;
    if (brand == 'dior') {
      const categoryMapping = {
        フレグランス: "フレグランス",
        スプレー: "スプレー",
        キャンドル: "キャンドル",
        パウダ: "パウダ",
        バーム:"スキンケア",
        肌:"スキンケア"

      };
      category_url = Object.keys(categoryMapping).find(key => decoded_url.includes(key)) || "None";  
    } else {
      const c_pattern = /\/\/.*\/\w{2}\/(.*?)\//;
      category_url = url.match(c_pattern)[1];
    }

    await page.goto(url);
    await delay(2000);

    const dataItem = {
      url: url,
      product_url: product_url,
      category_url: category_url,
      product: null,
      pricenum: null,
      category: null,
      loading_date_price: loading_date_price,
      price_eur: null
    };

    try {
      // Product and Price from Class Names
      const productElement = await page.waitForSelector(String(product_element), { visible: true });
      const product = await page.evaluate(element => element.textContent, productElement);
      const priceElement = await page.waitForSelector(String(price_element), { visible: true });
      const price = await page.evaluate(element => element.textContent, priceElement);

      // Get highlighted category
      let category;
      if (brand == 'dior') {
        const categoryElement = await page.waitForSelector('.desktop-navigation-tab--open', { visible: true });
        category = await categoryElement.$eval('a', (element) => element.getAttribute('aria-label'));
      } else {
        category = await page.evaluate(() => {
          const xpath = '//*[@id="main-navigation"]/ul[1]';
          const result = document.evaluate(xpath, document, null, XPathResult.FIRST_ORDERED_NODE_TYPE, null);
          const ul = result.singleNodeValue;
  
          if (!ul) {
            return null;
          }
  
          const liItems = Array.from(ul.querySelectorAll('li'));
          for (const li of liItems) {
            const span = li.querySelector('span[style]');
  
            if (span) {
              return span.textContent.trim();
            }
          }
  
          return null;
        });
      }

      // Push data items
      dataItem.product_url = product_url.replaceAll("-"," ");
      dataItem.product = product.toLowerCase();
      dataItem.pricenum = parseFloat(price.replace(/[^0-9.]/g, "")); // Only keeping numerical characters from price variable
      dataItem.category = category.toLowerCase();
      dataItem.loading_date_price = loading_date_price;
      dataItem.price_eur = dataItem.pricenum / urls[i].rate;
      data.push(dataItem);

    } catch (error) {
      console.log(error);
      console.log('Error occurred for URL:', url);
    }
  }

  // Print the result
  console.log(data);

  // Insert data into the "f_website_prices" table
  for (const item of data) {
    const query = `
    INSERT INTO public.f_website_prices (url, product_url, category_url, product, price, category, loading_date_price, price_eur)
    VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
    ON CONFLICT (url)
    DO UPDATE SET product = EXCLUDED.product, price = EXCLUDED.price, category = EXCLUDED.category, loading_date_price = EXCLUDED.loading_date_price, price_eur = EXCLUDED.price_eur;
  `;
  const values = [item.url, item.product_url, item.category_url, item.product, item.pricenum, item.category, item.loading_date_price, item.price_eur];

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
